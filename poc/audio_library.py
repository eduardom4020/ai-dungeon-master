"""The world's sound library: runs the audio workers over the sound plan.

Phase 8 (plan, section 3). The service calls generate() on its job thread
after Godot has stopped the story model (one big model on an 8 GB GPU). Each
worker runs in its own model's Python environment:

    music              -> ACE-Step 1.5   (poc/audio/music_worker.py)
    ambience, sfx, stinger -> MOSS-SoundEffect v2 (poc/audio/sfx_worker.py)

Every finished clip is written to <world>/audio/library.json at once, so a run
that is stopped or fails halfway still leaves a usable partial library.

Where the workers live comes from the environment (set in launcher.json):
    ADM_MUSIC_PYTHON, ADM_MUSIC_DIR   ACE-Step's python.exe and checkout
    ADM_SFX_PYTHON,   ADM_SFX_MODEL   MOSS-SoundEffect's python.exe and weights
"""

from __future__ import annotations

import json
import os
import sys
import random
import subprocess
import tempfile
import threading
import time
from pathlib import Path

import sound_plan

HERE = Path(__file__).parent
# Frozen (PyInstaller), the workers sit in the bundle's "audio" folder.
WORKERS = Path(getattr(sys, "_MEIPASS", HERE)) / "audio"
MUSIC = ("music",)
SFX = ("ambience", "sfx", "stinger")


class Cancelled(Exception):
    pass


def available() -> dict:
    """Which workers are installed here: {"music": bool, "sfx": bool}."""
    def ok(*keys):
        return all(os.environ.get(k) and Path(os.environ[k]).exists() for k in keys)
    return {"music": ok("ADM_MUSIC_PYTHON", "ADM_MUSIC_DIR"), "sfx": ok("ADM_SFX_PYTHON", "ADM_SFX_MODEL")}


# Measured on an RTX 4060 laptop 8 GB (phase 8, see docs/sound-library-report-*.md):
# seconds to load each model, and to make one clip.
LOAD_S = {"music": 30.0, "sfx": 14.0}
CLIP_S = {"music": 5.0, "sfx": 25.0}


def estimate_seconds(clips: list) -> float:
    t = 0.0
    for worker, kinds in (("music", MUSIC), ("sfx", SFX)):
        mine = [c for c in clips if c.get("kind") in kinds]
        if mine:
            t += LOAD_S[worker]
        for c in mine:  # music: longer pieces and more versions take longer
            t += CLIP_S[worker] * (int(c.get("takes", 1)) * max(1.0, c.get("seconds", 30) / 30)
                                   if worker == "music" else 1)
    return t + 20.0  # the story model stopping and starting again


def library_path(world_dir: Path) -> Path:
    return sound_plan.audio_dir(world_dir) / "library.json"


def load_library(world_dir: Path) -> dict:
    p = Path(world_dir) / "audio" / "library.json"
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            pass
    return {"version": 1, "clips": {}}


def _save_library(world_dir: Path, lib: dict) -> None:
    p = library_path(world_dir)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(lib, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, p)


def _priority(plan: dict) -> list:
    """Order clips so a partial library is already playable: the theme and the
    common moods first, then the opening place's beds, effects, stingers, the rest."""
    first_moods = ["music-theme", "music-calm", "music-mystery", "music-tense"]
    rank = {cid: i for i, cid in enumerate(first_moods)}
    start = plan.get("start_kind", "")  # the opening scene's place
    rank.update({f"amb-{start}-day": 5, f"amb-{start}-night": 6})
    kind_rank = {"ambience": 10, "sfx": 20, "stinger": 30, "music": 40}
    return sorted(plan["clips"], key=lambda c: (rank.get(c["id"], kind_rank.get(c["kind"], 50)), c["id"]))


def _fresh(clip: dict, rec: dict) -> bool:
    """A made piece still matches the plan (its prompt, length, versions and
    style reference): not made again. Records from before signatures existed
    are compared by prompt."""
    if rec.get("status") != "ok":
        return False
    if "sig" in rec:
        return rec["sig"] == sound_plan.signature(clip)
    return rec.get("prompt", clip.get("prompt")) == clip.get("prompt")


