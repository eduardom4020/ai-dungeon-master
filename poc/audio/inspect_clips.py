"""Look at generated clips without listening: stats per clip and a spectrogram sheet.

    python inspect_clips.py <folder or files...> [--png sheet.png]

Per clip: length, loudness (RMS dBFS), peak, how much is near-silent, how much
the level moves (a flat line = a drone or noise; very jumpy = clicks), and the
spectral centroid (dark vs bright). Catches broken output -- silence, clipping,
white noise, a click -- not taste; that needs ears.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import soundfile as sf


def stats(path: Path) -> dict:
    a, sr = sf.read(str(path), dtype="float32", always_2d=True)
    m = a.mean(axis=1)
    hop = max(1, sr // 20)  # 50 ms frames
    frames = m[: len(m) // hop * hop].reshape(-1, hop)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    spec = np.abs(np.fft.rfft(m[: min(len(m), sr * 10)]))
    freqs = np.fft.rfftfreq(min(len(m), sr * 10), 1 / sr)
    flat = np.exp(np.mean(np.log(spec + 1e-9))) / (np.mean(spec) + 1e-9)  # 1 = white noise
    return {"file": path.name, "s": round(len(m) / sr, 1), "rms_db": round(float(20 * np.log10(np.sqrt((m ** 2).mean()) + 1e-12)), 1),
            "peak": round(float(np.abs(a).max()), 2), "silent_%": round(float((db < -50).mean() * 100)),
            "level_sd_db": round(float(db[db > -60].std()) if (db > -60).any() else 0.0, 1),
            "centroid_hz": int((spec * freqs).sum() / (spec.sum() + 1e-9)), "flatness": round(float(flat), 3),
            # a loop's wrap: level of its last vs first 300 ms (big = an audible jump)
            "seam_db": round(float(abs(db[-6:].mean() - db[:6].mean())), 1) if len(db) > 12 else None}


def spectrogram(path: Path, w: int = 600, h: int = 120) -> np.ndarray:
    a, sr = sf.read(str(path), dtype="float32", always_2d=True)
    m = a.mean(axis=1)
    n = 1024
    hop = max(n // 4, len(m) // w)
    cols = []
    win = np.hanning(n)
    for i in range(0, max(1, len(m) - n), hop):
        cols.append(np.abs(np.fft.rfft(m[i:i + n] * win))[: n // 2])
    s = 20 * np.log10(np.array(cols).T + 1e-6)
    s = np.clip((s + 80) / 80, 0, 1)[::-1]
    # log-frequency rows
    idx = (np.geomspace(1, s.shape[0] - 1, h)).astype(int)[::-1]
    img = s[s.shape[0] - 1 - idx]
    xi = np.linspace(0, img.shape[1] - 1, w).astype(int)
    return (img[:, xi] * 255).astype(np.uint8)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--png")
    a = ap.parse_args()
    files = []
    for p in map(Path, a.paths):
        files += sorted(p.glob("*.ogg")) + sorted(p.glob("*.wav")) if p.is_dir() else [p]
    for f in files:
        print(stats(f))
    if a.png and files:
        from PIL import Image, ImageDraw
        tiles = [spectrogram(f) for f in files]
        sheet = Image.new("L", (600, len(tiles) * 140), 255)
        d = ImageDraw.Draw(sheet)
        for i, (f, t) in enumerate(zip(files, tiles)):
            sheet.paste(Image.fromarray(t), (0, i * 140 + 18))
            d.text((4, i * 140 + 3), f"{f.parent.name}/{f.name}", fill=0)
        sheet.save(a.png)
        print("sheet:", a.png)


if __name__ == "__main__":
    sys.exit(main())
