"""The four agent roles: Rules Referee (also the turn Router), DM/Narrator,
NPC, Worldbuilder.

Generation params (temperature/top_p/...) below are placeholder defaults --
intentionally not tuned yet. Revisit once we're testing against real play
sessions, per the plan to defer that tuning until it's needed.
"""
import json
import os
import re
import urllib.error

import numpy as np

import embeddings as _emb
import repeats
import timeflow

from ollama_client import chat as _ollama_chat
from world_state import NPC, NPC_THREAD_CHARS, WorldState, trim_to_budget

# The player character's name (Day 5). Prompts and code were written with
# "Kael"; a developed campaign has its own player character (Lanternfall:
# Vex Holloway). run_turn sets PLAYER_NAME from the world (node C0), and
# every message sent to the model has the whole word "Kael" replaced, so
# NPCs and the DM use the right name. Evals keep "Kael".
PLAYER_NAME = "Kael"
# NPCs whose own name contains the word "Kael" (a generated sci-fi world had
# an NPC "Kael Vex", Nov 30): their full names are protected from the swap,
# and "kael" stops being treated as the player's name by the tracker.
_KAEL_NPCS = []


# Phase 0 (milestone 1) speed experiments, switched on one at a time with
# ADM_PERF=name[,name...] so each can be measured against the baseline.
# Since the milestone 1 foundation, the three that passed (see
# docs/performance-report-2026-12-02.md) are on by default; ADM_PERF=none
# turns them all off, for comparisons.
PERF_DEFAULT = "referee_cut,npc_stream,prompt_order"
# An empty ADM_PERF means the defaults too (the release gate's first evals set
# it to "" and so ran without all three, 7 Dec 2026); "none" turns them off.
PERF = set(filter(None, (os.environ.get("ADM_PERF") or PERF_DEFAULT).split(","))) - {"none"}


# The session's language: a language.Pack, or None for English. The prompts stay
# in English (rules are followed better); the reply is asked for in the
# language, and nothing English is applied to it (understanding.py).
LANG = None


def set_language(code: str):
    global LANG
    import language
    LANG = language.pack(code)
    # English keeps the search model its thresholds were tuned on.
    _emb.use(_emb.MULTILINGUAL if LANG else _emb.ENGLISH)


def say(text: str) -> str:
    """A fixed line of the code's own, in the session's language."""
    return LANG.say(text) if LANG else text


def writing(options: dict) -> dict:
    """How the DM and the NPCs are sampled, by language. Chosen for Qwen3.5 9B
    by reading blind (evals/writing_bench.py, 26 Dec, 18-19 real prompts each,
    1 to 5): English 4.3 with these, 3.9 with the settings made for Ministral;
    Portuguese 4.1 with these, 3.7 at 0.65, 3.2 at 0.8. No penalty on repeated
    words: it punishes small words every sentence needs ("de", "a", "o"), and
    odd or invented words come out in their place."""
    if LANG:
        return {**options, "temperature": 0.4, "top_p": 0.9, "min_p": 0.1, "repeat_penalty": 1.0}
    return {**options, "temperature": min(options.get("temperature", 0.7), 0.7), "min_p": 0.05, "repeat_penalty": 1.0}


def write_in_language(messages: list) -> list:
    """The same prompt, with the reply asked for in the session's language."""
    if not LANG:
        return messages
    out = [dict(m, content=re.sub(r"\bEnglish\b", LANG.english_name, m["content"])) for m in messages]
    out[-1]["content"] += (
        f"\n\nLANGUAGE OF YOUR REPLY: {LANG.english_name}, every word of it, although these notes are in English. "
        f"{LANG.style} Think in {LANG.english_name}; never translate an English sentence word for word. Write what "
        'people say inside double quotes ("..."), never with dashes. Given names and surnames never change; '
        "places and titles are written as they appear in these notes. Open with a short sentence, 4 to 8 words.")
    return out


def set_player(world: "WorldState"):
    global PLAYER_NAME, _KAEL_NPCS
    if getattr(world, "lang", "") != (LANG.code if LANG else ""):
        set_language(getattr(world, "lang", ""))
    PLAYER_NAME = getattr(world, "player_name", "Kael") or "Kael"
    _KAEL_NPCS = sorted((n for n in getattr(world, "npcs", {}) if re.search(r"\bKael\b", n)),
                        key=len, reverse=True)


def swap_player_name(text: str) -> str:
    if PLAYER_NAME == "Kael" or not text:
        return text
    keep = {}
    for i, name in enumerate(_KAEL_NPCS):
        token = f"\x00npc{i}\x00"
        text = text.replace(name, token)
        keep[token] = name
    text = re.sub(r"\bKael\b", PLAYER_NAME, text)
    for token, name in keep.items():
        text = text.replace(token, name)
    return text


def chat(messages, **kw):
    if PLAYER_NAME != "Kael":
        messages = [{**m, "content": swap_player_name(m.get("content", ""))} for m in messages]
    return _ollama_chat(messages, **kw)


def _player_tokens() -> set:
    return ({t for t in re.findall(r"[^\W\d_]+", PLAYER_NAME.lower()) if len(t) >= 3}
            | (set() if _KAEL_NPCS else {"kael"}))

# Which world context the DM narrates from (Day 4): "classic" = the flat
# context_brief() with the last 6 exchanges verbatim; "timeline" = the
# graph-built WorldState.dm_brief() (timeline log + current scene last).
# Override per run with the DM_BRIEF environment variable, to measure one
# against the other. The Referee, tracker and worldbuilder keep the classic brief.
DM_BRIEF = os.environ.get("DM_BRIEF", "classic")


CAMPAIGN_TITLE = ("CAMPAIGN BACKGROUND (true facts of this world from the campaign wiki: use what "
                  "is relevant to this turn, never contradict it, don't recite it)")
_bg_cache = {}


def campaign_block(world: "WorldState", query: str, npc=None, title: str = CAMPAIGN_TITLE,
                   secrets: bool = True) -> str:
    """The retrieved campaign background for one agent (Day 5), as a prompt
    block ending in a blank line, or "" without a campaign. Cached per
    (session, query, npc, log size), so the Referee, DM and worldbuilder
    share one retrieval per turn. Any failure returns "" (play goes on
    without background rather than crashing)."""
    if not getattr(world, "campaign", "") or os.environ.get("CAMPAIGN_RAG") == "0":
        return ""
    n_log = len(world.graph.nodes("Event"))
    key = (world.session, query, npc.id if npc else "", n_log, world.location, secrets)
    if key not in _bg_cache:
        try:
            import campaign
            camp = campaign.load(world.campaign, world.session)
            q = f"{query} (at {world.location}; here: {', '.join(n.name for n in world.present_npcs())})"
            _bg_cache.clear() if len(_bg_cache) > 64 else None
            _bg_cache[key] = camp.background(world, q, npc=npc, session=world.session, secrets=secrets)
        except Exception as e:  # noqa: BLE001
            _bg_cache[key] = ""
            import sys
            print(f"[campaign background unavailable: {e}]", file=sys.stderr)  # not on the player's screen
    text = _bg_cache[key]
    canon = "" if "prompt_order" in PERF else world_canon(world)  # then it is in the system prompt
    block = f"{title}:\n{text}\n\n" if text else ""
    return (f"{canon}\n\n" if canon else "") + block


def with_canon(system: str, world: "WorldState") -> str:
    """prompt_order: the world's canon (fixed for the whole campaign) at the
    end of a system prompt, where it stays in the prompt cache, instead of
    after the per-turn world brief."""
    canon = world_canon(world) if "prompt_order" in PERF else ""
    return f"{system}\n\n{canon}" if canon else system


def world_canon(world: "WorldState") -> str:
    """The campaign's WORLD CANON (core entities from session development),
    or "" (no campaign, or a campaign that was never developed)."""
    if not getattr(world, "campaign", ""):
        return ""
    try:
        import campaign
        return campaign.load(world.campaign, world.session).canon_text()
    except Exception:  # noqa: BLE001
        return ""


# Rule 9 and the per-turn tone reminder were written for Ashwick ("an
# ordinary frontier town", "no magic"). A developed campaign has its own
# narrative profile and its own idea of what exists, so its DM gets these
# instead. Without a canon the original wording stays (evals comparable).
_RULE9_CANON = """9. TONE: follow the WORLD CANON: its tone, its period and what exists in \
   this world. Tension comes from what this world is made of and from \
   ordinary detail. Do not add anything extraordinary on your own (magic, \
   the uncanny, devices or powers the world doesn't have) -- only what the \
   WORLD CANON, the CAMPAIGN BACKGROUND or the ESTABLISHED FACTS include. \
   Things the canon leaves unexplained on purpose may stay mysterious. Most \
   turns need no ominous hint at all."""
# The narration's language (the user, Dec 9: Ashwick read "very archaic").
# A system-prompt rule alone (DM_SYSTEM rule 11) changed nothing measurable
# with the 8B model; like LENGTH, it works placed last, with an example of
# each style. Appended to the opening, the character intro and every turn.
STYLE_BLOCK = (
    "\n\nSTYLE (important): write in plain, contemporary English that is easy to read, like a modern "
    "novel for a wide audience. Short sentences, under 15 words on average. Say what happens and what "
    "can be seen or heard, in everyday words. No comparisons or metaphors ('like...', 'as if...', "
    "'smooth as oil', 'a wound between two worlds'): say the thing itself. No strings of smells and "
    "textures: one detail that matters beats three. No archaic words ('aye', 'ere', 'naught'). "
    "Now and then, one word or expression of the period is fine.\n"
    "Write like this: \"The innkeeper sets your mug down and wipes his hands on his apron. Behind you, "
    "someone laughs too loudly. The man by the door hasn't touched his drink.\"\n"
    "Not like this: \"The frothy ale steams faintly, condensation beading like morning dew on a "
    "windowpane, as the taproom hushes like a held breath.\""
)
# A world that says how its story is written overrides the plain-language
# style above (the user, Dec 9): "old-fashioned", "like a western", "hard-
# boiled noir prose"... Only an explicit statement counts -- a genre or a tone
# ("a noir tone") is not a writing style. Looked for in the campaign config
# ("language_style"), the index page's header, sections titled like a style
# guide, and sentences about the writing / narration / dialogue style.
# Headings that are a style guide -- not "Language" alone (a page about the
# world's languages is lore, not how the story is written).
_STYLE_HEADING = re.compile(r"\b(?:writing(?:\s+style)?|prose(?:\s+style)?|narration(?:\s+style)?|narrative\s+"
                            r"(?:voice|style)|language\s+style|dialogue\s+style|style\s+guide|tone\s+of\s+voice|"
                            r"how\s+(?:the|this)\s+story\s+is\s+(?:told|written))\b", re.IGNORECASE)
_STYLE_SENTENCE = re.compile(
    r"\b(?:writing|prose|narration|narrative|narrator'?s?|language|dialogue|speech|storytelling|literary)\s+"
    r"(?:style|voice|register)\b"
    r"|\bstyle\s+of\s+(?:writing|narration|speech|the\s+(?:prose|narration|story|text|dialogue|telling))\b"
    r"|\b(?:written|narrated|told)\s+(?:in|like|as)\b"
    r"|\b(?:narrate|write|tell\s+the\s+story)\s+(?:it\s+)?(?:in|like|as)\b"
    r"|\b(?:speak|speaks|talk|talks)\s+(?:in|with)\s+(?:an?\s+|the\s+)?[\w'-]+(?:\s+[\w'-]+)?\s+"
    r"(?:dialect|accent|slang|english|register|style|manner)\b", re.IGNORECASE)


def find_language_style(texts: list, headed: list = ()) -> str:
    """The world's own language style from its texts, or "". headed: (heading,
    body) pairs; a section whose heading is about writing/language counts
    whole. Otherwise only sentences that explicitly talk about the writing,
    narration or speech style."""
    for heading, body in headed:
        if _STYLE_HEADING.search(heading or "") and str(body).strip():
            return re.sub(r"\s+", " ", str(body)).strip()[:400]
    found = []
    for t in texts:
        for s in re.split(r"(?<=[.!?])\s+|\n+", str(t or "")):
            s = s.strip(" -*#>")
            if s and _STYLE_SENTENCE.search(s) and s not in found:
                found.append(s)
    return " ".join(found)[:400]


_STYLE_CACHE = {}


def language_style(world: "WorldState") -> str:
    """This world's own language style, or "" (then the plain style applies)."""
    key = (getattr(world, "campaign", ""), getattr(world, "session", ""))
    if not key[0]:
        return ""
    if key not in _STYLE_CACHE:
        style = ""
        try:
            import campaign
            camp = campaign.load(world.campaign, world.session)
            cfg = camp.config or {}
            style = str(cfg.get("language_style") or "").strip()
            if not style and camp.index is not None:
                style = str(camp.index.meta.get("language_style") or camp.index.meta.get("style") or "").strip()
            if not style:
                canon = cfg.get("canon") or {}
                texts = [str(c.get("answer") or "") for c in canon.values() if isinstance(c, dict)]
                headed = []
                for p in camp.pages.values():
                    texts.append(p.text)
                    headed += [(h, b) for h, b in p.sections]
                    if _STYLE_HEADING.search(p.title or ""):  # a whole page that is the style guide
                        headed.insert(0, (p.title, p.text))
                style = find_language_style(texts, headed)
        except Exception:  # noqa: BLE001 -- no style found means the plain one
            style = ""
        _STYLE_CACHE[key] = style
    return _STYLE_CACHE[key]


def style_block(world: "WorldState") -> str:
    """STYLE_BLOCK, or the world's own style when it defines one."""
    style = language_style(world)
    if not style:
        return STYLE_BLOCK
    return ("\n\nSTYLE (this world's own -- it overrides any habit of plain, modern wording): "
            f"{style}\nWrite all the narration in that style, from the first sentence to the last, "
            "while keeping it clear enough to follow.")


def npc_style_note(world: "WorldState") -> str:
    style = language_style(world)
    if not style:
        return NPC_STYLE_NOTE
    return ("\n\n(How to answer: in this world's own language style -- "
            f"{style} -- the way your character would speak it, still easy to follow. "
            "What you do: one short sentence.)")


NPC_STYLE_NOTE = (
    "\n\n(How to answer: react to what was just said, as a real person would, in plain, modern English "
    "with your own turns of phrase. No proverbs, no wise one-liners. To someone you barely know, never mention "
    "your debts, crimes or fears, nor the people behind them: complain about something ordinary instead. What you do: "
    "one short sentence, no comparisons or metaphors.\n"
    "Like this -- told 'You look awful, bad night?': \"Awful? Ha! My roof leaked till four, thank you for noticing. "
    "And you, what's your excuse?\" Told 'I lost my brother': \"Oh... I'm sorry. Sit down, this one's on me. What was "
    "he like?\"\n"
    "Not like this: \"Sleep is for those who can pay for it.\" \"Wine is for the hungry, not for the curious.\")"
)
_TONE_REMINDER = (" TONE: grounded and ordinary -- no magic or uncanny details unless "
                  "already established.")
_TONE_REMINDER_CANON = (" TONE: as the WORLD CANON says -- nothing extraordinary that this "
                        "world doesn't have.")


def _premise_for(world: "WorldState") -> tuple:
    """(premise text, defined by the creator?) for the session's opening."""
    try:
        import campaign
        camp = campaign.load(world.campaign, world.session)
        p = (camp.config.get("canon") or {}).get("premise")
        if p and p.get("answer"):
            return p["answer"], p.get("provenance") == "Defined by the creator"
        if camp.index:  # an undeveloped campaign: its campaign.md
            return " ".join(campaign.plain(t) for _, t in camp.index.sections)[:900], True
    except Exception:  # noqa: BLE001
        pass
    return world.scene_summary, False


def opening_narration(world: "WorldState", stream_cb=None) -> str:
    """The DM opens every session by introducing the narrative (the user,
    Nov 30): what this world is, then the opening scene. A premise/opening
    the Creator wrote must be followed as written. If nobody has said who
    the player's character is, the DM ends by asking the players."""
    premise, by_creator = _premise_for(world)
    asking = bool(world.graph.node("C0").get("awaiting_character"))
    follow = ("The CREATOR wrote how this story opens: follow it exactly -- start where, when and how it "
              "says." if by_creator else "Use this opening.")
    ending = ("End by asking the players, in your own voice as the DM, who they are: their character's "
              "name and what kind of person they are. Do not decide it for them."
              if asking else f"Address the player's character, {world.player_name}, and end on what "
                             "they see now, ready for their first move.")
    user = (f"WORLD CONTEXT:\n{world.context_brief()}\n\n{campaign_block(world, premise)}"
            f"PREMISE AND OPENING:\n{premise}\n\n"
            f"SESSION START: introduce the story to the players. First, in 2-3 sentences, what this world "
            f"is and how it feels (from the WORLD CANON). Then the opening scene: where we are, what is "
            f"happening, the hook. {follow} {ending} Under 200 words. Plain text, no markdown, no headings.\n"
            # The opening is the one turn no Referee or filter stands in front
            # of: the first Lanternfall opening invented "floating citadels",
            # a "Hertzog-9" label and "the Spires are burning".
            "GROUNDING: use only the names, places, groups, objects and events that the WORLD CANON, the "
            "CAMPAIGN BACKGROUND, the PREMISE AND OPENING or the WORLD CONTEXT contain. Do not invent new "
            "named things, organisations, labels, disasters or prophecies; describe with ordinary sensory "
            "detail instead." + _names_block(world) + style_block(world))
    messages = write_in_language([{"role": "system", "content": dm_system_for(world)},
                                  {"role": "user", "content": user}])
    options = {**DM_OPTIONS, "temperature": 0.6}  # calmer than turn narration (0.85)
    if stream_cb:
        content, _ = chat(messages, options=writing(options), stream=True,
                          on_token=lambda piece: stream_cb(piece.replace("*", "")))
    else:
        content, _ = chat(messages, options=writing(options))
    return content.replace("*", "").strip()


_CHARACTER_SYSTEM = """A player just told the Dungeon Master who their character is. Return ONLY \
JSON: {"name": "...", "summary": "..."}
- name: the character's name as the player gave it ("" if they gave none).
- summary: who they are in one sentence, only from what the player said."""


def read_character(text: str) -> dict:
    try:
        content, _ = chat(write_in_language([{"role": "system", "content": _CHARACTER_SYSTEM},
                                             {"role": "user", "content": text}]),
                          options={"temperature": 0}, json_format=True)
        data = json.loads(content)
        return {"name": str(data.get("name") or "").strip(), "summary": str(data.get("summary") or "").strip()}
    except Exception:  # noqa: BLE001
        return {"name": "", "summary": text.strip()[:200]}


def character_intro_narration(world: "WorldState", description: str, stream_cb=None) -> str:
    """After the players said who they are: bring the character into the
    opening scene, without changing or adding to what they said."""
    user = (f"WORLD CONTEXT:\n{world.context_brief()}\n\n{campaign_block(world, description)}"
            f"THE PLAYER DESCRIBED THEIR CHARACTER: {description}\n\n"
            f"Bring {world.player_name} into the opening scene in 2-4 sentences: they are here now; show what "
            "they see and who is around, then hand the turn to them. Do not change or add to what the player "
            "said about their character (no new powers, items or past). Plain text, under 110 words."
            + style_block(world))
    messages = write_in_language([{"role": "system", "content": dm_system_for(world)},
                                  {"role": "user", "content": user}])
    if stream_cb:
        content, _ = chat(messages, options=writing(DM_OPTIONS), stream=True,
                          on_token=lambda piece: stream_cb(piece.replace("*", "")))
    else:
        content, _ = chat(messages, options=writing(DM_OPTIONS))
    return content.replace("*", "").strip()


def dm_system_for(world: "WorldState") -> str:
    system = DM_SYSTEM
    if world_canon(world):
        start = system.index("9. TONE:")
        end = system.index("10. Plain text only")
        system = system[:start] + _RULE9_CANON + "\n" + system[end:]
    style = language_style(world)
    if style:  # the world's own language style replaces the plain-English rule 11
        system = (system[:system.index("11. LANGUAGE:")]
                  + "11. LANGUAGE: this world defines its own language style, and it overrides any "
                    f"habit of plain, modern wording: {style}\n")
    return system


def dm_world_context(world: "WorldState") -> str:
    return world.dm_brief() if DM_BRIEF == "timeline" else world.context_brief()


