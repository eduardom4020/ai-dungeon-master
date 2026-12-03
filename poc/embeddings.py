"""Sentence embeddings on onnxruntime (milestone 1 foundation).

Replaces sentence-transformers + torch, which made the frozen game service
gigabytes big. Same model and same maths as before (all-MiniLM-L6-v2:
WordPiece tokens, 256-token truncation, mean pooling over the attention
mask, L2 normalisation), so the vectors match the old ones and the
thresholds tuned on them (fast path, scene shift, claim sentences,
retrieval cut-offs) still hold.

The model folder holds onnx/model.onnx + tokenizer.json, as published at
huggingface.co/sentence-transformers/<model>. It is looked up in
$ADM_MODELS_DIR/embed/<model>, then <repo>/models/embed/<model>.
"""
import os
from pathlib import Path

import numpy as np

MODEL_NAME = os.environ.get("ADM_EMBED_MODEL", "all-MiniLM-L6-v2")
MAX_TOKENS = 256
_REPO = Path(__file__).resolve().parent.parent
_session = _tokenizer = None


def model_dir() -> Path:
    roots = [os.environ.get("ADM_MODELS_DIR", ""), str(_REPO / "models")]
    for root in filter(None, roots):
        d = Path(root) / "embed" / MODEL_NAME
        if (d / "onnx" / "model.onnx").exists():
            return d
    raise FileNotFoundError(f"embedding model {MODEL_NAME} not found; set ADM_MODELS_DIR "
                            f"(looked in {', '.join(filter(None, roots))})")


def _load():
    global _session, _tokenizer
    if _session is None:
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
        _session = ort.InferenceSession(str(d / "onnx" / "model.onnx"), opts, providers=["CPUExecutionProvider"])
        _tokenizer = tok
    return _session, _tokenizer


def encode(texts, batch_size: int = 32) -> np.ndarray:
    """Unit-length float32 vectors, one row per text."""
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
