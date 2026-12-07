"""Sound-effect worker (MOSS-SoundEffect v2): ambiences, effects and stingers.

Runs in MOSS-SoundEffect's own environment while the story model is unloaded.
Parts are loaded on the CPU and moved to the GPU only while used (the 1.7B
text encoder, then the DiT, then the codec), so it fits an 8 GB card.

    python sfx_worker.py --model <MOSS dir> --jobs jobs.json --out <audio dir> [--steps 100]

stdout: one JSON line per event -- loaded, clip, error, done.
"""

from __future__ import annotations

import argparse
import math
import os
import sys
import time
import traceback
from pathlib import Path

os.environ.setdefault("TORCHDYNAMO_DISABLE", "1")  # no Triton on Windows: run eagerly
sys.path.insert(0, str(Path(__file__).parent))
from post import emit, fail, finish, read_jobs  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--jobs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--steps", type=int, default=50)  # = 100 steps in tests, half the time
    ap.add_argument("--cfg", type=float, default=4.0)
    ap.add_argument("--short-latent", action="store_true",
                    help="denoise only as long as the clip: 3-6x faster, but tested worse "
                         "(flat, hits smeared), so off by default")
    a = ap.parse_args()

    t0 = time.time()
    try:
        import torch
        from moss_soundeffect_v2 import MossSoundEffectPipeline
        pipe = MossSoundEffectPipeline.from_pretrained(a.model, torch_dtype=torch.bfloat16, device="cpu")
        eng = pipe.engine
        # The DiT loads as float32 (5.3 GB) whatever dtype is asked for; it runs under
        # bf16 autocast anyway, so bf16 weights (2.6 GB) change nothing but memory.
        # (Only real-valued tensors: its rotary-position buffers are complex and must stay so.)
        for t in list(eng.dit.parameters()) + list(eng.dit.buffers()):
            if t.is_floating_point():
                t.data = t.data.to(torch.bfloat16)
        eng.device = torch.device("cuda")
        eng.vram_management_enabled = True  # each part on the GPU only while it's used
    except Exception as e:  # noqa: BLE001
        fail(f"MOSS-SoundEffect did not load: {e}\n{traceback.format_exc()[-800:]}")
    emit("loaded", model="moss-soundeffect-v2", s=round(time.time() - t0, 1))

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for clip in read_jobs(a.jobs):
        t1 = time.time()
        try:
            torch.cuda.reset_peak_memory_stats()
            secs = max(1.0, min(30.0, float(clip.get("seconds", 4))))
            kw = {}
            if a.short_latent:
                kw["max_inference_seconds"] = max(4, math.ceil(secs))
            audio = pipe(prompt=clip["prompt"], seconds=secs, num_inference_steps=a.steps,
                         cfg_scale=a.cfg, seed=int(clip.get("seed", 0)), progress_bar_cmd=lambda x: x, **kw)
            dest = out / f"{clip['id']}.ogg"
            info = finish(audio, pipe.sample_rate, clip, str(dest))
            emit("clip", id=clip["id"], path=str(dest), s=round(time.time() - t1, 1),
                 vram_gb=round(torch.cuda.max_memory_allocated() / 2**30, 2), **info)
        except Exception as e:  # noqa: BLE001 -- one bad clip never stops the rest
            emit("error", id=clip.get("id"), error=str(e)[:300], trace=traceback.format_exc()[-800:])
    emit("done", s=round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