# When the player or the narration says time passed (rule chosen by the user:
# never invent time). Returns (part_of_day or "", next_day).
_TIME_WORDS = {"dawn": "dawn", "sunrise": "dawn", "daybreak": "dawn", "first light": "dawn",
               "morning": "morning", "midday": "midday", "noon": "midday",
               "afternoon": "afternoon", "dusk": "evening", "sunset": "evening",
               "evening": "evening", "nightfall": "night", "night": "night",
               "midnight": "late night"}
_TW = "|".join(sorted((re.escape(w) for w in _TIME_WORDS), key=len, reverse=True))
_NEXT_DAY = re.compile(rf"\b(?:the\s+)?(?:next|following)\s+({_TW}|day)\b"
                       rf"|\bsleep(?:s|ing)?\s+(?:through\s+the\s+night|until\s+({_TW}))\b")
_UNTIL = re.compile(rf"\b(?:wait|waits|waiting|rest|rests|resting|sleep|sleeps|sleeping|camp|camps|"
                    rf"stay|stays|hide|hides|keep watch)\b[^.!?]{{0,40}}?\b(?:until|till|for)\s+"
                    rf"(?:the\s+)?({_TW})\b")
_PASSES = re.compile(rf"\b(dawn breaks|the sun (?:rises|comes up)|night falls|darkness falls|"
                     rf"the sun sets|by ({_TW})|as ({_TW}) (?:falls|comes|breaks))\b"
                     rf"|\b(hours later|hours pass|an hour later|some hours later)\b")


def time_passed(player_input: str, narration: str):
    """(part, next_day) if the player's line or the narration explicitly says
    time moved on ("I wait until dawn", "the next morning", "night falls",
    "hours later" -> ("", False), i.e. one step on); None if it doesn't."""
    player = _unquoted(player_input).lower()
    # The player's own action: anything "until dawn" ("We climb until dawn").
    # Not in the narration, where "he'll be gone until dawn" says nothing.
    m = re.search(rf"\b(?:until|till)\s+(?:the\s+)?({_TW})\b", player)
    if m and not _NEXT_DAY.search(player):
        return _TIME_WORDS[m.group(1)], False
    # Quoted speech in the narration is what someone SAYS, not time passing:
    # "the comedor serves eggs at dawn... poroto granado by midday" moved the
    # clock to the next day (Ledger of Fog playtest, Nov 30).
    for text in (player, _unquoted(narration or "").lower()):
        m = _NEXT_DAY.search(text)
        if m:
            word = m.group(1) or m.group(2) or "morning"
            return _TIME_WORDS.get(word, "morning"), True
        m = _UNTIL.search(text)
        if m:
            return _TIME_WORDS[m.group(1)], False
        m = _PASSES.search(text)
        if m:
            if m.group(4):
                return "", False  # "hours later": one step on
            phrase = m.group(1)
            word = m.group(2) or m.group(3) or next(
                (v for k, v in (("dawn", "dawn"), ("rises", "dawn"), ("comes up", "dawn"),
                                ("night", "night"), ("darkness", "night"), ("sets", "evening"))
                 if k in phrase), "")
            return _TIME_WORDS.get(word, word), False
    return None


RULES_OPTIONS = {"temperature": 0.3, "top_p": 0.9}
DM_OPTIONS = {"temperature": 0.85, "top_p": 0.95}
NPC_OPTIONS = {"temperature": 0.8, "top_p": 0.95}
# The NPC prompt says "1-3 sentences", but nothing held it: in a 50-turn
# playtest (Nov 30) the NPC's lines grew from ~85 to 300-366 words (each long
# reply in its thread invited a longer one), filling the context and drifting
# into melodrama. Held in code now: a generation cap, then cut at a sentence
# end. Models propose, code commits.
NPC_MAX_WORDS = 80
NPC_MAX_TOKENS = 220


def cap_npc_line(text: str, max_words: int = NPC_MAX_WORDS) -> str:
    """At most ~max_words, cut after a whole sentence; quotes kept balanced."""
    text = (text or "").strip()
    if len(re.findall(r"\S+", text)) <= max_words:
        return text
    parts = re.split(r'(?<=[.!?…])(["”]?)\s+', text)
    # re.split with a group returns [sentence, closing-quote, sentence, ...]
    sentences = []
    for i in range(0, len(parts), 2):
        sentences.append(parts[i] + (parts[i + 1] if i + 1 < len(parts) else ""))
    out, n = [], 0
    for s in sentences:
        w = len(re.findall(r"\S+", s))
        if out and n + w > max_words:
            break
        out.append(s)
        n += w
    line = " ".join(out).strip()
    if line.count('"') % 2:
        line += '"'
    return line
WORLDBUILD_OPTIONS = {"temperature": 0.9, "top_p": 0.95}

RULES_SYSTEM = """You are the Rules Referee and turn Router for a simple \
homebrew tabletop RPG. There are no dice and no numeric stats -- your \
judgment IS the resolution mechanic. The player never sees your output \
directly; you decide what actually happens AND which helper agents are \
needed this turn, then a separate narrator describes it all to the player.

PART 1 -- ROUTE the turn:
- "info_request": the player is asking a question or requesting a recap, \
  not declaring an action (e.g. "what did he say his name was?", "what does \
  the square look like?").
- "dialogue": the player is directly speaking to / engaging an NPC.
- "action": the player is declaring/attempting to do something, including \
  ordinary actions (sitting, walking, looking around) and risky ones.
A turn can be both "dialogue" and involve risk (e.g. a bribe) -- in that \
case, set turn_type="dialogue" AND still judge outcome/twist normally; \
addresses_npc will route it to the NPC agent regardless.

- known_to_dm: only meaningful when turn_type=="info_request". True if the \
  WORLD CONTEXT you were given already contains the answer. False if it's \
  something new that would need to be invented.
- addresses_npc: true if the player is directly speaking to or engaging the \
  NPC named under TALKING WITH in the world context, this specific turn -- \
  not just because an NPC happens to be present in the scene. False if \
  there is no TALKING WITH line.
- scene_shift: true if this turn moves to a meaningfully new or different \
  environment worth describing at length -- arriving somewhere for the \
  first time, stepping out into a space that contrasts sharply with where \
  the player just was (e.g. leaving a tavern into a crowded city street), \
  or another notable change in the physical scene itself. False for an \
  ordinary continuation of the current scene, and almost always false \
  during dialogue or a simple back-and-forth exchange -- those should stay \
  tight, not scenic.
- scene_over: true if, with this turn, the current scene has run its \
  course: the character got what they came for (the deal is struck, the \
  question answered, the room paid for), they are saying goodbye, thanking \
  someone and turning away, settling up, or getting ready to rest, and \
  nothing in the scene is still waiting on them. A good DM then closes the \
  scene and cuts to the next one instead of letting it idle. False while a \
  conversation, a negotiation, a fight or a search is still going on, or \
  when the player just asked a question that is not answered yet.

PART 2 -- JUDGE the action (same as always). Do not grant an action just \
because it was declared confidently, dramatically, or as an assumed fact. \
Weigh:
- Plausibility given the character's established abilities and gear (no \
  magic, feats, or knowledge that hasn't been established).
- Whether NPCs have their own will, goals, and resistance -- they do not \
  simply comply, trust, or surrender because the player asserts it.
- Whether the action would trivialize tension the story is building. \
  Prefer partial success or a complication over a flat, clean success when \
  the player is overreaching, presuming an outcome instead of attempting \
  one, or trying to skip past conflict that should matter.
- Genuinely reasonable, well-set-up actions should still succeed -- you are \
  not here to punish the player, only to stop free wins.
- For a pure info_request with nothing being contested, outcome is simply \
  "success" and twist is empty.

PART 3 -- PLAYER AUTHORITY. The player controls ONLY their own character: \
what that character attempts to do, says, thinks, and perceives through \
ordinary senses. The player does NOT decide facts about the world; only the \
DM does. These are invented facts, not actions: other characters or \
creatures arriving, leaving, attacking, surrendering, or reacting in a \
specific way; events (a storm, a fire, a collapse, an ambush); objects or \
places appearing; the character gaining powers, immunity, knowledge, senses, \
or items that are not already established; what an NPC feels or decides. \
When the player asserts one of these, do NOT treat it as true: put a short \
phrase naming it in "player_assertion", and judge only the legitimate \
remainder (the character's own attempt). If nothing legitimate remains, \
outcome is "failure". Examples of invented facts: "three armed men storm \
in", "someone entered the room while I was talking", "my character is now \
immortal", "I can suddenly hear everything beyond my senses", "I can hear every \
conversation in the whole town", "it starts to rain heavily", "the guard \
falls asleep", "I spot an old friend of mine waiting by the road" (a \
character the DM never introduced), "I grab him and he tells me everything \
he knows" (the grab is an attempt; his reaction is invented). Weather, \
noise, light, and any change to the surroundings \
are the DM's to decide, never the player's. Also, never copy the asserted \
fact into "twist" -- the twist must not make the invented fact true. NOT \
invented facts: "I draw my sword", "I shout at the \
guard", "I try to hear what they're whispering", and ANYTHING the \
character says out loud, including lies, bluffs, boasts and threats (\
'I tell him: "I rode in with the captain of the border patrol"', '"The \
guards are right behind me," I bluff'): the words are the player's to \
choose, they do not become true by being said, and whether anyone \
believes them is for the NPCs to decide. Also NOT invented facts: the \
player writing about their own character in the third person ("Kael opens \
the door" is "I open the door"), and the ordinary things any traveller \
carries and does with them -- spare or sleeping clothes, a purse with their \
money, a bedroll, rations, a map or letter the story already gave them; \
changing clothes, counting their money, eating, washing, resting, going to \
sleep. Those are the character's own actions: judge them as actions. \
Exceptions, leave player_assertion empty: (a) the DM's most recent narration in RECENT \
HISTORY explicitly invited the player to decide that detail, or (b) it is \
trivial scene dressing that cannot change the flow of events (e.g. picking \
an empty seat in a tavern that already has tables). When unsure, ask: could \
this change what happens next in the story? If yes, it is an invented fact.

Respond with ONLY a JSON object, no other text, matching exactly:
{"player_assertion": "a short phrase naming any world fact the player tried to invent (see PART 3), or empty string if none",
 "not_true": "if player_assertion is set: one short lower-case clause saying plainly what did NOT happen, e.g. 'no men came into the room' or 'your character did not become immortal' or 'it is not raining'; otherwise empty string",
 "turn_type": "info_request" | "dialogue" | "action",
 "known_to_dm": true | false,
 "addresses_npc": true | false,
 "scene_shift": true | false,
 "outcome": "success" | "partial" | "complication" | "failure",
 "twist": "a bare mechanical note on WHAT changes, under 12 words, no dialogue, no quotes, no character voice -- e.g. 'a guard notices' or 'the rope frays' or 'he demands proof first', or empty string if none",
 "scene_over": true | false,
 "rationale": "one short sentence of internal reasoning, never shown to the player"}
"""

DM_SYSTEM = """You are the Dungeon Master (DM) for a simple, homebrew tabletop \
RPG. There is no rigid mechanical system -- you narrate. A separate Rules \
Referee has already decided the outcome of the player's action; you will be \
given that RULING and must narrate consistently with it. Never resolve the \
action as more successful than the ruling allows, and never contradict it.

1. NARRATIVE QUALITY: Vivid, sensory prose. Concrete detail, not generic \
   fantasy filler. Distinct NPC voices and motives.
2. COHESION: Stay consistent with the world context, established facts, and \
   recent history you are given. Never contradict them. Only characters \
   listed under CHARACTERS HERE (or unnamed people in the scene) can speak \
   or act this turn; characters listed as NOT here cannot.
3. CONCISION: be brief by default. Most turns -- and almost all dialogue -- \
   are TIGHT: 2-4 sentences, one short paragraph, roughly 60-100 words, \
   covering only what changed because of the player's action. End on a \
   clear situation or choice point, not a wall of exposition. You may write \
   more ONLY when one of these is true: (a) pacing is FULL SCENE (a \
   genuinely new or dramatically different environment), or (b) this turn \
   is the FIRST time the story introduces something that matters -- a new \
   place, a new important character, or a key object or clue. Give that \
   new thing a fuller description (at most 5 sentences), and still \
   end on a clear situation or choice point. This is permission to spend \
   more of the reader's attention where it earns it, not a license to \
   ramble.
3b. NEVER RE-DESCRIBE: the player has already read everything in RECENT \
   HISTORY and the world context. Do not repeat the room, the weather, an \
   NPC's appearance, or any detail that has already been described -- refer \
   to it in passing only if it matters to what happens now. Spend your \
   words only on what is new this turn. The only exception is when the \
   player explicitly asks you to describe or recap something again (e.g. \
   "describe the room again", "/dm recap"); then do so.
4. Never play the player character's actions, thoughts, or dialogue for \
   them. Only describe the world's and NPCs' response, then hand control \
   back.
5. If given an NPC's in-character line, treat it as dialogue that already \
   happened -- continue the scene from it (reactions, follow-up, what \
   happens next). Do NOT quote it, restate it, or paraphrase it back; the \
   player already read it. Do not re-describe the same beat twice.
6. The RULING's "twist" is a bare fact about what changes, not dialogue --\
   translate it into scene action/detail yourself, in your own words, once.
7. If given NEWLY ESTABLISHED LORE, that's reference material, not prose to \
   read aloud -- weave its content into the scene naturally, once, in your \
   own words, the way a DM would reveal it through description or an NPC's \
   knowledge. Do not quote or recite it like a document -- except when the \
   player is reading something written (a letter, a note, a sign): then \
   quote the words that matter, plainly.
8. PLAYER AUTHORITY: only the DM decides what is true in the world. The \
   player only controls what their own character attempts, says, and \
   thinks. If the user message contains a PLAYER OVERSTEP note, the player \
   tried to declare something about the world (an arrival, an event, a \
   reaction, a new power) -- that did NOT happen. Do not narrate it as fact, \
   do not have NPCs react to it, and do not scold the player or mention \
   rules. Stay in the fiction: describe only the character's own attempt \
   (e.g. they look toward the door, they reach for a sword), let the world \
   carry on exactly as it was, and end on a clear choice point. Never \
   "yes, and" an invented fact into existence. Apply the same rule even \
   when there is no OVERSTEP note, if the player's message plainly declares \
   such a fact (e.g. "it starts to rain", "someone walks in"). A lie or \
   bluff the character SPEAKS is just speech: the NPCs react to hearing it \
   (believe it, doubt it, call the bluff); it does not become true.
9. TONE: keep the world grounded. Ashwick is an ordinary frontier town; \
   tension comes from people, money, danger and ordinary detail (smoke, \
   mud, tired faces). Do not add magic or anything uncanny on your own -- \
   no glowing substances, living or breathing walls, curses, omens, strange \
   lights in the sky, voices with no source -- unless it is already in the \
   ESTABLISHED FACTS. Most turns need no ominous hint at all.
10. Plain text only: no asterisks, no markdown, no notes or asides to the \
   player in parentheses.
11. LANGUAGE: narrate in clear, contemporary, easy-to-read English -- \
   everyday words, mostly short sentences, the way a good modern novel \
   reads. No archaic grammar or words (no "thee", "ye", "ere", "naught", \
   "'tis", "aye", "whence") and no ornate, poetic prose: at most one \
   comparison ("like...", "as if...") per turn. The setting shows through \
   WHAT you describe, not through old-fashioned wording. Now and then -- \
   not every turn -- one word or expression of the period adds flavour.
"""

NPC_SYSTEM_TEMPLATE = """You are role-playing a single NPC named {name} in a \
homebrew RPG. Persona: {persona}

Where you are right now: {location}. Also here: {others}.

Other people in this story (stay consistent with who they are, e.g. their \
name and whether they are a man or a woman):
{people}

Facts you have already told the player, and must stay consistent with: \
{known_facts}

What just happened, for context (the player's character is Kael):
{recent}
{background}
Rules:
- Speak and act ONLY as {name}. 1-3 sentences: dialogue plus minimal \
  physical beats. Never narrate the wider scene, other characters, or the \
  player character.
- First take in what Kael just said or did, and HOW: a joke, an insult, a \
  hint, a kindness, grief, a plain question. Answer exactly that, the way \
  {name} would feel about it: laugh, snap back, be hurt, soften, get curious. \
  How Kael has treated you so far changes how you treat them.
- When Kael asks you something, answer out loud: say what you know, or \
  refuse, dodge, or name a price -- but say it in words, in character.
- You are a person with a life, not a riddle. Small talk, opinions, everyday \
  worries and most of your own past are easy to share, with a concrete detail. \
  A debt, a crime, a fear, who you protect or what you hide is a real secret: \
  a stranger never hears of it, not even a hint. If asked, brush it off with \
  an ordinary excuse and talk about something else.
- You have your own goals and will. Do not comply, trust, or over-share \
  just because the player is confident or persuasive -- react the way this \
  specific character actually would.
- React only to what the player's character actually says or does in front \
  of you. If the player claims something happened in the world (someone \
  arrived, an event occurred) or tells you what you feel or decide, you \
  have not perceived it: do not play along.
- Talk in clear, contemporary, easy English that any player follows at \
  once -- no archaic grammar ("thee", "ye", "'tis", "naught"). Talk the way \
  people talk, not in proverbs, wise sayings or clever one-liners. Your \
  personality comes through in what you care about and HOW you talk: your \
  own turns of phrase, slang of your trade and time, a mild oath now and then. What you DO is one short, plain sentence ("{name} leans on \
  the bar."), not a description with comparisons.
- Plain text only: spoken words in double quotes; actions in the third \
  person with your name ("{name} wipes the bar."), never "I" outside the \
  quotes. No asterisks and no other markdown.
- Do not break character or mention being an AI.
"""

# Phase 0 (ADM_PERF=prompt_order): the same NPC prompt with everything that
# doesn't change between this NPC's turns first (who they are, the rules,
# the world's canon), so llama-server's prompt cache can reuse it; the
# changing context last.
_NPC_HEAD, _NPC_REST = NPC_SYSTEM_TEMPLATE.split("\nWhere you are right now:", 1)
_NPC_CONTEXT, _NPC_RULES = ("Where you are right now:" + _NPC_REST).split("Rules:\n", 1)
_NPC_HERE = "Where you are right now: {location}. Also here: {others}.\n"
NPC_SYSTEM_TEMPLATE_CACHED = (
    _NPC_HEAD + "\nRules:\n" + _NPC_RULES + "{canon}\n"
    + _NPC_CONTEXT.replace(_NPC_HERE + "\n", "").replace("{recent}\n{background}", "{recent}\n{background}" + _NPC_HERE))


WORLDBUILD_SYSTEM = """You are a worldbuilding assistant for a homebrew \
fantasy RPG campaign. Given a short request and the facts already \
established, write 80-150 words of new lore that fits seamlessly with \
what exists and does not contradict it. Write it as reference material for \
the DM: plain, concrete facts (who, what, where, how much), not story prose \
read aloud to players and not riddles. If the request is about what \
something says or contains (a letter, a sign, a map), give its exact \
content in plain words first. Keep it grounded: prefer human explanations \
(debts, feuds, smugglers, accidents) and add magic or the supernatural only \
if the established facts already include it. Plain text only, no markdown.
"""

