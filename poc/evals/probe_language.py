"""Playing in another language (language.py, wiki_translate.py) and its
service side, with a scripted translator instead of the model: no model is
needed.

    python poc/evals/probe_language.py

The fake translator marks what it is given ("¤pt¤ the text") and leaves the
names to the code, so what is tested is everything around the model: what
never reaches it, names, links, order, fallbacks, what is kept, and that the
engine and the saved game stay in English.
"""
import json
import os
import re
import sys
import tempfile
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TMP = Path(tempfile.mkdtemp(prefix="adm-language-"))
os.environ["ADM_DATA_DIR"] = str(TMP / "data")
os.environ["ADM_STYLIST"] = "0"
sys.path.insert(0, str(REPO / "poc"))
sys.stdout.reconfigure(encoding="utf-8")

import campaign  # noqa: E402
import language  # noqa: E402
import service  # noqa: E402
import wiki_translate  # noqa: E402
from world_state import WorldState  # noqa: E402

failures = checks = 0


def check(label, got, want=True):
    global failures, checks
    checks += 1
    ok = got == want
    failures += not ok
    print(("ok   " if ok else "FAIL ") + label + ("" if ok else f"\n       got:  {got!r}\n       want: {want!r}"))


NAMES = {"mill": "moinho", "Border War": "Guerra da Fronteira", "Red Griffin tavern": "Taberna do Grifo Vermelho", "Red Griffin": "Grifo Vermelho", "old mill": "velho moinho",
         "man in the black coat": "homem do casaco preto", "Frostmonth": "Mês da Geada", "Year 200": "Ano 200",
         "Captain Mira Hale": "Capitã Mira Hale", "main street": "rua principal"}
COINED = {"Ashwick", "Duskborn", "Blackpine"}
BACK = {v: k for k, v in NAMES.items()}
asked = []
mode = {"bad": set(), "in": {}, "drop_link": 0}


def fake(system, user, max_tokens=0, temperature=0.0, json_format=False):
    """Stands in for language.translate_call."""
    if system == language.OWN_SYSTEM:
        return json.dumps({n: "name" if w in COINED else "word" for n, w in re.findall(r"(?m)^(\d+)\. (\S+)", user)})
    asked.append((system, user))
    if "You translate names from" in system:
        return json.dumps({n: BACK.get(t, t) for n, t in re.findall(r"(?m)^(\d+)\. (.*)$", user)})
    if system.startswith("You translate the names"):
        rows = re.findall(r"(?m)^(\d+)\. (.*?)(?: \[.*\])?$", user)
        return json.dumps({n: "a " + NAMES[t] if t in NAMES else t for n, t in rows})
    if system.startswith("You translate a player"):
        return mode["in"].get(user.split("MESSAGE:\n")[1], "")
    if system.startswith("You translate a page"):
        text = user.split("TEXT:\n")[1]
        if mode["drop_link"]:
            mode["drop_link"] -= 1
            text = re.sub(r"\[([^\]]*)\]\(L1\)", r"\1", text)
        return "¤pt¤ " + text.replace("the ", "o ").replace(" and ", " e ").replace(" is ", " é ")
    out = []
    for n, t in re.findall(r"(?m)^(\d+)\| (.*)$", user.split("TRANSLATE:\n")[1]):
        if t in mode["bad"]:
            continue
        t = re.sub(r"^The ", "O ", t).replace(" and ", " e ").replace("You ", "Você ")
        q = '"' if t.startswith('"') else ""
        out.append(f"{n}| {q}¤pt¤ {t.lstrip(chr(34))}")
    return "\n".join(out)


p = language.pack("pt-BR")
print("== packs")
check("codes", language.codes()[:1] == ["en"] and "pt-BR" in language.codes())
check("English has no pack", language.pack("en"), None)
check("an unknown language has none", language.pack("../../etc"), None)
check("any case", language.pack("pt-br").code, "pt-BR")
for rx, tpl in p.patterns:
    need, have = {int(x) for x in re.findall(r"\{(\d)", tpl)}, rx.groups
    if max(need or {0}) > have:
        check(f"pattern {rx.pattern}", False)

print("== without the model")
tr = language.Translator(p, path=TMP / "language.json", ask=fake)
tr.learn_names([("Ashwick -- the Red Griffin tavern", "a place", ""), ("the old mill", "a place", ""),
                ("the man in the black coat", "how people call a character", "he"), ("Frostmonth", "a month", ""),
                ("Year 200", "a year", ""), ("Captain Mira Hale", "a person's name", "she"), ("Mira Winter", "a person's name", "she")])
