"""Summarise a Godot autoplay log (game/main.gd --autoplay ... --log=<file>):
what the player sees and hears, measured in the client.

    python evals/godot_report.py <autoplay.jsonl> [...]

Per kind of turn (NPC speaks / Referee, no NPC / fast path), the median
and p90 of: first text on screen, first DM sentence, first audio PLAYING
(the voice actually starts), the gap between first text and first audio,
and the full turn. The opening (which includes starting the model and the
service) and the character-creation turn are reported on their own.
"""
import json
import statistics
import sys
from pathlib import Path


def pct(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, round(p * (len(xs) - 1)))]


def fmt(xs):
    xs = [x for x in xs if x is not None]
    return f"{statistics.median(xs):.1f} / {pct(xs, .9):.1f}" if xs else "n/a"


def kind(r):
    roles = {c["role"] for c in r.get("server", {}).get("calls", [])}
    if "npc_reply" in roles:
        return "NPC speaks"
    if roles & {"judge_action", "_judge_until_rationale"}:
        return "Referee, no NPC"
    return "fast path"


def report(path):
    recs = [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]
    opening, turns = recs[0], recs[2:]  # recs[1] is the character turn
    print(f"## {Path(path).stem}\n")
    print(f"- launch to the opening's first sentence: {opening.get('first_text', float('nan')):.1f} s, "
          f"its voice: {opening.get('first_audio_playing', float('nan')):.1f} s (includes starting llama-server and the service)")
    print(f"- turns: {len(turns)}; notes only (no sentence): {sum(1 for r in turns if 'first_dm_sentence' not in r and 'first_npc_sentence' not in r)}\n")
    print("| Turn kind | turns | first text | first DM sentence | first audio playing | audio after text | full turn |")
    print("|---|---|---|---|---|---|---|")
    groups = {"all": turns}
    for r in turns:
        groups.setdefault(kind(r), []).append(r)
    for k in ("all", "NPC speaks", "Referee, no NPC", "fast path"):
        g = groups.get(k, [])
        if not g:
            continue
        lag = [r["first_audio_playing"] - r["first_text"] for r in g if "first_audio_playing" in r and "first_text" in r]
        print(f"| {k} | {len(g)} | {fmt([r.get('first_text') for r in g])} | {fmt([r.get('first_dm_sentence') for r in g])} "
              f"| {fmt([r.get('first_audio_playing') for r in g])} | {fmt(lag)} | {fmt([r.get('done') for r in g])} |")
    lag = [r["first_audio_playing"] - r["first_text"] for r in turns if "first_audio_playing" in r and "first_text" in r]
    print(f"\n- voice later than 1 s after the text: {sum(1 for x in lag if x > 1)} of {len(lag)} turns; "
          f"spoken turns with no audio at all: {sum(1 for r in turns if ('first_dm_sentence' in r or 'first_npc_sentence' in r) and 'first_audio_playing' not in r)}")
    srv = [r["server"].get("first_text") for r in turns if r.get("server", {}).get("first_text") is not None]
    cli = [r["first_text"] for r in turns if r.get("server", {}).get("first_text") is not None]
    if srv:
        print(f"- service -> window overhead on first text: median {statistics.median([c - s for c, s in zip(cli, srv)]) * 1000:.0f} ms\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for p in sys.argv[1:]:
        report(p)