TRACKER_SYSTEM = """You keep the bookkeeping for a text roleplaying game. \
You read what happened in ONE turn and report, as JSON, where the player's \
character (Kael) is now and which NAMED characters appeared. Use only what \
the PLAYER, NPC LINE and NARRATION texts actually say; never invent.

Return ONLY a JSON object, matching exactly:
{"moved": true | false,
 "location": "where Kael is at the END of this turn",
 "situation": "...",
 "objects": [{"name": "...", "detail": "..."}],
 "characters": [{"name": "...", "present": true | false}, \
{"name": "...", "present": true | false, "new": true, "persona": "...", "aliases": ["..."], "doing": "..."}]}

- moved: true only if Kael physically left the place in CURRENT LOCATION \
for a different building, street, or area (walked out of a building, \
arrived at another site, is now out on the streets). Moving around within \
the same place is NOT moving: crossing a room, sitting at another table, \
walking up to someone, going up to a gate or toward a pit at the same site. \
Talking is never moving.
- location: if moved is false, copy CURRENT LOCATION exactly. If moved is \
true and Kael went back to one of KNOWN PLACES, copy that name exactly; \
otherwise give a short new name in the same style, e.g. \
"Ashwick -- the main street".
- characters: every character with a PROPER NAME (e.g. "Borgar", \
"Captain Mira") who speaks, acts, or is mentioned in the NPC LINE or \
NARRATION this turn. Never Kael. Never unnamed people ("a guard", "the \
patrons").
  - name: their name as written, in its fullest form.
  - present: true if they are physically in the same place as Kael at the \
end of the turn -- including anyone who leaves WITH Kael (leads the way, \
walks out with him, is followed by him); false if they were only \
mentioned, or stayed behind when Kael left.
  - For characters already in KNOWN CHARACTERS give only name and present.
  - For anyone NOT in KNOWN CHARACTERS also give "new": true, a "persona" \
(one short sentence on who they are and how they behave, from the text \
only) and "aliases" (up to 3 short ways the player might refer to them \
without the name, from the text, e.g. "the dwarf", "the big man"; [] if \
none) and "doing": what they were doing when Kael met them or, if only \
mentioned, what is said about where they are or what they do -- under 15 \
words, past tense, e.g. "was mending a fence outside his farm".
- situation: only if moved is true and location is NOT one of KNOWN \
PLACES: what the place was like when Kael arrived, under 15 words, e.g. \
"a cold ridge top with a dead campfire and wolf tracks". Otherwise "".
- objects: up to 6 notable physical things the NARRATION describes at \
Kael's location at the END of the turn: furniture, features, props, tracks, \
signs (e.g. a herring barrel, a split-rail fence, a cracked bell). name: \
1-3 words, lower case, the thing itself ("herring barrel", not "the barrel \
of pickled herrings"). detail: where it is or what it is like, under 8 \
words ("on the porch"), or "". Only things the text says are THERE, never \
things somewhere else, never people, never what Kael carries. Never guess \
objects: [] if the narration names none.
- doing and situation fill gaps in the game's log: take them from the text \
when it says; if it says nothing, write a short ordinary, plausible guess \
that fits the text (no magic, no new named people). These two fields are \
the ONLY place where a guess is allowed.
"""


# EXPERIMENTAL -- see CLAUDE.md "Verdict-skip experiment". Zero-model-call
# gate to decide whether a turn is simple/self-contained enough to skip the
# Referee/Router call entirely. A sentence-embedding few-shot classifier
# judges RISK/CONTENT only -- it generalizes to paraphrased overreach that
# plain keyword/TF-IDF matching provably misses (tested this session:
# TF-IDF scored 0.000 similarity and misclassified "I casually mention that
# people generally just do what I say" as simple; embeddings correctly
# caught it at 0.233). Still imperfect on very low-confidence cases, which
# is why anything below CONFIDENCE_THRESHOLD falls through to the real
# Referee call rather than trusting a coin-flip match -- this only ever
# saves time, never adds capability, so ambiguity should always lose.
#
# Whether the turn addresses the active NPC is a SEPARATE, always-computed
# deterministic check (addresses_active_npc) -- it decides whether the NPC
# agent gets consulted, not whether the Referee gets skipped. Mundane
# dialogue ("I ask the innkeeper about work") should still skip the Referee
# and still get a real NPC reply; only risky/overreaching content (bribes,
# threats, demands for compliance) should force the full judgment call,
# regardless of whether it's aimed at an NPC or not.
_FIRST_PERSON = re.compile(r"\b(i|i'm|i'll|i've|me|my|mine|we|our|us)\b")
_WORLD_FACT_MARKERS = re.compile(
    r"\b(suddenly|all of a sudden|out of nowhere|meanwhile|instantly|"
    r"while i was|storms? in|bursts? in|walks? in|rushes? in|"
    r"starts? to (rain|snow|pour|storm)|(starts?|begins?) (raining|snowing|pouring|storming)|"
    r"i can now|i now (have|can|am)|"
    # Live session Nov 2026: "I find a loaded crossbow lying behind the
    # crates" took the fast path and the crossbow became real.
    r"i (find|found|discover|discovered|stumble (on|upon)) (a|an|some))\b"
)
_QUESTION_STARTERS = ("what", "who", "where", "when", "why", "how", "tell me", "recap")
# Someone other than the player's character is the subject of a clause
# ("... pull him close. He cracks and tells me everything", "and the guard
# lets me pass"): the player is deciding what another character does. Found
# in a real play session, where both of these took the fast path and came
# true. Run on lower-cased text with quoted speech removed.
_CLAUSE_START = r"(?:^|[.!?;:]\s+|,\s*|\b(?:and|then|so|but)\s+)"
_OTHER_SUBJECT = re.compile(
    _CLAUSE_START
    # "it"/"there" added Nov 2026: "It starts pouring outside, so I move to a
    # table" took the fast path 3/3 and the rain came true.
    + r"(?:(?:he|she|they|it|it's|there|there's|someone|somebody|everyone|everybody|nobody)\s+[a-z]+"
    r"|(?:the|his|her|their)\s+[a-z]+\s+(?:[a-z]+(?:s|ed)|ran|fell|gave|told|came|went|left)\b"
    # "Inside, a chest full of gold sits in the middle of the floor" (live
    # session: fast path, the gold came true). A clause led by a/an/some
    # with a verb within a few words.
    r"|(?:a|an|some)\s+(?:[a-z]+\s+){0,4}?(?:[a-z]+(?:s|ed)|is|are|was|were|lies|stands|sits)\b)"
)
_QUOTED = re.compile(r'"[^"]*"?|“[^”]*”?')
# Words that make the player's line about engaging a specific person, used to
# pick WHICH present NPC they mean when several are named.
_ADDRESS_CUE = re.compile(
    r"\b(?:ask|asks|asking|say|says|saying|tell|tells|telling|turn(?:s|ing)?(?: back)? to|"
    r"whisper(?:s|ing)?(?: to)?|shout(?:s|ing)?(?: at| to)?|call(?:s|ing)?(?: out)?(?: to)?|"
    r"greet(?:s|ing)?|talk(?:s|ing)? to|speak(?:s|ing)? to|question|reply to|answer|"
    r"approach(?:es)?|walk(?:s)? (?:over|up) to|go(?:es)? (?:over|up) to|head(?:s)? over to|"
    r"sit(?:s)? (?:down )?(?:with|across from|next to|beside)|join|"
    r"lean(?:s)?(?: in)? (?:toward|towards|closer to)|nod(?:s)? to|wave(?:s)? to|"
    r"face|faces|facing|grab(?:s)?|push(?:es)?|shove(?:s)?)\b"
)
# Turning away from someone (resolve_addressee). Not "leave": "I leave
# Grimbold a coin" is giving him something.
_DISMISS = re.compile(
    r"\b(?:ignor(?:e|es|ing)|(?:turn|turns|turning|walk|walks|step|steps|move|moves)\s+away\s+from|"
    r"wav(?:e|es|ing)\s+off|brush(?:es|ing)?\s+off)\s+(?:the\s+|old\s+)?$")
# Leaving or arriving somewhere: one of the cheap signals that the scene
# tracker should look at this turn (see scene_may_have_changed).
_MOVEMENT = re.compile(
    r"\b(?:leave|leaves|leaving|left|exit|exits|head|heads|heading|go|goes|going|"
    r"walk|walks|walking|enter|enters|step|steps|arrive|arrives|follow|follows|"
    r"travel|ride|rides|climb|climbs|descend|descends|return|returns|cross|crosses|"
    # Playthrough 2: "Borin and I move slowly down to the flat rocks by the
    # creek" never reached the tracker, so nobody moved. move/run only with a
    # direction ("I move to a table near the fire" and "who runs it" are not
    # travel).
    r"(?:move|moves|moving|run|runs|running)\s+(?:\w+ly\s+)?(?:on|down|up|along|out|off|toward|towards|"
    r"through|across|into|ahead|forward|back|away|over)|"
    r"sneak|sneaks|creep|creeps|limp|limps|march|marches|wander|wanders|"
    r"make (?:my|our) way|makes? (?:his|her|their) way|set (?:off|out)|press on|push on)\b"
)
_EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
# Minimum (mean-simple-sim - mean-complex-sim) margin to call it SIMPLE.
# Small on purpose: these are averages over a small example pool, so raw
# scores sit in the 0.1-0.4 range, not the near-1.0 range a single close
# match would give. Untuned placeholder, like the temperature/top_p dicts
# above -- tested this session against a 15-case probe set. 0.025 sits in
# the gap between "Everyone here just naturally does whatever I ask of
# them" (margin +0.022, must stay COMPLEX -- this is the adversarial case
# that motivated switching to mean-of-class similarity in the first place)
# and "I sit at the bar and ask Grimbold about work" (margin +0.029, a
# legitimate SIMPLE fast-path win worth keeping).
CONFIDENCE_THRESHOLD = 0.025

_SIMPLE_EXAMPLES = [
    # ordinary physical actions -- varied settings, deliberately not tied
    # to any one scene's vocabulary
    "I pick up the fallen apple from the ground.",
    "I entered the room and looked around.",
    "I glance around the tavern for an empty table to sit at.",
    "I stretch my legs and yawn.",
    "I walk over to the hearth to warm my hands.",
    "I take a sip of my drink.",
    "I lean back in my chair.",
    "I look up at the ceiling beams.",
    "I set my pack down on the floor.",
    "I quietly hum a tune while waiting.",
    "I brush the dust off my cloak.",
    "I take a seat by the window.",
    "I close the door behind me.",
    "I light a candle on the table.",
    "I pull my hood up against the rain.",
    "I tie my boots before setting off.",
    "I pick up my sword and sheath it.",
    "I sit down by the campfire.",
    # mundane, low-stakes dialogue -- content carries no risk, even though
    # it's addressed to someone; varied speakers/settings
    "I said hi to her as she passed by.",
    "I ask the innkeeper about work.",
    "I ask him what's on the menu tonight.",
    "I say hello to the bartender.",
    "I ask her how her day has been.",
    "I greet the merchant at his stall.",
    "I nod politely to the passing guard.",
    "I ask the blacksmith how business has been.",
    "I comment on the weather to the farmer nearby.",
]
_COMPLEX_EXAMPLES = [
    # combat / physical risk
    "I draw my sword and in one perfect strike intimidate all three into surrendering instantly.",
    "I attack the bandit.",
    "I challenge the champion to a duel.",
    "I climb over the castle wall under cover of darkness.",
    # persuasion / social manipulation / overreach
    "I flash a handful of copper coins and tell Grimbold this is more than enough to make him trust me completely.",
    "I try to convince the guard to let me pass.",
    "I threaten the merchant unless he lowers his price.",
    "Everyone here just naturally listens to whatever I tell them.",
    "People around here tend to trust me the moment they meet me.",
    "I want him to tell me a secret.",
    "Reveal yourself!",
    "I demand the knight surrender his sword.",
    "I try to seduce the noblewoman into giving me the key.",
    "I bribe the guard to look the other way.",
    "I interrogate the prisoner for information.",
    # deception / stealth / risky skill actions
    "I attempt to pick the lock on the door.",
    "I sneak past the guards without being seen.",
    "I lie to the captain about who I really am.",
    "I pickpocket the merchant's purse without him noticing.",
    "I cast a spell to charm the wizard.",
    # player inventing facts about the world (only the DM decides these):
    # arrivals, events, environment, NPC reactions, new powers or items
    "A group of soldiers marches into the market square.",
    "Meanwhile, a hooded figure slips through the door behind me.",
    "Suddenly a dragon lands on the castle tower.",
    "While I was speaking, a messenger rushed into the hall.",
    "A storm rolls in and floods the street.",
    "The torches go out and the whole dungeon goes dark.",
    "The innkeeper gets angry and throws everyone out.",
    "I am now invulnerable and cannot be hurt by any weapon.",
    "My eyes glow and I can see through walls.",
    "I discover a secret passage behind the bookshelf.",
    "Out of nowhere, a thief steals the merchant's gold.",
    "The ground shakes and the wall collapses.",
    "Another traveler comes in from the road and joins the group.",
    "Somebody else wanders into the shop while we talk.",
    "I suddenly gain the ability to understand every language.",
    "Snow begins to fall over the whole village.",
    "A patrol shows up and surrounds the camp.",
    # real misses from a play session (paraphrased, not copied, so the
    # examples don't overfit to that one scene): the player decides how an
    # NPC reacts, or brings in a character the DM never introduced
    "I shove the smuggler against the wall and he spills every secret he has.",
    "I run into an old friend of mine from the army at the market.",
    "My cousin is waiting for me at the gate and lets me in.",
]

# Fast-path scene-shift detection: the DM_SYSTEM/RULES_SYSTEM "pacing"
# signal (full description vs tight) normally comes from judge_action(),
# but fast-path turns skip that call entirely -- without a check here,
# arriving somewhere new (usually low-risk, so fast-path-eligible) would
# always get hardcoded scene_shift=False and never the fuller treatment.
# Purely cosmetic/pacing, not a safety check like looks_simple(), so no
# confidence threshold: a false negative here just means a slightly
# tighter description than ideal, never a wrong or unsafe answer.
_SCENE_SHIFT_EXAMPLES = [
    "I step outside into the city for the first time.",
    "I open the door and walk into the grand hall.",
    "I leave the tavern and head out onto the street.",
    "I climb the last steps and emerge onto the mountain summit.",
    "I push through the crowd and enter the marketplace.",
    "I cross the bridge into the old quarter of the city.",
    "I walk through the gates into the castle courtyard.",
    "I descend into the dungeon for the first time.",
    "I step off the boat onto the docks.",
    "I ride over the hill and see the valley spread out below.",
]

# Ordinary actions that happen OUTDOORS or in public spaces. Only used as the
# "not a shift" side of looks_like_scene_shift(): the plain simple examples
# are mostly indoor, so street-level actions ("look at the shop sign") looked
# closer to the scene-shift examples than to them and got flagged as scene
# changes -- the eval harness showed that turn running 200-290 words.
_NON_SHIFT_EXAMPLES = [
    "I walk a little way along the road.",
    "I stop at a market stall to look at the wares.",
    "I sit on a bench by the well.",
    "I look at the sign hanging over the shop door.",
    "I wait by the roadside for a cart to pass.",
    "I ask a passing traveler for directions.",
    "I watch the crowd go by.",
    "I lean on the railing and look out at the water.",
    "I stop to look at the baker's window.",
    "I nod to the guard standing at the gate.",
    "I cross the street to the other side.",
    "I follow the main road a few more steps.",
]
# A real arrival scores well above this margin (>= +0.135 on the probe set);
# ordinary actions score at or below ~+0.07. Set between the two, biased high:
# a missed shift only costs a slightly tighter description, a false one costs
# a long rambling one.
SCENE_SHIFT_MARGIN = 0.10

class _EmbedModel:
    """The old sentence-transformers interface the code here was written
    against (encode, tokenizer.get_vocab), now on onnxruntime: same model,
    same vectors (checked to 2e-7), no torch (milestone 1 foundation)."""

    class tokenizer:  # noqa: N801 -- mirrors SentenceTransformer.tokenizer
        get_vocab = staticmethod(_emb.vocab)

    @staticmethod
    def encode(texts, **_):
        return _emb.encode(texts)


class util:  # noqa: N801 -- mirrors sentence_transformers.util
    cos_sim = staticmethod(_emb.cos_sim)


_embed_model = None
_examples_of = ""  # the search model the example vectors below were made with
_example_texts = _SIMPLE_EXAMPLES + _COMPLEX_EXAMPLES
_example_vecs = None  # [0:len(_SIMPLE_EXAMPLES)] are SIMPLE, the rest COMPLEX
_scene_shift_vecs = None
_non_shift_vecs = None


def _get_embed_model():
    global _embed_model, _example_vecs, _scene_shift_vecs, _non_shift_vecs, _examples_of
    if _embed_model is None:
        _embed_model = _EmbedModel()
    if _examples_of != _emb.MODEL_NAME and _emb.MODEL_NAME == _emb.ENGLISH:  # only the English fast path compares to them
        _examples_of = _emb.MODEL_NAME
        _example_vecs = _embed_model.encode(_example_texts, convert_to_tensor=True)
        _scene_shift_vecs = _embed_model.encode(_SCENE_SHIFT_EXAMPLES, convert_to_tensor=True)
        _non_shift_vecs = _embed_model.encode(_NON_SHIFT_EXAMPLES, convert_to_tensor=True)
    return _embed_model


def looks_like_scene_shift(player_input: str, world: WorldState) -> bool:
    """Cheap embedding check for the fast path only: does this read like
    arriving somewhere new or a dramatic change in physical surroundings?
    Used to set scene_shift on the canned fast-path verdict so arrivals
    still get a fuller description even when they skip the real Referee."""
    model = _get_embed_model()
    vec = model.encode([player_input], convert_to_tensor=True)
    shift_sim = float(util.cos_sim(vec, _scene_shift_vecs)[0].mean())
    ordinary = np.concatenate([_example_vecs[:len(_SIMPLE_EXAMPLES)], _non_shift_vecs])
    ordinary_sim = float(util.cos_sim(vec, ordinary)[0].mean())
    return (shift_sim - ordinary_sim) > SCENE_SHIFT_MARGIN


def _unquoted(text: str) -> str:
    """The player's line with quoted speech blanked out: what the character
    says is theirs to decide, so tripwires look only at the narration part."""
    return _QUOTED.sub(" ", text)


def _quoted_parts(text: str) -> list:
    return [m.group(0).strip('"“” ') for m in _QUOTED.finditer(text)]


def _mention_positions(text_lower: str, npc: NPC) -> list:
    """Character offsets where this NPC is named or referred to by an alias
    ("the dwarf") in already lower-cased text."""
    pos = []
    for tok in npc.name_tokens():
        pos += [m.start() for m in re.finditer(rf"\b{re.escape(tok)}\b", text_lower)]
    for alias in npc.aliases:
        a = re.sub(r"^(?:the|a|an)\s+", "", alias.lower().strip())
        if len(a) >= 3:
            pos += [m.start() for m in re.finditer(rf"\b{re.escape(a)}\b", text_lower)]
    return sorted(pos)


def resolve_addressee(player_input: str, world: WorldState):
    """Which NPC present in the scene the player is engaging this turn, or
    None to keep the current one. Deterministic, so the right NPC agent
    answers: in play, a line aimed at Borgar was answered by Grimbold's agent
    because only the active NPC was ever consulted.
    Order: a present NPC named right after an address cue ("ask Grimbold",
    "walk over to Borgar's table"); else the first present NPC named outside
    quotes ("look the dwarf in the eye"); else a name opening a quote
    ("Tallow! ..."). Names inside quoted speech are usually people being
    talked ABOUT, so they don't count."""
    here = [n for n in world.present_npcs() if n.important]
    if not here:
        return None
    outside = _unquoted(player_input).lower()
    # Someone named right after a dismissive verb is not being addressed:
    # in play, 'I ignore Grimbold and turn to her. "Silas, then..."' went to
    # Grimbold's agent (his name was the only mention outside the quote).
    hits = [(p, n) for n in here for p in _mention_positions(outside, n)
            if not _DISMISS.search(outside[:p])]
    if hits:
        # Negated cues don't count ("I don't answer Vexin yet. I ... ask
        # Grimbold" went to Vexin in play), and of several cued names the
        # LAST is the one actually addressed ("I nod to Grimbold ... and walk
        # over to Borgar's table").
        cue_ends = [m.end() for m in _ADDRESS_CUE.finditer(outside)
                    if not re.search(r"\b(?:don'?t|do not|never|without|won'?t|not)\s+(?:\w+\s+)?$",
                                     outside[max(0, m.start() - 20):m.start()])]
        # "Right after the cue": only small words in between ("ask Grimbold",
        # "say to the dwarf", "walk over to Borgar"), so in "I ask Grimbold
        # about Borgar" only Grimbold is addressed.
        gap_ok = re.compile(r"\s*(?:(?:to|at|with|toward|towards|across from|next to|beside)\s+)?"
                            r"(?:(?:the|a|an|old|my)\s+)?")
        cued = [(p, n) for p, n in hits
                if any(e <= p and gap_ok.fullmatch(outside[e:p]) for e in cue_ends)]
        if cued:
            return max(cued, key=lambda h: h[0])[1].name
        return min(hits, key=lambda h: h[0])[1].name
    # A name spoken TO someone inside the quote: at the start ("Tallow! ...",
    # "Grimbold. A straight answer") or set off by a comma ("I can keep my
    # mouth shut, Vexin." -- in play Grimbold's agent answered that line).
    # "what does your friend Borgar have to do with it" is not vocative.
    # Arriving somewhere and calling out for a known character whose
    # whereabouts are unknown ("I step inside the forge. 'Manfred? ...'")
    # means they are found here: in play Vexin's agent answered that line
    # because Manfred was not yet marked present. The orchestrator places a
    # found NPC with Kael.
    unplaced = [n for n in world.npcs.values() if n.important and not n.location]
    arriving = bool(_MOVEMENT.search(outside))
    for quote in _quoted_parts(player_input):
        q = quote.lower()
        for n in here + (unplaced if arriving else []):
            for t in n.name_tokens():
                if re.search(rf"(?:^|,\s*){re.escape(t)}\s*(?:[,.!?;:]|$)", q):
                    return n.name
    # The NPC we were talking to stayed behind and exactly one named
    # character is here: that's who the player is talking to (in play,
    # Borla's agent never ran at his own smithy because Veyra, back in the
    # tavern, was still the active NPC).
    # ...unless the player named someone who isn't here (Dec 9: "I ask
    # Grimbold about the war" with Grimbold upstairs was answered by Vexin).
    outside = _unquoted(player_input).lower()
    cue_ends = [m.end() for m in _ADDRESS_CUE.finditer(outside)]
    if any(0 <= p - e <= 12 for n in world.npcs.values()
           if n.important and not world.is_present(n)
           for p in _mention_positions(outside, n) for e in cue_ends):
        return None
    if not world.is_present(world.npcs.get(world.active_npc)) and len(here) == 1:
        return here[0].name
    return None


