"""Shared by the audio workers: progress lines, loudness, seamless loops, saving.

Each worker runs in its own model's Python environment (they pin different
torch versions), so this file needs only numpy and soundfile.
"""

from __future__ import annotations

import json
import sys
import time

import numpy as np
import soundfile as sf

# Target loudness per kind (RMS, dBFS) -- a simple stand-in for LUFS that keeps
# music under the voice and effects, and ambience under everything.
TARGET_RMS = {"music": -20.0, "ambience": -26.0, "sfx": -18.0, "stinger": -18.0}
PEAK = -1.0


def emit(event: str, **kw) -> None:
    """One progress line for the service (stdout is the protocol)."""
    print(json.dumps({"event": event, "t": round(time.time(), 2), **kw}), flush=True)


def to_2d(audio) -> np.ndarray:
    """Any (C, T) / (T,) / (1, C, T) array or tensor -> float32 (T, C)."""
    a = audio.detach().float().cpu().numpy() if hasattr(audio, "detach") else np.asarray(audio, dtype=np.float32)
    while a.ndim > 2:
        a = a[0]
    if a.ndim == 1:
        a = a[:, None]
    elif a.shape[0] <= 8 and a.shape[1] > a.shape[0]:  # (C, T)
        a = a.T
    return np.ascontiguousarray(a, dtype=np.float32)


def trim_silence(a: np.ndarray, sr: int, floor_db: float = -50.0) -> np.ndarray:
    """Cut leading/trailing near-silence (one-shots only)."""
    env = np.abs(a).max(axis=1)
    on = np.where(env > 10 ** (floor_db / 20))[0]
    if not len(on):
        return a
    pad = int(0.02 * sr)
    return a[max(0, on[0] - pad): min(len(a), on[-1] + 4 * pad)]


def normalise(a: np.ndarray, kind: str) -> np.ndarray:
    rms = float(np.sqrt(np.mean(a ** 2)) + 1e-9)
    a = a * (10 ** (TARGET_RMS.get(kind, -20.0) / 20) / rms)
    peak = float(np.abs(a).max() + 1e-9)
    lim = 10 ** (PEAK / 20)
    if peak > lim:
        a = a * (lim / peak)
    return a


def trim_fades(a: np.ndarray, sr: int, drop_db: float = 15.0) -> np.ndarray:
    """Cut a song's fade-in and fade-out (music models end pieces like songs):
    keep from the first to the last 50 ms frame within drop_db of the median level."""
    hop = sr // 20
    n = len(a) // hop
    if n < 20:
        return a
    rms = np.sqrt((a[: n * hop].mean(axis=1).reshape(n, hop) ** 2).mean(axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    loud = np.where(db > np.median(db) - drop_db)[0]
    if len(loud) < n // 2:
        return a
    return a[loud[0] * hop: (loud[-1] + 1) * hop]


def loopify(a: np.ndarray, sr: int, xfade: float = 1.5) -> np.ndarray:
    """Make a seamless loop: the tail crossfades into the head (equal power)."""
    a = trim_fades(a, sr)
    n = int(xfade * sr)
    if len(a) < 4 * n:
        return a
    t = np.linspace(0, np.pi / 2, n, dtype=np.float32)[:, None]
    head, tail = a[:n], a[-n:]
    out = a[:-n].copy()
    out[:n] = head * np.sin(t) + tail * np.cos(t)
    return out


def fades(a: np.ndarray, sr: int, fin: float = 0.005, fout: float = 0.08) -> np.ndarray:
    i, o = int(fin * sr), int(fout * sr)
    if len(a) > i + o:
        a[:i] *= np.linspace(0, 1, i, dtype=np.float32)[:, None]
        a[-o:] *= np.linspace(1, 0, o, dtype=np.float32)[:, None]
    return a


def finish(audio, sr: int, clip: dict, path: str) -> dict:
    """Post-process one clip and save it as OGG Vorbis. Returns its library record."""
    a = to_2d(audio)
    if clip.get("loop"):
        a = loopify(a, sr)
    else:
        a = fades(trim_silence(a, sr), sr)
    a = normalise(a, clip.get("kind", "sfx"))
    # In small blocks: libsndfile's Vorbis encoder overflows the stack on long writes.
    with sf.SoundFile(path, "w", sr, a.shape[1], format="OGG", subtype="VORBIS") as f:
        for i in range(0, len(a), 8192):
            f.write(a[i:i + 8192])
    return {"seconds": round(len(a) / sr, 2), "sr": sr, "channels": int(a.shape[1])}


def read_jobs(path: str) -> list:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def fail(msg: str) -> None:
    emit("fatal", error=msg)
    sys.exit(1)
