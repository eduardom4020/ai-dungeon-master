"""Suggested actions (milestone 1, phase 6): three short things the player
character could TRY next, shown as numbered cards above the prompt, in
ACTION moments only:
- yes: a practical task with little role play (searching a room, picking
  a road, crossing a river, fixing something), a physical or risky task
  (a climb, sneaking, a lock, a fight, a chase), or a scene that has
  stalled and needs the player to take the lead (they wait, hesitate,
  nothing is happening);
- no: role play, talking, persuading or convincing someone, bargaining,
  asking about something, planning or drafting a strategy, weighing a
  complex choice, a personal or emotional moment. Suggestions there would
  put words in the player's mouth and break the immersion.

- **When.** The plan put a "challenge" flag in the router. The router's
  Referee prompt is tuned and evaluated, and what matters is the situation
  AFTER the narration (the guard turned; the ledge is ahead). So the flag is
  decided here, after the narration, in two steps:
  1. a free keyword gate (`worth_asking`): no task words in the player's
     line or the narration, an out-of-character /dm turn, or a refused
     claim -> no call at all. Dialogue turns almost never pass it.
  2. one small JSON call (`suggest`) that decides whether this is a task
     situation (a physical or risky task: a climb, stealth, a fight, a
     chase, an escape) and, if so, gives three actions.
- **What.** Actions the character attempts, never outcomes or claims
  ("Climb the drainpipe", not "You climb it easily"). `clean` drops
  anything phrased as a result, a claim, or not as an action, and the
  probe checks it on real scenes (evals/probe_suggestions.py).
- **How they're used.** A click puts the action in the prompt, in the first
  person ("I climb the drainpipe."), to send or edit: never sent directly.
"""
import json
import re

import agents

TASK_WORDS = re.compile(r"\b(" + "|".join([
    "climb\\w*", "ledge", "roof\\w*", "wall", "drainpipe", "rope", "jump\\w*", "leap\\w*", "fall\\w*", "cliff",
    "sneak\\w*", "hide", "hiding", "hidden", "shadows?", "creep\\w*", "crouch\\w*", "stealth\\w*", "patrol\\w*",
    "sentr\\w*", "guards?", "lock\\w*", "pick\\w*", "window", "infiltrat\\w*", "alarm\\w*", "trap\\w*",
    "chase\\w*", "pursu\\w*", "flee\\w*", "run(?:s|ning)?", "escape\\w*", "follow\\w*",
    "fight\\w*", "attack\\w*", "swing\\w*", "strike\\w*", "punch\\w*", "sword\\w*", "blade\\w*", "knife",
    "daggers?", "guns?", "shoot\\w*", "shot", "arrows?", "bow", "dodge\\w*", "ambush\\w*", "wolf", "wolves",
    "beast\\w*", "monster\\w*", "charg\\w*", "lunge\\w*", "grab\\w*", "fire", "flames?", "burning",
    "collaps\\w*", "flood\\w*", "drown\\w*", "swim\\w*", "storm", "danger\\w*", "threat\\w*",
    # practical tasks, with little role play
    "search\\w*", "open\\w*", "doors?", "chests?", "drawers?", "boxe?s?", "crates?", "desk", "shel(?:f|ves)",
    "examin\\w*", "inspect\\w*", "cross\\w*", "bridge", "river", "paths?", "roads?", "fork\\w*", "trail\\w*",
    "maps?", "repair\\w*", "fix\\w*", "dig\\w*", "tracks?", "footprints?", "stairs", "tunnel\\w*", "cellar",
    "gates?", "blocked", "stuck", "broken",
]) + r")\b", re.I)

# The player waits, hesitates, looks around, or the DM hands the move back:
# a scene that needs the player to take the lead.
STALLED = re.compile(r"^\s*(?:i\s+)?(?:just\s+)?(?:wait\w*|look\w* around|do nothing|stand\w*(?: still| there)?|"
                     r"stay\w*|hesitat\w*|linger\w*|keep going|continue\w*|hm+|\.\.\.|ok(?:ay)?)\b", re.I)
HANDS_BACK = re.compile(r"what (?:do|will|would) you do|the choice is yours|it'?s up to you", re.I)

