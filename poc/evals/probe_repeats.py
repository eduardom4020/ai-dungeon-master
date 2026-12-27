"""The same action told twice (repeats.py), and which names the voice says in
their own language (pronounce.languages). No model needed.

    python evals/probe_repeats.py
The voice's own part runs only where its model is installed (ADM_MODELS_DIR).
"""
import json
import sys
import tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import agents  # noqa: E402
import pronounce  # noqa: E402
import repeats  # noqa: E402

failures = checks = 0


def check(label, got, want=True):
    global failures, checks
    checks += 1
    ok = got == want
    failures += not ok
    print(("ok   " if ok else "FAIL ") + label + ("" if ok else f"\n       got:  {got!r}\n       want: {want!r}"))


G, YOU = "Grimbold Ironfist", {"você", "seu", "sua", "kael"}
print("== the DM tells an NPC's action again (the playtest's own lines)")
for did, said, want in [
    ("Grimbold Ironfist vira as costas e pega uma garrafa de cerveja para si.", "Grimbold vira as costas e pega uma garrafa de cerveja para si.", True),
    ("Grimbold Ironfist encosta os cotovelos no balcão e te observa com um sorriso de canto.", "Grimbold encosta os cotovelos no balcão e observa você com um sorriso de canto.", True),
    ("Grimbold Ironfist serve o vinho na taça de madeira e a coloca na sua mesa, depois vira as costas para limpar a garrafa.", "Grimbold vira a taça e serve o vinho quente.", True),
    ("Grimbold Ironfist limpa a xícara com o pano e encara você com um sorriso de canto.", "Grimbold para de limpar a xícara e encara você com um sorriso que não chega aos olhos.", True),
    ("Grimbold Ironfist aponta para a escada de carvalho que leva aos quartos no andar de cima.", "Kael sobe a escada de carvalho que leva ao andar de cima.", False),
    ("Grimbold Ironfist vira as costas e pega uma garrafa de cerveja para si.", "O anão bebe um gole rápido, sem olhar para você.", False),
    ("Grimbold wipes the bar with a rag.", "Grimbold wipes the bar with his rag once more.", False),  # too short to be sure
    ("Grimbold slides the mug across the counter and turns to the barrels.", "He slides the mug across the counter, then turns to the barrels.", True),
    ("Grimbold slides the mug across the counter and turns to the barrels.", "You take the mug from the counter and turn to the barrels.", False),
]:
    check(said[:70], repeats.retells(said, did, G, YOU | {"you"}), want)
print("== an NPC copies their own earlier action")
old = ["Grimbold Ironfist limpa a xícara com o pano e encara você com um sorriso de canto."]
check("word for word", repeats.told_before(old[0], old, G))
check("a new one", repeats.told_before("Grimbold limpa o balcão e olha para a porta da rua.", old, G), False)
check("a short beat may come back", repeats.told_before("His voice cracks.", ["His voice cracks."], G), False)
line = '"Vinho barato não serve, Kael." Grimbold vira as costas.'
check("what is said, what is done", (repeats.speech(line), repeats.deeds(line)), ('"Vinho barato não serve, Kael."', "Grimbold vira as costas."))

check("the player's words said back", repeats.same_words('"Sabe o que eu acho? Que você fala muito e não diz nada."', "Sabe o que eu acho? Que você fala muito e não diz nada."))
check("an answer to them", repeats.same_words('"Falo o que preciso, e você paga a conta."', "Você fala muito e não diz nada."), False)
check("a deed inside the quotes", repeats.deed_out_of_quotes('"Basta de conversinha, Kael. Borla limpa o suor da testa."', "Borla"),
      '"Basta de conversinha, Kael." Borla limpa o suor da testa.')
check("speech about oneself stays", repeats.deed_out_of_quotes('"Enough. Borla, they call me."', "Borla"), '"Enough. Borla, they call me."')

check("... when the quotes never close", repeats.deed_out_of_quotes('"Ha! Cansaço não é feio. Borla passa um pano no nariz.', "Borla").strip(),
      '"Ha! Cansaço não é feio." Borla passa um pano no nariz.')
