"""Sentence embeddings on onnxruntime (milestone 1 foundation).

Replaces sentence-transformers + torch, which made the frozen game service
gigabytes big. Same model and same maths as before (all-MiniLM-L6-v2:
WordPiece tokens, 256-token truncation, mean pooling over the attention
mask, L2 normalisation), so the vectors match the old ones and the
thresholds tuned on them (fast path, scene shift, claim sentences,
retrieval cut-offs) still hold.

Two models (docs/languages.md): sessions in English keep all-MiniLM-L6-v2 and
its thresholds; every other language uses Granite Embedding 97M Multilingual R2
(Apache 2.0), which also matches a line in one language to a page in another.
`use()` switches; `limits()` are the thresholds tuned for the one in use.

The model folder holds onnx/model.onnx + tokenizer.json, as published at
huggingface.co/sentence-transformers/<model>. It is looked up in
$ADM_MODELS_DIR/embed/<model>, then <repo>/models/embed/<model>.
"""
import os
from pathlib import Path

import numpy as np

ENGLISH = os.environ.get("ADM_EMBED_MODEL", "all-MiniLM-L6-v2")
MULTILINGUAL = os.environ.get("ADM_EMBED_MODEL_MULTI", "granite-embedding-97m-multilingual-r2")
MODEL_NAME = ENGLISH  # the one in use
FILES = ("model.onnx", "model_quint8_avx2.onnx")  # whichever is there, the full one first
CLS = {"granite-embedding-97m-multilingual-r2"}  # pooled by the first token, not the mean
MAX_TOKENS = 256


class limits:
    """Cosine similarities (and distances) that mean something, per model."""

    def __init__(self):
        multi = MODEL_NAME in CLS
        # (measured with evals/search_check.py)
        self.claim_sentence = 0.37 if multi else 0.40  # a sentence that repeats a refused claim
        self.page = 0.80 if multi else 0.85            # farthest useful wiki section (distance)
        self.log_line = 0.78 if multi else 0.80        # ... and line of the session's log


# Granite's vectors all point much the same way (unrelated sentences score
# 0.7), so the direction they share is taken out: the average of these lines.
_COMMON = ("You walk on through the quiet street.", "He answers your question and goes back to his work.", "The door is closed.",
           "She waits by the window without a word.", "I ask about the road.", "The fire is low and the room is dark.",
           "They talk for a while about ordinary things.", "A man sits at the table and drinks.", "The old town has a market and a mill.",
           "You arrive somewhere new and look around.", "Something is wrong here.", "He takes the coin and nods.",
           "Você anda pela rua silenciosa.", "Ele responde à sua pergunta e volta ao trabalho.", "A porta está fechada.",
           "Eu pergunto sobre a estrada.", "El fuego está bajo y la sala está oscura.", "Un hombre bebe sentado a la mesa.",
           "La vieille ville a un marché et un moulin.", "Elle attend près de la fenêtre.", "Der Mann nimmt die Münze und nickt.",
           "Sie kommen an und sehen sich um.")
_centre = {}


def tag() -> str:
    """What an index is marked with: the model, and how its vectors are made."""
    return MODEL_NAME + ("+centred" if MODEL_NAME in CLS else "")


def use(name: str):
    global MODEL_NAME
    MODEL_NAME = name


_REPO = Path(__file__).resolve().parent.parent
_loaded = {}  # name -> (session, tokenizer)


def model_dir() -> Path:
    roots = [os.environ.get("ADM_MODELS_DIR", ""), str(_REPO / "models")]
    for root in filter(None, roots):
        d = Path(root) / "embed" / MODEL_NAME
        if any((d / "onnx" / f).exists() for f in FILES):
            return d
    raise FileNotFoundError(f"embedding model {MODEL_NAME} not found; set ADM_MODELS_DIR "
                            f"(looked in {', '.join(filter(None, roots))})")


def _load():
    if MODEL_NAME not in _loaded:
        import onnxruntime as ort
        from tokenizers import Tokenizer
        d = model_dir()
        tok = Tokenizer.from_file(str(d / "tokenizer.json"))
        tok.enable_truncation(MAX_TOKENS)
        tok.enable_padding()
        opts = ort.SessionOptions()
        opts.log_severity_level = 3
        # Two threads are plenty for a sentence or two, and leave the CPU to
        # the voice: with every core each, the two models fought and the
        # voice's first words came 1.3-2.0 s late instead of ~0.8 s
        # (foundation test, 3 Dec 2026).
        opts.intra_op_num_threads = int(os.environ.get("ADM_EMBED_THREADS", "2"))
        model = next(d / "onnx" / f for f in FILES if (d / "onnx" / f).exists())
        _loaded[MODEL_NAME] = (ort.InferenceSession(str(model), opts, providers=["CPUExecutionProvider"]), tok)
    return _loaded[MODEL_NAME]


def encode(texts, batch_size: int = 32) -> np.ndarray:
    """Unit-length float32 vectors, one row per text."""
    v = _encode(texts, batch_size)
    if MODEL_NAME not in CLS or not len(v):
        return v
    if MODEL_NAME not in _centre:
        _centre[MODEL_NAME] = _encode(list(_COMMON)).mean(0)
    v = v - _centre[MODEL_NAME]
    return (v / np.clip(np.linalg.norm(v, axis=1, keepdims=True), 1e-12, None)).astype(np.float32)


def _encode(texts, batch_size: int = 32) -> np.ndarray:
    if isinstance(texts, str):
        texts = [texts]
    sess, tok = _load()
    names = {i.name for i in sess.get_inputs()}
    out = []
    for start in range(0, len(texts), batch_size):
        enc = tok.encode_batch(list(texts[start:start + batch_size]))
        ids = np.array([e.ids for e in enc], dtype=np.int64)
        mask = np.array([e.attention_mask for e in enc], dtype=np.int64)
        feed = {"input_ids": ids, "attention_mask": mask}
        if "token_type_ids" in names:
            feed["token_type_ids"] = np.zeros_like(ids)
        hidden = sess.run(None, feed)[0]  # (batch, tokens, dim)
        m = mask[..., None].astype(np.float32)
        if hidden.ndim == 2:  # already pooled
            pooled = hidden
        elif MODEL_NAME in CLS:
            pooled = hidden[np.arange(len(ids)), mask.argmax(1)]  # the first real token
        else:
            pooled = (hidden * m).sum(1) / np.clip(m.sum(1), 1e-9, None)
        out.append(pooled / np.clip(np.linalg.norm(pooled, axis=1, keepdims=True), 1e-12, None))
    if not out:
        return np.zeros((0, 384), dtype=np.float32)
    return np.concatenate(out).astype(np.float32)


def cos_sim(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Cosine similarity matrix of two sets of unit vectors."""
    return np.atleast_2d(a) @ np.atleast_2d(b).T


def vocab() -> dict:
    """The tokenizer's whole-word vocabulary (lower-case WordPiece)."""
    return _load()[1].get_vocab()