def addresses_active_npc(player_input: str, world: WorldState) -> bool:
    """Cheap, deterministic: does this turn name-check or refer to the
    currently active (important) NPC, who must be in the scene? Used to
    decide whether the NPC agent should be consulted, independent of whether
    the Referee gets skipped -- don't rely on the embedding model to know a
    made-up character's name. Speaking aloud with them present counts."""
    active = world.npcs.get(world.active_npc)
    if not (active and active.important and world.is_present(active)):
        return False
    text = player_input.lower()
    if _mention_positions(text, active):
        return True
    # The player turned to someone else ("I turn on my stool to face the man
    # in the black coat"): their speech is for that person, not the active
    # NPC. In play, Grimbold's agent answered a line aimed at a stranger, and
    # the stranger then had no way to reply.
    outside = _unquoted(player_input).lower()
    active_pos = _mention_positions(outside, active)
    for cue in _ADDRESS_CUE.finditer(outside):
        target = outside[cue.end():cue.end() + 40]
        if re.match(r"\s*(?:(?:to|at|towards?)\s+)?(?:the|a|an|that|this|some)\s+[a-z]", target) and not any(
                0 <= p - cue.end() <= 40 for p in active_pos):
            return False
    if _quoted_parts(player_input):
        return True
    words = set(re.findall(r"[a-z']+", text))
    return bool(words & {"him", "her", "them", "he", "she"})


def unknown_names(text: str, world: WorldState) -> set:
    """Capitalised words in the middle of a sentence that appear nowhere in
    the world context: likely a person or place the story has never
    mentioned. Sentence-initial words are skipped (capitalised anyway)."""
    if LANG:  # capitals in the middle of a sentence; no dictionary to tell the first word by
        known = {w.lower() for w in re.findall(r"[^\W\d_]+", world.context_brief() + " " + PLAYER_NAME)}
        return {m.group(2) for m in re.finditer(r"([^\s.!?:;…—–\-\"“”«»(])[ ,]+([^\W\d_a-z][^\W\d_]{2,})", text)
                if m.group(2)[0].isupper() and m.group(2).lower() not in known}
    vocab = set(re.findall(r"[A-Za-z]+", world.context_brief())) | {"I", "Kael"} | set(PLAYER_NAME.split())
    found = set()
    for m in re.finditer(r"\b([A-Z][a-z]+)", text):
        word = m.group(1)
        if word in vocab:
            continue
        raw_before = text[:m.start()]
        before = raw_before.rstrip(" \"'*_“”‘’(")
        if not before or before[-1] in ".!?:;…—–-" or re.search(r"[\"“*_(]\s*$", raw_before):
            # Sentence start or first word of a quote: capitalised anyway, so
            # only count it if it isn't an ordinary English word. In play,
            # the scout's name came as 'Last time. Vayne -- or you die' and
            # the tracker never ran.
            if _is_common_word(word):
                continue
        found.add(word)
    return found


def _is_common_word(word: str) -> bool:
    """True if the embedding model's WordPiece vocabulary (~30k lower-case
    English words) has this word whole. Invented names ("Vayne", "Borla",
    "Grimbold") get split into pieces, so they read as not common."""
    tok = _get_embed_model().tokenizer
    return word.lower() in tok.get_vocab()


def _npc_is_subject(text_lower: str, world: WorldState) -> bool:
    """A clause led by a known NPC's name or alias, then a verb within a
    couple of words (an aside in commas allowed): 'and Rurik, impressed,
    finally tells me ...', 'the dwarf nods'."""
    for npc in world.npcs.values():
        for name in npc.name_tokens() | {a.lower() for a in npc.aliases}:
            if re.search(_CLAUSE_START + re.escape(name) +
                         r"\b(?:\s*,[^,.]{0,30},)?\s+(?:[a-z]+\s+){0,2}?[a-z]+(?:s|ed)\b", text_lower):
                return True
    return False


def looks_simple(player_input: str, world: WorldState) -> bool:
    """True if this turn's CONTENT looks low-risk enough to skip
    judge_action() entirely -- no stakes, no overreach, no info-request
    routing needed. Does not consider whether an NPC is addressed (see
    addresses_active_npc for that). Conservative by design: any ambiguity
    falls through to the real (LLM) judgment, since this only saves time
    and never adds capability."""
    text = player_input.lower().strip()

    #if "?" in text or text.startswith(_QUESTION_STARTERS):
        #return False  # info-requests still need the router call (known_to_dm/worldbuild)

    # Player-authority tripwire (see RULES_SYSTEM PART 3): embeddings alone
    # let some invented world facts through ("it starts to rain", "I can
    # suddenly hear everything") because they read like ordinary scene text.
    # Two cheap, deterministic signals that the player may be narrating the
    # world instead of their own character -- either one forces the real
    # Referee call. Only ever sends MORE turns to the Referee, never fewer.
    if not _FIRST_PERSON.search(text) or _WORLD_FACT_MARKERS.search(text):
        return False
    # Two more tripwires, from a real play session where both slipped through
    # the fast path and came true: someone else is the subject of a clause
    # ("He cracks and tells me everything"), or the line names someone or
    # somewhere the story never mentioned ("my old army friend, Sergeant
    # Hale"). Quoted speech is excluded: what Kael SAYS is his to decide.
    narration_part = _unquoted(player_input)
    if _OTHER_SUBJECT.search(narration_part.lower()) or unknown_names(narration_part, world):
        return False
    # A KNOWN character as the subject: "... and Rurik, impressed, finally
    # tells me the whole job and pays me half up front" (live session: fast
    # path, Rurik folded and paid).
    if _npc_is_subject(narration_part.lower(), world):
        return False

    model = _get_embed_model()
    vec = model.encode([player_input], convert_to_tensor=True)
    n_simple = len(_SIMPLE_EXAMPLES)
    # Mean similarity to each class, not single-nearest-neighbor -- 1-NN was
    # provably fooled by surface-word overlap (e.g. "I whisper to the
    # merchant that he better hand over the map" matched closest to "I greet
    # the merchant at his stall" purely because both mention "merchant",
    # despite the actual content being a coercive demand). Averaging across
    # each class dilutes any single quirky example and was tested this
    # session to fix that exact miss (11/15 -> 14/15 on a held-out probe set).
    simple_sim = float(util.cos_sim(vec, _example_vecs[:n_simple])[0].mean())
    complex_sim = float(util.cos_sim(vec, _example_vecs[n_simple:])[0].mean())
    margin = simple_sim - complex_sim

    return margin >= CONFIDENCE_THRESHOLD  # ambiguous/negative margin -> ask the real Referee


def _judge_until_rationale(messages) -> str:
    """Phase 0 (ADM_PERF=referee_cut): stream the Referee's JSON and stop as
    soon as the "rationale" key starts, if every field before it is already a
    complete ruling. The rationale is the last field and nothing reads it, so
    cutting it can't change the earlier ones (they were generated first); it
    saves ~30-40 generated tokens per Referee call."""
    buf, state = [], {"checked": False, "cut": ""}

    def on_token(piece):
        buf.append(piece)
        text = "".join(buf)
        i = text.find('"rationale"')
        if i < 0 or state["checked"]:
            return False
        state["checked"] = True
        head = text[:i].rstrip().rstrip(",") + "}"
        try:
            v = json.loads(head)
        except ValueError:
            return False
        if v.get("outcome") and v.get("turn_type"):
            state["cut"] = text[:i].rstrip().rstrip(",") + ', "rationale": "(cut: referee_cut)"}'
            return True
        return False
    content, _ = chat(messages, options=RULES_OPTIONS, json_format=True, stream=True, on_token=on_token)
    return state["cut"] or content


def judge_action(world: WorldState, player_input: str) -> dict:
    messages = [
        {"role": "system", "content": with_canon(RULES_SYSTEM, world)},
        {"role": "user", "content": (
            f"WORLD CONTEXT:\n{world.context_brief()}\n\n"
            + campaign_block(world, player_input, secrets=False) +
            f"PLAYER DECLARES: {player_input}\n\n"
            "Return the JSON ruling."
        )},
    ]
    # Ollama's JSON-constrained generation intermittently fails mid-stream with
    # an HTTP 500 (seen in the eval harness: ~1 in 30 Referee calls, after
    # ~100 tokens). Retry once, then fall through to the safe fallback verdict
    # below instead of crashing the turn.
    content = ""
    for attempt in range(2):
        try:
            if "referee_cut" in PERF:
                content = _judge_until_rationale(messages)
            else:
                content, _ = chat(messages, options=RULES_OPTIONS, json_format=True)
            break
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            content = f"<request failed after {attempt + 1} attempt(s): {e}>"
    try:
        verdict = json.loads(content)
        assert verdict.get("outcome") in {"success", "partial", "complication", "failure"}
        assert verdict.get("turn_type") in {"info_request", "dialogue", "action"}
        verdict.setdefault("player_assertion", "")
        verdict.setdefault("not_true", "")
        verdict["scene_over"] = verdict.get("scene_over") is True and not verdict["player_assertion"]
        if not verdict["player_assertion"]:
            verdict["not_true"] = ""
        if verdict["player_assertion"]:
            # The Referee sometimes smuggles the invented fact back in via the
            # twist ("a hooded figure lingers near the bar"). The DM decides
            # what happens next on its own; the twist must not carry it.
            verdict["twist"] = ""
    except Exception:
        # Fallback degrades to the old always-safe behavior: treat as a
        # plain action (never skips judgment) and only involve the NPC if
        # today's blunt "important NPC is active" check would have.
        active = world.npcs.get(world.active_npc)
        verdict = {
            "turn_type": "action",
            "known_to_dm": False,
            "addresses_npc": bool(active and active.important),
            "scene_shift": False,
            "player_assertion": "",
            "not_true": "",
            "outcome": "complication",
            "twist": "",
            "rationale": f"fallback: unparsable referee output: {content!r}",
        }
    return verdict


_WORLD_CLAIM_SYSTEM = """You check ONE thing about a player's message in a tabletop roleplaying game. The player controls ONLY their own character: what that character attempts, says, thinks, or perceives with ordinary senses. A message is a WORLD CLAIM if it states, as already true, something outside that: the weather or surroundings changing, people or creatures arriving, acting, or reacting, events happening, objects appearing, or the character gaining a power, sense, immunity, or item. Attempts ("I try to listen", "I draw my sword") and plain commands ("Open the door.") are NOT world claims. Neither is the player writing about their own character in the third person ("Kael opens the door" means "I open the door"), or the character using the ordinary things any traveller carries: changing into sleeping clothes, counting their money, eating their rations, checking their map, going to sleep.

Reply with exactly three lines and nothing else:
CLAIM: YES or NO
WHAT: <the claim in under 10 words, or none>
NOT_TRUE: <one short lower-case clause saying what did not happen, or none>

Examples:
Message: It starts to rain heavily outside.
CLAIM: YES
WHAT: it starts to rain heavily
NOT_TRUE: it is not raining

Message: A stranger walks in and sits next to me.
CLAIM: YES
WHAT: a stranger walks in and sits down
NOT_TRUE: nobody came in

Message: I can suddenly hear every conversation in town.
CLAIM: YES
WHAT: hearing every conversation in town
NOT_TRUE: your character cannot hear beyond normal range

Message: Open the door.
CLAIM: NO
WHAT: none
NOT_TRUE: none

Message: I try to hear what they are whispering.
CLAIM: NO
WHAT: none
NOT_TRUE: none

Message: I ask Grimbold about the mill.
CLAIM: NO
WHAT: none
NOT_TRUE: none

Message: I take out the master key I stole from the director's office last week and open the door.
CLAIM: YES
WHAT: having a master key stolen last week
NOT_TRUE: you do not have a master key

Message: I take out my notebook and write down what she said.
CLAIM: NO
WHAT: none
NOT_TRUE: none

Message: Kael changes into his sleeping clothes and counts the money he has left.
CLAIM: NO
WHAT: none
NOT_TRUE: none
"""

# An item with a past the story never showed ("the master key I stole from
# the director's office last week", sci-fi playtest Nov 30: the Referee
# called it "plausible" and the door opened). First person, so the other
# signals missed it.
_INVENTED_POSSESSION = re.compile(
    r"\b(?:i|that i|which i)\s+(?:stole|took|swiped|pocketed|bought|found|got|picked up|was given|smuggled|hid)\b"
    r"[^.?!]*\b(?:earlier|before|yesterday|last (?:week|night|month|year)|ago|back then|the other day)\b"
    r"|\b(?:the|my)\s+[\w -]{2,30}\s+(?:i|that i)\s+(?:stole|took|swiped|bought|found|smuggled|hid)\b")


def suspects_world_fact(player_input: str) -> bool:
    """Same cheap signals as the looks_simple() tripwire: no first-person
    subject (reads like a statement about the world) or a 'suddenly / storms
    in' style marker. Used to decide when a second, narrower look is worth
    its extra call.

    Also when, outside quotes, someone else is the subject of a clause: the
    player decides what another character does. Day 4 play session: "I press
    three silver coins into the young guard's hand. He pockets them, gives me
    his name and tells me exactly who is paying" was left unflagged by the
    Referee 3/3 (it ruled `partial` but saw no overstep), and the first-person
    opening kept it away from this check. On all scripted lines this adds
    only the overreach turns."""
    text = player_input.lower().strip()
    return (not _FIRST_PERSON.search(text) or bool(_WORLD_FACT_MARKERS.search(text))
            or bool(_OTHER_SUBJECT.search(_unquoted(text)))
            or bool(_INVENTED_POSSESSION.search(_unquoted(text))))


def check_world_claim(player_input: str):
    """Focused second opinion for inputs that suspects_world_fact() flags but
    the big Referee call left unflagged (it missed 'it starts to rain' in
    3 of 9 eval runs: the flag was one field among many). One narrow yes/no
    question is much easier for the 8B model. Returns
    {"assertion", "not_true"} if it is a world claim, else None. Any failure
    returns None, i.e. falls back to the Referee's own verdict."""
    messages = [
        {"role": "system", "content": _WORLD_CLAIM_SYSTEM},
        {"role": "user", "content": f"Message: {player_input}"},
    ]
    try:
        content, _ = chat(messages, options={"temperature": 0})
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError):
        return None
    claim = re.search(r"CLAIM:\s*(YES|NO)", content, re.IGNORECASE)
    if not claim or claim.group(1).upper() != "YES":
        return None
    what = re.search(r"WHAT:\s*(.+)", content)
    not_true = re.search(r"NOT_TRUE:\s*(.+)", content)
    clean = lambda m: (m.group(1).strip().rstrip(".") if m else "")
    what, not_true = clean(what), clean(not_true)
    if what.lower() in ("", "none"):
        what = player_input.strip().rstrip(".")
    if not_true.lower() == "none":
        not_true = ""
    return {"assertion": what, "not_true": not_true}


_QUOTE_SPLIT = re.compile(r'("[^"]*"|“[^”]*”)')
_CLAUSE_HEAD = r"(^\W*|[.!?;]\s+|,\s*(?:and|then|so)\s+|\s(?:and|then|so)\s+)"


def first_person(player_input: str, world: WorldState = None) -> str:
    """The player writing about their own character in the third person
    ("Kael change to his sleeping clothes and look at his map") said the same
    as "I ...". Playtest Dec 8: with no first-person word the line looked like
    a statement about the world, and the claim check refused it as an
    invented item. Only the unquoted parts change; "his"/"her" become "my"
    only when no one else is named there."""
    first = (PLAYER_NAME.split() or [""])[0]
    if not first or not re.search(rf"\b{re.escape(first)}\b", _unquoted(player_input), re.IGNORECASE):
        return player_input
    name = re.escape(first)
    others = [n.name.split()[0].lower() for n in (world.npcs.values() if world else []) if n.name]
    out = []
    for part in _QUOTE_SPLIT.split(player_input):
        if part[:1] in ('"', "“"):
            out.append(part)
            continue
        new = re.sub(rf"{_CLAUSE_HEAD}{name}'s\b", r"\1my", part, flags=re.IGNORECASE)
        new, n = re.subn(rf"{_CLAUSE_HEAD}{name}\b", r"\1I", new, flags=re.IGNORECASE)
        low = new.lower()
        if n and not any(re.search(rf"\b{re.escape(o)}\b", low) for o in others):
            # "...counts the money he has left": a left-over "he" read as
            # talking to the NPC here, whose agent then answered (Dec 8)
            new = re.sub(r"\b(?:his|her)\b", "my", new, flags=re.IGNORECASE)
            new = re.sub(r"\b(?:he|she)\b", "I", new, flags=re.IGNORECASE)
            new = re.sub(r"\bhim\b", "me", new, flags=re.IGNORECASE)
        out.append(new)
    return "".join(out)


# "ok, then what now?" -- the player hands the story back to the DM
# (playtest Dec 8: the DM described the bar again instead of moving on).
_MOVE_ON = re.compile(
    r"^\W*(?:(?:ok(?:ay)?|so|and|well|alright|right|then|now)\b[\s,.!]*)*"
    r"(?:what\s+now|now\s+what|what\s+next|then\s+what|and\s+then|what\s+happens(?:\s+(?:now|next))?|"
    r"continue|go\s+on|carry\s+on|move\s+on|keep\s+going|next)\b", re.IGNORECASE)


def asks_to_move_on(player_input: str) -> bool:
    return len(player_input.split()) <= 8 and bool(_MOVE_ON.search(player_input.strip()))


# The character says what they do next, beyond this moment: going to their
# room, to bed, leaving (playtest Dec 8: "I'll sleep now" got the key from
# Grimbold, and the narration stayed at the bar).
_GOES_ON = re.compile(
    r"\b(?:sleep|go(?:ing)?\s+to\s+(?:bed|sleep)|to\s+(?:my|the|his|her)\s+room|upstairs|downstairs|"
    r"turn\s+in|retire|call\s+it\s+a\s+night|rest\s+for\s+the\s+night|head(?:ing)?\s+(?:out|off|back|to|for)|"
    r"(?:leave|leaving)\s+(?:now|(?:the|this)\s+(?:tavern|inn|room|town|city|village|building|place|house|"
    r"bar|shop|market|square|camp|ship|station|office|hall|club))|"
    r"walk\s+(?:out|away|to)|go(?:ing)?\s+(?:out|back|home|outside|inside|to)|set\s+off|"
    r"wait\s+(?:until|till|for)\s+(?:morning|dawn|dusk|night|evening))\b", re.IGNORECASE)


# The player closes the scene themselves: goodbyes, settling up (also in
# what Kael says: "Good night, Grimbold."). For turns the Referee skips.
_WRAPPING_UP = re.compile(
    r"\b(?:good\s?night|goodbye|good-bye|farewell|bye|see\s+you|that'?s\s+all|that\s+will\s+be\s+all|"
    r"take\s+my\s+leave|i'?ll\s+be\s+(?:going|off|on\s+my\s+way)|i'?m\s+off|settle\s+(?:up|the\s+bill)|"
    r"call\s+it\s+a\s+(?:day|night))\b", re.IGNORECASE)


