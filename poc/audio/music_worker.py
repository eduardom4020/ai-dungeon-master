"""Music worker (ACE-Step 1.5): generates the plan's music clips, then exits.

Runs in ACE-Step's own environment, started by the service only while the
story model is unloaded (plan, section 1: one big model on an 8 GB GPU).

    python music_worker.py --ace <ACE-Step dir> --jobs jobs.json --out <audio dir> [--lm]

stdout: one JSON line per event -- loaded, clip, error, done.
"""

from __future__ import annotations

import argparse
import os
import sys
import tempfile
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from post import emit, fail, finish, read_jobs  # noqa: E402
from reference import originality  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ace", required=True)
    ap.add_argument("--jobs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--lm", action="store_true", help="also load the 0.6B helper LM (more VRAM)")
    ap.add_argument("--steps", type=int, default=8)
    ap.add_argument("--no-offload", action="store_true",
                    help="keep every part on the GPU (faster; needs ~7.3 GB free, more than an 8 GB card "
                         "has once the game window is open)")
    a = ap.parse_args()

    ace = Path(a.ace)
    sys.path.insert(0, str(ace))
    os.chdir(ace)
    t0 = time.time()
    try:
        import soundfile as sf
        import torch
        from acestep.handler import AceStepHandler
        from acestep.inference import GenerationConfig, GenerationParams, generate_music

        dit = AceStepHandler()
        status, ok = dit.initialize_service(project_root=str(ace), config_path="acestep-v15-turbo",
                                            device="cuda", offload_to_cpu=not a.no_offload)
        if not ok:
            fail(f"ACE-Step did not load: {status}")
        llm = None
        if a.lm:
            from acestep.llm_inference import LLMHandler
            llm = LLMHandler()
            llm.initialize(checkpoint_dir=str(ace / "checkpoints"), lm_model_path="acestep-5Hz-lm-0.6B",
                           backend="pt", device="cuda")
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001
        fail(f"ACE-Step did not load: {e}")
    emit("loaded", model="ace-step-1.5-turbo", lm=bool(a.lm), s=round(time.time() - t0, 1),
         vram_gb=round(torch.cuda.max_memory_allocated() / 2**30, 2))

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="ace-"))
    for clip in read_jobs(a.jobs):
        t1 = time.time()
        try:
            takes, guard = [], []  # versions to choose from; the originality guard's numbers
            style_ref = clip.get("style_reference") or None  # "clearly inspired": a style condition only
            check = [r for r in clip.get("references", []) if Path(r).exists()]
            for n in range(max(1, min(3, int(clip.get("takes", 1))))):
                dest = out / (f"{clip['id']}.ogg" if n == 0 else f"{clip['id']}~{n + 1}.ogg")
                for attempt in range(3):  # a take too close to a reference is thrown away, then made again
                    seed = (int(clip["seed"]) + n + 101 * attempt) if clip.get("seed") is not None else -1
                    params = GenerationParams(caption=clip["prompt"], lyrics="[Instrumental]", instrumental=True,
                                              duration=max(10, int(round(clip.get("seconds", 30)))),
                                              bpm=clip.get("bpm"), keyscale=clip.get("key") or "",
                                              timesignature=str(clip.get("timesig") or ""),
                                              inference_steps=a.steps, shift=3.0, seed=seed, thinking=bool(a.lm),
                                              task_type="text2music", reference_audio=style_ref)
                    # New music from noise; the reference only conditions its style. Never "cover",
                    # "repaint" or "extract", which rework a source recording.
                    assert params.task_type == "text2music" and not params.src_audio and not params.audio_codes
                    cfg = GenerationConfig(batch_size=1, audio_format="wav", use_random_seed=seed < 0)
                    res = generate_music(dit, llm, params, cfg, save_dir=str(tmp))
                    if not res.success and "VRAM" in str(getattr(res, "error", "") or getattr(res, "status_message", "")):
                        torch.cuda.empty_cache()  # once more, after freeing the cache
                        res = generate_music(dit, llm, params, cfg, save_dir=str(tmp))
                    if not res.success or not res.audios:
                        raise RuntimeError(getattr(res, "error", None) or getattr(res, "status_message", "no audio"))
                    data, sr = sf.read(res.audios[0].get("path"), dtype="float32", always_2d=True)
                    info = finish(data, sr, clip, str(dest))
                    verdicts = [originality(str(dest), r) for r in check]
                    if not any(v["copied"] for v in verdicts):
                        break
                    emit("too_close", id=clip["id"], take=n + 1, attempt=attempt + 1, guard=verdicts)
                    dest.unlink(missing_ok=True)
                else:
                    raise RuntimeError("every try came out too close to a reference, so none was kept")
                takes.append(str(dest))
                guard += verdicts
            emit("clip", id=clip["id"], path=takes[0], takes=takes, s=round(time.time() - t1, 1),
                 vram_gb=round(torch.cuda.max_memory_allocated() / 2**30, 2), guard=guard, **info)
        except Exception as e:  # noqa: BLE001 -- one bad clip never stops the rest
            emit("error", id=clip.get("id"), error=str(e)[:300], trace=traceback.format_exc()[-600:])
    emit("done", s=round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
