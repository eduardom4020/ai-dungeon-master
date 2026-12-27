"""The narrator in every language but English: Supertonic 3 (ONNX, 99M, on the
CPU). It reads plain text, so it needs no phonemizer: espeak-ng, which most
voices need for Portuguese, is GPL and can't ship with the game.

    v = MultiVoice("pt")            # one of LANGUAGES
    for clause, pcm in v.speak("A porta range, devagar.", voice="M1"):
        ...                         # int16 mono PCM at 24 kHz, as voice.Voice

Same interface as voice.Voice (Kokoro, which stays the English narrator).
Licence of the model: BigScience OpenRAIL-M (free, commercial use allowed, no
royalty; its use restrictions must be passed on to the players). Inference
follows Supertone's own MIT-licensed example (py/helper.py).
Model files: $ADM_MODELS_DIR/supertonic-3/{onnx/*, voice_styles/*.json}.

Names from another language ("Ironfist" in a Portuguese story) are said with
that language's own sounds. The model reads a whole text in one language, and a
language tag in the middle of a sentence garbles it. So the name is encoded a
second time inside a short sentence of its own language (CARRIERS), and that
encoding of its letters takes the place of the first one; the sentence is then
spoken in one go, with one voice and no cut. set_lexicon() says which words.
"""
import json
import os
import re
import unicodedata
from pathlib import Path

import numpy as np

import voice as kokoro

SAMPLE_RATE = kokoro.SAMPLE_RATE  # what the window plays
LANGUAGES = ("ar bg cs da de el en es et fi fr hi hr hu id it ja ko lt lv nl pl pt ro ru sk sl sv tr uk vi").split()
STEPS = int(os.environ.get("ADM_VOICE_STEPS", "5"))  # more is cleaner and slower
SPEED = 1.0
# A plain sentence of each language a name may come from: the name is read there.
CARRIERS = {"en": "I spoke with {} yesterday.", "pt": "Eu falei com {} ontem.", "es": "Ayer hablé con {} en casa.",
            "fr": "J'ai parlé avec {} hier.", "de": "Ich habe mit {} gesprochen.", "it": "Ho parlato con {} ieri."}
_SWAP = str.maketrans({"–": "-", "‑": "-", "—": "-", "_": " ", "“": '"', "”": '"', "„": '"', "«": '"', "»": '"', "‘": "'",
                       "’": "'", "´": "'", "`": "'", "[": " ", "]": " ", "|": " ", "/": " ", "#": " ", "*": " ", "\\": " "})


def model_dir() -> Path:
    for root in filter(None, [os.environ.get("ADM_MODELS_DIR", ""), str(Path(__file__).resolve().parent.parent / "models")]):
        d = Path(root) / "supertonic-3"
        if (d / "onnx" / "vector_estimator.onnx").exists():
            return d
    raise FileNotFoundError("Supertonic 3 model not found; set ADM_MODELS_DIR")


def _resample(x: np.ndarray, src: int, dst: int) -> np.ndarray:
    """Band-limited, by FFT: one clause at a time, silence at both ends."""
    n = int(round(len(x) * dst / src))
    if src == dst or n < 2:
        return x
    X = np.fft.rfft(x)
    keep = n // 2 + 1
    X = X[:keep] if len(X) >= keep else np.pad(X, (0, keep - len(X)))
    return np.fft.irfft(X, n) * (n / len(x))


def _nfkd(text: str) -> str:
    return unicodedata.normalize("NFKD", text)