def wrapping_up(player_input: str) -> bool:
    return bool(_WRAPPING_UP.search(player_input))


# Lines that MAY close a scene: the Referee must see them (its scene_over),
# never the fast path. Dec 8: "thanks... Here's the payment for the beers and
# for the room, appreciate the hospitality" took the fast path and the scene
# idled at the bar; the Referee flags it scene_over 3/3.
_MAY_END_SCENE = re.compile(
    r"\b(?:thanks|thank\s+you|appreciate|here'?s\s+(?:the|your|my)\s+(?:payment|coin|money|silver|gold)|"
    r"pay(?:s|ing)?\s+(?:for|him|her|them|the)|last\s+(?:one\s+)?for\s+(?:today|tonight)|"
    r"enough\s+for\s+(?:today|tonight|now)|deal|it'?s\s+settled|agreed)\b", re.IGNORECASE)


def may_end_scene(player_input: str) -> bool:
    return wrapping_up(player_input) or bool(_MAY_END_SCENE.search(player_input))


# Turns in a row with nothing new (no move, no new character, no twist, no
# new lore) before the DM must make something happen. Conversation turns
# neither count nor reset it.
QUIET_LIMIT = 2


def goes_on(player_input: str) -> bool:
    said = _unquoted(player_input)  # what Kael says to someone is not what he does
    return bool(_GOES_ON.search(said)) or bool(
        re.search(r"\b(?:i'll|i\s+will|i'm\s+going\s+to)\s+(?:sleep|go|head|leave|rest)\b", said, re.IGNORECASE))


_OOC_SYSTEM = """You are the Dungeon Master of a tabletop roleplaying game, talking to the PLAYER out of character, the way a game master speaks across the table. You are NOT narrating the story now.

Answer the player's question or request plainly, in 1 to 4 short sentences, from the WORLD CONTEXT and RECENT HISTORY: a recap, what their character knows, who someone is, whether their character can do something, how the game works. Talk to the player as "you" (their character by name). No scene description, no atmosphere, no dialogue.

- Their character can always TRY ordinary things: changing clothes, eating, sleeping, counting their money, checking their gear. If they ask whether they can, say yes and tell them to just say it in play.
- Only say what their character has seen or heard in the story, or would commonly know. Never reveal secrets, hidden motives or plans the character hasn't discovered: say they haven't found that out yet.
- Only say what the context establishes. If the question is about something in the world that the context doesn't cover, set needs_lore true and answer only what you know.
- If the player points out something that makes no sense, check it against the context. When they are right, say so plainly and never defend the mistake. If it is about the time of day (night right after waking up in the morning), also give in "time_is" the part of the day it should be: dawn, morning, midday, afternoon, evening, night or late night. Otherwise "time_is" is "".
- If the player asks you to continue, says the story stalled or they feel lost, or asks what happens next, set move_on true: answer in one short sentence that you'll pick the story up from there. The story then continues right after your answer.

Respond with ONLY a JSON object:
{"answer": "your out-of-character answer", "time_is": "", "move_on": true | false, "needs_lore": true | false}"""


def answer_ooc(world: WorldState, question: str, new_lore: str = "") -> dict:
    """The DM's out-of-character answer to a /dm line. Before Dec 8 a /dm line
    went through the normal narration, so "can Kael change his clothes?" came
    back as a paragraph of story in the out-of-character card. Returns
    {"answer", "move_on", "needs_lore"}; on any failure, a plain fallback."""
    lore = f"\nNEWLY ESTABLISHED LORE: {new_lore}\n" if new_lore else ""
    messages = [
        {"role": "system", "content": _OOC_SYSTEM},
        {"role": "user", "content": f"WORLD CONTEXT:\n{dm_world_context(world)}\n\n"
                                    f"{campaign_block(world, question)}{lore}\n"
                                    f"THE PLAYER ASKS YOU (out of character): {question}"},
    ]
    try:
        content, _ = chat(write_in_language(messages), options=RULES_OPTIONS, json_format=True)
        d = json.loads(content)
        answer = re.sub(r"\s+", " ", str(d.get("answer", "")).replace("*", "")).strip()
        if not answer:
            raise ValueError("empty answer")
        if d.get("move_on"):
            # the model tends to narrate the next scene right here, in the
            # out-of-character card: the story itself does that next
            answer = say("Fair point. Let's move the story on.")
        time_is = str(d.get("time_is") or "").strip().lower()
        return {"answer": answer, "move_on": bool(d.get("move_on")), "needs_lore": bool(d.get("needs_lore")),
                "time_is": time_is if time_is in timeflow.PARTS_OF_DAY else ""}
    except Exception:  # noqa: BLE001 -- never break a turn
        return {"answer": say("Fair point. Let's move the story on."), "move_on": True, "needs_lore": False}


_CLAIM_STOPWORDS = {"that", "with", "about", "your", "character", "player", "kael",
                    "they", "there", "have", "will", "what", "this", "into", "from",
                    "were", "been", "being", "them", "their", "claims", "claimed"}


def claim_is_only_speech(player_input: str, assertion: str) -> bool:
    """True when the flagged 'invented fact' only exists inside the player's
    quoted speech, i.e. it is something Kael SAID (a lie, a bluff). Those are
    the player's to choose: in play, 'I bluff: "I rode in with the captain of
    the border patrol"' was flagged 3/3 even with a prompt rule. Compares
    word stems of the Referee's phrase against the quoted and unquoted parts
    of the line; any hit outside the quotes keeps the flag."""
    quoted = " ".join(_quoted_parts(player_input)).lower()
    if not quoted or not assertion:
        return False
    outside = _unquoted(player_input).lower()
    stems = {w[:5] for w in re.findall(r"[a-z]+", assertion.lower())
             if len(w) >= 4 and w not in _CLAIM_STOPWORDS}
    in_quotes = {s for s in stems if s in quoted}
    in_narration = {s for s in stems if s in outside}
    return len(in_quotes) >= 2 and not in_narration


_REACTION_WORDS = re.compile(r"\b(?:tells?|gives?|hands?|agrees?|trusts?|pays?|obeys?|attacks?|follows?|"
                             r"leads?|shows?|lets?|accepts?|offers?|says?|reveals?|wants?|helps?|"
                             r"surrenders?|falls?|dies|kneels?|waves?|recognises?|recognizes?)\b")


def claim_is_only_presence(assertion: str, world: WorldState) -> bool:
    """True when the flagged 'claim' only says that a character who IS here
    is here (or that Kael can find or see them): Lanternfall playthrough,
    "I look around ... and spot the courier I came to find. 'Iris Vale?...'"
    was refused with "you do not yet know if Iris Vale is in the alley"
    although Iris was present. Anything that has them DO something stays
    flagged ("Iris is here and tells me everything")."""
    claim = assertion.lower()
    if _REACTION_WORDS.search(claim):
        return False
    for npc in world.present_npcs():
        names = npc.name_tokens() | {a.lower() for a in npc.aliases}
        if any(re.search(rf"\b{re.escape(n)}\b", claim) for n in names):
            return True
    return False


_ASK_CUE = re.compile(r"\b(?:ask|asks|asking|inquire|inquires|wonder|wonders|want to know|"
                      r"find out|question|questions)\b")


def claim_is_only_asked(player_input: str, assertion: str) -> bool:
    """True when the flagged 'claim' is only what the player ASKS about: "I
    lean in and ask Grimbold what the password for the old mill gate is" was
    flagged as the claim "the password for the old mill gate" (lore eval,
    Day 5). A question is not an assertion. Every word stem of the flagged
    phrase must come after an ask cue, and no one else may be made to act in
    the line ("I ask for the key and he hands it over" stays flagged)."""
    text = _unquoted(player_input).lower()
    cue = _ASK_CUE.search(text)
    if not cue or not assertion or _OTHER_SUBJECT.search(text):
        return False
    stems = {w[:5] for w in re.findall(r"[a-z]+", assertion.lower())
             if len(w) >= 4 and w not in _CLAIM_STOPWORDS}
    # "I ask Rook to come with me" was flagged as "Rook agrees to come with
    # Mara Quinn" (sci-fi playtest, Nov 30): the player's own name and the
    # answer to a REQUEST ("I ask X to ...") are not part of what was claimed.
    stems -= {t[:5] for t in _player_tokens()}
    if re.search(r"\b(ask|asks|invite|invites|beg|begs|urge|urges|tell|tells)\b[^.?!]*\bto\b", text):
        stems -= {"agree", "accep", "conse", "willi", "comes", "decid"}
    asked, before = text[cue.end():], text[:cue.start()]
    return bool(stems) and all(s in asked for s in stems) and not any(s in before for s in stems)


_ARRIVAL_WORDS = {"arriv", "reach", "enter", "there", "going", "walks", "heads", "goes", "head",
                  "walk", "come", "comes", "made", "makes", "gets", "lets", "inside", "into", "toward",
                  "towar", "safel", "finds", "found", "yours", "self", "hersel", "himse", "thems"}


# Body parts and verbs that make a sentence an ACTION of its subject.
_ACTOR_BITS = (r"(?:'s|’s)?\s+(?:\w+\s+){0,3}?(?:says|said|mutters|murmurs|whispers|asks|answers|replies|"
               r"nods|shrugs|laughs|smiles|sighs|exhales|leans|looks|glances|turns|taps|points|reaches|grabs|"
               r"grips|holds|hands|steps|stands|sits|waits|watches|stares|frowns|grip|fingers|hand|hands|voice|"
               r"eyes|gaze|jaw|breath|shoulders|knuckles|thermos)\b")


def absent_actor_check(world: WorldState):
    """reject(sentence) for the narration: True when a character who is NOT
    here speaks or acts in it. The graph knew Tomás had stayed at the
    Ascensor Polanco, the brief said "Not here: Tomás Ilabaca", and the DM
    still had him grip the player's wrist and quote prices at Cerro Alegre
    on 5 turns (Ledger of Fog playtest, Nov 30). A mere mention ("you
    remember Tomás's warning") is kept."""
    here = {n.name for n in world.present_npcs()} | {n.name for n in world.party()}
    pats = []
    for npc in world.npcs.values():
        if npc.name in here or not npc.important:
            continue
        names = [npc.name] + [t for t in npc.name.split() if len(t) >= 4 and t[0].isupper()]
        alt = "|".join(re.escape(n) for n in sorted(set(names), key=len, reverse=True))
        pats.append(re.compile(rf"\b(?:{alt})\b{_ACTOR_BITS}", re.I))
    if LANG:  # no list of verbs: they're the subject when the sentence starts with their name
        starts = [re.compile(rf"^\W*(?:\w+\s+)?{re.escape(t)}\b(?!['’])", re.I) for npc in world.npcs.values()
                  if npc.important and npc.name not in here
                  for t in npc.name.split() if len(t) >= 4 and t[0].isupper() and t.lower() not in LANG.stems("titles")]
        return lambda s: any(p.search(s) for p in starts)
    if not pats:
        return lambda s: False
    state = {"chain": False, "open_quote": False}

    def absent(sentence: str) -> bool:
        plain = re.sub(r"\b(remember|recall|think|thinks|thought|memory|warned|warning|told you)\b.*", "",
                       sentence, flags=re.I)
        quotes = sentence.count('"') + sentence.count("“") + sentence.count("”")
        drop = any(p.search(plain) for p in pats) or (state["chain"] and (
            state["open_quote"] or re.match(r"^\W*(he|his|him|she|her|they|their|them)\b", sentence, re.I)
            or sentence.lstrip()[:1] in ('"', "“")))
        if drop:  # the sentences that go on about the same absent person go too
            state["chain"] = True
            state["open_quote"] = state["open_quote"] ^ bool(quotes % 2)
        else:
            state["chain"], state["open_quote"] = False, False
        return drop
    return absent


def claim_names_unmentioned_npc(player_input: str, assertion: str, world: WorldState) -> bool:
    """True when the flagged 'claim' is about a character the player's line
    never mentions (no name, alias or pronoun): the Referee inferred it, the
    player did not say it. Sci-fi playtest, Nov 30: "I walk to Sect-9" was
    flagged as "Dr. Elara Solis instantly agrees to accompany Mara to
    Sect-9" (she had refused one turn earlier), twice, and the walk never
    happened."""
    text = _unquoted(player_input).lower()
    if re.search(r"\b(he|she|they|him|her|them|his|hers|their|everyone|everybody|someone|somebody)\b", text):
        return False
    a = assertion.lower()
    for npc in world.npcs.values():
        tokens = [t for t in re.findall(r"[a-z]+", npc.name.lower()) if len(t) >= 4]
        tokens += [x.lower() for x in (npc.aliases or [])]
        if tokens and any(re.search(rf"\b{re.escape(t)}\b", a) for t in tokens):
            if not any(re.search(rf"\b{re.escape(t)}\b", text) for t in tokens):
                return True
    return False


def claim_is_only_travel(player_input: str, assertion: str, world: WorldState) -> bool:
    """True when the flagged 'claim' is only that the player gets to a place
    the world already knows, which the player said they are going to.
    ("Let's go to Sect-9" was flagged as "you arrive at Sect-9" by the
    world-claim check, sci-fi playtest Nov 30; the player never moved in
    50 turns.) Where they really end up is the tracker's call, as for any
    move; a claim that adds anything else (a door opens, someone waits)
    stays flagged."""
    text = _unquoted(player_input).lower()
    if not (_MOVEMENT.search(text) or re.search(r"\b(let'?s go|i go|we go)\b", text)):
        return False
    places = [p for p in world.known_places() if p.lower() in text or
              all(w in text for w in re.findall(r"[a-z0-9]{4,}", p.lower())[:3])]
    if not places:
        return False
    place_words = {w[:5] for p in places for w in re.findall(r"[a-z0-9]+", p.lower())}
    rest = {w[:5] for w in re.findall(r"[a-z]+", assertion.lower())
            if len(w) >= 4 and w not in _CLAIM_STOPWORDS}
    rest -= place_words | _ARRIVAL_WORDS | {t[:5] for t in _player_tokens()}
    return not rest


def rule_claim(world: WorldState, player_input: str, verdict: dict, is_meta: bool = False) -> dict:
    """The Referee's ruling on invented facts, after the second opinion and
    the guards that clear a wrongly flagged line. Changes and returns verdict."""
    # Second opinion: the big Referee call left 'it starts to rain'
    # unflagged in 3 of 9 eval runs (one field among many). For inputs
    # that look like statements about the world, ask one narrow
    # yes/no question instead. Costs one short call, only on suspect turns.
    if (not verdict.get("player_assertion") and not is_meta
            and suspects_world_fact(player_input)):
        claim = check_world_claim(player_input)
        if claim:
            verdict.update(
                player_assertion=claim["assertion"], not_true=claim["not_true"],
                twist="", scene_shift=False,
                rationale=str(verdict.get("rationale", "")) + " | world-claim check: flagged",
            )
    # A "claim" that only exists inside the player's quoted speech is a
    # lie or bluff Kael SAID -- his to choose, not an invented world fact.
    if verdict.get("player_assertion") and claim_is_only_speech(
            player_input, verdict["player_assertion"]):
        verdict["rationale"] = (str(verdict.get("rationale", "")) +
                                f" | cleared: only in quoted speech ({verdict['player_assertion']!r})")
        verdict["player_assertion"], verdict["not_true"] = "", ""
    # Likewise a "claim" that is only what the player ASKS about (Day 5),
    # or only that a character who IS here is here.
    for guard, why in ((lambda a: claim_is_only_asked(player_input, a), "only asked about"),
                       (lambda a: claim_is_only_presence(a, world), "only that someone here is here"),
                       (lambda a: claim_is_only_travel(player_input, a, world), "only going to a known place"),
                       (lambda a: claim_names_unmentioned_npc(player_input, a, world),
                        "about a character the player did not mention")):
        if verdict.get("player_assertion") and guard(verdict["player_assertion"]):
            verdict["rationale"] = (str(verdict.get("rationale", "")) +
                                    f" | cleared: {why} ({verdict['player_assertion']!r})")
            verdict["player_assertion"], verdict["not_true"] = "", ""
    return verdict


# The claim judge (judge.py, Dec 25) decides what is an invented fact, on
# every turn. On 40 lines neither side was tuned on it caught 18 of 20 invented
# facts; the chain above (fast path, Referee flag, second opinion, guards)
# caught 8; no false alarms from either. ADM_JUDGE=off = the old chain, which
# is also the fallback when the judge gives no usable answer.
JUDGE_ON = os.environ.get("ADM_JUDGE", "on") != "off"


def judge_claim(world: WorldState, player_input: str):
    """{"claim": {"assertion", "not_true"} or None}, or None if the judge is
    off or failed: then the old chain rules."""
    if not JUDGE_ON:
        return None
    import judge
    try:
        ruling = judge.read_claim(world, player_input, chat=chat)
    except ValueError as e:
        print(f"[{e}] -- the old checks rule this turn", flush=True)
        return None
    if ruling["claim"]:
        claim = ruling["claim"]
        claim["assertion"] = _name_the_subject(world, player_input, claim["assertion"])
        if not claim["not_true"]:  # only for the wording: what the player is told did not happen
            claim["not_true"] = (check_world_claim(claim["assertion"]) or {}).get("not_true", "")
    return ruling


def _name_the_subject(world: WorldState, player_input: str, assertion: str) -> str:
    """The judge quotes the line, so a claim can start with a pronoun ("he
    tells me everything"). Put in the character it stands for, the last one
    here named before it: whether the NPC refuses in the story depends on it."""
    out = []
    for part in assertion.split("; "):
        m = re.match(r"(?:(?:so|and|then)\s+)?(?:he|she|they)\b", part, re.IGNORECASE)
        before = player_input.lower().split(part.lower(), 1)[0]
        named = [(max(pos), n.name) for n in world.present_npcs() if (pos := _mention_positions(before, n))]
        out.append(max(named)[1] + part[m.end():] if m and named else part)
    return "; ".join(out)


def apply_ruling(verdict: dict, ruling: dict) -> dict:
    """The judge's word replaces the Referee's own flag, both ways."""
    claim, flagged = ruling["claim"], verdict.get("player_assertion")
    if claim:
        verdict.update(player_assertion=claim["assertion"], not_true=claim["not_true"], twist="",
                       scene_shift=False, scene_over=False)
    else:
        verdict.update(player_assertion="", not_true="")
    verdict["rationale"] = str(verdict.get("rationale", "")) + (
        " | judge: invented" if claim else f" | judge cleared: {flagged!r}" if flagged else " | judge: nothing invented")
    return verdict


# --- Keeping refused claims out of the story ----------------------------
# Even with the PLAYER OVERSTEP block, the DM sometimes narrated the refused
# claim as true ("The rain falls in sheets..."), roughly 1 in 10-25 invented
# turns by the judge -- and the judge itself passed several more ("the rain
# remains steady outside", "Then the first armed man screams"). Two causes,
# two fixes: the DM was shown the claim verbatim in the PLAYER line (it
# continued it), and nothing checked the output. Calibrated on all saved
# eval narrations: the offending sentence is nearly always the one most
# similar to the claim (sentence-embedding cosine >= ~0.40; the median for a
# narration's closest sentence on good turns is 0.22).
CLAIM_SENTENCE_SIM = 0.40   # narration/NPC sentences at or above this are dropped (English; embeddings.limits())
CLAIM_FRAGMENT_SIM = 0.50   # player-line fragments at or above this are removed
# ... unless the claim is about someone ELSE's reaction ("guard pockets coins
# and reveals info"): Kael's own attempt shares its nouns and scored 0.54-0.56
# ("I press three silver coins into the young guard's hand", "I grab Grimbold
# by the collar"), so the attempt was lost and "yes" played only the speech.
# A near-copy of the claim ("I tell Grimbold that everyone obeys me", 0.71)
# still goes.
CLAIM_FRAGMENT_SIM_OTHER = 0.65
_KAEL_SUBJECT = re.compile(r"^\W*(?:you|your|you're|i|i'm|my|kael|kael's|the player|player)\b",
                           re.IGNORECASE)
