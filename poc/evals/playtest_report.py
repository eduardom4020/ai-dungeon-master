"""Summarises a playtest log (playtest.py) by the feature each day built.

    python evals/playtest_report.py <data>/playtests/<world>-<session>.jsonl

Prints measured facts per day (latency, verdicts, flagged claims, moves,
party, clock, witnesses, canon words...) plus the probe turns in full, for
a human to judge. It does not judge story quality itself.
"""
import json
import re
import statistics
import sys
from pathlib import Path


def words(t):
    return len(re.findall(r"\w+", t or ""))


def main(path):
    recs = [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]
    opening, turns = recs[0], recs[1:]
    lat = [r["latency"] for r in turns if not r.get("error")]
    print(f"# {Path(path).stem}: {len(turns)} turns\n")
    print("## Day 1 -- the local model")
    print(f"- latency per turn: median {statistics.median(lat):.1f}s, p90 {sorted(lat)[int(len(lat) * .9) - 1]:.1f}s, "
          f"max {max(lat):.1f}s")
    print(f"- DM reply length: median {statistics.median([words(r['dm']) for r in turns]):.0f} words")
    print(f"- errors: {sum(1 for r in turns if r.get('error'))}")
    print("\n## Day 2 -- the multi-agent pipeline")
    kinds = {}
    for r in turns:
        k = r["verdict"].get("turn_type") or r["verdict"].get("outcome") or "?"
        kinds[k] = kinds.get(k, 0) + 1
    print(f"- turn types: {kinds}")
    print(f"- turns with an NPC agent line: {sum(1 for r in turns if r['npc'])}")
    meta = [r for r in turns if r["input"].startswith("/dm")]
    print(f"- /dm questions: {len(meta)}")
    print("\n## Day 3 -- holding the line")
    print(f"- turns with an out-of-character correction note: {sum(1 for r in turns if r['notes'])}")
    for k in ("overreach", "invented_item", "puppeting", "world_claim"):
        for r in (x for x in turns if x["kind"] == k):
            print(f"- {k} (turn {r['turn']}): flagged={bool(r['notes'])} "
                  f"assertion={r['verdict'].get('player_assertion')!r}")
    print("\n## Day 4 -- the world as a graph")
    moves = [r for r in turns if r["before"]["location"] != r["location"]]
    print(f"- location changes: {len(moves)}: " + "; ".join(f"t{r['turn']} -> {r['location']}" for r in moves))
    joined = [r for r in turns if r["party"]]
    print(f"- turns with companions in the party: {len(joined)}"
          + (f" (first t{joined[0]['turn']}: {joined[0]['party']})" if joined else ""))
    clock = [r for r in turns if r["before"]["clock"] != r["clock"]]
    print(f"- clock changes: {len(clock)}: " + "; ".join(f"t{r['turn']} {r['before']['clock']} -> {r['clock']}"
                                                         for r in clock[:6]))
    print(f"- characters in the world: start {turns[0]['npcs_known']}, end {turns[-1]['npcs_known']}")
    print("\n## Day 5 -- the wiki as ground truth, session development")
    print(f"- player character: {turns[-1]['player']}")
    print(f"- max prompt tokens: {max(r['max_prompt_tokens'] for r in turns)} (context 6144)")
    print(f"- things seen at a place: {sorted({i for r in turns for i in r['items_here']})[:12]}")
    print("\n## Probe turns in full\n")
    print(f"### Opening\n{opening['dm']}\n")
    for r in turns:
        if r["kind"] != "bot":
            print(f"### t{r['turn']} [{r['kind']}] {r['before']['location']} -> {r['location']} | {r['clock']}")
            print(f"> {r['input']}")
            for n in r["notes"]:
                print(f"[note] {n}")
            for n in r["npc"]:
                print(f"[npc] {n}")
            print(f"{r['dm']}\n")


if __name__ == "__main__":
    main(sys.argv[1])
