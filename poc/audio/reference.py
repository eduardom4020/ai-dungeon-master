"""Reference sounds: what the Creator's author likes, turned into inspiration.

A reference never becomes part of the game. It is only:
- measured (here, on the CPU) into a plain "sounds like" description that the
  Sound Designer reads -- tempo, key, brightness, attack, rhythm, texture;
- for music the author marks "clearly inspired": given to the music model as a
  style condition (ACE-Step text-to-music: random slices are encoded into a
  style embedding; the new music is generated from noise). Never the "cover",
  "repaint" or "extract" tasks, which rework the source audio itself.

And every piece made from a reference must pass the originality guard
(`originality()`): it is compared with the reference, melody/harmony (chroma)
and sound (log-mel), over every few-second stretch at every offset. A piece
that matches any stretch too closely is thrown away and made again, so no
part of a reference is ever copied or trimmed into the library.

    python reference.py analyse <in> <out.wav> <out.json>   # used by the service
    python reference.py compare <made> <reference>          # prints the guard's numbers

Runs in either audio environment (numpy + soundfile).
"""

from __future__ import annotations

import json
import sys

import numpy as np
import soundfile as sf

SR = 22050  # analysis rate
HOP = 512   # ~23 ms frames


# ---- reading ---------------------------------------------------------------------------
def load_mono(path: str, sr: int = SR, max_s: float = 240.0) -> np.ndarray:
    a, r = sf.read(path, dtype="float32", always_2d=True, frames=int(max_s * 48000 * 2))
    m = a.mean(axis=1)
    if r != sr:  # linear resampling: plenty for analysis
        n = int(len(m) * sr / r)
        m = np.interp(np.linspace(0, len(m) - 1, n), np.arange(len(m)), m).astype(np.float32)
    return m


def _stft_mag(m: np.ndarray, n: int = 2048, hop: int = HOP) -> np.ndarray:
    if len(m) < n:
        m = np.pad(m, (0, n - len(m)))
    frames = np.lib.stride_tricks.sliding_window_view(m, n)[::hop]
    return np.abs(np.fft.rfft(frames * np.hanning(n), axis=1)).T  # (bins, frames)


def chroma(mag: np.ndarray, sr: int = SR, n: int = 2048) -> np.ndarray:
    freqs = np.fft.rfftfreq(n, 1 / sr)
    ok = (freqs > 55) & (freqs < 4200)
    pc = np.round(12 * np.log2(freqs[ok] / 440.0)).astype(int) % 12
    c = np.zeros((12, mag.shape[1]), dtype=np.float32)
    for k in range(12):
        c[k] = mag[ok][pc == k].sum(axis=0)
    return c / (np.linalg.norm(c, axis=0, keepdims=True) + 1e-9)


def logmel(mag: np.ndarray, sr: int = SR, n: int = 2048, bands: int = 48) -> np.ndarray:
    freqs = np.fft.rfftfreq(n, 1 / sr)
    mel = 2595 * np.log10(1 + freqs / 700)
    edges = np.linspace(mel[1], mel[-1], bands + 1)
    idx = np.clip(np.digitize(mel, edges) - 1, 0, bands - 1)
    out = np.zeros((bands, mag.shape[1]), dtype=np.float32)
    for b in range(bands):
        out[b] = (mag[idx == b] ** 2).sum(axis=0)
    return np.log(out + 1e-8)