SYSTEM = """You help a player of a text role-playing game. Read where the scene stands, and decide what kind of moment it is NOW.

"action": the character faces something to DO rather than to SAY or DECIDE:
- a practical task with little role play: searching a room, opening or getting past something, picking which road to take, crossing a river, fixing or finding something;
- a physical or risky task: a climb, sneaking past guards, a lock, a fight, a chase, an escape, a fire, a beast, a danger closing in;
- a scene that has stalled, but ONLY when a NOTE below says so.

"roleplay": the moment is about people, words or a plan:
- talking with someone, persuading or convincing them, bargaining, asking about something;
- planning or drafting a strategy, weighing a complex choice;
- a personal or emotional moment;
- a quiet or calm moment the player chose to spend (listening, resting, watching, enjoying a drink).
When it is both (convincing a guard to open the gate), it is "roleplay": the player should find their own words.

Only for "action", give exactly 3 short actions the character could TRY next:
- each one an imperative, 2 to 7 words: "Climb the drainpipe", "Wait for the guard to turn", "Throw the lantern at the wolf";
- three different approaches (a bold one, a careful one, a clever one);
- only things the scene makes possible, using only people, places and things the scene mentions;
- an attempt, NEVER its result: no "successfully", "easily", "manage to", no "you ...", nothing about how it turns out;
- no dialogue and no talking (no "Ask...", "Tell...", "Convince..."): those are the player's own words to find;
- no invented facts about the world.

Return JSON only: {"kind": "action" or "roleplay", "why": "a few words", "actions": ["...", "...", "..."]} (actions empty for "roleplay")."""

_OUTCOME = re.compile(r"\b(succeed\w*|success\w*|manag\w+ to|easily|finally|safely|it works|works|without fail|"
                      r"unnoticed by all|you (?!can\b))", re.I)
# a claim about the world dressed as an action ("Kick the cobwebs to reveal hidden hooks")
_CLAIM = re.compile(r"\b(reveal\w*|uncover\w*|discover\w*|hidden|secret\w*)\b", re.I)
# a line of dialogue (the player says what their character says themselves)
_SPEECH = re.compile(r"[\"“”]|(?:^|\s)['‘][^'’]+['’]")
# talking is role play: the player finds their own words
_TALK = {"ask", "tell", "say", "talk", "speak", "convince", "persuade", "bargain", "haggle", "negotiate", "plead",
         "flatter", "lie", "explain", "argue", "discuss", "chat", "promise", "offer", "beg", "apologize", "apologise"}
_NOT_VERB = {"i", "you", "he", "she", "they", "we", "it", "the", "a", "an", "his", "her", "their", "your", "my",
             "kael", "there", "this", "that"}


def worth_asking(player_input: str, dm_text: str, verdict: dict | None = None) -> bool:
    """The free gate: task words, a stalled scene, or the DM handing the move
    back; never /dm or a refused claim."""
    verdict = verdict or {}
    if str(player_input).strip().lower().startswith("/dm") or verdict.get("awaiting_player") \
            or verdict.get("player_assertion"):
        return False
    if not dm_text.strip():
        return False
    if agents.LANG:  # the reader's own flag (understanding.ModelReading.task), not English words
        return bool(verdict.get("task") or verdict.get("move_on") or verdict.get("quiet_turns"))
    tail = " ".join(re.split(r"(?<=[.!?])\s+", dm_text.strip())[-4:])  # where the scene ends up
    return bool(TASK_WORDS.search(player_input) or TASK_WORDS.search(tail) or STALLED.search(player_input)
                or HANDS_BACK.search(tail))


def clean(actions) -> list:
    """Keep only short attempts in the imperative; drop outcomes and claims."""
    out = []
    for a in actions if isinstance(actions, list) else []:
        a = re.sub(r"\s+", " ", str(a)).strip().strip('"\'').rstrip(".!")
        a = re.sub(r"^\d+[.)]\s*", "", a)
        # a trailing "-ing" clause says how it goes ("Freeze, blending into the shadows"): keep the action
        if not agents.LANG:
            a = re.sub(r"(?:\s*[,;—–]|\s+-)\s*\w+ing\b.*$", "", a).strip()
        words = a.split()
        if agents.LANG:  # the English word checks don't apply: short, no speech, no question
            a = a[:1].upper() + a[1:]
            if 2 <= len(words) <= 12 and len(a) <= 80 and not _SPEECH.search(a) and "?" not in a and a not in out:
                out.append(a)
            continue
        if not (2 <= len(words) <= 10) or len(a) > 64:
            continue
        if words[0].lower().strip(",") in _NOT_VERB or words[0].lower() in _TALK or _OUTCOME.search(a) or _CLAIM.search(a) \
                or _SPEECH.search(a) or "?" in a or "!" in a:
            continue
        a = a[0].upper() + a[1:]
        if a.lower() not in (x.lower() for x in out):
            out.append(a)
    return out[:3]