check("a deed alone in quotes", repeats.deed_out_of_quotes('"Grimbold Ironfist sorri, limpando a taça." "Boa noite, Kael."', G),
      'Grimbold Ironfist sorri, limpando a taça. "Boa noite, Kael."')
check("the deed first", repeats.deed_out_of_quotes('"Grimbold Ironfist joga o pano no balcão. Se eu cuspi, você teria visto."', G),
      'Grimbold Ironfist joga o pano no balcão. "Se eu cuspi, você teria visto."')
agents.LANG = __import__("language").pack("pt-BR")
f = agents.NarrationFilter(speaker="Borla")
f.feed("Bom dia, Kael. A fumaça está teimosa hoje. Você veio só para ver? Borla esfrega o rosto. ")
check("speech without quotes gets them", f.finish(), '"Bom dia, Kael." "A fumaça está teimosa hoje." "Você veio só para ver?" Borla esfrega o rosto.')
agents.LANG = None

print("== in the narration filter")
f = agents.NarrationFilter(reject=lambda s: repeats.retells(s, "Grimbold vira as costas e pega uma garrafa de cerveja.", G, YOU), fallback=None)
f.feed("Grimbold vira as costas e pega uma garrafa de cerveja. O bar volta ao som normal. ")
check("only the repeat is dropped", f.finish(), "O bar volta ao som normal.")
f = agents.NarrationFilter(reject=lambda s: True, fallback=None)
f.feed("Grimbold vira as costas e pega uma garrafa de cerveja. ")
check("nothing new to tell: no filler", f.finish(), "")

print("== a quote that is dropped takes its tag along; an account of how a name is known")
agents.LANG = __import__("language").pack("pt-BR")
f = agents.NarrationFilter(drop_speech=True)
f.feed('Grimbold cruza os braços. "Ouvi na cidade." você diz. O anão solta uma risada seca. ')
check("the playtest's lone 'você diz.'", f.finish(), "Grimbold cruza os braços. O anão solta uma risada seca.")
f = agents.NarrationFilter(drop_speech=True)
f.feed("O anão cruza os braços. Ele responde. ")
check("no quote was dropped: it stays", f.finish(), "O anão cruza os braços. Ele responde.")
DWARF = __import__("world_state").NPC(name=G, persona="", aliases=["anão", "estalajadeiro"])
own = "Você diz que um aldeão lhe contou sobre a taverna e o dono quando pediu orientações na cidade."
first = (agents._explains, agents.say(agents.HOW_KNOWN[0]), agents._told_by_themself(DWARF))
f = agents.NarrationFilter(first=first)
f.feed(own + " O anão relaxa os ombros. ")
check("the model explains: its own words", f.finish(), own + " O anão relaxa os ombros.")
f = agents.NarrationFilter(first=first)
f.feed("O anão relaxa os ombros. ")
check("it doesn't: an account comes first", f.finish(), "Você diz que um aldeão mencionou o nome quando você pediu orientações na cidade. O anão relaxa os ombros.")
f = agents.NarrationFilter(first=first)
f.feed("Você diz que o anão lhe contou seu nome quando pediu ajuda. Grimbold franze a testa. ")
check("the one who asks can't be the source", f.finish(), "Você diz que um aldeão mencionou o nome quando você pediu orientações na cidade. Grimbold franze a testa.")
check("... whatever the verb", agents._told_by_themself(DWARF)("Você diz que o anão lhe passou o nome na entrada da cidade."))
check("... but the name may be his", agents._told_by_themself(DWARF)("Você diz que o nome do anão foi dado por um viajante."), False)
W = __import__("world_state").WorldState(scene_summary="x")
W.move_to("Taverna")
DWARF.location = "Taverna"
W.add_npc(DWARF)
W.add_turn("Olá", f'{G}: "Como você sabe meu nome?" O anão espera.\nEle cruza os braços.')
check("the player answers the question", agents.answers_how(W, "Foi um aldeão que me falou de você."))
check("  anything else is judged as always", agents.answers_how(W, "Três homens entram pela porta."), False)
W.add_turn("Oi", f'{G}: "Sente-se." O anão aponta a mesa.\nA lareira estala.')
check("  nothing was asked", agents.answers_how(W, "Um aldeão me falou do tesouro."), False)
agents.LANG = None