# ---- the description -----------------------------------------------------------------------
_KEYS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
_MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
_MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def features(m: np.ndarray, sr: int = SR) -> dict:
    mag = _stft_mag(m)
    rms = np.sqrt((np.lib.stride_tricks.sliding_window_view(np.pad(m, (0, 2048)), 2048)[::HOP] ** 2).mean(axis=1))
    db = 20 * np.log10(rms + 1e-9)
    loud = db > db.max() - 40
    dur = len(m) / sr
    freqs = np.fft.rfftfreq(2048, 1 / sr)
    spec = mag.mean(axis=1)
    centroid = float((spec * freqs).sum() / (spec.sum() + 1e-9))
    flat = float(np.exp(np.mean(np.log(spec + 1e-9))) / (np.mean(spec) + 1e-9))
    peak_i = int(np.argmax(rms))
    attack = peak_i * HOP / sr
    after = db[peak_i:]
    below = np.where(after < db[peak_i] - 20)[0]
    decay = (below[0] * HOP / sr) if len(below) else (len(after) * HOP / sr)
    # onsets and tempo
    flux = np.maximum(np.diff(np.log(mag + 1e-6), axis=1), 0).sum(axis=0)
    flux = (flux - flux.mean()) / (flux.std() + 1e-9)
    onsets = int(((flux[1:-1] > 1.5) & (flux[1:-1] > flux[:-2]) & (flux[1:-1] >= flux[2:])).sum())
    bpm = None
    if dur > 6:
        ac = np.correlate(flux, flux, "full")[len(flux) - 1:]
        lags = np.arange(len(ac)) * HOP / sr
        ok = (lags > 60 / 180) & (lags < 60 / 60)
        if ok.any():
            lag = lags[ok][np.argmax(ac[ok])]
            bpm = int(round(60 / lag))
    ch = chroma(mag).mean(axis=1)
    key, tonal = None, float(ch.max() / (ch.mean() + 1e-9))
    best = -2.0
    for i in range(12):
        for mode, prof in (("major", _MAJ), ("minor", _MIN)):
            r = float(np.corrcoef(np.roll(prof, i), ch)[0, 1])
            if r > best:
                best, key = r, f"{_KEYS[i]} {mode}"
    return {"seconds": round(dur, 2), "centroid_hz": int(centroid), "flatness": round(flat, 3),
            "attack_s": round(attack, 3), "decay_s": round(decay, 2), "onsets_per_s": round(onsets / max(dur, 0.1), 2),
            "bpm": bpm, "key": key if best > 0.5 else None, "tonal": round(tonal, 2),
            "dynamics_db": round(float(db[loud].std()) if loud.any() else 0.0, 1)}


def describe(f: dict, music: bool) -> str:
    """The features in plain words (what the Sound Designer reads)."""
    w = []
    c = f["centroid_hz"]
    w.append("very dark and muffled" if c < 700 else "dark and warm" if c < 1500 else
             "balanced" if c < 3000 else "bright" if c < 5000 else "very bright and crisp")
    w.append("noisy, textural" if f["flatness"] > 0.25 else "tonal, pitched" if f["tonal"] > 1.6 else "mixed tone and texture")
    if music:
        if f.get("bpm"):
            w.append(f"about {f['bpm']} bpm")
        if f.get("key"):
            w.append(f"in {f['key']}")
        r = f["onsets_per_s"]
        w.append("busy, many notes" if r > 4 else "steady pulse" if r > 1.5 else "slow, few events, held sounds")
        d = f["dynamics_db"]
        w.append("big swells and drops" if d > 8 else "even dynamics")
    else:
        s = f["seconds"]
        w.append(f"{s:.1f} seconds long")
        w.append("sudden sharp attack" if f["attack_s"] < 0.03 else "quick attack" if f["attack_s"] < 0.2
                 else "slow swelling start")
        w.append("short, dry tail" if f["decay_s"] < 0.3 else "ringing decay" if f["decay_s"] < 1.5 else "long fading tail")
        r = f["onsets_per_s"]
        if s > 1.5:
            w.append("a single event" if r < 0.8 else "a few separate hits" if r < 3 else "a rapid repeating pattern")
    return ", ".join(w)


def analyse(src: str, out_wav: str, out_json: str) -> dict:
    """Measure a reference and keep a 48 kHz stereo WAV copy for the music model."""
    a, r = sf.read(src, dtype="float32", always_2d=True)
    if a.shape[1] == 1:
        a = np.repeat(a, 2, axis=1)
    a = a[:, :2]
    if r != 48000:
        n = int(len(a) * 48000 / r)
        x = np.linspace(0, len(a) - 1, n)
        a = np.stack([np.interp(x, np.arange(len(a)), a[:, k]) for k in range(2)], axis=1).astype(np.float32)
    a = a[: 48000 * 600]  # ten minutes at most
    sf.write(out_wav, a, 48000, subtype="PCM_16")
    m = load_mono(out_wav)
    f = features(m)
    music = f["seconds"] > 8 and f["tonal"] > 1.2
    info = {"features": f, "looks_like": "music" if music else "sound",
            "music_words": describe(f, True), "sound_words": describe(f, False)}
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(info, fh, indent=1)
    return info


# ---- the originality guard ---------------------------------------------------------------
WINDOW_S = 4.0
# A made piece is rejected when any 4-second stretch matches a stretch of the
# reference this closely at any offset (chroma, mel: cosine, 1 = identical), or
# when its fingerprint matches pile up at one offset (z-score). Calibrated in
# phase 8 (docs/sound-library-report-*.md) on 416 pairs of different pieces and
# sounds (none flagged; highest chroma 0.84, mel 0.92, z 9.6) and 72 hidden
# copies: verbatim copies and pasted excerpts score ~1.0; 65 of 72 excerpts
# mixed quietly under other music are caught by the fingerprint.
LIMITS = {"chroma": 0.93, "mel": 0.96, "fingerprint_z": 10.0}


