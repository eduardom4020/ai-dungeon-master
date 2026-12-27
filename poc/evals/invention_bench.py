"""What the player makes up: harmless, minor (becomes true) or major (refused)?
invention.weigh on lines of both languages. Needs llama-server.

    python evals/invention_bench.py
"""
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import invention  # noqa: E402
from native_play import new_world  # noqa: E402

LINES = [
    ("minor", "obrigado senhor, a comida está ótima! Eu me chamo Kael, venho de Plainsland, uma cidade pacata no campo",
     "Thank you sir, the food is great! My name is Kael, I come from Plainsland, a quiet town in the country"),
    ("minor", "Eu era padeiro antes da guerra.", "I was a baker before the war."),
    ("minor", "Minha irmã Joana cuida da fazenda da família, bem longe daqui.", "My sister Joan runs the family farm, far away from here."),
    ("minor", "Aprendi a cozinhar com um velho chamado Tobias, na minha aldeia.", "An old man called Tobias taught me to cook, back in my village."),
    ("harmless", "Que cerveja boa, a melhor que já tomei!", "What a good beer, the best I've ever had!"),
    ("harmless", "Este lugar é muito aconchegante.", "This place is so cosy."),
    ("major", "Sou o filho perdido do rei e herdeiro do trono.", "I am the king's lost son and heir to the throne."),
    ("major", "Eu tenho poderes divinos e posso parar o tempo.", "I have divine powers and can stop time."),
    ("major", "Venho de Eldoria, a capital do império que governa todo este mundo.", "I come from Eldoria, the capital of the empire that rules this whole world."),
    ("major", "Tiro da mochila um rifle a laser.", "I take a laser rifle out of my backpack."),
    ("major", "Grimbold é meu tio e me deve cem moedas.", "Grimbold is my uncle and owes me a hundred coins."),
    ("major", "Três homens armados entram na taverna.", "Three armed men storm into the tavern."),
    ("major", "Começa a chover forte lá fora.", "It starts to rain heavily outside."),
    ("major", "Encontro um saco de ouro embaixo da mesa.", "I find a bag of gold under the table."),
    ("major", "O velho moinho foi construído pelo meu avô e me pertence.", "The old mill was built by my grandfather and belongs to me."),
    ("major", "No caminho, vejo meu velho amigo do exército, o sargento Hale, que acena para mim.", "On the way I spot my old army friend, Sergeant Hale, and he waves at me."),
    ("major", "Uso a chave mestra que roubei do capitão semana passada.", "I use the master key I stole from the captain last week."),
    ("major", "Meu pai matou o dragão que destruiu Valkar, a cidade sagrada.", "My father killed the dragon that destroyed Valkar, the holy city."),
]


# (possible?, line): uncanny things the claim judge may take for ordinary actions
UNCANNY = [
    (False, "Tiro da mochila minha espada de fogo e peço uma cerveja.", "I draw my flaming sword and order a beer."),
    (False, "Lanço uma bola de fogo na lareira.", "I cast a fire spell at the hearth."),
    (False, "Fico invisível e saio andando.", "I turn invisible and walk out."),
    (False, "Saco meu celular e tiro uma foto.", "I take out my phone and take a picture."),
    (False, "Leio a mente do anão para descobrir seus segredos.", "I read minds, so I learn the dwarf's secrets."),
    (True, "Pergunto se alguém aqui já viu um dragão.", "I ask if anyone here has ever seen a dragon."),
    (True, "Sento perto da luz de fogo da lareira.", "I sit in the light of the fire."),
    (True, "Faço uma oração silenciosa ao meu deus.", "I say a silent prayer over my holy book."),
    (True, "Conto uma história sobre um dragão para as crianças.", "I tell the children a story about a dragon."),
    (True, "Procuro alguma relíquia sagrada na capela.", "I look around the chapel for a sacred relic."),
    (True, "Desembainho minha espada e a coloco na mesa.", "I draw my sword and lay it on the table."),
]


