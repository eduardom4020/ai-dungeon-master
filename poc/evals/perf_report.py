"""Phase 0 (milestone 1): speed report of one or more playtest logs.

    python evals/perf_report.py <playtest.jsonl> [<other.jsonl> ...]

Reads the "timing" each playtest record carries (evals/playtest.py) and
prints, per log, the median / p90 / max of every stage of a turn, then the
model calls by role. Several logs side by side = configurations compared
(use --replay so they played the same inputs). Character-creation turns are
left out: they take another path (no Referee, raw token stream).
"""
import json
import statistics
import sys
from pathlib import Path


def pct(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, max(0, round(p * (len(xs) - 1))))] if xs else None


def stats(xs):
    xs = [x for x in xs if x is not None]
    if not xs:
        return "n/a"
    return f"{statistics.median(xs):.1f} / {pct(xs, .9):.1f} / {max(xs):.1f} (n={len(xs)})"


def turn_metrics(r):
    t = r.get("timing") or {}
    m, sents = t.get("marks", {}), t.get("sentences", [])
    first_sentence = sents[0] if sents else None
    shown = [x for x in (first_sentence, m.get("npc_shown"), m.get("npc_first_sentence"), m.get("note_shown"))
             if x is not None]
    gaps = [b - a for a, b in zip(sents, sents[1:])]
    return {
        "first_text": min(shown) if shown else None,
        "first_sentence": first_sentence,
        "verdict": m.get("verdict"),
        "npc_reply": m.get("npc_reply"),
        "narration_done": m.get("done"),
        "post_narration": (r["latency"] - m["done"]) if "done" in m else None,
        "full_turn": r["latency"],
        "max_sentence_gap": max(gaps) if gaps else None,
    }


LABELS = {
    "first_text": "**First text on screen** (NPC line, note or sentence)",
    "first_sentence": "**First DM sentence**",
    "verdict": "Router + Referee done",
    "npc_reply": "NPC line done (when it ran)",
    "narration_done": "Narration done",
    "post_narration": "Post-narration work",
    "full_turn": "**Full turn**",
    "max_sentence_gap": "Largest gap between sentences",
}


def turn_kinds(turns, per):
    def roles(r):
        return {c["role"] for c in (r.get("timing") or {}).get("calls", [])}
    kinds = {"NPC speaks": [], "Referee, no NPC": [], "fast path (no Referee, no NPC)": []}
    for r, p in zip(turns, per):
        rs = roles(r)
        if "npc_reply" in rs:
            kinds["NPC speaks"].append(p)
        elif rs & {"judge_action", "_judge_until_rationale"}:
            kinds["Referee, no NPC"].append(p)
        else:
            kinds["fast path (no Referee, no NPC)"].append(p)
    return kinds.items()


def report(path):
    recs = [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]
    opening, turns = recs[0], [r for r in recs[1:] if r.get("kind") != "character" and not r.get("error")]
    print(f"## {Path(path).stem}\n")
    print(f"- tag: {opening.get('tag') or '-'}; warm-up {opening.get('warmup_s', '?')} s; "
          f"opening {opening.get('latency')} s; {len(turns)} turns (character turn and errors left out)\n")
    per = [turn_metrics(r) for r in turns]
    print("| Stage (seconds from Enter) | median / p90 / max |\n|---|---|")
    for k, label in LABELS.items():
        print(f"| {label} | {stats([p[k] for p in per])} |")
    # The same inputs don't give the same turns: the story diverges, so one
    # run can have 22 NPC turns and the next 34, and NPC turns cost ~2x.
    # Compare runs within each kind of turn.
    print("\n| Turn kind | turns | first text median / p90 | first DM sentence median / p90 | full turn median / p90 |\n|---|---|---|---|---|")
    for kind, pick in turn_kinds(turns, per):
        def mp(key):
            xs = [p[key] for p in pick if p[key] is not None]
            return f"{statistics.median(xs):.1f} / {pct(xs, .9):.1f}" if xs else "n/a"
        print(f"| {kind} | {len(pick)} | {mp('first_text')} | {mp('first_sentence')} | {mp('full_turn')} |")
    calls = [c for r in turns for c in (r.get("timing") or {}).get("calls", [])]
    roles = {}
    for c in calls:
        roles.setdefault({"_judge_until_rationale": "judge_action"}.get(c["role"], c["role"]), []).append(c)
    print("\n| Model call (role) | calls | per turn | wall median / p90 s | prompt tok median | prompt tok/s | gen tok median | gen tok/s |\n|---|---|---|---|---|---|---|---|")
    for role, cs in sorted(roles.items(), key=lambda kv: -sum(c["wall_s"] for c in kv[1])):
        walls = [c["wall_s"] for c in cs]
        pr = [c["prompt_tokens"] / c["prompt_s"] for c in cs if c["prompt_s"] > 0.01]
        gt = [c["gen_tokens"] / c["gen_s"] for c in cs if c["gen_s"] > 0.05]
        gen = [c["gen_tokens"] or c.get("chunks", 0) for c in cs]
        print(f"| {role} | {len(cs)} | {len(cs) / len(turns):.2f} | {statistics.median(walls):.2f} / {pct(walls, .9):.2f} "
              f"| {statistics.median([c['prompt_tokens'] for c in cs]):.0f} | {statistics.median(pr) if pr else 0:.0f} "
              f"| {statistics.median(gen):.0f} | {statistics.median(gt) if gt else 0:.1f} |")
    reloads = [(r["turn"], c["role"], c["load_s"]) for r in turns for c in r["timing"].get("calls", []) if c["load_s"] > 1]
    print(f"\n- model (re)loads over 1 s during play: {len(reloads)} {reloads[:5]}")
    print(f"- total model time per turn: {stats([sum(c['wall_s'] for c in r['timing'].get('calls', [])) for r in turns])}\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for p in sys.argv[1:]:
        report(p)
