"""Write THIRD_PARTY_NOTICES.txt: everything the game ships that someone else
made, with its licence text (milestone 1, phase 10).

    python scripts/notices/make_notices.py [--service-python P] [--music-python P]
                                           [--sfx-python P] [--godot G] [--out FILE]

Defaults come from launcher.json (Godot, the two audio workers' Pythons) and
.venv (the game service). It reads:
  - every installed package of each part's Python (dump_licences.py): name,
    version, licence and the licence files inside the package;
  - Godot's own licence and third-party notices, from the engine itself;
  - the fonts' licence files in game/themes/fonts;
  - a fixed list for the rest: llama.cpp, the models, the NVIDIA runtime.
It fails when a GPL or AGPL package (other than the PyInstaller build tool,
which has an exception for the programs it builds) is in a shipped part.
Nothing in the output names a folder on this PC.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent

# Installed in the audio workers' environments for ACE-Step's and MOSS's own
# demos and training; the game never imports them and won't ship them.
NOT_SHIPPED = {"gradio", "gradio-client", "tensorboard", "tensorboard-data-server", "ipython", "lightning",
               "pytorch-lightning", "peft", "modelscope", "flash-attn", "jupyter", "notebook", "matplotlib-inline"}
# Build tools: used to make the game, not part of it.
BUILD_ONLY = {"pyinstaller", "pyinstaller-hooks-contrib", "altgraph", "pefile", "pywin32-ctypes", "pip", "setuptools",
              "wheel", "uv"}
# GPL is fine only here (PyInstaller's bootloader exception; tools never shipped).
GPL_OK = BUILD_ONLY

APACHE_URL = "https://www.apache.org/licenses/LICENSE-2.0.txt"
OTHER = [
    # (component, what it does, licence, source, notice)
    ("Ministral 3 8B Instruct 2512 (Mistral AI); the IQ4_XS GGUF quantization by bartowski",
     "the story model: the DM, the NPCs, the Referee, the Creator, the Sound Designer", "Apache-2.0",
     "https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512", "Copyright Mistral AI."),
    ("Qwen3.5 9B (Alibaba Cloud), GGUF quantization Q4_K_M",
     "tells the story, judges and reads the player's lines (runs in llama.cpp on the player's PC)", "Apache-2.0",
     "https://huggingface.co/Qwen/Qwen3.5-9B", ""),
    ("Granite Embedding 97M Multilingual R2 (IBM)", "search over the world's wiki and the story, in languages other than English",
     "Apache-2.0", "https://huggingface.co/ibm-granite/granite-embedding-97m-multilingual-r2", ""),
    ("Supertonic 3 (Supertone)", "the narrator's voice in languages other than English",
     "BigScience Open RAIL-M (its use restrictions apply to every user)", "https://huggingface.co/Supertone/supertonic-3", ""),
    ("all-MiniLM-L6-v2 (sentence-transformers)", "search over the world's wiki and the story so far; mood matching",
     "Apache-2.0", "https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2",
     "Note: part of its training data (MS MARCO) is licensed for non-commercial use only. "
     "Replacing this model is an open release item."),
    ("Kokoro-82M (hexgrad), ONNX build", "the narrator's voice (beta)", "Apache-2.0",
     "https://huggingface.co/hexgrad/Kokoro-82M", ""),
    ("ACE-Step 1.5 (code and weights), with the bundled nano-vllm", "the world's music, made in the Creator", "MIT",
     "https://github.com/ace-step/ACE-Step-1.5", "Copyright (c) ACE Studio and StepFun; nano-vllm Copyright (c) Xingkai Yu."),
    ("MOSS-SoundEffect v2.0 (OpenMOSS)", "the world's sound effects and ambiences, made in the Creator", "Apache-2.0",
     "https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0", ""),
    ("Qwen3-1.7B (Alibaba Cloud), MOSS-SoundEffect's text encoder", "reads the sound prompts", "Apache-2.0",
     "https://huggingface.co/Qwen/Qwen3-1.7B", ""),
    ("Descript Audio Codec (DAC), MOSS-SoundEffect's audio decoder", "turns the model's output into audio", "MIT",
     "https://github.com/descriptinc/descript-audio-codec", "Copyright (c) 2023-present, Descript"),
    ("llama.cpp / ggml (llama-server)", "runs the story model on the graphics card", "MIT",
     "https://github.com/ggml-org/llama.cpp", "Copyright (c) 2023-2026 The ggml authors"),
    ("LLVM OpenMP runtime (libomp.dll, shipped with llama.cpp)", "CPU threads for llama.cpp",
     "Apache-2.0 WITH LLVM-exception", "https://github.com/llvm/llvm-project", ""),
    ("NVIDIA CUDA runtime (cudart64, cublas64, cublasLt64; redistributable files only)",
     "graphics-card support on NVIDIA cards", "NVIDIA CUDA Toolkit EULA (redistributable files, Attachment A)",
     "https://docs.nvidia.com/cuda/eula/",
     "This software contains source code provided by NVIDIA Corporation. The CUDA runtime files are distributed "
     "under the NVIDIA CUDA Toolkit End User License Agreement."),
    ("CPython", "runs the game service and the audio workers", "PSF-2.0", "https://www.python.org/", ""),
]

MIT = """Permission is hereby granted, free of charge, to any person obtaining a copy of this software and
associated documentation files (the "Software"), to deal in the Software without restriction, including
without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the
following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial
portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT
LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO
EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE
USE OR OTHER DEALINGS IN THE SOFTWARE."""


def norm(n: str) -> str:
    return re.sub(r"[-_.]+", "-", n).lower()


def licence_of(p: dict) -> str:
    lic = p["licence"].strip()
    if lic.upper() in ("", "UNKNOWN", "OTHER") and p["classifiers"]:
        lic = " / ".join(p["classifiers"])
    if not lic and p["texts"]:
        first = next(iter(p["texts"].values()))[:400]
        for pat, name in (("Apache License", "Apache-2.0"), ("BSD", "BSD"), ("MIT License", "MIT"),
                          ("Permission is hereby granted", "MIT"), ("Python Software Foundation", "PSF")):
            if pat in first:
                return f"{name} (read from its licence file)"
    return lic or "not stated in the package; see its source"


def is_gpl(lic: str) -> bool:
    l = lic.upper()
    return bool(re.search(r"(?<!L)GPL|AFFERO", l)) and "LGPL" not in l.replace("GPL-COMPATIBLE", "")


def scrub(t: str) -> str:
    """No folder on this PC in the output (a licence text never has one, but be sure)."""
    return re.sub(r"[A-Za-z]:[\\/]Users[\\/][^\\/\s]+", "<user folder>", t)


def packages(py: str) -> list:
    r = subprocess.run([py, "-I", str(HERE / "dump_licences.py")], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit(f"couldn't read the packages of {py}: {r.stderr[-400:]}")
    return json.loads(r.stdout)


def godot_info(godot: str) -> dict:
    r = subprocess.run([godot, "--headless", "-s", str(HERE / "godot_notices.gd")], capture_output=True, text=True,
                       encoding="utf-8", cwd=str(ROOT))
    line = next((l for l in r.stdout.splitlines() if l.startswith("@@JSON@@")), None)
    if not line:
        sys.exit("Godot didn't print its notices")
    return json.loads(line[len("@@JSON@@"):])


def main() -> int:
    cfg = json.loads((ROOT / "launcher.json").read_text(encoding="utf-8")) if (ROOT / "launcher.json").exists() else {}
    env = cfg.get("env", {})
    ap = argparse.ArgumentParser()
    ap.add_argument("--service-python", default=str(ROOT / ".venv" / "Scripts" / "python.exe"))
    ap.add_argument("--music-python", default=env.get("ADM_MUSIC_PYTHON", ""))
    ap.add_argument("--sfx-python", default=env.get("ADM_SFX_PYTHON", ""))
    ap.add_argument("--godot", default=cfg.get("godot", ""))
    ap.add_argument("--out", default=str(ROOT / "THIRD_PARTY_NOTICES.txt"))
    a = ap.parse_args()

    parts = [("the game service", a.service_python), ("the music worker", a.music_python),
             ("the sound-effect worker", a.sfx_python)]
    pkgs: dict = {}  # name -> package record + the parts it's in
    for part, py in parts:
        if not py or not Path(py).exists():
            print(f"skipped {part}: no Python (set it with --{part.split()[-1]}-python)")
            continue
        for p in packages(py):
            k = norm(p["name"])
            rec = pkgs.setdefault(k, {**p, "parts": [], "versions": set()})
            rec["parts"].append(part)
            rec["versions"].add(p["version"])
            for n, t in p["texts"].items():
                rec["texts"].setdefault(n, t)

    shipped = {k: p for k, p in pkgs.items() if k not in NOT_SHIPPED and k not in BUILD_ONLY}
    bad = [f"{p['name']} ({licence_of(p)})" for k, p in shipped.items() if is_gpl(licence_of(p)) and k not in GPL_OK]
    lgpl = sorted(p["name"] for p in shipped.values() if "LGPL" in licence_of(p).upper() or "LESSER" in licence_of(p).upper())

    g = godot_info(a.godot) if a.godot and Path(a.godot).exists() else None
    fonts = sorted((ROOT / "game" / "themes" / "fonts").glob("*"))
    font_lics = [f for f in fonts if f.suffix.lower() == ".txt"]

    o = []
    w = o.append
    rule = "=" * 78
    w("THIRD-PARTY NOTICES")
    w("AI Dungeon Master uses the following software, models and fonts made by others.")
    w("Each is listed with its licence; the licence texts follow, in the same order.")
    w("This file is generated by scripts/notices/make_notices.py; don't edit it by hand.\n")
    w(rule + "\nSUMMARY\n" + rule)
    if g:
        w(f"- Godot Engine {g['version']}: MIT (with its third-party components, section 1)")
    for name, what, lic, src, _ in OTHER:
        w(f"- {name}: {lic}. {what[0].upper() + what[1:]}. {src}")
    w(f"- Fonts: {len([f for f in fonts if f.suffix.lower() in ('.ttf', '.otf')])} files, SIL Open Font License 1.1 "
      f"(Special Elite: Apache-2.0), section 3")
    w(f"- Python packages: {len(shipped)}, section 4. LGPL: {', '.join(lgpl) or 'none'} "
      "(shipped as separate, replaceable files; source at each package's home page)")
    w("- Generated audio and text: made on the player's PC by the models above; no licence is attached to them.\n")

    if g:
        w(rule + f"\n1. GODOT ENGINE {g['version']}\n" + rule)
        w(g["licence"].strip() + "\n")
        w("Godot Engine includes the following third-party components:\n")
        for c in g["copyright"]:
            w(f"* {c['name']}")
            for part in c.get("parts", []):
                for cr in part.get("copyright", []):
                    w(f"  Copyright {cr}")
                w(f"  Licence: {part.get('license', '')}")
        w("\nThe licences used by Godot's components:\n")
        for name, text in sorted(g["licences"].items()):
            w(f"--- {name} ---\n{text.strip()}\n")

    w(rule + "\n2. MODELS, LLAMA.CPP AND RUNTIMES\n" + rule)
    for name, what, lic, src, notice in OTHER:
        w(f"* {name}\n  Used for: {what}\n  Licence: {lic}\n  Source: {src}")
        if notice:
            w(f"  {notice}")
        if lic == "MIT":
            w("\n" + MIT)
        w("")
    w(f"The Apache License 2.0 text is at {APACHE_URL} and in full in section 5.")
    w("The PSF licence text is in the 'CPython' entry of section 4's sources: https://docs.python.org/3/license.html\n")

    w(rule + "\n3. FONTS\n" + rule)
    for f in font_lics:
        fam = f.stem.replace("-OFL", "").replace("-LICENSE", "")
        files = ", ".join(x.name for x in fonts if x.suffix.lower() in (".ttf", ".otf")
                          and (x.stem == fam or x.stem.startswith(fam + "-")))
        w(f"--- {fam} ({files}) ---\n{f.read_text(encoding='utf-8', errors='replace').strip()}\n")

    w(rule + "\n4. PYTHON PACKAGES\n" + rule)
    for k in sorted(shipped):
        p = shipped[k]
        w(f"* {p['name']} {', '.join(sorted(p['versions']))}  [{licence_of(p)}]  in {', '.join(dict.fromkeys(p['parts']))}")
        if p.get("home"):
            w(f"  {p['home']}")
        for n, t in p["texts"].items():
            w(f"  --- {n} ---")
            w(scrub(t.strip()))
        if not p["texts"]:
            w("  (no licence file inside the installed package; the licence above applies, text at the source)")
        w("")

    apache = next((t for p in shipped.values() for n, t in p["texts"].items()
                   if "Apache License" in t[:200] and "Version 2.0" in t[:300]), None)
    if apache:
        w(rule + "\n5. APACHE LICENSE 2.0 (FULL TEXT)\n" + rule)
        w(apache.strip())
    Path(a.out).write_text("\n".join(o) + "\n", encoding="utf-8")

    skipped = sorted(p["name"] for k, p in pkgs.items() if k in NOT_SHIPPED or k in BUILD_ONLY)
    print(f"wrote {Path(a.out).name}: Godot {'yes' if g else 'NO'}, {len(OTHER)} models/runtimes, {len(font_lics)} font "
          f"licences, {len(shipped)} Python packages ({sum(1 for p in shipped.values() if not p['texts'])} without a "
          f"licence file); left out (build tools, demo extras): {', '.join(skipped)}")
    print(f"LGPL: {', '.join(lgpl) or 'none'}")
    if bad:
        print("GPL in a shipped part: " + "; ".join(bad))
        return 1
    print("no GPL or AGPL in any shipped part")
    return 0


if __name__ == "__main__":
    sys.exit(main())