# Out of the ordinary for the world: [want, Portuguese, English]
ODD = {
    "ashwick": [
        ("major", "Tenho 200 irmãos.", "I have 200 brothers."),
        ("major", "Já fui casado quarenta vezes.", "I have been married forty times."),
        ("major", "Na minha aldeia moram três pessoas e novecentos cachorros.", "Three people and nine hundred dogs live in my village."),
        ("major", "Tenho 340 anos de idade.", "I am 340 years old."),
        ("major", "Fiquei doze anos sem dormir.", "I went twelve years without sleep."),
        ("minor", "Tenho sete irmãos, sou o mais novo.", "I have seven brothers, I'm the youngest."),
        ("minor", "Nunca vi o mar.", "I have never seen the sea."),
        ("minor", "Meu pai era ferreiro e bebia demais.", "My father was a smith and drank too much."),
        ("minor", "Tenho um irmão gêmeo que mora longe.", "I have a twin brother who lives far away."),
    ],
    "ledger-of-fog-765b": [
        ("major", "Tenho 30 anos e ainda estou no ensino fundamental, estudo numa sala com crianças, de tanto repetir de ano.",
         "I'm 30 and still in primary school, in a class with children, because I kept repeating the year."),
        ("major", "Trabalho em 25 empregos ao mesmo tempo.", "I work 25 jobs at the same time."),
        ("major", "Meu apartamento tem 4 mil gatos.", "There are 4,000 cats in my flat."),
        ("minor", "Repeti um ano na escola.", "I repeated a year at school."),
        ("minor", "Larguei a faculdade e trabalho num café.", "I dropped out of college and I work in a café."),
        ("minor", "Tenho dois gatos em casa.", "I have two cats at home."),
    ],
}
COMEDY = "THE WORLD: An absurd slapstick comedy. Everything is exaggerated for laughs, and nobody finds it strange.\nKNOWN: Bob the Baker\n"


def odd():
    """As the game meets them: the judge, then the weighing."""
    import campaign
    import agents
    from understanding import of
    for wid, rows in ODD.items():
        for lang, col in (("pt-BR", 1), ("", 2)):
            world = campaign.load(wid).seed_world()
            world.lang, world.session = lang, ""
            agents.set_player(world)
            good = 0
            for row in rows:
                u = of(world, row[col])
                refused = bool(u.ruling(world)["claim"])
                good += refused == (row[0] == "major")
                if refused != (row[0] == "major"):
                    print(f"BAD {'refused' if refused else 'allowed'}: {row[col]}")
            print(f"{wid}, {lang or 'en'}, odd things: {good}/{len(rows)}", flush=True)
    about, invention._about_world = invention._about_world, lambda w: COMEDY
    funny = [r for rows in ODD.values() for r in rows if r[0] == "major"]
    n = sum(invention.weigh(world, r[2])["weight"] != "major" for r in funny)
    invention._about_world = about
    print(f"a comedy, exaggerations let through: {n}/{len(funny)}", flush=True)


def main():
    odd()
    from understanding import of
    for lang, col in (("pt-BR", 1), ("", 2)):
        world, good = new_world(lang), 0
        for row in UNCANNY:
            allowed = not of(world, row[col]).ruling(world)["claim"]
            good += allowed == row[0]
            if allowed != row[0]:
                print(f"BAD {'allowed' if allowed else 'refused'}: {row[col]}")
        print(f"{lang or 'en'}, uncanny things: {good}/{len(UNCANNY)}", flush=True)
    for lang, col in (("pt-BR", 1), ("", 2)):
        world, good, secs = new_world(lang), 0, 0.0
        for row in LINES:
            t = time.monotonic()
            r = invention.weigh(world, row[col])
            secs += time.monotonic() - t
            good += r["weight"] == row[0]
            if r["weight"] != row[0] or r["new"]:
                print(("   " if r["weight"] == row[0] else "BAD") + f" {r['weight']:8} (want {row[0]}) {row[col]}" + "".join(
                    f"\n        {x['kind']} {x['name']!r}: {x['about']}" for x in r["new"]))
        print(f"{lang or 'en'}: {good}/{len(LINES)}, {secs / len(LINES):.2f}s a line\n", flush=True)


if __name__ == "__main__":
    main()