check("the article is dropped", tr.names["old mill"]["to"], "velho moinho")
check("a label, with its town", tr.name("Ashwick -- the Red Griffin tavern"), "Ashwick -- Taberna do Grifo Vermelho")
check("a clock", tr.known("Year 200, 14th of Frostmonth, late night"), "Ano 200, 14 de Mês da Geada, madrugada")
check("last seen", tr.known("Last seen at the old mill, Year 200, 2nd of Frostmonth, dawn."),
      "Último lugar onde foi visto: Velho moinho (Ano 200, 2 de Mês da Geada, amanhecer).")
check("two names", tr.known("Kael and Captain Mira Hale arrived."), "Na chegada: Kael e Capitã Mira Hale.")
check("the yes question", tr.known("(Type yes to go ahead, or write what Kael does instead.)")[:14], '(Digite "sim" ')
n = len(asked)
check("a scripted line needs no call", tr.text("Fair point. Let's move the story on."), "Tem razão. Vamos em frente com a história.")
check("...", len(asked), n)

print("== the player's line")
for said, want in (("sim", "yes"), ("Sim, pode ser!", "yes"), ("não", "no"), ("deixa pra lá", "no")):
    check(said, tr.to_engine(said), want)
check("no call for yes and no", len(asked), n)
check("dash speech", language.dash_to_quotes("— Quanto custa? — pergunto."), '"Quanto custa?" pergunto.')
check("a dash inside stays", language.dash_to_quotes("Entro — devagar."), "Entro — devagar.")
mode["in"]["Vou ao velho moinho."] = "I go to the velho moinho."
check("a name left untranslated", tr.to_engine("Vou ao velho moinho."), "I go to the old mill.")
check("the prompt lists the name", "velho moinho = old mill" in asked[-1][1])
mode["in"]["quem é ela?"] = "Who is she?"
check("/dm stays", tr.to_engine("/dm quem é ela?"), "/dm Who is she?")
check("a failed translation keeps the line", tr.to_engine("Abro a porta."), "Abro a porta.")
check("the player's own words come back", tr.known("I go to the old mill."), "Vou ao velho moinho.")

print("== the engine's lines")
two = [("The man in the black coat waits.", "DM"), ("You nod and sit.", "DM")]
n = len(asked)
tr.prime(two)
check("two sentences, one call", len(asked), n + 1)
check("a name forced in code", tr.known(two[0][0]), "¤pt¤ O homem do casaco preto waits.")
tr.prime(two)
check("kept: no second call", len(asked), n + 1)
mode["bad"].add("The wind is up and the door is open.")
check("a bad reply: English", tr.text("The wind is up and the door is open."), "The wind is up and the door is open.")
check("asked twice, never again", (len(asked), tr.text("The wind is up and the door is open.") and len(asked)), (n + 3, n + 3))
check("speech must stay speech", language.acceptable('"Two silver a night," he says.', "Duas pratas por noite, diz ele."), False)
en, pt = "You see the old mill and the Red Griffin.", "Você vê o Grifo Vermelho e o velho moinho."
tr.add_name("the Red Griffin", "Grifo Vermelho")
lk = tr.links(en, pt, [{"start": 12, "end": 20, "entry": "P1"}, {"start": 29, "end": 40, "entry": "P2"}])
check("links follow the names", [(pt[x["start"]:x["end"]], x["entry"]) for x in lk], [("Grifo Vermelho", "P2"), ("velho moinho", "P1")])
check("a link not found is dropped", tr.links(en, "Você olha.", [{"start": 12, "end": 20, "entry": "P1"}]), [])
s = tr.localize({"type": "suggestions", "actions": [{"label": "Follow the man", "text": "I follow the man."}]})["actions"][0]
n = len(asked)
check("a clicked suggestion is its English", tr.to_engine(s["text"]), "I follow the man.")
check("... with no call", len(asked), n)
tr.add_name("the inn", "estalagem")
check("an everyday word isn't forced on a sentence", [e["en"] for e in tr.names_in("You sleep at the inn by the old mill.")], ["old mill"])
tr.save()
again = language.Translator(p, path=TMP / "language.json", ask=fake)
check("kept with the session", again.known(two[1][0]), tr.known(two[1][0]))

print("== names: the check")
bad = {"n": 0}


