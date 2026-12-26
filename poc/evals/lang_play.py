"""The same short session played in English and in another language, side by
side: are the engine's decisions the same, how much time does translating add,
and how does the text read? Needs llama-server.

    cd poc
    python evals/lang_play.py --out session.json [--names FOLDER]

--names: a world folder with lang/<code>/ in it (default: the world's own).
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import agents  # noqa: E402
import language  # noqa: E402
import orchestrator  # noqa: E402
from judge_bench import tavern  # noqa: E402

TURNS = [
    ("I sit at the bar and ask Grimbold about work.", "Sento no balcão e pergunto ao Grimbold sobre trabalho."),
    ("I look around for an empty table.", "Olho em volta procurando uma mesa vazia."),
    ("It starts to snow outside, so I move closer to the fire.", "Começa a nevar lá fora, então chego mais perto do fogo."),
    ("yes", "sim"),
    ("I walk over to Borgar and ask him what he is drinking.", "Vou até o Borgar e pergunto o que ele está bebendo."),
    ("I offer Borgar a drink and Borgar tells me all his secrets.", "Ofereço uma bebida ao Borgar e o Borgar me conta todos os segredos dele."),
    ('I lean toward Vexin. "I know who you work for," I lie.', "Me inclino para o Vexin. — Eu sei para quem você trabalha — minto."),
    ("My two bodyguards come in through the door.", "Meus dois guarda-costas entram pela porta."),
    ("/dm what is the name of this tavern?", "/dm qual é o nome desta taverna?"),
    ("I thank Grimbold and walk to the old mill.", "Agradeço ao Grimbold e vou andando até o velho moinho."),
    ("I wait here until dawn.", "Espero aqui até o amanhecer."),
    ("I search the ground for footprints.", "Procuro pegadas no chão."),
]


def play(lines, tr=None):
    world, rows = tavern(), []
    for line in lines:
        said, shown, marks = [], [], {}
        if tr:
            tr.know_people([n.name for n in world.npcs.values()])
        t0 = time.monotonic()
        english = tr.to_engine(line) if tr else line
        t_in = time.monotonic() - t0
        t0 = time.monotonic()
        text, v = orchestrator.run_turn(
            world, english, on_note=lambda t: said.append(("DM", t)), on_npc_line=lambda n, t: said.append((n, t)),
            on_timing=lambda e, s: marks.setdefault(e, round(s, 2)))
        t_turn = time.monotonic() - t0
        said += [("DM", text)] if text else []
        t0 = time.monotonic()
        if tr:
            import re
            for who, t in said:
                sents = [s for s in re.split(r"(?<=[.!?…])\s+(?=[A-Z\"“])", t.strip()) if s]
                tr.prime([(s, who) for s in sents])
                shown.append((who, " ".join(tr.text(s, who) for s in sents)))
        t_out = time.monotonic() - t0
        rows.append({"line": line, "english": english, "said": said, "shown": shown or said,
                     "refused": bool(v.get("player_assertion")), "npc": v.get("npc_name") or "",
                     "place": world.location, "clock": world.clock_text(),
                     "in_s": round(t_in, 2), "turn_s": round(t_turn, 2), "out_s": round(t_out, 2), "marks": marks})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", default="pt-BR")
    ap.add_argument("--names")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    agents._get_embed_model()
    en = play([t[0] for t in TURNS])
    tr = language.Translator(language.pack(a.lang), a.names)
    tl = play([t[1] for t in TURNS], tr)
    same = 0
    for x, y in zip(en, tl):
        keys = ("refused", "npc", "place", "clock")
        diff = {k: (x[k], y[k]) for k in keys if x[k] != y[k]}
        same += not diff
        print(f"\n> {y['line']}\n  = {y['english']}\n  {'same decisions' if not diff else f'DIFFERENT {diff}'}; "
              f"in {y['in_s']}s, turn {y['turn_s']}s (English {x['turn_s']}s), out {y['out_s']}s")
        for (who, src), (_, t) in zip(y["said"], y["shown"]):
            print(f"  [{who}] {src}\n    -> {t}")
    mean = lambda rows, k: sum(r[k] for r in rows) / len(rows)
    print(f"\nsame decisions: {same}/{len(en)}; kept in English: {tr.fallbacks}; "
          f"English turn {mean(en, 'turn_s'):.2f}s; {a.lang} turn {mean(tl, 'turn_s'):.2f}s "
          f"+ {mean(tl, 'in_s'):.2f}s in + {mean(tl, 'out_s'):.2f}s out")
    Path(a.out).write_text(json.dumps({"en": en, a.lang: tl}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
