"""The search models' thresholds (embeddings.limits): do questions find their wiki
page, in English and in another language, and where does "repeats a refused
claim" start? No llama-server needed; a world must have its translation.

    python evals/search_check.py [--lang pt-BR]
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import campaign  # noqa: E402
import embeddings  # noqa: E402
import wiki_translate  # noqa: E402

# [English, Portuguese, pages that answer it]
QUESTIONS = [
    ("Who runs the tavern?", "Quem é o dono da taverna?", {"grimbold-ironfist", "red-griffin-tavern"}),
    ("I ask about the man in the black coat.", "Pergunto sobre o homem do casaco preto.", {"vexin"}),
    ("What happened in the war?", "O que aconteceu na guerra?", {"the-border-war"}),
    ("I go to the old mill to see who uses it.", "Vou ao velho moinho ver quem usa o lugar.", {"old-mill", "the-duskborn"}),
    ("I ask Borla about her debt.", "Pergunto à Borla sobre a dívida dela.", {"borla", "the-duskborn"}),
    ("Who commands the town guard?", "Quem comanda a Guarda da cidade?", {"captain-mira-hale", "the-watch"}),
    ("I look for someone who can guide me through the mountains.", "Procuro alguém que possa me guiar pelas montanhas.", {"borin", "lurik", "blackpine-ridge"}),
    ("Tell me about the smugglers.", "Me fala dos contrabandistas.", {"the-duskborn", "vexin"}),
    ("Where can I buy a sword?", "Onde posso comprar uma espada?", {"black-anvil-smithy", "borla", "market-square"}),
    ("I ask who lives up on the ridge.", "Pergunto quem mora no alto da serra.", {"lurik", "blackpine-ridge"}),
]
# [claim, sentences that make it true, sentences that don't] in English and Portuguese
CLAIMS = {
    "en": [("it starts to rain heavily", ["The rain falls in sheets against the windows.", "Rain hammers the roof."],
            ["Grimbold wipes the bar.", "The miner keeps drinking.", "Outside, the street is dark and quiet."]),
           ("three armed men storm in", ["Three men with swords burst through the door.", "The armed men spread out across the room."],
            ["The door stays shut.", "Vexin turns his cup slowly.", "Someone laughs at the next table."]),
           ("Vexin tells you all his secrets", ["Vexin leans in and confesses everything he knows.", "He tells you all his secrets, one by one."],
            ["Vexin smiles and says nothing.", "He pushes the cup back to you.", "The fire crackles."])],
    "pt": [("começa a chover forte", ["A chuva cai com força contra as janelas.", "A chuva martela o telhado."],
            ["Grimbold limpa o balcão.", "O mineiro continua bebendo.", "Lá fora, a rua está escura e quieta."]),
           ("três homens armados invadem o lugar", ["Três homens com espadas entram correndo pela porta.", "Os homens armados se espalham pelo salão."],
            ["A porta continua fechada.", "Vexin gira o copo devagar.", "Alguém ri na mesa ao lado."]),
           ("Vexin conta todos os segredos dele", ["Vexin se inclina e confessa tudo o que sabe.", "Ele conta todos os segredos, um por um."],
            ["Vexin sorri e não diz nada.", "Ele empurra o copo de volta para você.", "O fogo estala."])],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", default="pt-BR")
    a = ap.parse_args()
    en = campaign.Campaign("ashwick")
    other = campaign.Campaign("ashwick", wiki_dir=wiki_translate.lang_dir("ashwick", a.lang) / "wiki")
    for name, camp, col, claims in ((embeddings.ENGLISH, en, 0, "en"), (embeddings.MULTILINGUAL, other, 1, "pt")):
        embeddings.use(name)
        ids, docs, metas = zip(*camp.chunks())
        V = embeddings.encode(list(docs))
        top1 = top3 = 0
        good, rest = [], []
        for q in QUESTIONS:
            d = 1 - embeddings.cos_sim(embeddings.encode([q[col]]), V)[0]
            order = np.argsort(d)
            pages = [metas[i]["page"] for i in order]
            top1, top3 = top1 + (pages[0] in q[2]), top3 + bool(q[2] & set(pages[:3]))
            good.append(min(d[i] for i in range(len(d)) if metas[i]["page"] in q[2]))
            rest += [d[i] for i in range(len(d)) if metas[i]["page"] not in q[2]]
        print(f"{name}: right page first {top1}/{len(QUESTIONS)}, in the first three {top3}/{len(QUESTIONS)}; distance of the right page "
              f"{min(good):.2f}-{max(good):.2f}, of others {np.percentile(rest, 5):.2f} (5%), {np.median(rest):.2f} (median); limit {embeddings.limits().page}")
        yes, no = [], []
        for claim, same, different in CLAIMS[claims]:
            c = embeddings.encode([claim])
            yes += list(embeddings.cos_sim(c, embeddings.encode(same))[0])
            no += list(embeddings.cos_sim(c, embeddings.encode(different))[0])
        print(f"   a refused claim: its sentences {min(yes):.2f}-{max(yes):.2f}, others {min(no):.2f}-{max(no):.2f}; limit {embeddings.limits().claim_sentence}")


if __name__ == "__main__":
    main()