def eagle(system, user, **k):
    if system == language.OWN_SYSTEM:
        return "{}"
    if "You translate names from" in system:
        return json.dumps({"1": "red eagle" if "Águia" in user else "red griffin"})
    bad["n"] += 1
    return json.dumps({"1": "Águia Vermelha" if bad["n"] == 1 else "Grifo Vermelho"})


t2 = language.Translator(p, ask=eagle)
check("a wrong animal is asked again", t2.learn_names([("the Red Griffin", "a tavern", "")], check=True), {"the Red Griffin": "Grifo Vermelho"})
check("... and not marked", "check" in t2.names["red griffin"], False)
t2 = language.Translator(p, ask=lambda s, u, **k: json.dumps({"1": "red eagle" if "from" in s[:30] else "Águia Vermelha"}))
t2.learn_names([("the Red Griffin", "a tavern", "")], check=True)
check("still wrong: marked for the Creator", t2.names["red griffin"].get("check"), "red eagle")
t2 = language.Translator(p, ask=lambda s, u, **k: json.dumps({"1": "Mira Inverno"}))
check("a person's own name never changes", t2.learn_names([("Mira Winter", "a person's name", "she")]), {"Mira Winter": "Mira Winter"})

print("== what is never translated")
for name, want in [("Captain Mira Hale", ["Mira", "Hale"]), ("Joel the Innkeeper", ["Joel"]), ("Captain John", ["John"]),
                   ("Mira Van Hale", ["Mira", "Van", "Hale"]), ("Dr. Elara Solis", ["Elara", "Solis"]),
                   ("Grimbold Ironfist", ["Grimbold", "Ironfist"]), ("Old Harlow", ["Harlow"]), ("Iris Vale", ["Iris", "Vale"])]:
    check(name, language.person_words(name), want)


def novelist(system, user, **k):
    """A model that translates everything it can, names too."""
    if system == language.OWN_SYSTEM:
        return fake(system, user)
    out = {"Captain John": "Capitão João", "Joel the Innkeeper": "Joel Estalajadeiro", "Blackpine Ridge": "Serra Blackpine",
           "Mt. Doom": "Monte da Perdição", "Ashwick square": "Praça Cinzenta", "John's farm": "Fazenda de John",
           "stone bridge": "ponte de pedra"}
    return json.dumps({n: out.get(t, "INVENTED") for n, t in re.findall(r"(?m)^(\d+)\. (.*?)(?: \[.*\])?$", user)})


t2 = language.Translator(p, ask=novelist)
check("names, titles, places", t2.learn_names([
    ("Captain John", "a person's name", "he"), ("Joel the Innkeeper", "a person's name", "he"), ("Captain Stone", "a person's name", "he"),
    ("Ashwick", "a place", ""), ("Blackpine Ridge", "a place", ""), ("Mt. Doom", "a place", ""), ("Ashwick square", "a place", ""),
    ("John's farm", "a place", ""), ("the stone bridge", "a place", ""), ("john", "how people call a character", "he")]),
    {"Captain John": "Captain John", "Joel the Innkeeper": "Joel Estalajadeiro", "Captain Stone": "Captain Stone",
     "Ashwick": "Ashwick", "Blackpine Ridge": "Serra Blackpine", "Mt. Doom": "Monte da Perdição", "Ashwick square": "Ashwick square",
     "John's farm": "Fazenda de John", "the stone bridge": "ponte de pedra", "john": "john"})
check("a trade agrees with the person", language.Translator(p, ask=fake).learn_names([
    ("the blacksmith", "how people call a character", "she"), ("the innkeeper", "how people call a character", "he")]),
    {"the blacksmith": "ferreira", "the innkeeper": "estalajadeiro"})
t2._label("Captain John", person=True), t2._label("Vexin", person=True), t2._label("Sergeant Hale", person=True)
check("someone met in play: only a title is asked for", t2.want_names, {"Sergeant Hale": "a person's name"})

t2 = language.Translator(p, ask=lambda s, u, **k: fake(s, u) if s == language.OWN_SYSTEM else json.dumps({n: {"ashwick town": "Aldeia Cinzenta", "Ashwick square": "praça de Ashwick"}[t] for n, t in re.findall(r"(?m)^(\d+)\. (.*?)(?: \[.*\])?$", u)}))
check("a town's own name stays inside longer names", t2.learn_names([("Ashwick", "a town", ""), ("ashwick town", "a town", ""),
      ("Ashwick square", "a place", "")]), {"Ashwick": "Ashwick", "ashwick town": "ashwick town", "Ashwick square": "praça de Ashwick"})

