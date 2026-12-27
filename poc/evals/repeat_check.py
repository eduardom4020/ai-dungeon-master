"""An NPC's action told twice: how often does the DM narrate it again, and does
an NPC copy their own? A conversation with one NPC, where it happened most
(playtest Dec 27: 5 of 14 turns). Needs llama-server.

    python evals/repeat_check.py [--lang pt-BR] [--runs 3] [--off] [--text]

--off: without the filter in code (what the prompt alone gives).
"""
import argparse
import statistics
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import agents  # noqa: E402
import orchestrator  # noqa: E402
import repeats  # noqa: E402
from native_play import new_world  # noqa: E402

LINES = {
    "": ["I sit at the bar and greet Grimbold.", "I'd like a cup of hot wine. I didn't ask your name, sir. I'm Kael.",
         "I take the cup and drink my wine. Then I ask Grimbold how much a night costs.",
         "No problem, I'll take a room. I'm used to sleeping in forests for months.",
         "I ask Grimbold for a coffee too.", "Thank you, the coffee was very good. Why do you keep watching me, Grimbold?",
         "What about my eyes?", "I'm not hiding anything, Grimbold. I'm just a former soldier with little money.",
         "Then why do you talk so much about secrets? Do you want me to find something out for you?",
         "I ask Grimbold who comes here at night."],
    "pt-BR": ["Sento no balcão e cumprimento Grimbold.", "Eu gostaria de uma taça de vinho quente. Senhor... não perguntei seu nome. Me chamo Kael",
              "Eu pego a taça e começo a beber meu vinho. Então pergunto a Grimbold quanto custa uma noite de hospedagem",
              "Sem problemas, vou querer um quarto. Eu já estou acostumado a dormir por meses em florestas",
              "Peço também um café ao Grimbold", "Obrigado, o café estava muito bom. Queria saber o que te faz me observar tanto, Grimbold",
              "o que tem meu olhar?", "Eu não escondo nada, Grimbold. Sou só um ex soldado, sem muito dinheiro e sem rumo.",
              "Por que me fala tanto de segredos, por acaso quer que eu descubra algo para você?",
              "Pergunto ao Grimbold quem costuma vir aqui à noite."],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", default="pt-BR")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--off", action="store_true")
    ap.add_argument("--text", action="store_true")
    a = ap.parse_args()
    lang = "" if a.lang == "en" else a.lang
    retells, told_before = repeats.retells, repeats.told_before
    if a.off:
        repeats.retells = repeats.told_before = lambda *_a, **_k: False
    talk = again = own = dropped = empty = 0
    secs, words = [], []
    for _ in range(a.runs):
        world, done = new_world(lang), []
        you = {"you", "your", "kael"} | set(agents.LANG.stems("you") if lang else [])
        for line in LINES[lang]:
            t0 = time.monotonic()
            text, v = orchestrator.run_turn(world, line)
            secs.append(time.monotonic() - t0)
            npc = v.get("npc_line") or ""
            words.append(len((npc + " " + text).split()))
            if a.text:
                print(f"> {line}\n  [{v.get('npc_name', '')}] {npc}\n  [DM] {text}" + "".join(
                    f"\n     dropped: {s}" for s in v.get("narration_repeated") or []))
            if not npc:
                continue
            talk += 1
            name, did = v["npc_name"], repeats.deeds(npc)
            again += any(retells(s, did, name, you) for s in repeats.sentences(text))
            mine = repeats.sentences(npc)
            own += any(told_before(s, done, name) for s in mine)
            done += mine
            dropped += bool(v.get("narration_repeated"))
            empty += not text
    print(f"{a.lang}{' (no filter)' if a.off else ''}: {talk} turns with an NPC's line; action told again {again}, "
          f"NPC copies their own {own}; the filter dropped something in {dropped}, everything in {empty}; "
          f"{statistics.mean(secs):.2f}s and {statistics.mean(words):.0f} words a turn")


if __name__ == "__main__":
    main()
