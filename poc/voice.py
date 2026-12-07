"""The narrator's voice (milestone 1, beta): Kokoro 82M (int8 ONNX, Apache
2.0) on the CPU, phonemes from misaki (Apache 2.0) with NO espeak fallback
(espeak-ng is GPL). Phase 0 measured it: the first clause of a sentence is
ready ~0.6 s after the sentence, ~6x faster than real time, and it doesn't
slow the LLM (which is on the GPU).

    v = Voice()                     # loads in ~1 s
    for pcm in v.speak("The door creaks open, slowly.", voice="bm_george"):
        ...                         # int16 mono PCM at 24 kHz, one clause per chunk

Words misaki can't spell (invented names, mostly) are left out of the audio
for now; the Creator's pronunciation list (plan, section 4a) fixes that.
Model files: $ADM_MODELS_DIR/kokoro/{onnx/model_quantized.onnx, tokenizer.json, voices/*.bin}.
"""
import json
import os
import re
from pathlib import Path

import numpy as np

SAMPLE_RATE = 24000
NARRATOR = os.environ.get("ADM_NARRATOR_VOICE", "bm_george")
_REPO = Path(__file__).resolve().parent.parent


def model_dir() -> Path:
    for root in filter(None, [os.environ.get("ADM_MODELS_DIR", ""), str(_REPO / "models")]):
        d = Path(root) / "kokoro"
        if (d / "onnx" / "model_quantized.onnx").exists():
            return d
    raise FileNotFoundError("Kokoro model not found; set ADM_MODELS_DIR")


def clauses(sentence: str, min_words: int = 4, max_words: int = 14) -> list:
    """Split at , ; : and dashes, merging pieces under min_words, so the
    voice starts on the first clause instead of the whole sentence."""
    parts = [p for p in re.split(r"(?<=[,;:—–])\s+", sentence.strip()) if p]
    out = []
    for p in parts:
        if out and len(out[-1].split()) < min_words:
            out[-1] += " " + p
        else:
            out.append(p)
    if len(out) > 1 and len(out[-1].split()) < min_words:
        last = out.pop()
        out[-1] += " " + last
    # A long clause (the DM's first is often 15-25 words) takes 1-1.5 s to
    # synthesize before anything is heard: split it once more at a joining
    # word, keeping at least 5 words on each side.
    split = []
    for c in out:
        words = c.split()
        cut = next((i for i in range(5, len(words) - 4)
                    if words[i].lower() in _JOINERS), None) if len(words) > max_words else None
        if cut:
            split += [" ".join(words[:cut]), " ".join(words[cut:])]
        else:
            split.append(c)
    return split


_JOINERS = {"and", "as", "while", "but", "then", "before", "until", "when", "where", "which", "because", "though"}


class Voice:
    def __init__(self, threads: int = 0):
        import onnxruntime as ort
        from misaki import en
        d = model_dir()
        self.dir = d
        self.vocab = json.loads((d / "tokenizer.json").read_text(encoding="utf-8"))["model"]["vocab"]
        opts = ort.SessionOptions()
        opts.log_severity_level = 3
        if threads:
            opts.intra_op_num_threads = threads
        self.sess = ort.InferenceSession(str(d / "onnx" / "model_quantized.onnx"), opts,
                                         providers=["CPUExecutionProvider"])
        self.g2p = {b: en.G2P(trf=False, british=b, fallback=None) for b in (True, False)}
        self.voices = {}
        self.unknown_words = 0
        self.speak_text("Ready.")  # warm up the tagger and the model

    def set_lexicon(self, words: dict) -> None:
        """The world's pronunciations (pronounce.py): {name: phonemes}. Replaces
        the previous world's; without them, names the dictionary doesn't know
        are dropped from the speech."""
        for g in self.g2p.values():
            for w in getattr(self, "_added", set()):
                g.lexicon.golds.pop(w, None)
        self._added = set()
        for w, ph in (words or {}).items():
            for key in {w, w.lower()}:
                for g in self.g2p.values():
                    g.lexicon.golds[key] = ph
                self._added.add(key)

    def _style(self, voice: str):
        if voice not in self.voices:
            self.voices[voice] = np.fromfile(self.dir / "voices" / f"{voice}.bin", dtype=np.float32).reshape(-1, 1, 256)
        return self.voices[voice]

    def speak_text(self, text: str, voice: str = NARRATOR, speed: float = 1.0) -> np.ndarray:
        """One piece of text -> int16 PCM (no clause splitting)."""
        phonemes, tokens = self.g2p[voice[:1] == "b"](text)
        self.unknown_words += sum(1 for t in tokens if t.phonemes in (None, "❓"))
        ids = [self.vocab[c] for c in phonemes if c in self.vocab][:510]
        if not ids:
            return np.zeros(0, dtype=np.int16)
        style = self._style(voice)[min(len(ids), 509)]
        audio = self.sess.run(None, {"input_ids": np.array([[0, *ids, 0]], dtype=np.int64), "style": style,
                                     "speed": np.array([speed], dtype=np.float32)})[0].reshape(-1)
        return (np.clip(audio, -1, 1) * 32767).astype(np.int16)

    def speak(self, sentence: str, voice: str = NARRATOR, speed: float = 1.0):
        """Yield int16 PCM, one chunk per clause."""
        for c in clauses(sentence):
            pcm = self.speak_text(c, voice, speed)
            if pcm.size:
                yield c, pcm


def npc_voice(persona: str) -> str:
    """A voice for an NPC from their persona text: female or male by the
    pronouns it uses (narrator is bm_george, so NPCs get other voices)."""
    p = f" {persona.lower()} "
    she = len(re.findall(r"\b(she|her|hers|woman|girl|lady)\b", p))
    he = len(re.findall(r"\b(he|him|his|man|boy|lord)\b", p))
    return "bf_emma" if she > he else "am_michael"