def first_person(action: str) -> str:
    """"Climb the drainpipe" -> "I climb the drainpipe." (what goes in the prompt)."""
    a = action.strip().rstrip(".")
    if agents.LANG:  # already asked for in the first person
        return f"{a}." if a else ""
    return f"I {a[0].lower()}{a[1:]}." if a else ""


def stalled(player_input: str, dm_text: str) -> bool:
    """The player waits or hesitates, or the DM hands the move back: the scene
    needs the player to take the lead."""
    tail = " ".join(re.split(r"(?<=[.!?])\s+", dm_text.strip())[-3:])
    if agents.LANG:
        return False  # the DM moves a quiet scene on by itself (world.quiet_turns)
    return bool(STALLED.search(player_input) or HANDS_BACK.search(tail))


def suggest(world, player_input: str, dm_text: str, ask_json) -> dict:
    """{"task": bool, "why": str, "actions": [...]} (actions only in action moments)."""
    # Stalled is the game's call, not the model's: given people nearby, the model
    # called a stalled scene "roleplay"; given a quiet one, it called it "stalled".
    is_stalled = stalled(player_input, dm_text)
    note = ("\n\nNOTE: the scene has stalled (the player is waiting or hesitating, or the DM handed the move back). "
            "This IS an \"action\" moment: give 3 things the character could DO to get things moving "
            "(go somewhere, look into something, act), not things to say." if is_stalled else "")
    user = (f"WHERE THINGS STAND:\n{world.scene_block()}\n\n"
            f"WHAT THE PLAYER DID: {player_input}\n\n"
            f"WHAT HAPPENED (the narration):\n{dm_text.strip()[-1500:]}{note}\n\n"
            "Return the JSON.")
    if agents.LANG:
        user += (f"\n\nWrite the actions in {agents.LANG.english_name}, in the first person singular of the present tense, "
                 "as the player would type them (\"I climb the drainpipe\"), not in the imperative. Keep \"kind\" in English.")
    r = ask_json(SYSTEM, user, 0.2)  # low: the yes/no on "task situation" should not be a coin toss
    kind = str(r.get("kind", "")).lower() if isinstance(r, dict) else ""
    task = kind == "action" or (kind == "" and bool(r.get("task")) if isinstance(r, dict) else False)
    if is_stalled and not task and isinstance(r, dict) and r.get("actions"):
        task = True  # it gave actions for a stalled scene but kept calling it role play
    actions = clean(r.get("actions")) if task else []
    if len(actions) < 2:  # fewer than two good ones: none at all (still a task situation)
        actions = []
    return {"task": task, "why": str(r.get("why", ""))[:120] if isinstance(r, dict) else "", "actions": actions}


def ask_json_local(system: str, user: str, temperature: float = 0.4, cancel=None) -> dict:
    """One JSON call to the game's model ({} on failure). With `cancel` (a
    threading.Event), the call streams and stops as soon as it's set: the
    connection closes, which stops the model, so the player's next move
    doesn't wait for suggestions nobody will see (phase 10)."""
    from agents import chat
    for _ in range(2):
        if cancel is not None and cancel.is_set():
            return {}
        try:
            stream = {"stream": True, "on_token": lambda _p: cancel.is_set()} if cancel is not None else {}
            content, _ = chat([{"role": "system", "content": system}, {"role": "user", "content": user}],
                              options={"temperature": temperature, "num_predict": 160}, json_format=True, **stream)
            if cancel is not None and cancel.is_set():
                return {}
            data = json.loads(content)
            if isinstance(data, dict):
                return data
        except Exception:  # noqa: BLE001 -- retry once, then give up
            pass
    return {}
