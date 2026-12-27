"""The music and sounds that come with the sample worlds.

Three steps, because the story model and the sound models don't fit on an 8 GB
GPU together. For each world (default: all three):

    plan    -- the Sound Designer writes what is missing of its sound plan (needs llama-server)
    make    -- the sound models make every piece the library lacks (llama-server stopped)
    export  -- the finished library goes to campaigns/<world>/audio, without anything of
               this PC's: sessions' sounds, the author's references, unused versions

    .venv\\Scripts\\python scripts\\make_sample_audio.py make [world ...]
"""
import json
import os
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "poc"))
sys.stdout.reconfigure(encoding="utf-8")
launcher = REPO / "launcher.json"
if launcher.exists():
    for k, v in json.loads(launcher.read_text(encoding="utf-8-sig")).get("env", {}).items():
        os.environ.setdefault(k, v)

import audio_library  # noqa: E402
import campaign  # noqa: E402
import sound_plan  # noqa: E402

WORLDS = ["ashwick", "lanternfall", "quickplay"]


def plan(world):
    import sound_designer
    wd = campaign.world_dir(world)
    p = sound_plan.load_plan(wd)
    if p is None:
        p = sound_designer.plan_world(wd)
    sound_designer.add_opening(wd, p)
    sound_designer.write_cues(p)
    sound_plan.save_plan(wd, p)
    print(f"{world}: {p['music_style']}; {len(p['clips'])} pieces; opens with: {p['clips'][-1]['prompt']}", flush=True)


def make(world):
    def show(e):
        if e["stage"] in ("clip", "fatal", "skipped", "done"):
            print(f"{world}: " + " ".join(f"{k}={e[k]}" for k in ("stage", "id", "ok", "done", "total", "s", "error", "why") if k in e), flush=True)
    audio_library.generate(campaign.world_dir(world), progress=show)


def export(world):
    src, dst = campaign.world_dir(world) / "audio", REPO / "campaigns" / world / "audio"
    p, lib = sound_plan.load_plan(src.parent), audio_library.load_library(src.parent)
    p["references"] = []
    p["settings"] = {**sound_plan.clean_settings(p.get("settings")), "takes": 1}
    out = {"version": lib["version"], "clips": {}}
    shutil.rmtree(dst, ignore_errors=True)
    dst.mkdir(parents=True)
    for c in p["clips"]:
        c.pop("references", None)
        c.pop("style_reference", None)
        if "takes" in c:
            c["takes"] = 1
        r = {k: v for k, v in lib["clips"].get(c["id"], {}).items() if k not in ("takes", "guard")}
        if r.get("status") != "ok":
            print(f"{world}: {c['id']} is missing")
            continue
        r["sig"] = sound_plan.signature(c)
        shutil.copyfile(src / r["file"], dst / r["file"])
        out["clips"][c["id"]] = r
    (dst / "plan.json").write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
    (dst / "library.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    left = audio_library.todo(p, out)
    print(f"{world}: {len(out['clips'])} pieces, {sum(f.stat().st_size for f in dst.iterdir()) / 1e6:.1f} MB; to make: {len(left)}")


if __name__ == "__main__":
    for w in sys.argv[2:] or WORLDS:
        campaign.install_sample(w)
        {"plan": plan, "make": make, "export": export}[sys.argv[1]](w)