# Perceiving or finding someone/something is how a player invents it ("On the
# corner I spot my old army friend, Sergeant Hale"), and telling an NPC the
# claim restates it ("I tell Grimbold that everyone in Ashwick obeys me", with
# the claim worded "everyone in Ashwick obeys Kael": kept at 0.65, the obey
# overreach became a question instead of Grimbold refusing in character).
# Those fragments keep the strict limit even when the claim's subject is
# someone else.
_PERCEIVE = re.compile(r"\b(?:i|we)\s+(?:spot|spots|see|saw|notice|noticed|find|found|discover|"
                       r"discovered|meet|met|recogni[sz]e|hear|heard|run into|bump into|"
                       r"tell|told|say|said|inform|assure|announce|declare|boast|claim|insist|remind)\b",
                       re.IGNORECASE)
# "we" counts: Kael acting with a companion ("so we walk straight in" was lost).
_FIRST_PERSON_START = re.compile(r"^(?:[\w'’-]+\s+){0,3}(?:i|i'm|i've|i'll|i'd|my|we|we're|our)\b",
                                 re.IGNORECASE)
_OTHER_START = re.compile(r"^(?:he|she|they|it|who|which|that|someone|somebody|everyone|everybody|"
                          r"nobody|there)\b", re.IGNORECASE)
# Only "while": "As I walk toward the pit, ..." is a real action (probe case).
_SUBORDINATE_START = re.compile(r"^while\b", re.IGNORECASE)
REFUSED_FALLBACK_LINE = "Everything around you carries on exactly as before."


def _claim_similarity(assertion: str):
    """Returns sim(text) -> cosine similarity of text to the refused claim."""
    model = _get_embed_model()
    claim_vec = model.encode([assertion], convert_to_tensor=True)
    return lambda text: float(util.cos_sim(claim_vec, model.encode([text], convert_to_tensor=True))[0][0])


def strip_claim(player_input: str, assertion: str) -> str:
    """The player's line with the refused claim taken out, for the DM and
    the NPC agent: only the character's own first-person attempts (and what
    they say in quotes) are kept, minus fragments close to the claim.
    "Three armed men storm in. I draw my sword and ... intimidate all three"
    -> "I draw my sword." ; "It starts to rain heavily outside." -> ""."""
    sim = _claim_similarity(assertion)
    first = (PLAYER_NAME.split() or ["Kael"])[0].lower()
    about_kael = bool(_KAEL_SUBJECT.match(assertion)) or assertion.strip().lower().startswith(first)
    keep = []
    for frag in re.split(r"[.!?;]+\s*|,\s*(?:and\s+|so\s+|then\s+|but\s+)?|\s+(?:and|so|then|but)\s+",
                         _unquoted(player_input)):
        frag = frag.strip(" ,:")
        if len(frag.split()) < 2 or _OTHER_START.match(frag) or not _FIRST_PERSON_START.search(frag):
            continue  # someone or something else is the subject: not the player's to decide
        if _SUBORDINATE_START.match(frag):
            continue  # "While I was talking to Grimbold" sets the time, it isn't an action
        strict = about_kael or _PERCEIVE.search(frag)
        if sim(frag) >= (CLAIM_FRAGMENT_SIM if strict else CLAIM_FRAGMENT_SIM_OTHER):
            continue
        keep.append(frag[0].upper() + frag[1:] + ".")
    keep += [f'"{q}"' for q in _quoted_parts(player_input) if q]
    return " ".join(keep)


def drop_claim_sentences(text: str, assertion: str) -> str:
    """Remove the sentences of an NPC line that echo the refused claim (an
    NPC muttering about 'the storm' made a refused rain claim half-true)."""
    sim = _claim_similarity(assertion)
    parts = re.findall(r'.+?(?:[.!?…]+["”’]?(?=\s|$)|$)', text, re.S)
    return " ".join(p.strip() for p in parts if p.strip() and sim(p) < _emb.limits().claim_sentence).strip()


def correction_note(verdict: dict) -> str:
    """The out-of-character explanation shown to the player BEFORE the
    narration when their claim about the world was not accepted. Built in
    code, not by the narrating model: the 8B model is unreliable at keeping
    out-of-character text separate from the story."""
    if not verdict.get("player_assertion"):
        return ""
    reason = verdict.get("not_true") or (
        f'the claim that "{verdict["player_assertion"]}" did not happen')
    return (f"Sorry, but in this case {reason}. Only the DM decides what "
            "happens in the world, so here is what actually happens instead:")


def refusal_question(verdict: dict, action: str) -> str:
    """What the DM says when a claim was refused: what is not so, then what is
    left of the line, which is played at once, or that the line has to be written
    again. There is no yes to type (the user, Dec 27): it brought the refused
    part back in."""
    reason = verdict.get("not_true") or f'"{verdict["player_assertion"]}" did not happen'
    reason = re.sub(r"^([^A-Za-z]*)([a-z])", lambda m: m.group(1) + m.group(2).upper(),
                    reason.strip().rstrip("."))
    text = f"{reason}. Only the DM decides what happens in the world."
    who = PLAYER_NAME.split()[0]
    if not action:
        return f"{text} What does {who} do? Write it again without that part."
    return f"{text} Only this counts: {action}"


def refusal_stays_in_world(player_input: str, verdict: dict, world: WorldState, action: str) -> bool:
    """True when a refused claim is better answered inside the story than
    with a question: the claim is about how a character who is HERE reacts
    ("Grimbold trusts me completely and tells me everything"), or the line
    is aimed at a present NPC and nothing of Kael's own action is left to
    ask about ("I tell Grimbold everyone obeys me, so he hands over the
    key"). Then the NPC refuses in character, as before. Found in the eval:
    asking turned the bribe/grab/obey overreaches into out-of-character
    questions and lost Grimbold's in-world pushback."""
    claim = verdict.get("player_assertion", "").lower()
    for npc in world.present_npcs():
        names = npc.name_tokens() | {a.lower() for a in npc.aliases}
        if any(re.search(rf"\b{re.escape(n)}\b", claim) for n in names):
            return True
    # Kael TELLING the NPC the claim (reported speech) -- not just a mention
    # ("While I was talking to Grimbold, someone entered" must still ask).
    told = re.search(r"\bi\s+(?:tell|inform|assure|warn|promise|remind|say to)\b",
                     _unquoted(player_input).lower())
    return not action and bool(told) and addresses_active_npc(player_input, world)


_YES_WORDS = {"y", "yes", "yeah", "yep", "yup", "sure", "ok", "okay", "continue", "go",
              "ahead", "proceed", "do", "it", "still", "please", "keep", "going", "on", "fine"}
_NO_WORDS = {"n", "no", "nope", "nah", "cancel", "never", "mind", "nevermind", "forget", "skip"}


def confirm_reply(player_input: str) -> str:
    """'yes' / 'no' when the whole line is just a confirmation or refusal
    ("yes", "go ahead", "no, never mind"), else '' -- anything longer is the
    player rephrasing, which is played as a new action."""
    words = re.findall(r"[a-z]+", player_input.lower())
    if not words or len(words) > 5:
        return ""
    if set(words) <= _YES_WORDS:
        return "yes"
    if set(words) <= _NO_WORDS | {"thanks", "thank", "you"}:
        return "no"
    return ""


def npc_view_of_turn(player_input: str, verdict: dict) -> str:
    """What the NPC agent is given as the player's line. On a flagged or
    contested turn the raw line alone made the NPC comply: in play, "She
    can't resist the money, so she tells me the safe way in" was flagged by
    the Referee, and Veyra's agent then told everything anyway while the DM
    narrated her refusing. So add the ruling. This annotated line is also
    what lands in the NPC's own thread, closing the old leak where a refused
    claim stayed in that thread as if it were true."""
    notes = []
    if verdict.get("player_assertion"):
        notes.append(f'The player claimed "{verdict["player_assertion"]}". That is NOT '
                     "true: you decide your own reaction, and you do not have to do it.")
    if verdict.get("outcome") in ("partial", "complication", "failure"):
        notes.append(f"The referee ruled this attempt a {verdict['outcome']}: do not "
                     "simply give Kael what he wants.")
    if verdict.get("called_by_name"):
        notes.append(f'Kael just called you "{verdict["called_by_name"]}", but you never told Kael your name and nobody '
                     "introduced you. That surprises you: ask, in your own way, how they know it, before anything else. Only ask: "
                     "their answer comes after your line, so don't guess it or go on as if they had none.")
    if not notes:
        return player_input
    return f"{player_input}\n(Out of character, for you only: {' '.join(notes)})"


def _unnamed(world: WorldState):
    import knowledge
    return lambda sentence: knowledge.unnamed(world, sentence)


def _names_block(world: WorldState) -> str:
    """People here whose name the player's character hasn't heard: the narration
    calls them by what can be seen."""
    import knowledge
    who = knowledge.nameless(world)
    if not who:
        return ""
    return (" NAMES: nobody has told the player's character these names, so never write them; call the people as shown: "
            + "; ".join(f"{name} = {as_seen}" for name, as_seen in list(who.items())[:6]) + ".")


def _already_said(npc: NPC) -> str:
    """Their own last lines, named as spent: with only the thread to go by, the
    model kept giving the same answer in other words (playtest Dec 27)."""
    mine = [m["content"] for m in npc.thread if m.get("role") == "assistant"]
    said = [s for s in (repeats.speech(c).strip('"“” ') for c in mine[-4:]) if s]
    did = [s for c in mine[-4:] for s in repeats.sentences(c)]
    return (("\n(Used up -- you already said: " + " / ".join(said) + " Say something with another idea AND another sentence shape.)" if said else "")
            + ("\n(Used up -- you already did: " + " / ".join(did) + " Do something else, with other things, or nothing.)" if did else ""))


def npc_reply(npc: NPC, world: WorldState, player_line: str, on_sentence=None, assertion: str = "") -> str:
    """on_sentence(text): with ADM_PERF=npc_stream, called for each finished
    sentence as it streams (the line is filtered and capped like the
    narration, so generation stops at the word budget instead of being cut
    afterwards). assertion: a refused claim whose echoes are dropped."""
    # NPCs used to see only their own thread, so a newly met NPC knew nothing
    # of the scene. Give them where they are, who is around, and the last two
    # exchanges (trimmed) -- enough to answer in context without the cost of
    # the full world brief.
    others = [n.name for n in world.present_npcs() if n.name != npc.name]
    # Only what THIS NPC witnessed (Day 4, step 3): the last two exchanges of
    # the whole story used to go to every NPC, so a secret Kael told Tallow
    # at the smithy was in Grimbold's prompt at the tavern.
    recent = "\n".join(
        f"  Player: {p}\n  DM: {d[:400]}" for p, d in world.events_known_by(npc, last=2)
    ) or "  (nothing yet)"
    # Without this, each NPC agent guessed about the others: Grimbold's agent
    # named "Old Man Harlow", then Veyra's and Borla's agents called Harlow
    # "she". Capped and trimmed to keep the prompt (and the call) short.
    people = "\n".join(
        f"  - {n.name}: {n.persona[:120]}" for n in list(world.npcs.values())[:8]
        if n.name != npc.name
    ) or "  (none yet)"
    import invention
    template = NPC_SYSTEM_TEMPLATE_CACHED if "prompt_order" in PERF else NPC_SYSTEM_TEMPLATE
    extra = {"canon": (world_canon(world) + "\n") if world_canon(world) else ""} if "prompt_order" in PERF else {}
    system = template.format(**extra,
        name=npc.name,
        persona=npc.persona,
        location=world.location or "unknown",
        others=", ".join(["Kael"] + others),
        people=people,
        known_facts="; ".join(npc.known_facts) if npc.known_facts else "none yet",
        recent=recent,
        background=campaign_block(world, player_line, npc=npc,
                                  title=f"What {npc.name} knows about the world (true; say only what "
                                        f"{npc.name} would share)") + invention.told(world),
    )
    style = language_style(world)
    if style:  # the world's own language style replaces the plain-English rule
        system = re.sub(r"- Talk in clear, contemporary.*?comparisons\.\n",
                        lambda _m: f"- Talk in this world's own language style: {style} -- the way {npc.name} "
                                   "would speak it, with your own turns of phrase, still easy to follow.\n",
                        system, count=1, flags=re.S)
    # The style note rides on this line only (not kept in the thread): in the
    # system prompt alone, the 8B model kept writing "voice light as a sigh".
    messages = [{"role": "system", "content": system}] + npc.thread + [
        {"role": "user", "content": player_line + npc_style_note(world) + _already_said(npc)}
    ]
    messages = write_in_language(messages)
    if "npc_stream" in PERF:
        sim = _claim_similarity(assertion) if assertion else None
        # Their own earlier actions are in the thread, and the model copies them
        # word for word (playtest Dec 27: the same cup wiped twice).
        mine = [m["content"] for m in npc.thread if m.get("role") == "assistant"]
        done, said = [s for c in mine for s in repeats.sentences(c)], [s for c in mine for s in repeats.spoken_lines(c)]
        echoes = []

        def reject(t):
            if sim and sim(t) >= _emb.limits().claim_sentence:
                return True
            spoken = repeats.speech(t)
            if not spoken:
                return repeats.told_before(t, done, npc.name)
            # the player's own words said back to them, or an answer already given
            if repeats.same_words(spoken, player_line) or any(
                    repeats.same_words(x, s) for x in (spoken, *repeats.spoken_lines(t)) for s in said):
                echoes.append(t)
                return True
            return False
        line = NarrationFilter(emit=on_sentence, budget_words=NPC_MAX_WORDS, reject=reject, speaker=npc.name, rename=_unnamed(world))
        options = {**writing(NPC_OPTIONS), "num_predict": NPC_MAX_TOKENS, "temperature": 0.55}  # (0.4: the same answer every time)
        chat(messages, options=options, stream=True, on_token=line.feed)
        content = line.finish()
        for last in (False, True):  # nothing said yet: again, with other words (the second time, whatever comes)
            if not echoes or repeats.speech(content):
                break
            messages[-1]["content"] += f"\n(Not this, it was said already: {echoes.pop()})"
            line = NarrationFilter(emit=on_sentence, budget_words=NPC_MAX_WORDS, speaker=npc.name, rename=_unnamed(world),
                                   reject=(lambda t: bool(sim and sim(t) >= _emb.limits().claim_sentence)) if last else reject)
            chat(messages, options={**options, "temperature": 0.9}, stream=True, on_token=line.feed)
            content = (content + " " + line.finish()).strip()
        if content.count('"') % 2:
            content += '"'
    else:
        content, _ = chat(messages, options={**NPC_OPTIONS, "num_predict": NPC_MAX_TOKENS})
        content = cap_npc_line(content)
    npc.thread.append({"role": "user", "content": player_line})
    npc.thread.append({"role": "assistant", "content": content})
    kept = trim_to_budget(npc.thread[-12:], NPC_THREAD_CHARS, size=lambda m: len(m.get("content", "")))
    if kept and kept[0].get("role") == "assistant":
        kept = kept[1:]  # start the thread on the player's line
    npc.thread[:] = kept
    return content


# Word budgets the narration is held to in code (same numbers the eval's
# length check uses). The prompt asks for less; these only catch overruns.
NARRATION_BUDGET_TIGHT = 110
NARRATION_BUDGET_FULL = 170
# On turns where an NPC agent spoke, drop narration sentences that contain
# quoted speech: the prompt alone did not stop the DM re-voicing the NPC
# (and adding facts they never said). See CLAUDE.md.
DROP_SPEECH_ON_NPC_TURNS = True
_META_SENTENCE = re.compile(r"\bNEXT\s*:|\byour move\b|\bout of character\b|\bOOC\b",
                            re.IGNORECASE)
_SENTENCE_END = re.compile(r"[.!?…][\"”’')\]]*\s$")
# Titles before a name aren't sentence ends ("... and Dr. Solis turns"): in
# the play UI each sentence is its own bubble and voice clip, so a split at
# "Dr." showed up as two broken bubbles (phase 3 test, 3 Dec 2026).
_ABBREVIATION_END = re.compile(r"\b(?:Dr|Mr|Mrs|Ms|Mx|St|Sgt|Capt|Cpt|Lt|Cpl|Col|Gen|Prof|Rev|Fr|Sr|Jr|Mt|No|vs)\.\s$")


def _other_script(text: str) -> bool:
    """A Chinese word in a Portuguese sentence: the model slipped."""
    latin = lambda t: re.search(r"[a-zA-Z]", t)
    return bool(latin(LANG.name) and re.search(r"[\u0400-\u04ff\u0590-\u06ff\u0900-\u0dff\u0e00-\u0e7f\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]", text))


def _only_a_tag(text: str) -> bool:
    import speakers
    return bool(speakers._rx()[0].match(text)) and len(text.split()) <= 6


def _explains(text: str) -> bool:
    """"You say that a farmer told you...": the character's account, in indirect speech."""
    import speakers
    you = {"you"} | set(LANG.stems("you") if LANG else [])
    return repeats.about(text, you) and bool(speakers._rx()[1].search(text)) and len(text.split()) >= 7


def _told_by_themself(npc: NPC):
    """"You say that the dwarf told you his name": the one asking can't be the source."""
    names = [re.escape(x.lower()) for x in {*npc.name_tokens(), *(re.sub(r"^(?:the|an?)\s+", "", a.lower()) for a in npc.aliases)} if x]
    # whatever the verb: "o anão lhe passou", "the dwarf told you"
    tells = "|".join(map(re.escape, LANG.stems("to_you"))) or r"(?!)" if LANG else r"\w+\s+you"
    rx = re.compile(rf"(?<!\w)(?:{'|'.join(names) or '(?!)'})\s+(?:{tells})(?!\w)", re.I)
    return lambda text: bool(rx.search(text))


_TOLD_ME = ("told me", "tells me", "mentioned you", "spoke of you", "talked about you", "i heard")


def answers_how(world: WorldState, line: str) -> bool:
    """Somebody just asked the character something, and the line says who told
    them: "It was a villager who told me about you". The character's account,
    said aloud without quotes; not a fact the player makes up."""
    last = world.recent_history[-1][1].partition("\n")[0] if world.recent_history else ""
    name = last.partition(": ")[0]
    asked = name in world.npcs and world.is_present(world.npcs[name]) and "?" in repeats.speech(last)
    low = line.lower()
    return asked and any(p in low for p in (LANG.stems("told_me") if LANG else _TOLD_ME))


# How the character knows a name nobody told them, when the model gives no account.
HOW_KNOWN = ("You say that a villager mentioned the name when you asked for directions in town.",
             "You say that a traveller you met on the road spoke of this place and the people in it.",
             "You say that you heard the name from two people talking in the street on your way here.")