def todo(plan: dict, lib: dict, only: list | None = None) -> list:
    have = lib.get("clips", {})
    clips = _priority(plan)
    if only:
        return [c for c in clips if c["id"] in only]
    return [c for c in clips if not _fresh(c, have.get(c["id"], {}))]


# ---- references -------------------------------------------------------------------------
REF_DIR = "references"
AUDIO_TYPES = (".wav", ".ogg", ".mp3", ".flac")


def _analysis_python() -> str:
    for k in ("ADM_SFX_PYTHON", "ADM_MUSIC_PYTHON"):
        if os.environ.get(k) and Path(os.environ[k]).exists():
            return os.environ[k]
    raise RuntimeError("the music and sound models aren't installed")


def import_reference(world_dir: Path, src: str, target: str, strength: str, note: str = "") -> dict:
    """Copy a reference into the world (as a 48 kHz WAV) and measure it. Only the
    Creator ever uses it: it is never played in the game or put in the library."""
    src_p = Path(src)
    if not src_p.is_file() or src_p.suffix.lower() not in AUDIO_TYPES:
        raise ValueError(f"not an audio file: {src_p.name}")
    d = sound_plan.audio_dir(world_dir) / REF_DIR
    d.mkdir(exist_ok=True)
    rid = "ref-" + time.strftime("%H%M%S") + f"-{random.randrange(1000):03d}"
    wav, js = d / f"{rid}.wav", d / f"{rid}.json"
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    r = subprocess.run([_analysis_python(), str(WORKERS / "reference.py"), "analyse", str(src_p), str(wav), str(js)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300,
                       creationflags=flags)
    if r.returncode != 0 or not js.exists():
        raise RuntimeError(f"couldn't read {src_p.name}: {(r.stderr or '').strip()[-200:]}")
    info = json.loads(js.read_text(encoding="utf-8"))
    return {"id": rid, "name": src_p.name, "file": f"{REF_DIR}/{rid}.wav", "target": target,
            "strength": strength if strength in ("hint", "inspired") else "hint",
            "note": sound_plan._short(note, 200), "looks_like": info["looks_like"],
            "music_words": info["music_words"], "sound_words": info["sound_words"],
            "features": info["features"]}


def sync_references(world_dir: Path, current: list, wanted: list) -> tuple[list, list]:
    """The author's reference list from the Creator card -> (the plan's list, problems):
    kept ones updated (target, strength, note), new files imported, removed
    ones deleted from the world. A file that can't be read is left out and named."""
    valid = {t for t, _ in sound_plan.targets(sound_plan.load_plan(world_dir))}
    by_id = {r["id"]: r for r in current or []}
    out, problems = [], []
    for w in wanted or []:
        if not isinstance(w, dict):
            continue
        target = str(w.get("target") or "music")
        target = target if target in valid else "music"
        strength = str(w.get("strength") or "hint")
        note = str(w.get("note") or "")
        if w.get("id") in by_id:
            r = dict(by_id[w["id"]])
            r.update(target=target, strength=strength if strength in ("hint", "inspired") else "hint",
                     note=sound_plan._short(note, 200))
            out.append(r)
        elif w.get("path"):
            try:
                out.append(import_reference(world_dir, str(w["path"]), target, strength, note))
            except Exception as e:  # noqa: BLE001 -- one bad file never stops the rest
                problems.append(f"{Path(str(w['path'])).name}: {e}")
    kept = {r["id"] for r in out}
    for rid, r in by_id.items():
        if rid not in kept:
            for ext in (".wav", ".json"):
                (sound_plan.audio_dir(world_dir) / REF_DIR / f"{rid}{ext}").unlink(missing_ok=True)
    return out, problems


def _run_worker(cmd: list, cwd: str, on_event, cancel: threading.Event) -> None:
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                         text=True, encoding="utf-8", errors="replace", creationflags=flags)
    watcher_done = threading.Event()

    def watch():
        while not watcher_done.wait(0.3):
            if cancel.is_set() and p.poll() is None:
                p.kill()
                return
    threading.Thread(target=watch, daemon=True).start()
    try:
        for line in p.stdout:
            line = line.strip()
            if line.startswith("{"):
                try:
                    on_event(json.loads(line))
                except ValueError:
                    pass
        p.wait()
    finally:
        watcher_done.set()
    if cancel.is_set():
        raise Cancelled()


