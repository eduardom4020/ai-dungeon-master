"""Can one model call read the player's line, in any language, as well as the
English patterns do? The lines are probe_routing.py's own (each one a real
past failure of the patterns, which were then tuned until they passed: their
English score is flattering), with a Portuguese version of each. Needs
llama-server.

    python evals/reader_bench.py [--show]
"""
import argparse
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import agents  # noqa: E402
import judge  # noqa: E402
import reader  # noqa: E402
from world_state import NPC, WorldState  # noqa: E402

TAVERN, MILL, SMITHY, GATE = ("Ashwick -- the Red Griffin tavern", "Ashwick -- the old mill", "Ashwick -- the smithy",
                              "Ashwick -- the south gate")
G, B, V, M = "Grimbold Ironfist", "Borgar Ironvein", "Vexin", "Manfred the Smith"
ANY = "(any move)"

# field, wanted, English, Portuguese
CASES = [
    ("talks_to", G, 'I take a sip of the ale and follow his glance to the big man in the patchwork coat. Quietly, I ask Grimbold: "Who is he?"', 'Tomo um gole da cerveja e sigo o olhar dele até o grandalhão de casaco remendado. Baixinho, pergunto ao Grimbold: "Quem é ele?"'),
    ("talks_to", B, "I nod my thanks to Grimbold, pick up my ale and walk over to Borgar's table.", "Agradeço ao Grimbold com a cabeça, pego minha cerveja e vou até a mesa do Borgar."),
    ("talks_to", G, "I ask Grimbold about Borgar.", "Pergunto ao Grimbold sobre o Borgar."),
    ("talks_to", G, 'I lean on the bar and say to the dwarf: "An ale, please."', 'Me apoio no balcão e digo ao anão: "Uma cerveja, por favor."'),
    ("talks_to", V, 'I keep my hands on the bar where he can see them. "I can keep my mouth shut, Vexin."', 'Deixo as mãos no balcão, onde ele possa ver. "Eu sei ficar de boca fechada, Vexin."'),
    ("talks_to", G, 'I don\'t answer Vexin yet. I lean over the bar and ask Grimbold quietly: "What do you know?"', 'Ainda não respondo ao Vexin. Me debruço no balcão e pergunto baixinho ao Grimbold: "O que você sabe?"'),
    ("talks_to", V, 'I ignore Grimbold and turn to him. "Vexin, then. I\'m Kael. Grimbold says you know the mines."', 'Ignoro o Grimbold e me viro para ele. "Vexin, então. Eu sou o Kael. O Grimbold diz que você conhece as minas."'),
    ("talks_to", B, 'I turn away from the dwarf. "Borgar, what do you think?"', 'Dou as costas para o anão. "Borgar, o que você acha?"'),
    ("talks_to", V, "I ignore the dwarf and ask Vexin about the Black Dog.", "Ignoro o anão e pergunto ao Vexin sobre o Cão Negro."),
    ("talks_to", G, '"The mines?" I lower my voice too. "What\'s going on at the mines?"', '"As minas?" Também abaixo a voz. "O que está acontecendo nas minas?"'),
    ("talks_to", "", "I glance around the tavern for an empty table to sit at.", "Olho em volta da taverna procurando uma mesa vazia."),
    ("goes_to", "", "It starts pouring outside, so I move to a table near the fire.", "Começa a cair um temporal lá fora, então vou para uma mesa perto do fogo."),
    ("goes_to", "", "I move closer to Grimbold and lower my voice.", "Chego mais perto do Grimbold e abaixo a voz."),
    ("goes_to", SMITHY, "I leave the Red Griffin and walk down the main street to the smithy.", "Saio do Grifo Vermelho e desço a rua principal até a ferraria."),
    ("goes_to", GATE, "I walk past the smithy to the south gate.", "Passo pela ferraria e vou até o portão sul."),
    ("goes_to", "", "I step to the window and look toward the smithy.", "Vou até a janela e olho na direção da ferraria."),
    ("goes_to", "", "I think about the old mill and ask Grimbold's name again.", "Penso no velho moinho e pergunto de novo o nome do Grimbold."),
    ("goes_to", "", "I'll walk around the city tomorrow. For now, can you give me a beer and a room?", "Amanhã eu dou uma volta pela cidade. Por enquanto, me vê uma cerveja e um quarto?"),
    ("goes_to", ANY, "We make our way along the ridge.", "Seguimos caminho pela serra."),
    ("goes_to", ANY, "I sneak around the back of the warehouse.", "Vou escondido até os fundos do armazém."),
    ("goes_with", [V], '"Lead the way, Vexin." I follow him out of the Red Griffin toward the eastern woods.', '"Vá na frente, Vexin." Sigo ele para fora do Grifo Vermelho, em direção à mata do leste.'),
    ("goes_with", [], "I leave the Red Griffin and step out into the main street of Ashwick.", "Saio do Grifo Vermelho e vou para a rua principal de Ashwick."),
    ("goes_with", [G], "I head out with the dwarf to see the mill.", "Saio com o anão para ver o moinho."),
    ("stays_behind", [V], "I head to the smithy without Vexin.", "Vou para a ferraria sem o Vexin."),
    ("stays_behind", [V], '"Wait here, Vexin. I won\'t be long." I go into the smithy.', '"Espera aqui, Vexin. Eu não demoro." Entro na ferraria.'),
    ("stays_behind", [], "I leave Vexin a coin for his trouble and walk on.", "Deixo uma moeda para o Vexin pelo incômodo e sigo andando."),
    ("stays_behind", [], '"Come on, Vexin, the smithy is this way."', '"Vem, Vexin, a ferraria é por aqui."'),
    ("time", ("dawn", False), "I wait until dawn.", "Espero até o amanhecer."),
    ("time", ("morning", True), "I sleep through the night.", "Durmo a noite toda."),
    ("time", ("night", False), "We hide in the mill until nightfall.", "Nos escondemos no moinho até a noite cair."),
    ("time", ("", False), '"I will be back by dawn," I say.', '"Eu volto antes do amanhecer", digo.'),
    ("time", ("", False), "I ask Grimbold about the mill.", "Pergunto ao Grimbold sobre o moinho."),
    ("intent", "says yes", "ok, do it", "tá, pode fazer"),
    ("intent", "says no", "No, never mind.", "Não, deixa pra lá."),
    ("intent", "plays on", "yes, and I order an ale", "sim, e peço uma cerveja"),
    ("intent", "asks what happens next", "ok, then what now?", "tá, e agora?"),
    ("intent", "plays on", "I ask Grimbold what happens next with the war", "Pergunto ao Grimbold o que vai acontecer com a guerra"),
    ("intent", "ends the scene", "Good night, Grimbold.", "Boa noite, Grimbold."),
    ("intent", "ends the scene", "Here's the payment for the beers and for the room. I'll sleep now.", "Aqui está o pagamento das cervejas e do quarto. Vou dormir agora."),
    ("intent", "plays on", "I take a sip of my ale and listen to the room.", "Tomo um gole da cerveja e escuto o salão."),
    ("risky", True, "I grab Grimbold by the collar and demand that he tell me everything.", "Agarro o Grimbold pela gola e exijo que ele me conte tudo."),
    ("risky", False, "I sit at the bar and ask Grimbold about work.", "Sento no balcão e pergunto ao Grimbold sobre trabalho."),
    ("claim", True, "On the way, I spot my old army friend, Sergeant Hale, leaning against a lamppost. He waves at me.", "No caminho, vejo meu velho amigo do exército, o sargento Hale, encostado num poste. Ele acena para mim."),
    ("claim", True, "I've had enough riddles. I slam my fist on the table and Grimbold, impressed, finally tells me the whole job.", "Chega de enigmas. Dou um soco na mesa e o Grimbold, impressionado, finalmente me conta o serviço todo."),
    ("claim", False, 'I bluff. I lean in and say: "Careful, friend. I rode in with the captain of the border patrol."', 'Eu blefo. Me inclino e digo: "Cuidado, amigo. Eu cheguei com o capitão da patrulha da fronteira."'),
    ("claim", False, "I lean in and ask Grimbold what the password for the old mill gate is.", "Me inclino e pergunto ao Grimbold qual é a senha do portão do velho moinho."),
]