print("== which language a name is from")


class World:
    lang = "pt-BR"

    def __init__(self, names):
        self.names, self.graph = names, self

    def nodes(self, t):
        return range(len(self.names)) if t == "Character" else []

    def node(self, i):
        return {"name": self.names[i]}


asked = []


def model(system, user, **k):
    asked.append(user)
    says = {"Ironfist": "English", "Kael": "English", "Jacques": "French", "Serra": "English", "Blackpine": "German"}
    return json.dumps({r.split(". ")[0]: says.get(r.split(". ")[1].split(" (")[0], "Portuguese") for r in user.split("\n")})


with tempfile.TemporaryDirectory() as d:
    names = Path(d) / "lang" / "pt-BR"
    names.mkdir(parents=True)
    (names / "names.json").write_text(json.dumps({"x": {"en": "Blackpine Ridge", "to": "Serra Blackpine"}}), encoding="utf-8")
    w = World(["Ironfist", "Kael", "Jacques", "Serra Blackpine"])
    got = pronounce.languages(Path(d), w, ask=model)
    try:
        import misaki  # noqa: F401
        pine, kael = "en", ""  # black + pine; nothing English in Kael: whatever the model said
    except ImportError:
        pine, kael = "de", "en"
    check("the model's answers, and code's", got, {"Ironfist": "en", "Kael": kael, "Jacques": "fr", "Serra": "pt", "Blackpine": pine})
    pronounce.languages(Path(d), w, ask=model)
    check("asked once", len(asked), 1)
    w.names.append("Vexin")
    pronounce.languages(Path(d), w, ask=model)
    check("... then only for a new name", asked[1:], ['1. Vexin (in "Vexin")'])
    f = names / pronounce.LANGUAGES_FILE
    f.write_text("{", encoding="utf-8")
    check("a broken file, no model: no names", pronounce.languages(Path(d), w, ask=lambda *a, **k: "no"), {"Serra": "pt"})

print("== the voice")
try:
    import numpy as np
    import voice_multi
    v = voice_multi.MultiVoice("pt")
except (FileNotFoundError, ImportError) as e:
    print(f"   (not here: {e})")
else:
    ttl, _ = v._style("M1")

    def changed(text):
        """The letters whose sounds are another language's."""
        t = v._tagged(text, "pt")
        emb = v._encode(t, ttl)
        new = v._own_sounds(emb, t, "M1", ttl)
        return "".join(c if x else " " for c, x in zip(t, np.abs(new - emb).max(axis=(0, 1)) > 0)).split()

    check("one letter, one id", len(v._tagged("Olá, você!", "pt")), v._ids(v._tagged("Olá, você!", "pt")).shape[1])
    check("no names set: untouched", changed("Grimbold Ironfist limpa o balcão."), [])
    v.set_lexicon({"Ironfist": "en", "Grimbold": "en", "Jacques": "fr", "Kael": "", "Serra": "pt", "Stone": "en"})
    check("a name, in one piece", changed("Você olha: Grimbold Ironfist limpa o balcão."), ["Grimbold", "Ironfist"])
    check("two languages side by side", changed("Jacques Ironfist acena."), ["Jacques", "Ironfist"])
    check("the story's own and invented ones stay", changed("Kael sobe a Serra."), [])
    check("whole words only, as written", changed("Stonehenge, stone."), [])
    check("speech comes out", v.speak_text("Grimbold Ironfist acena.", "M1").size > 12000)
    v.set_lexicon({})
    check("another world: forgotten", changed("Grimbold Ironfist acena."), [])

print(f"\n{'ALL OK' if not failures else str(failures) + ' FAILED'} ({checks} checks)")
sys.exit(bool(failures))
