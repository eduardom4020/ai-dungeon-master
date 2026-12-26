"""Invented facts: today's chain against the claim judge (judge.py), in English
and Portuguese. Needs llama-server running.

    cd poc
    python evals/judge_bench.py [--set heldout] [--arms chain-en,judge-pt] [--out file.json]

chain  = what a turn does today: fast path, Referee, second opinion, guards
judge  = one call to judge.py
-en    = the English line; -pt = the Portuguese line as typed;
-edge  = the Portuguese line translated to English first (language.py)

judge_lines.json: "dev" may be used to tune prompts and patterns; "heldout"
must not be, or its score stops meaning anything.
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import agents  # noqa: E402
import judge  # noqa: E402
import language  # noqa: E402
from world_state import NPC, WorldState  # noqa: E402

ARMS = ["chain-en", "chain-edge", "judge-en", "judge-pt", "judge-edge"]
TAVERN = "Ashwick -- the Red Griffin tavern"


def tavern():
    w = WorldState(scene_summary="Kael sits in the Red Griffin tavern in Ashwick, looking for work.")
    w.move_to("Ashwick -- the old mill")
    w.move_to(TAVERN)
    for name, persona, aliases in [("Grimbold Ironfist", "Stout dwarf innkeeper.", ["the dwarf", "the innkeeper"]),
                                   ("Borgar Ironvein", "Hulking ex-mercenary.", ["the big man"]),
                                   ("Vexin", "Black-coated man from the Black Dog.", [])]:
        w.add_npc(NPC(name=name, persona=persona, important=True, location=TAVERN, aliases=aliases))
    w.active_npc = "Grimbold Ironfist"
    return w


def chain(line):
    w = tavern()
    agents.set_player(w)
    line = agents.first_person(line, w)
    if not agents.may_end_scene(line) and agents.looks_simple(line, w):
        return "", "fast path"
    v = agents.rule_claim(w, line, agents.judge_action(w, line))
    return v.get("player_assertion") or "", str(v.get("rationale", ""))[-160:]


def by_judge(line):
    w = tavern()
    agents.set_player(w)
    r = judge.read_claim(w, line)
    return (r["claim"] or {}).get("assertion", ""), r["parts"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="dev,heldout")
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--out")
    a = ap.parse_args()
    data = json.loads((HERE / "judge_lines.json").read_text(encoding="utf-8"))
    names = HERE.parent.parent / "campaigns" / "ashwick"
    tr = language.Translator(language.pack("pt-BR"), names if names.exists() else None)
    tr.add_name("the Red Griffin tavern", "taverna do Grifo Vermelho")
    agents._get_embed_model()
    rows, edge = [], {}
    for which in a.set.split(","):
        for item in data[which]:
            for arm in a.arms.split(","):
                how, lang = arm.split("-")
                line, t_tr = item["pt" if lang != "en" else "en"], 0.0
                if lang == "edge":
                    if line not in edge:
                        t = time.monotonic()
                        edge[line] = (tr.to_engine(line), time.monotonic() - t)
                    line, t_tr = edge[line]
                t = time.monotonic()
                try:
                    got, why = (chain if how == "chain" else by_judge)(line)
                    ok = bool(got) == item["claim"]
                except ValueError as e:
                    got, why, ok = "", f"ERROR {e}", False
                rows.append({"set": which, "arm": arm, "line": line, "claim": item["claim"], "got": got, "ok": ok,
                             "why": why, "s": round(time.monotonic() - t, 2), "translate_s": round(t_tr, 2)})
                if not ok:
                    print(f"{which} {arm:<10} {'MISSED' if item['claim'] else 'FALSE ALARM'}: {line}\n"
                          f"      -> {got!r} {why if how == 'judge' else str(why)[-110:]}", flush=True)
    print(f"\n{'':22}{'right':>9}{'caught':>9}{'false alarms':>14}{'s/line':>8}{'+transl.':>9}")
    for which in a.set.split(","):
        for arm in a.arms.split(","):
            r = [x for x in rows if x["set"] == which and x["arm"] == arm]
            yes, no = [x for x in r if x["claim"]], [x for x in r if not x["claim"]]
            print(f"{which + ' ' + arm:<22}{sum(x['ok'] for x in r):>5}/{len(r):<3}"
                  f"{sum(x['ok'] for x in yes):>5}/{len(yes):<3}{sum(not x['ok'] for x in no):>9}/{len(no):<4}"
                  f"{sum(x['s'] for x in r) / len(r):>8.2f}{sum(x['translate_s'] for x in r) / len(r):>9.2f}")
    if a.out:
        Path(a.out).write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