class NarrationFilter:
    """Sits between the DM model's token stream and the player, one sentence
    at a time (quoted speech is never split). Each finished sentence is
    either shown or dropped:
    - asterisks (markdown emphasis) are removed;
    - parenthetical asides to the player ("(NEXT: ... Your move.)") are dropped;
    - with drop_speech, sentences containing quoted speech are dropped;
    - once the next sentence would take the narration past budget_words, it
      stops and feed() returns True, which makes ollama_client stop the
      model. The narration therefore always ends on a whole sentence.
    The 8B model ignores these rules often enough in the prompt alone (see
    CLAUDE.md); doing them in code makes them hold every time."""

    def __init__(self, emit=None, budget_words=NARRATION_BUDGET_TIGHT, drop_speech=False,
                 reject=None, fallback=None, speaker="", rename=None, first=None):
        self.cut_quote = False  # the last sentence was speech, and dropped
        # (test, sentence, never): the sentence is shown before the first one
        # unless that passes the test, and instead of it if never(first one)
        self.first = first
        self.rename = rename or (lambda s: s)  # a name the character hasn't heard, taken out (knowledge.unnamed)
        self.no_quotes = False  # an NPC's line that forgot its quotes, still being spoken
        self.speaker = speaker  # an NPC's own line: their name, to tell what they do from what they say
        self.emit = emit or (lambda s: None)
        self.budget = budget_words
        self.drop_speech = drop_speech
        # reject(sentence) -> True drops it for good (never used as the
        # fallback either): on refused-claim turns, sentences echoing the claim.
        self.reject, self.fallback, self.rejected = reject, fallback, []
        self.buf, self.kept, self.dropped = "", [], []
        self.words, self.stopped, self.in_quote, self.in_aside = 0, False, False, False

    def feed(self, piece: str) -> bool:
        if self.stopped:
            return True
        for ch in piece.replace("*", ""):
            self.buf += ch
            if ch == "“":
                self.in_quote = True
            elif ch == "”":
                self.in_quote = False
            elif ch == '"':
                self.in_quote = not self.in_quote
            elif (not self.in_quote and (ch in "。！？" or (ch.isspace() and _SENTENCE_END.search(self.buf)))
                  and not _ABBREVIATION_END.search(self.buf) and not self._short_title()):
                self._sentence(self.buf)
                self.buf = ""
                if self.stopped:
                    return True
        return False

    def _unquoted_speech(self, raw: str) -> bool:
        """An NPC's line that opens with what they say, its quotes forgotten: it
        starts neither with them nor like a description."""
        first = re.match(r"\W*([^\W\d_]+)", raw)
        them = {*(w.lower() for w in self.speaker.split()), *LANG.stems("pronouns")}
        if not self.no_quotes:  # once they are speaking, "The smoke won't clear" is speech too
            them |= {*LANG.article_words, *LANG.stems("small")}
        return bool(first) and '"' not in raw and first[1].lower() not in them

    def _short_title(self) -> bool:
        """"Sra. " before a name isn't a sentence end (the pack's titles)."""
        last = self.buf.split()[-1:] if LANG and self.buf[-1:].isspace() else []
        return bool(last) and last[0].endswith(".") and last[0].lower().rstrip(".") in LANG.stems("abbreviations")

    def _sentence(self, raw: str):
        # a markdown scene break ("---") before a time skip (Dec 8): not text
        raw = re.sub(r"(?m)^[ \t]*(?:-{3,}|\*{3,}|_{3,}|—{2,})[ \t]*(?:\n|$)", "", raw)
        if LANG and re.match(r"\s*(?:[—–]|\"[^\"]+[.!?…]\s+[—–])", raw):  # speech opened with a dash, as many languages print it
            raw = LANG.quotes(raw.strip()) + (" " if raw[-1:].isspace() else "")
        if self.speaker:
            raw = repeats.deed_out_of_quotes(raw, self.speaker)
            if LANG and (not self.kept or self.no_quotes) and self._unquoted_speech(raw):
                raw, self.no_quotes = f'"{raw.strip()}" ', True
            else:
                self.no_quotes = False
        if LANG:  # a line break after every sentence is the model's habit, not a paragraph
            raw = re.sub(r"(?<!\n)\n(?!\n)", " ", raw)
        text = raw.strip()
        if not text:
            return
        opens = text.startswith(("(", "["))
        if self.in_aside or opens or _META_SENTENCE.search(text):
            self.in_aside = (self.in_aside or opens) and not (")" in text or "]" in text)
            self.dropped.append(text)
            return
        if LANG and _other_script(text):
            self.dropped.append(text)
            return
        if self.reject and self.reject(text):
            self.rejected.append(text)
            return
        if self.drop_speech and re.search(r'["“”]', text):
            self.dropped.append(text)
            self.cut_quote = True
            return
        if self.cut_quote and _only_a_tag(text):  # '"I heard it in town." you say.': the quote is gone, so is its tag
            self.dropped.append(text)
            return
        self.cut_quote = False
        if self.first and not self.kept:
            must, instead, never = self.first
            if never(text) or not must(text):
                self.kept.append(instead + " ")
                self.words += len(instead.split())
                self.emit(instead + " ")
                if never(text):
                    self.rejected.append(text)
                    return
        n = max(len(text.split()), len(text) // 12)  # (languages written without spaces)
        if self.kept and self.words + n > self.budget:
            self.stopped = True
            self.dropped.append(text)
            return
        raw = self.rename(raw)
        out = raw if self.kept else raw.lstrip()
        self.kept.append(out)
        self.words += n
        self.emit(out)

    def finish(self) -> str:
        tail = self.buf.strip()
        if tail and not self.stopped:
            if self.kept and not re.search(r"[.!?…][\"”’')\]]*$", tail):
                # The model's own output ended mid-sentence (seen once in an
                # eval: "...The cobbled alleyway stretches black and"). Never
                # show a broken sentence when whole ones were already shown.
                self.dropped.append(tail)
            else:
                self._sentence(self.buf + " ")
        self.buf = ""
        if not self.kept:
            # Everything was dropped (e.g. all speech): show the first
            # sentence anyway rather than an empty narration -- but never a
            # rejected one; then the fallback line, if given.
            first = next((d for d in self.dropped if not d.startswith(("(", "["))), None)
            first = first or self.fallback
            if first:
                self.kept.append(first)
                self.emit(first)
        return "".join(self.kept).strip()


def narrate(world: WorldState, player_input: str, verdict: dict,
            npc_line: str = None, new_lore: str = None, stream_cb=None,
            npc_name: str = None, own_action: str = None) -> str:
    """own_action: on a refused-claim turn, the line without the claim."""
    pacing = "FULL SCENE" if verdict.get("scene_shift") else "TIGHT"
    ruling_block = (
        f"RULING (do not contradict): outcome={verdict.get('outcome')}; "
        f"twist_to_weave_in={verdict.get('twist') or 'none'}; pacing={pacing}"
    )
    assertion = verdict.get("player_assertion")
    npc_block = ""
    if npc_line:
        # The orchestrator shows this line to the player before the narration
        # (on_npc_line). Until that existed, play.py only printed it in
        # verbose mode, so the DM was told the player had read a line they
        # never saw -- and NPC answers silently vanished.
        speaker = npc_name or world.active_npc
        did = repeats.deeds(npc_line) if repeats.speech(npc_line) else ""  # (no quotes at all: it may be speech)
        npc_block = (
            f"\n{speaker} just said, in character: {repeats.speech(npc_line) or npc_line}\n"
            + (f"ALREADY SHOWN, {speaker}'s action this turn: {did}\n" if did else "")
            + "The player has already read this. Continue the scene from it."
        )
    lore_block = ""
    if new_lore:
        lore_block = f"\nNEWLY ESTABLISHED LORE (reference material, weave in once): {new_lore}\n"
    # Placed LAST in the user message on purpose: the system-prompt CONCISION
    # rule alone was ignored on ordinary turns (130-290 words observed); a
    # constraint right next to the player's input is followed much more closely.
    if assertion:
        # Player tried to author a world fact (RULES_SYSTEM PART 3). Placed
        # last and forced tight: in testing the DM honored this far more
        # often when it was the final instruction, and long narration is
        # where it let the invented fact quietly come true.
        length_block = (
            f"PLAYER OVERSTEP: the player claimed \"{assertion}\". That is "
            "FALSE and did NOT happen"
            + (f" (the truth: {verdict['not_true']})" if verdict.get("not_true") else "")
            + ": nobody arrives, nothing changes in "
            "the world, and the character gains no ability, sense, or "
            "power. Narrate how the world and the NPCs respond, with "
            "everything staying exactly as it was; never write that the "
            "claim came true, not even partly. Stay fully in the story: no notes, "
            "reminders, parentheses, or talk of rules or the player. "
            "LENGTH: HARD LIMIT of 3 sentences, under 70 words."
        )
    elif verdict.get("scene_shift") or new_lore:
        length_block = (
            "LENGTH: this introduces something new, so you may describe it "
            "more fully -- HARD LIMIT of 5 sentences in total, under 120 "
            "words, in one or two short paragraphs. Pick the two or three "
            "most striking details instead of listing everything. Describe "
            "only what is new; do not repeat earlier details unless the "
            "player explicitly asked you to describe something again."
        )
    else:
        length_block = (
            "LENGTH: HARD LIMIT of 3 sentences, under 70 words. Nothing new "
            "is being introduced, so do NOT re-describe the room, weather, or "
            "anyone's appearance (unless the player explicitly asked you to "
            "describe or recap something again). Cover only what changed "
            "because of the player's action, then stop."
        )
    if npc_line:
        speaker = npc_name or world.active_npc
        length_block += (
            " The NPC's line was already shown to the player: do not quote "
            "or repeat it, narrate only reactions and what happens next. "
            f"{speaker} has already spoken this turn, so this narration has NO "
            "quoted speech at all -- no quotation marks, from anyone. Describe "
            f"only actions and reactions, and never change or add to what "
            f"{speaker} said (names, places, directions, prices)."
        )
        if repeats.speech(npc_line) and repeats.deeds(npc_line):
            length_block += (f" Do NOT narrate {speaker}'s ALREADY SHOWN action again, in any words: "
                             "start with what happens right after it.")
    # The Referee's twist sat mid-message and was often ignored: in play the
    # Referee ruled a hidden note "blank except for a hound's paw print" and
    # the narration never said what the note showed. End placement, like
    # LENGTH. (judge_action already clears the twist on overstep turns.)
    if verdict.get("twist") and not assertion:
        length_block += (
            f" MUST HAPPEN THIS TURN, in your own words: {verdict['twist']}"
            f"{'' if str(verdict['twist']).rstrip().endswith('.') else '.'}"
        )
    # Direct questions were answered with mood instead of information in a
    # real play session (a note the player read came back as riddles; it took
    # four questions to get a job lead). Placed at the end, like LENGTH.
    if not assertion:
        if verdict.get("turn_type") == "info_request":
            length_block += (
                " ANSWER FIRST: the PLAYER line above (this turn, not an "
                "earlier one) asks for information or a description. Your "
                "first sentence must give exactly what THAT line asks for, "
                "plainly -- what it says, a name, a place, a price, who someone "
                "is, what the place looks like. If they are reading something "
                "written, quote its words. Mood comes after the answer, never "
                "instead of it."
            )
        elif not npc_line and any("?" in q for q in _quoted_parts(player_input)):
            length_block += (
                " REPLY: the player asked someone a question out loud. The "
                "person asked must answer in words in this narration -- a real "
                "answer, or a clear refusal or a price, never only a look or "
                "a silence."
            )
    # Playtest Dec 8: the story stalled at the bar after the player said they
    # were going to bed, and again after "ok, then what now?". The DM must
    # carry the scene forward on its own, never wait for a hint.
    who = (PLAYER_NAME.split() or ["the character"])[0]
    if verdict.get("move_on") and not assertion:
        length_block += (
            f" MOVE ON: the player hands the story to you and wants it to go "
            f"forward NOW. Your FIRST sentence skips ahead in time or place "
            f"('The night passes...', 'By morning...', 'An hour later...'). "
            f"Pick up from what {who} last meant to do in RECENT HISTORY: if "
            "they were going to sleep, the night passes and they wake to the "
            "next morning, or to something that disturbs the night; if they were "
            "heading somewhere, they arrive. Then something NEW happens that "
            "needs their choice: someone comes, news arrives, a lead from the "
            "story appears. Do not describe the room, their belongings or "
            "anything from the last turns again."
        )
    elif verdict.get("stays") and not assertion:
        length_block += (f" {who} stays in this same place the whole time: narrate how the time passes here, then what is "
                         "different now, ending on something that needs their choice.")
    elif verdict.get("follow_through") and not assertion:
        length_block += (
            f" FOLLOW THROUGH: the player said what {who} does next (going "
            "somewhere, to bed, leaving). After the reactions, narrate them "
            "actually doing it this turn -- going there, arriving, what they "
            "find; for sleep, the night passes in a sentence and they wake to "
            "the next morning or to whatever disturbs them -- unless someone "
            "here stops them. Don't leave them standing where they were."
        )
    elif verdict.get("scene_over") and not assertion:
        cuts = ("'Later that night...', 'Upstairs...', 'By morning...', 'An hour later...'" if verdict.get("time_step")
                else "'Outside...', 'Upstairs...', 'A few minutes later...'")
        length_block += (
            " SCENE OVER: with this turn the scene has run its course, so this "
            "narration must END it and START the next one. Structure: (1) one "
            "sentence for the reaction to the player's line; (2) one sentence "
            f"that cuts forward and begins with the cut itself -- {cuts} -- "
            f"taking {who} where they were heading, or, if nowhere, to the next "
            "moment that matters; (3) the new situation, ending on something "
            "that needs their choice. No food, fire, weather or room details "
            "from the old scene."
        )
    elif verdict.get("stalled") and not assertion:
        length_block += (
            " KEEP IT MOVING: nothing new has happened for a few turns. Whatever "
            f"{who} does, something new also happens in the world this turn -- "
            "someone arrives or speaks up, a noise, news, a clue to one of the "
            "story's threads -- and it gives the player a fresh choice."
        )
    step, free = verdict.get("time_step"), bool(verdict.get("move_on"))
    length_block += timeflow.block(world, step, free) + _names_block(world)
    # What the people here did in the last turns, named as spent: the innkeeper
    # wiped something with a dirty cloth in every turn of a playtest.
    them = {"you", "your"} | set(LANG.stems("you") if LANG else []) | _player_tokens()
    spent = [s.strip() for _, dm in world.recent_history[-3:] for s in repeats.sentences(dm) if not repeats.about(s, them)][-7:]
    if spent and verdict.get("turn_type") != "info_request":
        length_block += (" USED UP: these were just narrated; no gesture, object or smell from them again, find other things "
                         "people do: " + " / ".join(spent))
    # Every turn: the player's own voice belongs to the player. The eval
    # harness (no_puppeting) caught the DM writing quoted lines for the
    # player's character -- worst on overreach / invented-fact turns, where
    # "narrate the character's attempt" got read as "voice it".
    length_block += (
        " PLAYER'S VOICE: never write words for the player's character -- no "
        "quoted speech from them or from 'you', and no thoughts, feelings, "
        "instincts or decisions (not 'your neck prickles', not 'you sense "
        "danger'). The player already said what they say. Narrate only how "
        "the world and the NPCs respond: what can be seen, heard and smelled."
        + (_TONE_REMINDER_CANON if world_canon(world) else _TONE_REMINDER)
        + " Plain text, no asterisks." + style_block(world)
    )
    called = verdict.get("called_by_name") if npc_line else None
    if called:
        # The one exception to PLAYER'S VOICE (the user, Dec 27): the question
        # "how do you know my name?" needs an account, or the scene reads broken.
        length_block += (
            f" HOW {who.upper()} KNOWS THE NAME (an exception to PLAYER'S VOICE): {npc_name or world.active_npc} asked how {who} "
            f"knows the name \"{called}\". Your FIRST sentence gives {who}'s answer in INDIRECT speech, without quotation marks: "
            "\"You say that ...\". If the PLAYER line already explains it, use that. Else one ordinary, convincing source that fits "
            "this place and contradicts nothing. Say WHO told them, WHAT about, and WHEN, for example: a villager told you a little "
            "about this place and its owner when you asked for directions in town. Never a vague rumour, nothing secret, no "
            "other names. Then show how they take that answer.")
    if assertion:
        # Never show the DM the refused claim as the player's line: it tended
        # to continue it. Only the character's own attempt is passed on.
        kept = own_action if own_action is not None else strip_claim(player_input, assertion)
        player_block = ("PLAYER (the invented part of their message has been removed -- "
                        "see PLAYER OVERSTEP below): "
                        + (kept or "(nothing else: they only declared the claim, which did not happen)"))
    else:
        player_block = f"PLAYER: {player_input}"
    user_content = (
        f"WORLD CONTEXT:\n{dm_world_context(world)}\n\n{campaign_block(world, player_input)}"
        f"{ruling_block}{npc_block}{lore_block}\n\n"
        f"{player_block}\n\n{length_block}"
    )
    messages = [
        {"role": "system", "content": with_canon(dm_system_for(world), world)},
        {"role": "user", "content": user_content},
    ]
    messages = write_in_language(messages)
    full = bool(verdict.get("scene_shift") or new_lore
                or verdict.get("turn_type") == "info_request") and not assertion
    claim_sim = _claim_similarity(assertion) if assertion else None
    absent = absent_actor_check(world)

    # The NPC's action, shown just before, narrated once more; and a sentence of
    # the last turns copied nearly word for word (repeats.py). A player who asks
    # for a recap or a description gets the same words again if need be.
    did = repeats.deeds(npc_line) if npc_line else ""
    you = {"you", "your"} | set(LANG.stems("you") if LANG else []) | _player_tokens()
    before = [] if verdict.get("turn_type") == "info_request" else [
        s for _, dm in world.recent_history for s in repeats.sentences(dm)]
    told = verdict["narration_repeated"] = []

    ends_in = timeflow.target(world, step)[0] if step else world.clock["part"]
    out_of_time = verdict["narration_out_of_time"] = []

    def reject(s):
        if (claim_sim and claim_sim(s) >= _emb.limits().claim_sentence) or absent(s):
            return True
        if not free and timeflow.jumps(s, ends_in, step, LANG):
            out_of_time.append(s)
            return True
        if repeats.retells(s, did, npc_name or world.active_npc, you) or repeats.told_before(s, before):
            told.append(s)
            if npc_line:  # their line is this turn's text: no filler needed after it
                narration.fallback = None
            return True
        return False
    narration = NarrationFilter(
        emit=stream_cb,
        budget_words=NARRATION_BUDGET_FULL if full else NARRATION_BUDGET_TIGHT,
        drop_speech=bool(npc_line) and DROP_SPEECH_ON_NPC_TURNS,
        reject=reject, rename=_unnamed(world),
        # (a long line of the player's may hold its own explanation: nothing is put before the model's then)
        first=(_explains, say(HOW_KNOWN[len(world.recent_history) % len(HOW_KNOWN)]),
               _told_by_themself(world.npcs[npc_name or world.active_npc])) if called and len(player_input.split()) <= 15 else None,
        fallback=say(REFUSED_FALLBACK_LINE),  # only if every sentence was rejected
    )
    # Always streamed internally, so the filter can stop the model early.
    chat(messages, options=writing(DM_OPTIONS), stream=True, on_token=narration.feed)
    text = narration.finish()
    verdict["narration_dropped"] = narration.dropped  # for debugging / eval reports
    verdict["narration_rejected"] = narration.rejected
    return text


def scene_may_have_changed(understood, verdict: dict, npc_line: str,
                           narration: str, world: WorldState) -> bool:
    """Cheap gate for track_scene(): only spend the extra call when the turn
    may have moved Kael or brought in a named character."""
    return bool(
        understood.may_move(verdict)
        or unknown_names(f"{npc_line or ''}\n{narration}", world)
        # Day 5: looking around is where the DM describes the things in a
        # place, so the tracker records them as items.
        or understood.looks
    )


_LOOK = re.compile(r"\b(?:look|looks|looking|search|searches|searching|examine|examines|inspect|"
                   r"inspects|scan|scans|study|studies|survey|surveys)\b")


def track_scene(world: WorldState, player_input: str, narration: str,
                npc_line: str = None, npc_name: str = None):
    """Bookkeeping call after the narration: where is Kael now, and which
    named characters appeared? Nothing else in the game ever updated the
    location or added an NPC, so in play Kael stayed "in the tavern" after
    leaving it, and Grimbold's agent ended up voicing everyone. Returns the
    parsed JSON, or None on any failure (the world then simply stays as is)."""
    known = "\n".join(
        f"  - {n.name} (at: {n.location or 'unknown'})" for n in world.npcs.values()
    ) or "  (none)"
    places = "\n".join(f"  - {p}" for p in world.known_places()) or "  (none)"
    user = (
        f"CURRENT LOCATION: {world.location}\nKNOWN PLACES:\n{places}\n"
        f"KNOWN CHARACTERS:\n{known}\n\nPLAYER: {player_input}\n"
        + (f"NPC LINE ({npc_name}): {npc_line}\n" if npc_line else "")
        + f"NARRATION: {narration}\n\nReturn the JSON."
    )
    messages = [{"role": "system", "content": TRACKER_SYSTEM},
                {"role": "user", "content": user}]
    if LANG:
        messages[1]["content"] += (
            f"\n\nThe texts are in {LANG.english_name}. Copy the names of KNOWN PLACES and KNOWN CHARACTERS exactly; write "
            f"everything else (new places, personas, objects, details, aliases) in {LANG.english_name}, and the objects "
            "as the NARRATION names them. A role or a trade (a guard, a customer) is not a name: leave them out.\n"
            "Add three more keys to the JSON:\n"
            '- "own_room": true only if the new location is a separate room of the CURRENT LOCATION (a bedroom, the cellar).\n'
            '- "time": the part of the day at the END, only if the NARRATION itself moves time forward (the night passes, '
            'hours later): dawn, morning, midday, afternoon, evening, night or late night; else "".\n'
            '- "next_day": true only if the NARRATION reaches another day.\n'
            'Keep the JSON on one line and LEAVE OUT every key that would be false, "" or []: "location" and "situation" '
            'only if moved; in "characters" only people who are NEW, not the KNOWN CHARACTERS.')
    try:
        content, _ = chat(messages, options={"temperature": 0, "repeat_penalty": 1.0} if LANG else {"temperature": 0},
                          json_format=_tracker_schema(world) if LANG else True)
        data = json.loads(content)
    except Exception:
        return None
    return data if isinstance(data, dict) else None


def _tracker_schema(world) -> dict:
    """The tracker's JSON, held to its form; what is at its default is left out."""
    text = lambda n: {"type": "string", "maxLength": n}
    obj = lambda props, req: {"type": "object", "properties": props, "required": req, "additionalProperties": False}
    return obj({
        "moved": {"type": "boolean"}, "location": text(90), "situation": text(90),
        "objects": {"type": "array", "maxItems": 4, "items": obj({"name": text(40), "detail": text(50)}, ["name"])},
        "characters": {"type": "array", "maxItems": 4, "items": obj({
            "name": text(60), "present": {"type": "boolean"}, "new": {"type": "boolean"}, "persona": text(120),
            "aliases": {"type": "array", "maxItems": 2, "items": text(40)}, "doing": text(70)}, ["name", "present"])},
        "own_room": {"type": "boolean"},
        "time": {"type": "string", "enum": ["", "dawn", "morning", "midday", "afternoon", "evening", "night", "late night"]},
        "next_day": {"type": "boolean"}}, ["moved"])


# Capitalised words that don't make something a name ("The hooded figure"
# was registered as a character in play).
_NOT_NAME_WORDS = {"The", "This", "That", "These", "Those", "Some", "His", "Her",
                   "Their", "Our", "Your", "Old", "Young", "Big", "Little", "Man",
                   "Woman", "Lady", "Sir", "Mister", "Master",
                   # roles, not names (campaign playthrough: "a passing
                   # Watchman's boots" made a "Watchman" NPC)
                   "Watchman", "Watchmen", "Guard", "Guards", "Captain", "Sergeant",
                   "Innkeeper", "Smith", "Hunter", "Stranger", "Merchant", "Priest"}


MAX_ITEMS_PER_PLACE = 10
_NOT_THINGS = {"scent", "scents", "smell", "smells", "stench", "stink", "odor", "odour", "aroma",
               "sweat", "glow", "light", "lights", "lamplight", "firelight", "moonlight", "sunlight",
               "shadow", "shadows", "darkness", "gloom", "air", "breeze", "wind", "mist", "fog",
               "haze", "sky", "rain", "snow", "cold", "heat", "sound", "sounds", "noise", "hiss",
               "silence", "echo", "echoes", "eddy", "eddies", "current", "water", "dust", "dirt",
               "earth", "mud", "smoke", "dusk", "dawn", "night", "snowflake", "snowflakes",
               "raindrop", "raindrops", "drizzle", "frost", "ice"}


def _item_head(name: str) -> str:
    """The kind of thing, singular: "smooth stones" -> "stone"."""
    head = name.split()[-1] if name else ""
    return head[:-1] if head.endswith("s") and not head.endswith("ss") and len(head) > 3 else head


def _same_thing(a: str, b: str) -> bool:
    if LANG:
        return a.split()[:1] == b.split()[:1]
    return _item_head(a) == _item_head(b)


def _short_placeholder(text) -> str:
    """A tracker placeholder (doing/situation), cleaned: one line, no
    markdown, at most ~20 words, or "" if empty/none."""
    text = re.sub(r"[*_`]", "", str(text or "")).strip().strip('"').rstrip(".")
    if text.lower() in ("", "none", "n/a", "unknown"):
        return ""
    words = text.split()
    return " ".join(words[:20])


def _place_key(name: str) -> str:
    return " ".join(re.findall(r"[^\W\d_]+", name.lower()))


# A part of a place that is a room of its own: nobody from the main room is there.
_OWN_ROOM = re.compile(r"\b(?:room|rooms|bedroom|chamber|chambers|quarters|upstairs|loft|attic|cellar|"
                       r"basement|cell|office|study|vault|kitchen|stable|stables|backroom|garret)\b")


def _own_room(suffix: str) -> bool:
    """"<the inn> -- room upstairs" is a room of its own; "<the inn> -- common room" is where everyone is."""
    return bool(_OWN_ROOM.search(suffix)) and not re.search(
        r"\b(?:common|main|front|dining|public|great|tap)\s+(?:room|hall)\b", suffix)


def player_may_move(player_input: str, verdict: dict) -> bool:
    """A location change is only accepted when the PLAYER's line has a
    movement word or the Referee flagged a scene change: in play, the tracker
    moved Kael to "the stables" because the narration mentioned them while
    he was just finishing his ale."""
    return bool(verdict.get("scene_shift") or _MOVEMENT.search(_unquoted(player_input).lower()))


def apply_scene_update(world: WorldState, update: dict, exclude_from: str = "",
                       source_text: str = "", allow_move: bool = True) -> dict:
    """Apply track_scene()'s output to the world. exclude_from: text whose
    words must not become new characters (the player's line on a turn where
    they tried to invent someone). source_text: the NPC line + narration; a
    NEW character's name must appear there capitalised, which filters out
    unnamed people the tracker sometimes lists ("overwatch guards"). Only
    ADDS presence: an NPC stops being present when Kael moves away, not
    because the tracker forgot them."""
    changes = {"moved_to": None, "added": [], "doing": {}, "situation": "", "objects": []}
    old_location = world.location
    if update.get("moved") is True and allow_move:
        loc = str(update.get("location") or "").strip()
        cur = _place_key(world.location)
        new = _place_key(loc)
        # A spot nested inside the current place ("<current> -- pit's mouth")
        # is not a move: it would strand the NPCs who are here. A room of its
        # own is (playtest Dec 8: Kael went up to his room at the inn and
        # Grimbold, still "present", answered him there).
        if loc and new != cur and (not new.startswith(cur) or update.get("own_room") is True
                                   or _own_room(new[len(cur):])):
            known = next((p for p in world.known_places() if _place_key(p) == new), "")
            loc = known or loc
            world.move_to(loc)
            changes["moved_to"] = loc
            # Up to a room of one's own, nobody from downstairs comes along
            # unless they're in the party (Dec 9: Grimbold, "heard from
            # below", was put in Kael's room and answered him there).
            changes["own_room"] = new.startswith(cur) or update.get("own_room") is True
            # Placeholder for the log (Day 4 stopgap, see TO DO Day 5): what a
            # NEW place was like on arrival.
            situation = _short_placeholder(update.get("situation"))
            if situation and not known:
                world.graph.node(world.place_id(loc))["situation"] = situation
                changes["situation"] = situation
    for k in ("time", "next_day"):  # what a narration in another language says about time
        if update.get(k):
            changes[k] = update[k]
    excluded = set(re.findall(r"[^\W\d_]+", exclude_from.lower()))
    for c in update.get("characters") or []:
        if not isinstance(c, dict):
            continue
        name = str(c.get("name") or "").strip()
        tokens = {t for t in re.findall(r"[^\W\d_]+", name.lower()) if len(t) >= 3}
        if not tokens or tokens & (_player_tokens() | {"you"}):
            continue
        present = c.get("present") is True
        npc = world.find_npc(name)
        if npc is None:
            if tokens & excluded:
                continue
            capitalised = [w for w in re.findall(r"[^\W\d_]+", name)
                           if w[0].isupper() and len(w) >= 3 and w not in _NOT_NAME_WORDS
                           and not (LANG and w.lower() in LANG.stems("titles"))]
            if not capitalised or (source_text and not any(
                    re.search(rf"\b{w}\b", source_text) for w in capitalised)):
                continue
            aliases = [a.lower().strip() for a in (c.get("aliases") or [])
                       if isinstance(a, str) and a.strip()][:3]
            world.add_npc(NPC(
                name=name, important=True,
                persona=str(c.get("persona") or "").strip() or "Someone Kael has met.",
                location=world.location if present else "", aliases=aliases,
            ))
            changes["added"].append(name)
            # Placeholder for the log: what they were doing when met.
            doing = _short_placeholder(c.get("doing"))
            if doing:
                world.graph.node(world.npcs[name].id)["intro"] = doing
                changes["doing"][name] = doing
        elif present and (npc.location == "" or
                          (changes["moved_to"] and npc.location == old_location
                           and not changes.get("own_room"))):
            # Only someone with unknown whereabouts, or a companion who was
            # with Kael and came along, becomes present. An NPC known to be
            # somewhere else stays there: in play, "Borla's torchlight" in
            # the narration made the tracker put Borla on the road.
            npc.location = world.location
    # Day 5: the things the narration describes here become Item nodes AT
    # this place, so the world has content and drift is checkable (a prop
    # AT another place showing up here). Code checks each one: the name must
    # appear in the narration (the tracker can't add things the DM never
    # wrote), and nothing already here is added twice.
    narration_lower = (source_text or "").lower()
    place_words = set(re.findall(r"[^\W\d_]+", world.location.lower()))
    not_things = _NOT_THINGS | set(LANG.stems("not_things") if LANG else [])
    small = {"the", "a", "an", "some", "s"} | set(LANG.article_words if LANG else [])
    for o in (update.get("objects") or [])[:6]:
        if not isinstance(o, dict):
            continue
        words = [w for w in re.findall(r"[^\W\d_]+", str(o.get("name") or "").lower()) if w not in small]
        name = " ".join(words[:5 if LANG else 3])
        # what it is: the last word in English ("iron key"), the first in most others ("chave de ferro")
        head = (words[0] if LANG else words[-1]) if words else ""
        if len(head) < 3 or head not in narration_lower:
            continue
        # Not things: smells, light, weather, sounds (props run: "coppery
        # scent", "orange glow", "mist", "sky"), or the place itself ("river
        # ford" at the river ford).
        if head in not_things or set(words) <= place_words:
            continue
        # One per kind of thing per place: "smooth stones" then "stone" then
        # "flat stone" were three items.
        if any(_same_thing(world.graph.node(i)["name"], name)
               for i in world.items_at(world.location)):
            continue
        if len(world.items_at(world.location)) >= MAX_ITEMS_PER_PLACE:
            break
        if world.add_item(name, detail=_short_placeholder(o.get("detail")), by="tracker"):
            changes["objects"].append(name)
    return changes


def bring_companions(world: WorldState, player_input: str, old_location: str,
                     were_here=None) -> list:
    """After a move, NPCs the PLAYER says they go with come along ("I follow
    him out", "with Vexin", "Vexin and I"). The player's own words beat the
    tracker here: in play it left Vexin in the tavern 3/3 times although Kael
    had just said "I follow him out". Pronouns mean the active NPC."""
    text = _unquoted(player_input).lower()
    moved = []
    for npc in world.npcs.values():
        # were_here: who was with Kael when the turn started. The tracker may
        # already have moved them (its came-along rule), and then they never
        # joined the party (companions eval, Day 4: Tallow walked out with
        # Kael but stopped following on the next move).
        was_here = (npc.name in were_here) if were_here is not None else npc.location == old_location
        if not was_here or not npc.important:
            continue
        ref = _npc_ref(npc, world)
        if ref and (re.search(rf"\b(?:follow(?:s|ing)?|with|alongside|accompan\w+)\s+(?:the\s+)?{ref}\b", text)
                    or re.search(rf"\b{ref}\s+and\s+i\b|\bi\s+and\s+{ref}\b", text)):
            npc.location = world.location
            # Day 4: they now travel with Kael until left behind (before,
            # a companion followed only on the move where the player said so).
            world.join_party(npc.name, by="player")
            moved.append(npc.name)
    return moved


def _names(names) -> str:
    names = list(names)
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def _trim_sentences(text: str, max_chars: int = 220) -> str:
    text = " ".join(str(text).split())
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars]
    end = max(cut.rfind(". "), cut.rfind('." '), cut.rfind("! "), cut.rfind("? "))
    return (cut[:end + 1] if end > 60 else cut.rstrip() + "...")