t2 = language.Translator(p, ask=lambda s, u, **k: "1| Borgar Ferrobrasa ergue a caneca.")
t2.know_people(["Borgar Ironvein", "Captain Rook", "the stranger"])
check("someone met in play keeps their surname", t2.text("Borgar Ironvein raises his mug."), "Borgar Ironvein ergue a caneca.")
check("... a title or a description isn't fixed in English", sorted(t2.names), ["borgar ironvein"])
check("a link marker written twice", wiki_translate.restore_links("a [Guarda](L1) [L1].", wiki_translate.number_links("[W](w.md)")[1], {}),
      ("a [Guarda](w.md).", 0))

check("no title, list of links or web address of its own", wiki_translate.drop_extras(
    "Os Nascidos\n\nVexin manda no [moinho](L1) e na [loja](https://x.y/z).\n\nL1: [Vexin](https://x.y/v)", "Vexin runs the [mill](L1) and a shop."),
    "Vexin manda no [moinho](L1) e na loja.")
check("a first paragraph stays", wiki_translate.drop_extras("Curto\n\nLongo.", "Short\n\nLong."), "Curto\n\nLongo.")

print("== the build step (Ashwick)")
mode["drop_link"] = 1
r = wiki_translate.translate_world("ashwick", "pt-BR", log=lambda *_: None, ask=fake)
wiki, out = campaign.world_dir("ashwick") / "wiki", wiki_translate.lang_dir("ashwick", "pt-BR")
check("every page", sorted(f.name for f in (out / "wiki").glob("*.md")), sorted(f.name for f in wiki.glob("*.md")))
check("a lost link was asked for again", r["lost_links"], [])
check("nothing left in English", r["kept_in_english"], [])
a, b = campaign.Campaign("ashwick"), campaign.Campaign("ashwick", wiki_dir=out / "wiki")
check("the same links on every page", {s: p_.links for s, p_ in a.pages.items()}, {s: p_.links for s, p_ in b.pages.items()})
check("the same headers", [(p_.type, p_.at, p_.secret_known_by) for p_ in a.pages.values()],
      [(p_.type, p_.at, p_.secret_known_by) for p_ in b.pages.values()])
check("no link target was translated", all((out / "wiki" / t).exists() for f in (out / "wiki").glob("*.md")
      for t in re.findall(r"\]\(([^)]+)\)", f.read_text(encoding="utf-8"))))
check("the title is translated", b.pages["red-griffin-tavern"].name.endswith("Taberna do Grifo Vermelho"))
strings = (out / "strings.json").read_text(encoding="utf-8")
check("no Secrets among the panels' texts", "red heron" in strings.lower(), False)
r = wiki_translate.translate_world("ashwick", "pt-BR", log=lambda *_: None, ask=fake)
check("a second run translates nothing", (r["translated"], r["new_names"]), (0, 0))
names = json.loads((out / "names.json").read_text(encoding="utf-8"))
names["old mill"]["to"] = "moinho antigo"
(out / "names.json").write_text(json.dumps(names, ensure_ascii=False), encoding="utf-8")
r = wiki_translate.translate_world("ashwick", "pt-BR", log=lambda *_: None, ask=fake)
check("an edited name: only its pages", 0 < r["translated"] < 40)
check("... and it is kept", json.loads((out / "names.json").read_text(encoding="utf-8"))["old mill"]["to"], "moinho antigo")
stop = threading.Event()
stop.set()
try:
    wiki_translate.translate_world("ashwick", "pt-BR", log=lambda *_: None, ask=fake, cancel=stop)
    check("it can be stopped (nothing was left to do)", True)
except wiki_translate.Cancelled:
    check("it can be stopped", True)
check("links in wiki format", wiki_translate.restore_links(*wiki_translate.number_links("See [[Old Mill|the mill]]."), {"old-mill": "old-mill.md"}),
      ("See [the mill](old-mill.md).", 0))

lost, lks = wiki_translate.number_links("[Borla](borla.md) owes [the old mill](old-mill.md).")
check("a dropped link goes back on its words", wiki_translate.restore_links(wiki_translate.relink(
      "[Borla](L1) deve ao velho moinho.", lks, lambda t: "velho moinho"), lks, {})[0], "[Borla](borla.md) deve ao [velho moinho](old-mill.md).")
check("no preamble", wiki_translate.clean_reply("Aqui está a tradução:\n\n---\n\nChove.\n\n---", "It rains."), "Chove.")

