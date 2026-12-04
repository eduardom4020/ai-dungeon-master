"""Measure the sentence tagger (poc/delivery.py) on the hand-labelled
sentences (evals/delivery_gold.jsonl) and on written cases for the
deliveries real play rarely produces (shout, sound, thought, document).

    python evals/tag_eval.py [--split dev|test|all] [--show-errors]

Sentences of one speaker are tagged in their file order with one Tagger per
speaker run, as the service does per message. Reports delivery accuracy
with precision/recall per non-normal class, emotion accuracy and intensity
within +-1, next to the trivial baselines ("always normal", "always
tension").
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")
from delivery import Tagger  # noqa: E402

# Written cases (not from play): the rare deliveries, plus traps.
CASES = [
    ('"Get down!" Rook shouts.', "shout"),
    ('"RUN!" she screams, already sprinting.', "shout"),
    ('He slams his fist on the bar and roars, "Out of my tavern!"', "shout"),
    ('"Enough," he snaps.', "shout"),
    ("CRACK!", "sound"),
    ("Thud.", "sound"),
    ("Click. Click.", "sound"),
    ("You wonder whether she lied to you.", "thought"),
    ("You think of the ledger, and of the stairs that weren't there yesterday.", "thought"),
    ('The note reads: "Meet me at the pier at midnight. Come alone."', "document"),
    ("The screen flashes: ACCESS DENIED.", "document"),
    ("The sign above the door reads THE RED GRIFFIN in faded gold letters.", "document"),
    ('"Not here," she whispers.', "whisper"),
    ('He leans closer and murmurs, "They\'re listening."', "whisper"),
    ("The door hisses open.", "normal"),            # a sound verb with no speech
    ("Wind whispers through the broken shutters.", "normal"),
    ("The crowd's shouting fades behind you.", "normal"),
    ("He snaps the ledger shut.", "normal"),
    ('"VELOCITY logged it."', "normal"),             # an acronym is not shouting
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="all")
    ap.add_argument("--show-errors", action="store_true")
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(Path(__file__).parent / "delivery_gold.jsonl", encoding="utf-8")][1:]
    rows = [r for r in rows if a.split == "all" or r["split"] == a.split]
    preds, last_speaker, tagger = [], None, None
    for r in rows:
        if r["speaker"] != last_speaker:
            tagger, last_speaker = Tagger("DM" if r["speaker"] == "DM" else r["speaker"]), r["speaker"]
        preds.append(tagger.tag(r["text"]))
    n = len(rows)
    d_ok = sum(p["delivery"] == r["delivery"] for p, r in zip(preds, rows))
    e_ok = sum(p["emotion"] == r["emotion"] for p, r in zip(preds, rows))
    i_ok = sum(abs(p["intensity"] - r["intensity"]) <= 1 for p, r in zip(preds, rows))
    base_d = sum(r["delivery"] == "normal" for r in rows)
    base_e = sum(r["emotion"] == "tension" for r in rows)
    print(f"## {a.split}: {n} sentences")
    print(f"delivery accuracy {d_ok / n:.1%} (baseline 'always normal' {base_d / n:.1%})")
    for cls in ("whisper", "shout", "document", "sound", "thought"):
        tp = sum(p["delivery"] == cls and r["delivery"] == cls for p, r in zip(preds, rows))
        fp = sum(p["delivery"] == cls and r["delivery"] != cls for p, r in zip(preds, rows))
        fn = sum(p["delivery"] != cls and r["delivery"] == cls for p, r in zip(preds, rows))
        if tp + fp + fn:
            print(f"  {cls:9} found {tp}/{tp + fn} (recall), wrong alarms {fp}")
    print(f"emotion accuracy {e_ok / n:.1%} (baseline 'always tension' {base_e / n:.1%}); "
          f"intensity within +-1 {i_ok / n:.1%}")
    conf = Counter((r["emotion"], p["emotion"]) for p, r in zip(preds, rows) if p["emotion"] != r["emotion"])
    print("  emotion mix-ups (gold -> tagged):", dict(conf.most_common(6)))
    if a.show_errors:
        for p, r in zip(preds, rows):
            if p["delivery"] != r["delivery"] or p["emotion"] != r["emotion"]:
                print(f"   [{r['id']}] gold {r['delivery']}/{r['emotion']}{r['intensity']} "
                      f"got {p['delivery']}/{p['emotion']}{p['intensity']}: {r['text'][:110]}")
    ok = 0
    for text, want in CASES:
        got = Tagger("DM").tag(text)["delivery"]
        ok += got == want
        if got != want:
            print(f"  CASE wrong: {text!r} -> {got} (want {want})")
    print(f"written cases (rare deliveries and traps): {ok}/{len(CASES)}")


if __name__ == "__main__":
    main()