def _windows(x: np.ndarray, w: int, step: int) -> np.ndarray:
    if x.shape[1] < w:
        x = np.pad(x, ((0, 0), (0, w - x.shape[1])), mode="edge")
    v = np.lib.stride_tricks.sliding_window_view(x, w, axis=1)[:, ::step]  # (feat, n, w)
    v = v.transpose(1, 0, 2).reshape(v.shape[1], -1)
    v = v - v.mean(axis=1, keepdims=True)
    return v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)


def _max_filter(x: np.ndarray, size: int, axis: int) -> np.ndarray:
    pad = [(0, 0)] * x.ndim
    pad[axis] = (size // 2, size // 2)
    xp = np.pad(x, pad, mode="edge")
    return np.lib.stride_tricks.sliding_window_view(xp, size, axis=axis).max(axis=-1)


def _landmarks(mag: np.ndarray) -> dict:
    """Peak-pair hashes {(f1, f2, dt): [t1, ...]}: an audio fingerprint, robust
    to other sound playing over it (the way song-recognition apps work)."""
    s = np.log(mag[8:400] + 1e-6)  # ~90 Hz .. 4.3 kHz
    nb = _max_filter(_max_filter(s, 15, 0), 9, 1)
    peaks = (s == nb) & (s > np.median(s) + 2.0)
    f_idx, t_idx = np.nonzero(peaks)
    order = np.argsort(t_idx, kind="stable")
    f_idx, t_idx = f_idx[order], t_idx[order]
    out: dict = {}
    for i in range(len(t_idx)):
        n = 0
        for j in range(i + 1, min(i + 40, len(t_idx))):
            dt = t_idx[j] - t_idx[i]
            if dt < 1:
                continue
            if dt > 40:
                break
            if abs(int(f_idx[j]) - int(f_idx[i])) < 60:
                out.setdefault((int(f_idx[i]) // 2, int(f_idx[j]) // 2, int(dt)), []).append(int(t_idx[i]))
                n += 1
                if n >= 4:
                    break
    return out


def fingerprint_match(ma: np.ndarray, mb: np.ndarray) -> float:
    """How far the best-aligned fingerprint matches stand out from chance (a
    z-score): a copied passage piles matches up at one time offset, even under
    other sound; unrelated audio only scatters them."""
    la, lb = _landmarks(ma), _landmarks(mb)
    offs: dict = {}
    for h, ta in la.items():
        tb = lb.get(h)
        if not tb:
            continue
        for x in ta:
            for y in tb[:50]:
                offs[x - y] = offs.get(x - y, 0) + 1
    if not offs:
        return 0.0
    span = range(min(offs) - 1, max(offs) + 2)
    sm = np.array([offs.get(o - 1, 0) + offs.get(o, 0) + offs.get(o + 1, 0) for o in span], dtype=float)
    return round(float((sm.max() - sm.mean()) / (sm.std() + 1e-9)), 1)


def originality(made: str, ref: str) -> dict:
    """Closest match between any stretch of `made` and any stretch of `ref`:
    by melody/harmony (chroma), by sound (log-mel), and by fingerprint (seconds
    of the reference found inside, even under other sound). copied=True if any
    passes its limit."""
    a, b = load_mono(made), load_mono(ref)
    ma, mb = _stft_mag(a), _stft_mag(b)
    w = int(WINDOW_S * SR / HOP)
    out = {}
    for name, fn in (("chroma", chroma), ("mel", logmel)):
        fa, fb = fn(ma), fn(mb)
        if name == "mel":  # level-independent: compare shapes, not loudness
            fa, fb = fa - fa.mean(axis=0), fb - fb.mean(axis=0)
        wa, wb = _windows(fa, w, max(1, w // 4)), _windows(fb, w, 2)
        out[name] = round(float((wa @ wb.T).max()), 3)
    out["fingerprint_z"] = fingerprint_match(ma, mb)
    out["copied"] = (out["chroma"] >= LIMITS["chroma"] or out["mel"] >= LIMITS["mel"]
                     or out["fingerprint_z"] >= LIMITS["fingerprint_z"])
    return out


if __name__ == "__main__":
    if sys.argv[1] == "analyse":
        print(json.dumps(analyse(sys.argv[2], sys.argv[3], sys.argv[4])))
    elif sys.argv[1] == "compare":
        print(json.dumps(originality(sys.argv[2], sys.argv[3])))