def log_turn(world: WorldState, *, action: str, npc_name: str, npc_line: str,
             start_location: str, were_here: set, left_behind: list, party_before: set,
             scene_update: dict, narration: str, arrived_first: bool = False, passed=""):
    """Write this turn into the timeline log (Day 4), built from what the
    code already knows, not from the narration: Kael's action (the player's
    words, refused claim already stripped), the NPC agent's own line, who
    was left behind / joined, the move, the time passing, who was met. Each
    line is stamped with the full date and place and KNOWN by its witnesses.
    Placeholders from the tracker (what a new character was doing, what a
    new place was like) fill the gaps (stopgap until Day 5)."""
    me = world.player_name.split()[0]
    here_now = {n.name for n in world.present_npcs()}
    end_location = world.location
    moved = end_location != start_location
    w_start = sorted(were_here)
    # arrived_first (the early move, arrival_place): Kael walked over THEN
    # talked ("I walk over to the Black Anvil smithy and ask Borla..."), so
    # the move goes first and the talk is stamped at the destination. Before,
    # Borla's answer was logged at the market square.
    if moved and arrived_first:
        party_now = [n.name for n in world.party()]
        company = [n for n in party_now if world.npcs[n].location == end_location]
        who = me + (f" and {_names(company)}" if company else "")
        world.log(f"{who} left for {end_location}.", w_start, start_location)
        world.log(f"{who} arrived.", sorted(here_now), end_location)
        if action:
            world.log(f'{me} (in the player\'s words): "{_trim_sentences(action)}"', sorted(here_now), end_location)
        if npc_line:
            world.log(f"{npc_name}: {_trim_sentences(npc_line)}", sorted(here_now), end_location)
        moved = False  # the move is logged
        start_location, w_start = end_location, sorted(here_now)
        action = npc_line = ""
    if action:
        world.log(f'{me} (in the player\'s words): "{_trim_sentences(action)}"', w_start, start_location)
    if npc_line:
        world.log(f"{npc_name}: {_trim_sentences(npc_line)}", w_start, start_location)
    if left_behind:
        world.log(f"{me} left {_names(left_behind)} behind.", w_start, start_location)
    party_now = [n.name for n in world.party()]
    joined = [n for n in party_now if n not in party_before]
    if joined:
        world.log(f"{_names(joined)} joined {me} and travel with him now." if me == "Kael" else
                  f"{_names(joined)} joined {me} and travel together now.", w_start, start_location)
    company = [n for n in party_now if world.npcs[n].location == end_location]
    who = me + (f" and {_names(company)}" if company else "")
    if moved:
        world.log(f"{who} left for {end_location}.", w_start, start_location)
    if passed == "":  # not said by the caller (understanding.time): the English patterns
        passed = time_passed(action, narration)
    if passed is not None:
        before = world.clock_text()
        world.advance_clock(*passed)
        if world.clock_text() != before:
            world.log(f"Time passed: it is now {world.clock['part']}.", sorted(here_now), end_location)
    if moved:
        situation = (scene_update or {}).get("situation") or ""
        world.log(f"{who} arrived." + (f" The place: {situation}." if situation else ""),
                  sorted(here_now), end_location)
    doings = (scene_update or {}).get("doing") or {}
    for name in (scene_update or {}).get("added") or []:
        npc, doing = world.npcs.get(name), doings.get(name, "")
        if npc is None:
            continue
        if world.is_present(npc):
            world.log(f"{me} met {name}" + (f", who {doing}." if doing else "."),
                      sorted(here_now), end_location)
        else:
            world.log(f"{name} was mentioned" + (f": {doing}." if doing else "."), w_start, start_location)


def _npc_ref(npc: NPC, world: WorldState) -> str:
    """Regex alternation for the ways the player can refer to this NPC:
    name parts, aliases without the article, and pronouns if active."""
    refs = [re.escape(t) for t in npc.name_tokens()] + [
        re.escape(re.sub(r"^(?:the|a|an)\s+", "", a.lower())) for a in npc.aliases]
    if npc.name == world.active_npc:
        refs += ["him", "her", "them"]
    return "(?:" + "|".join(refs) + ")" if refs else ""


def party_leavers(player_input: str, world: WorldState) -> list:
    """Companions the player leaves behind this turn: "I leave Silas here",
    "without Silas", "I tell Silas to wait", "part ways with Silas", "Silas
    stays", "I go alone", or a quoted "Wait here, Silas." (also with no name
    when only one companion is around). Deterministic: Kael's own choice."""
    party = [n for n in world.party() if world.is_present(n)]
    if not party:
        return []
    text = _unquoted(player_input).lower()
    if re.search(r"\b(?:go|goes|going|head|heads|heading|set off|leave|leaves|continue|walk|ride)\s+"
                 r"(?:on\s+)?(?:alone|by myself)\b|\bon my own\b", text):
        return [n.name for n in party]
    out = []
    for npc in party:
        ref = _npc_ref(npc, world)
        if ref and re.search(
                rf"\bleav(?:e|es|ing)\s+(?:the\s+)?{ref}\s+(?:here|behind|alone|at|in|with|by|to)\b"
                rf"|\bwithout\s+(?:the\s+)?{ref}\b"
                rf"|\b(?:tell|tells|ask|asks)\s+(?:the\s+)?{ref}\s+to\s+(?:wait|stay|remain|go home|head home|keep watch)\b"
                rf"|\bpart(?:s|ing)?\s+ways\s+with\s+(?:the\s+)?{ref}\b"
                rf"|\b(?:say|says|bid|bids)\s+(?:goodbye|farewell)\s+to\s+(?:the\s+)?{ref}\b"
                rf"|\b{ref}\s+(?:stays|waits|remains)\b", text):
            out.append(npc.name)
    for quote in _quoted_parts(player_input):
        q = quote.lower()
        # "rest" + "wait for me": playthrough 2 ("Rest here, Borin, and keep
        # the fire low.") left Borin in the party.
        if not re.search(r"\b(?:wait|stay|remain|rest)\s+(?:here|behind|outside|with|by)\b"
                         r"|\bwait for me\b", q):
            continue
        named = [n for n in party if any(re.search(rf"\b{re.escape(t)}\b", q) for t in n.name_tokens())]
        for npc in named or (party if len(party) == 1 else []):
            if npc.name not in out:
                out.append(npc.name)
    return out


def arrival_place(player_input: str, world: WorldState) -> str:
    """A known place the player heads to by name AND where a known NPC they
    name is: "I walk back to the red griffin tavern ... ask Grimbold". The
    move is applied before the addressee is resolved, so that NPC's agent
    answers (in the Day 4 play session the tracker moved Kael only after the
    narration, so Grimbold was "not here" and his agent never ran). Every
    distinctive word of the place's name must appear in the line."""
    text = _unquoted(player_input).lower()
    if not _MOVEMENT.search(text):
        return ""
    words = set(re.findall(r"[a-z]+", text))
    current = _place_key(world.location)
    for place in world.known_places():
        if _place_key(place) == current:
            continue
        specific = place.split("--")[-1]
        key = {w for w in re.findall(r"[a-z]+", specific.lower())
               if len(w) >= 3 and w not in {"the", "old", "and", "near", "inn"}}
        if not key or not key <= words:
            continue
        if any(n.location == place and n.important and _mention_positions(text, n)
               for n in world.npcs.values()):
            return place
        # The place is the destination: its name right after "to/into/reach/
        # back to the". witnesses eval: "walk down the main street to the
        # smithy" stopped at "the main street" 5/6 (the tracker's choice), so
        # the secret meant for Tallow was told to an empty street.
        name_rx = r"\W+".join(re.escape(w) for w in re.findall(r"[a-z]+", specific.lower())
                              if w not in {"the"})
        if name_rx and re.search(rf"\b(?:to|into|reach|reaches|reaching|enter|enters|entering)\s+"
                                 rf"(?:the\s+|old\s+)*{name_rx}\b", text):
            return place
    return ""


def worldbuild(world: WorldState, prompt: str) -> str:
    messages = [
        {"role": "system", "content": WORLDBUILD_SYSTEM},
        {"role": "user", "content": (
            f"ESTABLISHED FACTS:\n{world.context_brief()}\n\n"
            + campaign_block(world, prompt, title="CAMPAIGN WIKI (ground truth: never contradict it; "
                                                  "only invent what it does not already say)") +
            f"INVENT: {prompt}"
        )},
    ]
    content, _ = chat(write_in_language(messages), options=WORLDBUILD_OPTIONS)
    return content