print("== the service")
language.translate_call = fake


class Conn:
    def __init__(self):
        self.sent = []

    def send(self, raw):
        if isinstance(raw, str):
            self.sent.append(json.loads(raw))

    def of(self, kind):
        return [m for m in self.sent if m["type"] == kind]


def settle(game, conn, kind, n=1, seconds=10):
    t = time.time()
    while len(conn.of(kind)) < n and time.time() - t < seconds:
        time.sleep(0.05)


import orchestrator  # noqa: E402

OPENING = ["Snow falls on Ashwick.", "The man in the black coat waits by the fire.", "You sit down and listen."]
orchestrator.open_session = lambda world, stream_cb=None: [stream_cb(x + " ") for x in OPENING] and _opened(world)


def _opened(world):
    world.recent_history.append(("(the session begins)", " ".join(OPENING)))
    world.log("Kael met Grimbold Ironfist, who polished mugs near him.")
    return " ".join(OPENING)


got = {}


def run_turn(world, text, stream_cb=None, on_note=None, on_npc_sentence=None, **k):
    got["line"] = text
    if on_note:
        on_note("Alright. What does Kael do instead?")
    on_npc_sentence("Grimbold Ironfist", '"Two silver a night."')
    stream_cb("Grimbold nods. ")
    world.recent_history.append((text, 'Grimbold Ironfist: "Two silver a night."\nGrimbold nods.'))
    return "Grimbold nods.", {"outcome": "success"}


orchestrator.run_turn = run_turn
conn = Conn()
game = service.Game(conn, voice_enabled=False)
game.settings.update(language="pt-BR", suggestions=False)
world, ref = campaign.start_session("ashwick")
game.set_language(world, ref)
check("no speech in a language it can't speak", game.speech.muted)
game.send(service.setup_card(world))
game.open(world, ref)
settle(game, conn, "turn_done")
kinds = [m["type"] for m in conn.sent]
check("order", [k for k in kinds if k != "knowledge"][:7], ["setup", "opened", "turn_start", "sentence", "sentence", "sentence", "turn_done"])
sent = conn.of("sentence")
check("translated", all("¤pt¤" in m["text"] for m in sent))
check("the name in the text", "homem do casaco preto" in sent[1]["text"])
link = sent[1]["links"]
check("its link is on it", [sent[1]["text"][x["start"]:x["end"]] for x in link], ["homem do casaco preto"])
check("the setup card's clock", "anoitecer" in conn.of("setup")[0]["clock"])
settle(game, conn, "knowledge", 1 + len(conn.of("knowledge")))
k = conn.of("knowledge")[-1]
check("... and hidden until then", conn.of("knowledge")[0]["timeline"], [])
check("the timeline is translated once the player reads", k["timeline"] and all(
    language.looks_english(t["text"]) is False for t in k["timeline"]))
mode["in"]["Pergunto o preço."] = "I ask the price."
game.play("Pergunto o preço.")
settle(game, conn, "turn_done", 2)
check("the engine got English", got["line"], "I ask the price.")
check("the note", conn.of("note")[-1]["text"], "Tudo bem. O que Kael faz, então?")
saved = campaign.session_path(ref).read_text(encoding="utf-8")
check("the saved game is English", "¤pt¤" in saved or "Pergunto" in saved, False)
game.close_language()

conn = Conn()
game = service.Game(conn, voice_enabled=False)
game.settings.update(language="pt-BR", suggestions=False)
world = WorldState.load(campaign.session_path(ref))
n = len(asked)
game.set_language(world, ref)
game.open(world, ref)
settle(game, conn, "opened")
hist = conn.of("opened")[0]["history"]
check("resumed: the player's own words", [h["text"] for h in hist if h["role"] == "player"], ["Pergunto o preço."])
check("resumed: the same translation", hist[0]["sentences"][0]["text"], sent[0]["text"])
check("resumed without a call", len(asked), n)
game.close_language()

conn = Conn()
game = service.Game(conn, voice_enabled=False)
game.settings.update(language="en", suggestions=False)
game.set_language(world, ref)
game.open(world, ref)
check("English: nothing changes", (game.tr, "¤pt¤" in json.dumps(conn.sent, ensure_ascii=False), game.speech.muted), (None, False, False))

print(f"\n{'ALL OK' if not failures else str(failures) + ' FAILED'} ({checks} checks)")
sys.exit(bool(failures))