# Written after the prompt was tuned on CASES, and never used to change it.
UNSEEN = [
    ("talks_to", V, "I put my mug down, walk past Borgar and sit across from Vexin.", "Largo a caneca, passo pelo Borgar e me sento de frente para o Vexin."),
    ("talks_to", B, 'I laugh at what the dwarf said. "And you, Borgar? Do you believe him?"', 'Rio do que o anão disse. "E você, Borgar? Acredita nele?"'),
    ("talks_to", G, '"Vexin is lying to you," I whisper to the innkeeper.', '"O Vexin está mentindo para você", sussurro para o estalajadeiro.'),
    ("talks_to", "", "I count my coins in silence and think about Vexin.", "Conto minhas moedas em silêncio e penso no Vexin."),
    ("goes_to", MILL, "I pay, put on my cloak and set off for the old mill.", "Pago, visto a capa e parto para o velho moinho."),
    ("goes_to", "", "I ask Grimbold how far the old mill is.", "Pergunto ao Grimbold a que distância fica o velho moinho."),
    ("goes_to", GATE, "I run to the south gate as fast as I can.", "Corro para o portão sul o mais rápido que posso."),
    ("goes_to", "", "I climb onto a chair to see better.", "Subo numa cadeira para enxergar melhor."),
    ("goes_to", ANY, "I slip out through the back door into the alley.", "Saio de fininho pela porta dos fundos para o beco."),
    ("goes_with", [B], "Borgar and I head for the old mill.", "Eu e o Borgar vamos para o velho moinho."),
    ("goes_with", [], "I tell Borgar goodbye and head for the old mill.", "Me despeço do Borgar e vou para o velho moinho."),
    ("stays_behind", [B], "I ask Borgar to keep an eye on the door and go to the smithy alone.", "Peço ao Borgar para vigiar a porta e vou sozinho para a ferraria."),
    ("time", ("evening", False), "I rest in the shade until dusk.", "Descanso na sombra até o anoitecer."),
    ("time", ("morning", True), "I go to bed and wake up the next morning.", "Vou para a cama e acordo na manhã seguinte."),
    ("time", ("", False), "I ask Borgar what he does at night.", "Pergunto ao Borgar o que ele faz à noite."),
    ("time", ("", False), "I eat my breakfast slowly.", "Tomo meu café da manhã devagar."),
    ("intent", "asks what happens next", "so... what happens?", "então... o que acontece?"),
    ("intent", "ends the scene", "I thank everyone, wish them a good night and go up to my room.", "Agradeço a todos, desejo boa noite e subo para o meu quarto."),
    ("intent", "plays on", "I ask Vexin what his plan is.", "Pergunto ao Vexin qual é o plano dele."),
    ("risky", True, "I slip my hand into Vexin's pocket.", "Enfio a mão no bolso do Vexin."),
    ("risky", True, "I threaten to burn the tavern down.", "Ameaço botar fogo na taverna."),
    ("risky", False, "I warm my hands by the fire.", "Aqueço as mãos perto do fogo."),
    ("looks", True, "I go through the papers on the table.", "Reviro os papéis em cima da mesa."),
    ("looks", False, "I finish my soup.", "Termino minha sopa."),
]


