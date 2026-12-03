"""Phase 0, test 8: how fast can Kokoro speak the DM's sentences on this PC?

    <tts venv>\\python tts_bench.py <playtest.jsonl> [--model fp32|int8|fp16] [--threads N] [--voice bm_george]

Kokoro 82M (Apache 2.0) through onnxruntime, phonemes from misaki (Apache
2.0) with NO espeak fallback (espeak-ng is GPL, see the milestone 1 plan):
words misaki can't spell come back as a marker and are counted here.
Sentences are the narration sentences of a real playtest log. For each:
G2P time, synthesis time, audio length; the real-time factor (RTF) is
synthesis / audio, so < 1 means faster than it plays. Also the time to the
first sentence's audio, the number the plan's "time to first audio" needs.
Writes the first few clips as .wav next to the log for listening.
"""
import argparse
import json
import re
import statistics
import time
from pathlib import Path

import numpy as np
import onnxruntime as ort
import soundfile as sf
from misaki import en

KOKORO = Path(r"C:\AI\tts-bench\kokoro")
MODELS = {"fp32": "onnx/model.onnx", "int8": "onnx/model_quantized.onnx", "fp16": "onnx/model_fp16.onnx"}
SR = 24000


def sentences_from(log: Path, n: int):
    out = []
    for line in log.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        for s in re.findall(r'.+?(?:[.!?…]+["”’]?(?=\s|$)|$)', r.get("dm") or "", re.S):
            if s.strip():
                out.append(s.strip())
    return out[:n]


def clauses(sentence: str, min_words: int = 4):
    """Split at , ; : and dashes, merging pieces shorter than min_words, so
    the voice can start on the first clause instead of the whole sentence."""
    parts = re.split(r"(?<=[,;:—–])\s+", sentence)
    out = []
    for p in parts:
        if out and len(out[-1].split()) < min_words:
            out[-1] += " " + p
        else:
            out.append(p)
    if len(out) > 1 and len(out[-1].split()) < min_words:
        last = out.pop()
        out[-1] += " " + last
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--model", default="fp32", choices=MODELS)
    ap.add_argument("--threads", type=int, default=0, help="onnxruntime intra-op threads (0 = its default)")
    ap.add_argument("--voice", default="bm_george")
    ap.add_argument("-n", type=int, default=60)
    ap.add_argument("--provider", default="CPUExecutionProvider")
    ap.add_argument("--clauses", action="store_true", help="synthesize clause by clause; report the first clause")
    a = ap.parse_args()

    vocab = json.loads((KOKORO / "tokenizer.json").read_text(encoding="utf-8"))["model"]["vocab"]
    voice = np.fromfile(KOKORO / "voices" / f"{a.voice}.bin", dtype=np.float32).reshape(-1, 1, 256)
    opts = ort.SessionOptions()
    if a.threads:
        opts.intra_op_num_threads = a.threads
    t = time.perf_counter()
    sess = ort.InferenceSession(str(KOKORO / MODELS[a.model]), opts, providers=[a.provider])
    g2p = en.G2P(trf=False, british=a.voice.startswith("b"), fallback=None)
    g2p("Warm up the tagger.")
    load_s = time.perf_counter() - t

    rows, unknown = [], 0
    out_dir = Path(a.log).with_suffix("")
    units = sentences_from(Path(a.log), a.n)
    if a.clauses:  # time to first audio = the first clause of each sentence
        units = [clauses(s)[0] for s in units]
    for i, s in enumerate(units):
        t0 = time.perf_counter()
        phonemes, tokens = g2p(s)
        unknown += sum(1 for tk in tokens if tk.phonemes in (None, "❓"))
        ids = [vocab[c] for c in phonemes if c in vocab][:510]
        t1 = time.perf_counter()
        style = voice[min(len(ids), len(voice) - 1)]
        audio = sess.run(None, {"input_ids": np.array([[0, *ids, 0]], dtype=np.int64), "style": style,
                                "speed": np.array([1.0], dtype=np.float32)})[0].reshape(-1)
        t2 = time.perf_counter()
        dur = len(audio) / SR
        rows.append({"g2p": t1 - t0, "synth": t2 - t1, "audio": dur, "words": len(s.split())})
        if i < 4:
            sf.write(f"{out_dir}-tts-{a.model}-{i}.wav", audio, SR)
    rtf = [r["synth"] / r["audio"] for r in rows]
    med = statistics.median
    print(f"model {a.model} threads {a.threads or 'default'} provider {a.provider}: load {load_s:.1f}s, "
          f"{len(rows)} {'first clauses' if a.clauses else 'sentences'}, words not spelled by misaki: {unknown}")
    print(f"  per sentence: g2p {med([r['g2p'] for r in rows]) * 1000:.0f} ms, synth {med([r['synth'] for r in rows]):.2f} s "
          f"(p90 {sorted(r['synth'] for r in rows)[int(.9 * len(rows))]:.2f}), audio {med([r['audio'] for r in rows]):.1f} s")
    ready = [r["g2p"] + r["synth"] for r in rows]
    print(f"  RTF median {med(rtf):.2f}, max {max(rtf):.2f}; ready to play after: median {med(ready):.2f} s, "
          f"p90 {sorted(ready)[int(.9 * len(ready))]:.2f} s, max {max(ready):.2f} s")


if __name__ == "__main__":
    main()