class MultiVoice:
    def __init__(self, lang: str, threads: int = 0):
        import onnxruntime as ort
        if lang not in LANGUAGES:
            raise ValueError(f"no voice for {lang!r}; there is: {', '.join(LANGUAGES)}")
        self.lang, self.dir = lang, model_dir()
        d = self.dir / "onnx"
        cfg = json.loads((d / "tts.json").read_text(encoding="utf-8"))
        self.rate = cfg["ae"]["sample_rate"]
        self.chunk = cfg["ae"]["base_chunk_size"] * cfg["ttl"]["chunk_compress_factor"]
        self.dim = cfg["ttl"]["latent_dim"] * cfg["ttl"]["chunk_compress_factor"]
        self.index = json.loads((d / "unicode_indexer.json").read_text(encoding="utf-8"))
        opts = ort.SessionOptions()
        opts.log_severity_level = 3
        if threads:
            opts.intra_op_num_threads = threads
        load = lambda n: ort.InferenceSession(str(d / f"{n}.onnx"), opts, providers=["CPUExecutionProvider"])
        self.duration, self.encoder = load("duration_predictor"), load("text_encoder")
        self.flow, self.vocoder = load("vector_estimator"), load("vocoder")
        self.voices, self.g2p, self.unknown_words = {}, {}, 0
        self.rng = np.random.default_rng(7)
        self.foreign, self._runs, self._said = {}, None, {}

    def set_lexicon(self, words: dict) -> None:
        """{name word: the language it is from}, from pronounce.languages().
        Replaces the previous world's. Any other name is read by the spelling
        of the story's own language."""
        words = {_nfkd(w): str(lang) for w, lang in (words or {}).items() if lang in CARRIERS and lang != self.lang}
        one = "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True))
        runs = re.compile(rf"(?<!\w)(?:{one})(?:[ -](?:{one}))*(?!\w)") if words else None
        self.foreign, self._runs, self._said = words, runs, {}

    def _style(self, name: str):
        if name not in self.voices:
            d = json.loads((self.dir / "voice_styles" / f"{name}.json").read_text(encoding="utf-8"))
            self.voices[name] = tuple(np.array(d[k]["data"], dtype=np.float32).reshape(d[k]["dims"])
                                      for k in ("style_ttl", "style_dp"))
        return self.voices[name]

    def _tagged(self, text: str, lang: str) -> str:
        """The text as the model gets it, one letter per id."""
        t = _nfkd(text.translate(_SWAP))
        t = "".join(c for c in t if unicodedata.category(c) not in ("So", "Cs", "Cc") or c in "\n\t ")
        t = re.sub(r"\s+([,.!?;:'])", r"\1", " ".join(t.split()))
        if not re.search(r"[.!?;:,'\")…。」』】〉》]$", t):
            t += "."
        t = f"<{lang}>{t}</{lang}>"
        return "".join(c for c in t if ord(c) < len(self.index) and self.index[ord(c)] >= 0)

    def _ids(self, tagged: str) -> np.ndarray:
        return np.array([[self.index[ord(c)] for c in tagged]], dtype=np.int64)

    def _encode(self, tagged: str, ttl) -> np.ndarray:
        ids = self._ids(tagged)
        return self.encoder.run(None, {"text_ids": ids, "style_ttl": ttl,
                                       "text_mask": np.ones((1, 1, ids.shape[1]), dtype=np.float32)})[0]

    def _own_sounds(self, emb: np.ndarray, tagged: str, voice: str, ttl) -> np.ndarray:
        """The encoded sentence with each foreign name encoded in its own language."""
        out, foreign, runs, said = None, self.foreign, self._runs, self._said  # (another thread may set new ones meanwhile)
        for m in runs.finditer(tagged) if runs else ():
            words = [(w.start(), w.end(), foreign.get(w[0])) for w in re.finditer(r"[^\s-]+", m[0])]
            if None in (x[2] for x in words):  # a name with a hyphen of its own
                words = [(0, len(m[0]), foreign.get(m[0]))]
            i = 0
            while i < len(words):  # neighbours from one language are read together: "Grimbold Ironfist"
                j = i
                while j + 1 < len(words) and words[j + 1][2] == words[i][2]:
                    j += 1
                a, b, lang = words[i][0], words[j][1], words[i][2]
                i = j + 1
                if lang is None:
                    continue
                name, key = m[0][a:b], (m[0][a:b], lang, voice)
                if key not in said:
                    carrier = self._tagged(CARRIERS[lang].format(name), lang)
                    at = carrier.find(name)
                    said[key] = self._encode(carrier, ttl)[:, :, at:at + len(name)] if at >= 0 else None
                if said[key] is not None:
                    out = emb.copy() if out is None else out
                    out[:, :, m.start() + a:m.start() + b] = said[key]
        return emb if out is None else out

    def speak_text(self, text: str, voice: str, speed: float = SPEED) -> np.ndarray:
        """One piece of text -> int16 PCM (no clause splitting)."""
        if not re.search(r"\w", text):
            return np.zeros(0, dtype=np.int16)
        ttl, dp = self._style(voice)
        tagged = self._tagged(text, self.lang)
        ids = self._ids(tagged)
        mask = np.ones((1, 1, ids.shape[1]), dtype=np.float32)
        secs = self.duration.run(None, {"text_ids": ids, "style_dp": dp, "text_mask": mask})[0] / speed
        emb = self._own_sounds(self._encode(tagged, ttl), tagged, voice, ttl)
        samples = int(float(secs.max()) * self.rate)
        n = max(1, (samples + self.chunk - 1) // self.chunk)
        x = self.rng.standard_normal((1, self.dim, n)).astype(np.float32)
        lat_mask = np.ones((1, 1, n), dtype=np.float32)
        for step in range(STEPS):
            x = self.flow.run(None, {"noisy_latent": x, "text_emb": emb, "style_ttl": ttl, "text_mask": mask,
                                     "latent_mask": lat_mask, "current_step": np.array([step], dtype=np.float32),
                                     "total_step": np.array([STEPS], dtype=np.float32)})[0]
        wav = self.vocoder.run(None, {"latent": x})[0].reshape(-1)[:samples]
        wav = _resample(wav.astype(np.float64), self.rate, SAMPLE_RATE)
        return (np.clip(wav, -1, 1) * 32767).astype(np.int16)

    def for_persona(self, persona: str, voices: dict, words) -> str:
        """An NPC's voice: her or his, by the words of the language's pack."""
        p = persona.lower()
        n = lambda k: len(re.findall(r"(?<!\w)(?:" + "|".join(map(re.escape, words(k))) + r")(?!\w)", p)) if words(k) else 0
        return voices.get("she", "F3") if n("she") > n("he") else voices.get("he", "M2")

    def speak(self, sentence: str, voice: str, speed: float = SPEED):
        """Yield (clause, int16 PCM), one per clause."""
        for c in kokoro.clauses(sentence):
            pcm = self.speak_text(c, voice, speed)
            if pcm.size:
                yield c, pcm