def generate(world_dir: Path, progress=None, cancel: threading.Event | None = None,
             only: list | None = None, reseed: bool = False, jobs: list | None = None) -> dict:
    """Generate every planned clip the library lacks (or just `only`).

    progress(event) gets {"stage", "id", "done", "total", "s", ...} dicts.
    Returns the library. Raises Cancelled if `cancel` is set."""
    world_dir = Path(world_dir)
    cancel = cancel or threading.Event()
    progress = progress or (lambda e: None)
    plan = sound_plan.load_plan(world_dir)
    if not plan:
        raise RuntimeError("no sound plan for this world")
    lib = load_library(world_dir)
    lib.setdefault("clips", {})
    jobs = list(jobs) if jobs is not None else todo(plan, lib, only)
    if reseed:
        jobs = [{**c, "seed": random.randrange(1, 2**31)} for c in jobs]
    out = sound_plan.audio_dir(world_dir)
    jobs = [dict(c) for c in jobs]  # copies: the plan's own clips keep their relative paths
    for c in jobs:  # the worker needs the references' full paths (the guard and the style condition)
        if c.get("references") or c.get("style_reference"):
            c["references"] = [str(out / r) for r in c.get("references", [])]
            c["style_reference"] = str(out / c["style_reference"]) if c.get("style_reference") else ""
    avail = available()
    total, done = len(jobs), [0]
    t0 = time.time()
    progress({"stage": "start", "total": total, "available": avail})

    def on_event(e):
        ev = e.get("event")
        if ev == "loaded":
            progress({"stage": "loaded", "model": e.get("model"), "s": e.get("s"), "done": done[0], "total": total})
        elif ev in ("clip", "error"):
            cid = e.get("id")
            clip = next((c for c in jobs if c["id"] == cid), {"id": cid})
            done[0] += 1
            rec = {k: clip[k] for k in ("kind", "label", "prompt", "loop", "mood", "place_kind", "time", "bpm",
                                        "key", "timesig") if k in clip}
            plan_clip = next((c for c in plan["clips"] if c["id"] == cid), clip)
            rec["sig"] = sound_plan.signature(plan_clip)
            if e.get("guard"):  # the originality guard's numbers, for each reference it was checked against
                rec["guard"] = e["guard"]
            if ev == "clip":
                rec.update(status="ok", file=Path(e["path"]).name, seconds=e.get("seconds"),
                           gen_s=e.get("s"), made=time.strftime("%Y-%m-%d %H:%M"))
                if len(e.get("takes") or []) > 1:  # versions to choose from; the first is used until then
                    rec["takes"] = [Path(t).name for t in e["takes"]]
                if "seed" in clip:
                    rec["seed"] = clip["seed"]
            else:
                rec.update(status="error", error=e.get("error", "")[:200])
            lib["clips"][cid] = rec
            _save_library(world_dir, lib)
            progress({"stage": "clip", "id": cid, "ok": ev == "clip", "done": done[0], "total": total,
                      "s": e.get("s"), "record": rec, "elapsed": round(time.time() - t0, 1)})
        elif ev == "too_close":  # thrown away by the originality guard; made again
            progress({"stage": "too_close", "id": e.get("id"), "done": done[0], "total": total,
                      "attempt": e.get("attempt")})
        elif ev == "fatal":
            progress({"stage": "fatal", "error": e.get("error", "")[:300]})

    groups = [("music", [c for c in jobs if c["kind"] in MUSIC]),
              ("sfx", [c for c in jobs if c["kind"] in SFX])]
    for worker, clips in groups:
        if not clips:
            continue
        if not avail[worker]:
            for c in clips:
                done[0] += 1
                progress({"stage": "skipped", "id": c["id"], "done": done[0], "total": total,
                          "why": f"the {worker} model isn't installed"})
            continue
        if cancel.is_set():
            raise Cancelled()
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(clips, f)
            job_file = f.name
        try:
            if worker == "music":
                cmd = [os.environ["ADM_MUSIC_PYTHON"], str(WORKERS / "music_worker.py"),
                       "--ace", os.environ["ADM_MUSIC_DIR"], "--jobs", job_file, "--out", str(out)]
                cwd = os.environ["ADM_MUSIC_DIR"]
            else:
                # Creativity: how loosely the sound model follows its prompts (CFG 5 literal .. 3 free)
                cfg = 5.0 - 2.0 * sound_plan.clean_settings(plan.get("settings"))["creativity"]
                cmd = [os.environ["ADM_SFX_PYTHON"], str(WORKERS / "sfx_worker.py"),
                       "--model", os.environ["ADM_SFX_MODEL"], "--jobs", job_file, "--out", str(out),
                       "--cfg", f"{cfg:.2f}"]
                cwd = str(WORKERS)
            progress({"stage": "loading", "worker": worker, "done": done[0], "total": total})
            _run_worker(cmd, cwd, on_event, cancel)
        finally:
            os.unlink(job_file)
    lib["updated"] = time.strftime("%Y-%m-%d %H:%M")
    _save_library(world_dir, lib)
    progress({"stage": "done", "done": done[0], "total": total, "elapsed": round(time.time() - t0, 1)})
    return lib


