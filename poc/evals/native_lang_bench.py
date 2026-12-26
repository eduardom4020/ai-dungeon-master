"""Can the DM and the NPCs write Portuguese themselves, with no translator?

The same real prompts (captured from a session), answered by each model
directly in Portuguese, against today's way (English, then language.py).

    python evals/native_lang_bench.py capture  prompts.json          # the game's model
    python evals/native_lang_bench.py run      prompts.json out.json --arm NAME [--translate]
    python evals/native_lang_bench.py blind    blind.md key.json out1.json out2.json ...

--translate: the prompts as they are, then language.py. Otherwise the prompts
stay in English (rules, world, history) and only the reply is asked for in
Portuguese. "blind" shuffles the arms scene by scene; read blind.md first.
"""
import argparse
import json
import random
import re
import sys
import time
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import agents  # noqa: E402
import campaign  # noqa: E402
import language  # noqa: E402
import ollama_client  # noqa: E402

LINES = [
    "I sit at the bar and ask Grimbold about work.",
    "I ask Grimbold who the man in the black coat is.",
    "I look around the tavern.",
    'I walk over to Vexin and say: "I hear you pay well for quiet work."',
    "I grab Vexin by the collar.",
    "I leave the tavern and walk to the Black Anvil smithy.",
    "I ask Borla why she looks so tired.",
    "I examine the crates by the wall.",
]


def capture(path):
    import orchestrator
    from play import seed_world
    got, real = [], agents._ollama_chat

    def spy(messages, **kw):
        f, role = sys._getframe(1), "?"
        while f:
            if f.f_code.co_name in ("narrate", "npc_reply"):
                role = f.f_code.co_name
                break
            f = f.f_back
        if role != "?":
            got.append({"role": role, "messages": messages, "options": kw.get("options") or {}, "line": line})
        return real(messages, **kw)
    agents._ollama_chat = spy
    world = seed_world("ashwick")
    for line in LINES:
        orchestrator.run_turn(world, line)
    Path(path).write_text(json.dumps(got, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(got), "prompts;", [g["role"] for g in got])


def ask(messages, options):
    payload = {"messages": messages, "stream": False, "cache_prompt": True, "top_k": 40, "min_p": 0.0, "seed": 7,
               "temperature": options.get("temperature", 0.8), "top_p": options.get("top_p", 0.95), "max_tokens": 260,
               "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(ollama_client.LLAMACPP_URL + "/v1/chat/completions",
                                 data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=300) as r:
        d = json.loads(r.read())
    return d["choices"][0]["message"]["content"] or "", time.monotonic() - t0, d.get("timings") or {}


def in_portuguese(messages, tr, pack):
    out = [dict(m, content=re.sub(r"\bEnglish\b", pack.english_name, m["content"])) for m in messages]
    names = tr._names_block(tr.names_in(" ".join(m["content"] for m in messages)[-6000:]))
    rule = (f"\n\n{names}REPLY LANGUAGE: {pack.english_name}, for every word, although these notes are in English. "
            f"{pack.style} Think of it in Portuguese; don't translate an English sentence. Given names and "
            "surnames never change; for places and titles use NAMES.")
    out[-1]["content"] += rule
    return out


def run(src, dst, arm, translate):
    pack = language.pack("pt-BR")
    rows = []
    for p in json.loads(Path(src).read_text(encoding="utf-8")):
        tr = language.Translator(pack, campaign.world_dir("ashwick"))
        messages = p["messages"] if translate else in_portuguese(p["messages"], tr, pack)
        text, s, t = ask(messages, p["options"])
        f = agents.NarrationFilter(budget_words=110)  # the game's own clean-up
        f.feed(text.strip() + " ")
        text, extra = f.finish(), 0.0
        if translate:
            t0 = time.monotonic()
            sents = [x for x in re.split(r"(?<=[.!?…])\s+(?=[A-Z\"“])", text) if x]
            tr.prime([(x, "") for x in sents])
            text = " ".join(tr.text(x) for x in sents)
            extra = time.monotonic() - t0
        rows.append({"arm": arm, "role": p["role"], "line": p["line"], "text": text, "s": round(s, 2),
                     "translate_s": round(extra, 2), "tok_s": round(t.get("predicted_per_second") or 0, 1),
                     "tokens": t.get("predicted_n"), "english": language.looks_english(text)})
    Path(dst).write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    n = len(rows)
    print(f"{arm}: {sum(r['s'] for r in rows) / n:.2f}s + {sum(r['translate_s'] for r in rows) / n:.2f}s translating, "
          f"{sum(r['tok_s'] for r in rows) / n:.0f} tok/s, came out in English: {sum(r['english'] for r in rows)}/{n}")


def blind(md, key, files):
    arms = [json.loads(Path(f).read_text(encoding="utf-8")) for f in files]
    rng, out, keys = random.Random(), [], []
    for i in range(len(arms[0])):
        rows = [a[i] for a in arms]
        rng.shuffle(rows)
        keys.append({chr(65 + j): r["arm"] for j, r in enumerate(rows)})
        out.append(f"## {i + 1}. {rows[0]['role']}: {rows[0]['line']}\n"
                   + "\n".join(f"{chr(65 + j)}: {r['text']}" for j, r in enumerate(rows)))
    Path(md).write_text("\n\n".join(out), encoding="utf-8")
    Path(key).write_text(json.dumps(keys, indent=1), encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["capture", "run", "blind"])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--arm", default="")
    ap.add_argument("--translate", action="store_true")
    a = ap.parse_args()
    if a.what == "capture":
        capture(a.files[0])
    elif a.what == "run":
        run(a.files[0], a.files[1], a.arm, a.translate)
    else:
        blind(a.files[0], a.files[1], a.files[2:])
