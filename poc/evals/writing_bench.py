"""Which model and settings write best? The same real DM and NPC prompts,
answered by each, shuffled so they can be read blind.

    python evals/writing_bench.py capture prompts.json [--lang pt-BR]     # plays a short session
    python evals/writing_bench.py run prompts.json out.json --arm NAME [--temp T] [--min-p P] [--top-p P] [--rp R] [--seeds 2]
    python evals/writing_bench.py blind blind.md key.json out1.json out2.json ...

Read and score blind.md first (1-5), then look at key.json. Needs llama-server.
"""
import argparse
import json
import random
import sys
import time
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import agents  # noqa: E402
import ollama_client  # noqa: E402
import orchestrator  # noqa: E402
from native_play import TURNS, new_world  # noqa: E402


def capture(path, lang):
    got, real, world = [], agents._ollama_chat, new_world(lang)

    def spy(messages, **kw):
        f, role = sys._getframe(1), ""
        while f and not role:
            role = f.f_code.co_name if f.f_code.co_name in ("narrate", "npc_reply") else ""
            f = f.f_back
        if role:
            got.append({"role": role, "messages": messages, "options": kw.get("options") or {}, "line": line, "lang": lang})
        return real(messages, **kw)
    agents._ollama_chat = spy
    for t in TURNS:
        line = t[1] if lang else t[0]
        orchestrator.run_turn(world, line)
    Path(path).write_text(json.dumps(got, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(got), "prompts")


def run(src, dst, a):
    rows = []
    for p in json.loads(Path(src).read_text(encoding="utf-8")):
        agents.set_language(p["lang"])
        o = p["options"]
        for seed in range(a.seeds):
            pay = {"messages": p["messages"], "stream": False, "cache_prompt": True, "top_k": 40, "seed": 11 + seed, "max_tokens": 220,
                   "temperature": a.temp if a.temp is not None else o.get("temperature", 0.8),
                   "top_p": a.top_p if a.top_p is not None else o.get("top_p", 0.95),
                   "min_p": a.min_p if a.min_p is not None else o.get("min_p", 0.0),
                   "repeat_penalty": a.rp if a.rp is not None else o.get("repeat_penalty", 1.1), "repeat_last_n": 64,
                   "chat_template_kwargs": {"enable_thinking": False}}
            req = urllib.request.Request(ollama_client.LLAMACPP_URL + "/v1/chat/completions", data=json.dumps(pay).encode(),
                                         headers={"Content-Type": "application/json"})
            t0 = time.monotonic()
            with urllib.request.urlopen(req, timeout=300) as r:
                text = json.loads(r.read())["choices"][0]["message"]["content"] or ""
            f = agents.NarrationFilter(budget_words=110)  # the game's own clean-up
            f.feed(text.strip() + " ")
            rows.append({"arm": a.arm, "role": p["role"], "line": p["line"], "text": f.finish(), "s": round(time.monotonic() - t0, 2)})
    Path(dst).write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{a.arm}: {len(rows)} texts, {sum(r['s'] for r in rows) / len(rows):.2f}s each")


def blind(md, key, files, every):
    arms = [json.loads(Path(f).read_text(encoding="utf-8")) for f in files]
    rng, out, keys = random.Random(), [], []
    for i in range(0, len(arms[0]), every):
        rows = [a[i] for a in arms]
        rng.shuffle(rows)
        keys.append([r["arm"] for r in rows])
        out.append(f"## {len(keys)}. {rows[0]['role']}: {rows[0]['line']}\n"
                   + "\n".join(f"{chr(65 + j)}: {' '.join(r['text'].split())}" for j, r in enumerate(rows)))
    Path(md).write_text("\n\n".join(out), encoding="utf-8")
    Path(key).write_text(json.dumps(keys, indent=1), encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["capture", "run", "blind"])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--lang", default="")
    ap.add_argument("--arm", default="")
    ap.add_argument("--seeds", type=int, default=1)
    ap.add_argument("--every", type=int, default=1)
    for x in ("--temp", "--min-p", "--top-p", "--rp"):
        ap.add_argument(x, type=float)
    a = ap.parse_args()
    if a.what == "capture":
        capture(a.files[0], a.lang)
    elif a.what == "run":
        run(a.files[0], a.files[1], a)
    else:
        blind(a.files[0], a.files[1], a.files[2:], a.every)