def topup_jobs(world_dir: Path, session_id: str, hook: str = "") -> list:
    """Only when the player asked for a new opening sound in each session (off
    by default: a session starts with what the Creator made). The session's own
    opening stinger, and the opening place's beds if the library lacks them.
    Nothing if the world has no library yet or the sound model isn't here.
    hook: the Sound Designer's opening sound for this session (else a default)."""
    world_dir = Path(world_dir)
    plan = sound_plan.load_plan(world_dir)
    lib = load_library(world_dir).get("clips", {})
    if not plan or not available()["sfx"] or not any(r.get("status") == "ok" for r in lib.values()):
        return []
    jobs = []
    start = plan.get("start_kind", "")
    for c in plan["clips"]:
        if c["id"] in (f"amb-{start}-day", f"amb-{start}-night") and lib.get(c["id"], {}).get("status") != "ok":
            jobs.append(c)
    try:
        camp = json.loads((world_dir / "campaign.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        camp = {}
    premise = sound_plan._short(camp.get("premise", ""), 110)
    jobs.append({"id": f"sting-hook-{session_id}", "kind": "stinger", "loop": False, "seconds": 5,
                 "session": session_id, "label": "This session's opening",
                 "prompt": hook or (f"a short, striking opening sting for a story, {plan.get('music_style', '')}"
                                    + (f", the mood of: {premise}" if premise else "")),
                 "seed": random.randrange(1, 2**31)})
    return jobs


def choose(world_dir: Path, choices: dict) -> None:
    """The author picked a version of some music pieces: {clip id: file name}."""
    lib = load_library(world_dir)
    for cid, name in (choices or {}).items():
        rec = lib["clips"].get(str(cid), {})
        if str(name) in rec.get("takes", []):
            rec["file"] = str(name)
    _save_library(world_dir, lib)


def summary(world_dir: Path) -> dict:
    """For the Creator's library screen: the plan's clips with their status."""
    plan = sound_plan.load_plan(world_dir) or {"clips": []}
    lib = load_library(world_dir)["clips"]
    rows = []
    order = {"music": 0, "ambience": 1, "sfx": 2, "stinger": 3}  # shown grouped by kind
    for c in sorted(_priority(plan), key=lambda c: order.get(c["kind"], 9)):
        r = lib.get(c["id"], {})
        rows.append({"id": c["id"], "kind": c["kind"], "label": c.get("label", c["id"]), "prompt": c["prompt"],
                     "status": r.get("status", "todo"),
                     "file": str(Path(world_dir) / "audio" / r["file"]) if r.get("file") else "",
                     "takes": [str(Path(world_dir) / "audio" / t) for t in r.get("takes", [])]})
    return {"clips": rows, "available": available(),
            "settings": sound_plan.clean_settings(plan.get("settings")), "music_style": plan.get("music_style", ""),
            "references": [{k: r.get(k) for k in ("id", "name", "target", "strength", "note")}
                           for r in plan.get("references") or []]}