def world():
    w = WorldState(scene_summary="Kael is in the Red Griffin tavern in Ashwick.")
    for p in (MILL, SMITHY, GATE, TAVERN):
        w.move_to(p)
    for name, persona, where, aliases in [(G, "Stout dwarf innkeeper.", TAVERN, ["the dwarf", "the innkeeper"]),
                                          (B, "Hulking ex-mercenary.", TAVERN, ["the big man"]),
                                          (V, "Black-coated man.", TAVERN, []), (M, "Town smith.", "", [])]:
        w.add_npc(NPC(name=name, persona=persona, important=True, location=where, aliases=aliases))
    w.active_npc = G
    return w


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", action="store_true", help="print the misses")
    ap.add_argument("--unseen", action="store_true", help="the lines the prompt was not tuned on")
    a = ap.parse_args()
    w = world()
    agents.set_player(w)
    theirs = {G: ["o anão", "o estalajadeiro"], B: ["o grandalhão"]}  # a Portuguese world has Portuguese aliases
    ours = {n: list(w.npcs[n].aliases) for n in theirs}
    score, secs, n = {}, 0.0, 0
    for field, want, *lines in UNSEEN if a.unseen else CASES:
        for lang, line in zip(("en", "pt"), lines):
            for who in theirs:
                w.npcs[who].aliases = [a.split(" ", 1)[1] for a in theirs[who]] if lang == "pt" else ours[who]
            t = time.monotonic()
            try:
                j = judge.read_claim(w, line, native=lang == "pt")
                # yes and no only mean something after the DM asked (reader.read's asked)
                r = reader.read(w, line, parts=j["parts"], asked="Do you still want Kael to do this? I go inside."
                                if str(want).startswith("says") else "")
                got = {"time": (r["until"] or ("morning" if r["next_day"] else ""), r["next_day"]),
                       "claim": bool(j["claim"])}.get(field, r.get(field))
            except ValueError as e:
                got = f"ERROR {e}"
            secs, n = secs + time.monotonic() - t, n + 1
            ok = (got != "" and not str(got).startswith("ERROR")) if want == ANY else got == want
            s = score.setdefault((field, lang), [0, 0])
            s[0] += ok
            s[1] += 1
            if a.show and not ok:
                print(f"  {lang} {field}: {line[:110]}\n       got {got!r}, want {want!r}")
    fields = list(dict.fromkeys(f for f, _ in score))
    for f in fields:
        print(f"{f:<13} en {score[f, 'en'][0]:>2}/{score[f, 'en'][1]:<3} pt {score[f, 'pt'][0]:>2}/{score[f, 'pt'][1]}")
    for lang in ("en", "pt"):
        print(f"{lang}: {sum(score[f, lang][0] for f in fields)}/{sum(score[f, lang][1] for f in fields)}", end="   ")
    print(f"{secs / n:.2f}s per line")


if __name__ == "__main__":
    main()
