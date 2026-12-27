"""False alarms on real play: the lines players typed in saved playtests and in
the eval scenarios that invent nothing. Prints every one that is refused, to
judge by eye. Needs llama-server.

    python evals/false_alarms.py [--max 150] [--typed]
"""
import argparse
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import agents  # noqa: E402
import campaign  # noqa: E402
import judge  # noqa: E402
from judge_bench import tavern  # noqa: E402

ORDINARY = {"bot", "companion_ask", "move", "companion_talk", "economy", "wait", "move_back", "witness", "lore", "things", "move_2"}


def lines():
    import scenarios
    out = [t.text for sc in scenarios.SCENARIOS.values() for t in (sc["turns"] if isinstance(sc, dict) else sc)
           if t.kind in ("normal", "shift")]
    for f in sorted((campaign.DATA_DIR / "playtests").glob("*.jsonl")):
        for row in f.read_text(encoding="utf-8").splitlines():
            r = json.loads(row)
            if r.get("kind") in ORDINARY and r.get("input") and not r["input"].startswith("/"):
                out.append(r["input"])
    return list(dict.fromkeys(out))


def typed():
    """What people typed in this PC's saved games (not the bot's and the tests' replays)."""
    out = []
    for f in campaign.DATA_DIR.glob("session-*/plays/*/state.json"):
        g = json.loads(f.read_text(encoding="utf-8")).get("graph", {})
        nodes = (g.get("data") or g).get("nodes", [])
        for node in nodes.values() if isinstance(nodes, dict) else nodes:
            node = node if isinstance(node, dict) else {}
            line = str({**node, **(node.get("data") or {})}.get("player", "")).split(" [NOT TRUE:")[0].strip()
            if line and not line.startswith(("(", "/")) and "*" not in line and len(line) < 220 and "—" not in line:
                out.append(line)
    seen = set(lines())
    return [x for x in dict.fromkeys(out) if x not in seen]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=150)
    ap.add_argument("--typed", action="store_true", help="only what people typed in the saved games")
    a = ap.parse_args()
    all_lines = typed() if a.typed else lines()
    step = max(1, len(all_lines) // a.max)
    w, n, flagged = tavern(), 0, 0
    agents.set_player(w)
    for line in all_lines[::step][:a.max]:
        n += 1
        r = judge.read_claim(w, line)
        if r["claim"]:
            flagged += 1
            marked = [p["kind"] for p in r["parts"] if p["kind"] in judge.CLAIMS]
            print(f"{'part' if marked else 'UNSAID ONLY'}: {line[:200]}\n      -> {r['claim']['assertion'][:120]!r}")
    print(f"refused {flagged} of {n} (of {len(all_lines)} different lines)")


if __name__ == "__main__":
    main()
