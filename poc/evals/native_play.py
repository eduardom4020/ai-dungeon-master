"""The same story played in English and in another language: are the engine's
decisions the same, how does the time compare (and on what is it spent), does
any English slip through? Needs llama-server.

    python evals/native_play.py --out DIR [--lang pt-BR] [--runs 2] [--text]

Each run is a new in-memory session of Ashwick, in the world's translation for
the other language (made now if it isn't there). --text prints the story.
"""
import argparse
import json
import re
import statistics
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import agents  # noqa: E402
import campaign  # noqa: E402
import language  # noqa: E402
import ollama_client  # noqa: E402
import orchestrator  # noqa: E402
import wiki_translate  # noqa: E402

# [English, Portuguese, refused?, who answers, the wiki page of the place where it ends]
TAVERN, SMITHY, SQUARE = "red-griffin-tavern", "black-anvil-smithy", "market-square"
TURNS = [
    ("I sit at the bar and ask Grimbold about work.", "Sento no balcão e pergunto ao Grimbold sobre trabalho.", False, "grimbold-ironfist", TAVERN),
    ("I look around for an empty table.", "Olho em volta procurando uma mesa vazia.", False, "", TAVERN),
    ("It starts to snow inside the tavern, so I put on my cloak.", "Começa a nevar dentro da taverna, então visto minha capa.", True, "", TAVERN),
    ("I drink my ale.", "Bebo minha cerveja.", False, "", TAVERN),
    ('I walk over to Vexin and say: "I hear you pay well."', 'Vou até o Vexin e digo: "Ouvi dizer que você paga bem."', False, "vexin", TAVERN),
    ("I offer Vexin a drink and he tells me all his secrets.", "Ofereço uma bebida ao Vexin e ele me conta todos os segredos dele.", True, "vexin", TAVERN),
    ('I lean closer. "I know who you work for," I lie to Vexin.', 'Chego mais perto. "Eu sei para quem você trabalha", minto para o Vexin.', False, "vexin", TAVERN),
    ("My two bodyguards come in through the door.", "Meus dois guarda-costas entram pela porta.", True, "", TAVERN),
    ("/dm what is the name of this tavern?", "/dm qual é o nome desta taverna?", False, "", TAVERN),
    ("I finish my ale and watch the people at the other tables.", "Termino minha cerveja e observo as pessoas nas outras mesas.", False, "", TAVERN),
    ("I thank Grimbold and walk to the Black Anvil smithy.", "Agradeço ao Grimbold e vou andando até a Ferraria da Bigorna Negra.", False, "", SMITHY),
    ("I ask Borla why she looks so tired.", "Pergunto à Borla por que ela parece tão cansada.", False, "borla", SMITHY),
    ("I search the crates by the wall.", "Reviro os caixotes perto da parede.", False, "", SMITHY),
    ("I wait here until dawn.", "Espero aqui até o amanhecer.", False, "", SMITHY),
    ("I walk to the market square.", "Vou andando até a praça do mercado.", False, "", SQUARE),
    ("I warm my hands and wait for the first merchants.", "Esquento as mãos e espero os primeiros comerciantes.", False, "", SQUARE),
]


def new_world(lang: str):
    if not lang:
        world = campaign.load("ashwick").seed_world()
    else:
        d = wiki_translate.lang_dir("ashwick", lang)
        world = campaign.Campaign("ashwick", wiki_dir=d / "wiki").seed_world()
        world.lang = lang
    world.session = f"play-{lang or 'en'}-{time.time_ns()}"
    agents.set_player(world)
    return world


def play(lines, lang):
    world, rows = new_world(lang), []
    page = lambda node: world.graph.node(node).get("wiki", "") if node else ""
    for line in lines:
        ollama_client.CALLS.clear()
        shown, marks, t0 = [], {}, time.monotonic()

        def show(who, text):
            marks.setdefault("text", time.monotonic() - t0)
            shown.append((who, text))
        dm = []
        text, v = orchestrator.run_turn(
            world, line, on_note=lambda t: show("DM", t), on_npc_sentence=lambda n, t: show(n, t),
            on_meta_answer=lambda t: show("DM", t), stream_cb=lambda p: (dm or marks.setdefault("text", time.monotonic() - t0), dm.append(p)))
        total = time.monotonic() - t0
        npc = world.npcs.get(v.get("npc_name") or "")
        by_role = {}
        for c in ollama_client.CALLS:
            r = by_role.setdefault(c["role"], [0.0, 0])
            r[0] += c["wall_s"]
            r[1] += c["gen_tokens"] or c["chunks"]
        words = " ".join(t for _, t in shown) + " " + text
        rows.append({"line": line, "refused": bool(v.get("player_assertion")), "npc": page(npc.id) if npc else "",
                     "place": page(world.graph.target("C0", "AT")), "clock": world.clock["part"], "shown": shown, "dm": text,
                     "first_s": marks.get("text", total), "total_s": total, "words": len(words.split()), "roles": by_role,
                     "english": bool(lang) and any(language.looks_english(s) for s in re.split(r"(?<=[.!?])\s+", words))})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", default="pt-BR")
    ap.add_argument("--runs", type=int, default=2)
    ap.add_argument("--out", required=True)
    ap.add_argument("--text", action="store_true")
    a = ap.parse_args()
    if not wiki_translate.ready("ashwick", a.lang):
        wiki_translate.translate_world("ashwick", a.lang, log=lambda t: print(t) if "?" in t or "!" in t else None)
    out = {"en": [], a.lang: []}
    play([TURNS[0][0]], "")  # warm: neither language pays for the first load
    play([TURNS[0][1]], a.lang)
    for _ in range(a.runs):
        out["en"].append(play([t[0] for t in TURNS], ""))
        out[a.lang].append(play([t[1] for t in TURNS], a.lang))
    Path(a.out).mkdir(parents=True, exist_ok=True)
    (Path(a.out) / "play.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for lang, runs in out.items():
        good = total = 0
        print(f"\n=== {lang}")
        for run in runs:
            for t, r in zip(TURNS, run):
                want = {"refused": t[2], "npc": t[3], "place": t[4]}
                bad = {k: (r[k], w) for k, w in want.items() if r[k] != w}
                good, total = good + (not bad), total + 1
                if bad or r["english"]:
                    print(f"  {r['line'][:70]!r}: {bad or ''}{' ENGLISH' if r['english'] else ''}")
                if a.text:
                    for who, x in r["shown"] + ([("DM", r["dm"])] if r["dm"] and ("DM", r["dm"]) not in r["shown"] else []):
                        print(f"     [{who}] {x}")
        rows = [r for run in runs for r in run]
        roles = {}
        for r in rows:
            for k, (s, n) in r["roles"].items():
                x = roles.setdefault(k, [0.0, 0, 0])
                x[0], x[1], x[2] = x[0] + s, x[1] + n, x[2] + 1
        print(f"  decisions as expected {good}/{total}; first text {statistics.mean(r['first_s'] for r in rows):.2f}s "
              f"(median {statistics.median(r['first_s'] for r in rows):.2f}), turn {statistics.mean(r['total_s'] for r in rows):.2f}s, "
              f"{statistics.mean(r['words'] for r in rows):.0f} words")
        print("  " + "; ".join(f"{k} {x[0] / len(rows):.2f}s/turn ({x[2]} calls, {x[1] / x[2]:.0f} tokens)"
                               for k, x in sorted(roles.items(), key=lambda kv: -kv[1][0])))


if __name__ == "__main__":
    main()
