"""The languages (language.py, wiki_translate.py) and a game played in one, with
a stand-in for the model: no llama-server needed.

    python poc/evals/probe_language.py

Tested here is everything around the model: a world's one-time translation
(names, links, secrets, canon), the code's own lines, what each answer of the
reader does to the game, and that English is left exactly alone. How well the
model reads and writes: reader_bench.py, native_play.py.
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
import agents  # noqa: E402
import judge  # noqa: E402
import reader  # noqa: E402
import service  # noqa: E402
import understanding  # noqa: E402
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
    if system.startswith("A game plays a sound"):
        return "{}"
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

print("== the code's own lines")
say = p.say
check("a clock", say("Year 200, 14th of Frostmonth, late night"), "Year 200, 14 de Frostmonth, madrugada")
check("last seen", say("Last seen at Velho moinho, Ano 200, 2nd of Mês da Geada, dawn."),
      "Último lugar onde foi visto: Velho moinho (Ano 200, 2 de Mês da Geada, amanhecer).")
check("two names", say("Kael and Capitã Mira Hale arrived."), "Na chegada: Kael e Capitã Mira Hale.")
check("what the player typed stays as typed", say('Kael (in the player\'s words): "Vou ao moinho."'), 'Kael: "Vou ao moinho."')
check("a refusal", say("Não está chovendo. Only the DM decides what happens in the world. Only this counts: Entro."),
      "Não está chovendo. Só o Mestre decide o que acontece no mundo. Fica valendo só isto: Entro.")
check("... with nothing left", say("Não está chovendo. Only the DM decides what happens in the world. What does Kael do? Write it again without that part."),
      "Não está chovendo. Só o Mestre decide o que acontece no mundo. O que Kael faz? Escreva de novo sem essa parte.")
check("a story line is never touched", say("Grimbold limpa o balcão."), "Grimbold limpa o balcão.")
for line in ("sim", "Sim, pode ser!", "beleza"):
    check(line, p.yes_or_no(line), "yes")
check("deixa pra lá", p.yes_or_no("deixa pra lá"), "no")
check("a longer answer is a move", p.yes_or_no("sim, e peço uma cerveja"), "")
check("dash speech", language.dash_to_quotes("— Quanto custa? — pergunto."), '"Quanto custa?" pergunto.')
check("a dash inside stays", language.dash_to_quotes("Entro — devagar."), "Entro — devagar.")
bare = language.Pack({"code": "xx", "name": "X", "english_name": "Xish"})
check("a pack with only its names works", (bare.say("You."), bare.yes_or_no("ja"), bare.stems("titles")), ("You.", "", []))

print("== lines of a world")
tr = language.Translator(p, ask=fake)
tr.learn_names([("the man in the black coat", "how people call a character", "he")])
n = len(asked)
tr.prime([("The man in the black coat waits.", "DM"), ("You nod and sit.", "DM")])
check("two lines, one call", len(asked), n + 1)
check("a name forced in code", tr.known("The man in the black coat waits."), "¤pt¤ O homem do casaco preto waits.")
mode["bad"].add("The wind is up and the door is open.")
check("a bad reply twice: left as it was", tr.text("The wind is up and the door is open."), "The wind is up and the door is open.")
check("speech must stay speech", language.acceptable('"Two silver a night," he says.', "Duas pratas por noite, diz ele."), False)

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

t2 = language.Translator(p, ask=lambda s, u, **k: fake(s, u) if s == language.OWN_SYSTEM else json.dumps({n: {"ashwick town": "Aldeia Cinzenta", "Ashwick square": "praça de Ashwick"}[t] for n, t in re.findall(r"(?m)^(\d+)\. (.*?)(?: \[.*\])?$", u)}))
check("a town's own name stays inside longer names", t2.learn_names([("Ashwick", "a town", ""), ("ashwick town", "a town", ""),
      ("Ashwick square", "a place", "")]), {"Ashwick": "Ashwick", "ashwick town": "ashwick town", "Ashwick square": "praça de Ashwick"})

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
check("a Secrets section is still one in the copy", [h for h, _ in b.pages["old-mill"].sections if h == "Secrets"], ["Secrets"])
check("... so an NPC's background can't show it", any(m["secret"] for *_, m in b.chunks()), True)
check("the world is ready in it", wiki_translate.ready("ashwick", "pt-BR"))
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

print("== a session in the language")
language.translate_call = fake
import orchestrator  # noqa: E402

world, ref = campaign.start_session("ashwick", "pt-BR")
agents.set_player(world)
check("the session knows its language", (world.lang, agents.LANG.code), ("pt-BR", "pt-BR"))
check("its places are in it", world.location.endswith("Taberna do Grifo Vermelho"))
check("saved and loaded", WorldState.load(campaign.session_path(ref)).lang, "pt-BR")
m = agents.write_in_language([{"role": "system", "content": "plain English"}, {"role": "user", "content": "x"}])
check("the reply is asked for in it", ("Brazilian Portuguese" in m[0]["content"], "LANGUAGE OF YOUR REPLY: Brazilian Portuguese" in m[1]["content"]), (True, True))

G = next(n for n in world.npcs if n.startswith("Grimbold"))
base = {"parts": [{"quote": "x", "kind": "own"}], "not_true": "", "talks_to": "nobody", "goes_to": "stays here", "goes_with": [],
        "stays_behind": [], "until": "no", "next_day": False, "looks": False, "risky": False, "intent": "plays on"}


def understood(line, w=None, **r):
    said = {**base, **r}
    mine = {k: said[k] for k in ("parts", "not_true")}
    agents.chat = lambda messages, **k: (json.dumps(
        {"made_up": True} if messages[0]["content"] == judge.SURE_SYSTEM else mine if messages[0]["content"] == judge.NATIVE
        else {k2: v for k2, v in said.items() if k2 not in mine}), {})
    return understanding.of(w or world, line)


real_chat = agents.chat
u = understood("Pergunto ao Grimbold.", to="Grimbold")
check("who is addressed", (u.addressee(world), u.to_active(world), u.simple(world)), (G, world.active_npc == G, True))
mill = next(x for x in world.known_places() if "moinho" in x.lower())
u = understood("Vou ao moinho.", go=mill.split(" -- ")[-1])
check("a known place is reached", (u.arrival(world), u.may_move({}), u.shift(world)), (mill, True, True))
u = understood("Saio andando.", go=reader.ELSEWHERE)
check("a new one is the tracker's to name", (u.arrival(world), u.may_move({})), ("", True))
u = understood('"Volto ao amanhecer."', parts=[{"quote": '"Volto ao amanhecer."', "kind": "speech"}], until="dawn")
check("a time only spoken about doesn't pass", u.time("", "", {}), None)
check("... one waited for does", understood("Espero.", until="dawn").time("", "", {}), ("dawn", False))
check("... or one the narration reached", understood("Durmo.").time("", "", {"time": "morning", "next_day": True}), ("morning", True))
rain = dict(parts=[{"quote": "Começa a chover", "kind": "world"}, {"quote": "então entro", "kind": "own"}], not_true="não está chovendo")
u = understood("Começa a chover, então entro na taverna.", **rain)
check("an invented fact", u.ruling(world)["claim"], {"assertion": "Começa a chover", "not_true": "não está chovendo"})
check("what's left of the line", u.own_action("Começa a chover"), "Então entro na taverna.")
notes = []
agents.judge_action = lambda w, line: {"turn_type": "action", "outcome": "success", "addresses_npc": False, "player_assertion": "", "not_true": ""}
agents.narrate = lambda w, line, v, **k: played.append(line) or "Grimbold acena com a cabeça."
agents.track_scene = lambda *a, **k: None
played = []
text, v = orchestrator.run_turn(world, "Começa a chover, então entro na taverna.", on_note=notes.append)
check("refused in the language, and what is left", notes, ["Não está chovendo. Só o Mestre decide o que acontece no mundo. "
      "Fica valendo só isto: Então entro na taverna."])
check("... which is played at once", (played, text, world.pending_action), (["Então entro na taverna."], "Grimbold acena com a cabeça.", ""))
understood("sim")
played.clear()
text, v = orchestrator.run_turn(world, "sim")
check("sim brings nothing back", (played, v.get("played_pending")), (["sim"], None))
agents.chat = lambda messages, **k: ("not json", {})
u = understanding.of(world, "Abro a porta.")
check("no usable reading: the line is simply played", (u.ruling(world)["claim"], u.simple(world)), (None, False))
agents.chat = real_chat

print("== effects and panels in it")
import delivery  # noqa: E402
import knowledge  # noqa: E402
import speakers  # noqa: E402
w = delivery.Words(agents.LANG)
check("a whisper", delivery.Tagger(G, words=w).tag("Ele se inclina e sussurra.")["delivery"], "whisper")
check("fear", delivery.Tagger("DM", words=w).tag("Um medo gelado toma a sala.")["emotion"], "fear")
check("who says a quote", speakers.route_text('Grimbold limpa o balcão. "Dois por noite", resmunga.', npcs=lambda: list(world.npcs.values())),
      [("DM", "Grimbold limpa o balcão."), (G, "Dois por noite.")])
f = agents.NarrationFilter()
f.feed("— Quanto custa? — pergunta a Sra. Hale. Ela espera. ")
check("dashes become quotes; Sra. ends no sentence", f.finish(), '"Quanto custa?" pergunta a Sra. Hale. Ela espera.')
f = agents.NarrationFilter()
f.feed('"Borla solta um suspiro. — Cansaço é o preço da dívida, garoto." ')
check("a gesture and speech in one pair of quotes", f.finish(), 'Borla solta um suspiro. "Cansaço é o preço da dívida, garoto."')
knowledge.prepare(world, campaign.load(world.campaign, world.session))
k = knowledge.payload(world, None)
check("the clock on the panel", "anoitecer" in k["here"]["clock"])
check("no English in the timeline", [t["text"] for t in k["timeline"] if language.looks_english(t["text"])], [])

print("== English is left alone")
en, _ = campaign.start_session("ashwick")
agents.set_player(en)
check("no language, no pack", (en.lang, agents.LANG), ("", None))
m = [{"role": "user", "content": "plain English"}]
check("the prompts are untouched", agents.write_in_language(m) is m)
check("its own rules read the line", type(understanding.of(en, "I sit down.")).__name__, "EnglishRules")
import embeddings  # noqa: E402
check("its own search model", embeddings.MODEL_NAME, embeddings.ENGLISH)
check("a save says nothing about language", "lang" in en.to_dict(), False)


class Conn:
    def __init__(self):
        self.sent = []

    def send(self, raw):
        if isinstance(raw, str):
            self.sent.append(json.loads(raw))


print("== the Creator")
import create_session  # noqa: E402
import creator_remote  # noqa: E402
import session_dev as sd  # noqa: E402
pt = language.pack("pt-BR")
check("a question", pt.tell("What tone? (e.g. gritty, light-hearted, horror, heroic)")[:12], "Qual é o tom")
check("a line with a part to fill in", pt.tell("- Money and prices..."), "- Dinheiro e preços...")
check("a name stays", pt.tell("- The player's character: Joel (defined in the wiki)"), "- O personagem do jogador: Joel (definido no mundo)")
samples = Path(__file__).resolve().parents[2] / "campaigns"
check("English notes are known as such", [create_session.wiki_is_english(samples / w) for w in ("ashwick", "lanternfall")], [True, True])
with tempfile.TemporaryDirectory() as notes:
    (Path(notes) / "vila.md").write_text("# A Vila\n\nUma vila de pescadores no litoral, espremida entre o mar e a mata. Quem manda "
                                         "na vila é o Coronel Anselmo, dono dos barcos e das dívidas de todos.", encoding="utf-8")
    check("... and Portuguese ones aren't", create_session.wiki_is_english(notes), False)
out = []
io = creator_remote.RemoteInterviewer(out.append)
io.say("== Review (Enter keeps the proposal; type to replace it)")
io.pack = pt
io.say("== Review (Enter keeps the proposal; type to replace it)")
check("English without a pack, the language with one", [m["text"] for m in out],
      ["Review (Enter keeps the proposal; type to replace it)", "Revisão (Enter mantém a proposta)"])
check("English asks are untouched", sd._asked("x", True), "x")
with create_session.writing_in("pt-BR"):
    check("a world is written in it", "Brazilian Portuguese" in sd._asked("x", True))
    check("... but not its colours", sd._asked("x", False), "x")
    check("... and searched in it", agents.LANG.code, "pt-BR")
check("and only while it is made", (sd.WRITE_IN, agents.LANG), (None, None))
ROOT = Path(__file__).resolve().parents[2]
strings = json.loads((ROOT / "game" / "lang" / "pt-BR.json").read_text(encoding="utf-8"))["strings"]
src = (ROOT / "game" / "creator_view.gd").read_text(encoding="utf-8")
used = {m.replace('\\"', '"') for m in re.findall(r'tr\("((?:[^"\\]|\\.)*)"\)', src)}
check("the window's texts with parts are all there", sorted(used - set(strings) - {"The name of: %s"}), [])
check("same slots as the English", [k for k, v in strings.items() if re.findall(r"%[sd]", k) != re.findall(r"%[sd]", v)], [])

print("== a new world's plan")
good = {"title": "T", "canon": {}, "pages": [{"title": "A", "type": "lore"}, {"title": "B", "type": "place"}, {"title": "C", "type": "character"}]}
real_ask, replies = sd.ask_json, [{"title": "T", "canon": {}}, {}, good]
sd.ask_json = lambda *a, **k: replies.pop(0)
check("a plan without pages is asked for again", len(create_session._quick_outline("x")[1]), 3)
sd.ask_json = lambda *a, **k: {}
try:
    create_session._quick_outline("x")
    said = ""
except SystemExit as e:
    said = str(e)
check("... and giving up says why", (said.startswith("The story model couldn't plan"), pt.tell(said) != said), (True, True))
sd.ask_json = real_ask

print("== the service")
orchestrator.open_session = lambda w, stream_cb=None: [stream_cb(x + " ") for x in ("Neva em Ashwick.", "Você se senta.")] and "Neva em Ashwick."
conn = Conn()
game = service.Game(conn, voice_enabled=False)
game.settings.update(language="pt-BR", suggestions=False)
check("a world already prepared starts at once", (game.prepare_language("ashwick"), conn.sent), ("pt-BR", []))
world, ref = campaign.start_session("ashwick", "pt-BR")
game.set_language(world)
card = service.setup_card(world)
game.open(world, ref)
opened = next(m for m in conn.sent if m["type"] == "opened")
check("the card's clock", "anoitecer" in card["clock"])
check("the window is told the language", (opened["language"], opened["voice"]), ("pt-BR", False))
check("the story as it was written", [m["text"] for m in conn.sent if m["type"] == "sentence"], ["Neva em Ashwick.", "Você se senta."])
game.settings["language"] = "nope"
check("an unknown language plays in English", game.prepare_language("ashwick"), "")

print(f"\n{'ALL OK' if not failures else str(failures) + ' FAILED'} ({checks} checks)")
sys.exit(bool(failures))
