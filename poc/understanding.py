"""What the player's line means for the game, whatever language it is in.

The orchestrator asks these questions; it never looks at words itself:

    u = understanding.of(world, line, asked)     # one per turn
    u.addressee(world), u.arrival(world), u.leavers(world), u.ruling(world) ...

Two ways to answer them:
- EnglishRules: the patterns in agents.py, tuned on months of English play,
  and the claim judge. Used only for sessions in English, so English plays
  exactly as it did before there were other languages.
- ModelReading: the same judge, and one more small model call (reader.py), for
  every other language. A new language needs nothing here.
"""
import agents
import invention
import judge
import knowledge
import reader
import repeats
import timeflow


def of(world, line: str, asked: str = ""):
    return ModelReading(world, line, asked) if agents.LANG else EnglishRules(world, line, asked)


def nothing(world, line: str):
    """No player's line this turn (a /dm request moved the story on)."""
    if not agents.LANG:
        return EnglishRules(world, line)
    u = ModelReading.__new__(ModelReading)
    u.raw, u.line, u.r, u.j, u.invented = line, line, reader.neutral(), {"claim": None, "parts": []}, []
    return u


def own_account(world, line: str) -> bool:
    """Said to someone's face, about how the character knows them: speech."""
    return agents.answers_how(world, line) or any(called for *_, called in knowledge.names_used(world, line))


class EnglishRules:
    def __init__(self, world, line, asked=""):
        self.raw, self.line, self.invented = line, line, []  # invented: what the line adds to the world (invention.py)

    def confirm(self) -> str:
        return agents.confirm_reply(self.raw)

    def play(self, world, line=None):
        """The line as it is played (another one, after a "yes")."""
        self.line = agents.first_person(self.raw if line is None else line, world)
        return self.line

    def leavers(self, world):
        return agents.party_leavers(self.line, world)

    def arrival(self, world):
        return agents.arrival_place(self.line, world)

    def addressee(self, world):
        return agents.resolve_addressee(self.line, world)

    def ruling(self, world):
        r = agents.judge_claim(world, self.line)
        if r is not None:
            if r["claim"] and own_account(world, self.line):
                r["claim"] = None
            r["claim"], self.invented = invention.settle(world, self.line, r["claim"], parts=r.get("parts") or [])
        return r

    def simple(self, world):
        return not agents.may_end_scene(self.line) and agents.looks_simple(self.line, world)

    def to_active(self, world):
        return agents.addresses_active_npc(self.line, world)

    def shift(self, world):
        return agents.looks_like_scene_shift(self.line, world)

    def without_ruling(self, world, verdict):
        """The judge gave no answer: the older checks rule."""
        return agents.rule_claim(world, self.line, verdict)

    asks_to_move_on = property(lambda self: agents.asks_to_move_on(self.line))
    goes_on = property(lambda self: agents.goes_on(self.line))
    wraps_up = property(lambda self: agents.wrapping_up(self.line))

    def scene_over(self, verdict):
        return bool(verdict.get("scene_over")) or self.wraps_up

    @property
    def leaves(self):
        """Does the line itself take the character somewhere?"""
        return self.goes_on or agents.player_may_move(self.line, {})

    def own_action(self, assertion):
        return agents.strip_claim(self.line, assertion)

    def refused_in_story(self, world, verdict, action):
        return agents.refusal_stays_in_world(self.line, verdict, world, action)

    def may_move(self, verdict):
        return agents.player_may_move(self.line, verdict)

    @property
    def looks(self):
        return bool(agents._LOOK.search(agents._unquoted(self.line).lower()))

    task = None  # English has its own word list for that (suggestions.TASK_WORDS)

    def brings(self, world, old_location, were_here):
        return agents.bring_companions(world, self.line, old_location, were_here)

    def passing(self):
        """How far this line moves the clock: a timeflow step, or None."""
        said = agents.time_passed(self.line, "")
        far = timeflow.english(agents._unquoted(self.line).lower())
        return far if far and (far["days"] or not said) else timeflow.step(*said) if said else None

    def time(self, action, narration, update):
        return agents.time_passed(action, narration)


class ModelReading:
    def __init__(self, world, line, asked=""):
        self.raw = self.line = agents.LANG.quotes(line)
        self.invented = []
        try:
            self.j = judge.read_claim(world, self.raw, chat=agents.chat, native=True)
            if self.j["claim"] and (self._said_to_them(self.j["claim"]["assertion"]) or own_account(world, self.raw)):
                self.j["claim"] = None
            if not asked:  # (a yes or a no invents nothing)
                self.j["claim"], self.invented = invention.settle(world, self.raw, self.j["claim"], parts=self.j["parts"])
        except ValueError as e:
            print(f"[{e}] -- the line is played as it is", flush=True)
            self.j = {"claim": None, "parts": []}
        self.r = reader.neutral() if self._only_asked_about(world) else \
            reader.read(world, self.raw, asked, parts=self.j["parts"])
        print(f"[reader] {self.raw[:80]!r}: " + ", ".join(
            f"{k}={v}" for k, v in {**self.r, "claim": self.j["claim"]}.items() if v), flush=True)

    @staticmethod
    def _said_to_them(assertion: str) -> bool:
        """"You've been watching me since yesterday", without quotes: the player's
        "you" is whoever the character talks to, so it is speech, true or not."""
        you = agents.LANG.stems("you")
        return bool(you) and all(repeats.about(part, you) for part in assertion.split("; "))

    def _only_asked_about(self, world):
        """Refused with a question: nothing of the line is played now, so there is
        nothing more to read (it is read when the player says yes)."""
        return bool(self.j["claim"]) and not self.refused_in_story(world, None, None)

    def confirm(self):
        words = agents.LANG.yes_or_no(self.raw)
        return words or {"says yes": "yes", "says no": "no"}.get(self.r["intent"], "")

    def play(self, world, line=None):
        if line is not None:  # the action the player just said yes to: read when it was first said
            self.line, self.j = line, {"claim": None, "parts": []}
            self.r = reader.read(world, line)
        return self.line

    def leavers(self, world):
        party = {n.name for n in world.party()}
        return [n for n in self.r["stays_behind"] if n in party]

    def arrival(self, world):
        place = self.r["goes_to"]
        return place if place in world.known_places() and place != world.location else ""

    def addressee(self, world):
        npc = world.npcs.get(self.r["talks_to"])
        if npc is None:  # nobody named: whoever is alone here with the character is the one they talk to
            here = [n for n in world.present_npcs() if n.important]
            alone = len(here) == 1 and not world.is_present(world.npcs.get(world.active_npc))
            return here[0].name if alone and self._speaks() else None
        if world.is_present(npc) or (not npc.location and self.r["goes_to"]):
            return npc.name  # (called out on arrival: found here)
        return None

    def _speaks(self):
        return any(p.get("kind") == "speech" for p in self.j["parts"])

    def ruling(self, world):
        return {"claim": self.j["claim"], "parts": self.j["parts"]}

    def simple(self, world):
        """No Referee needed: nothing at stake, or only words are (a lie, a
        threat, a bargain): the character spoken to decides how they take it."""
        if self.j["claim"] or self.asks_to_move_on:
            return False
        return not self.r["risky"] or (self._speaks() and bool(self.r["talks_to"]))

    def to_active(self, world):
        active = world.npcs.get(world.active_npc)
        return bool(active and active.important and world.is_present(active) and self.r["talks_to"] == active.name)

    def shift(self, world):
        return bool(self.r["goes_to"])

    def without_ruling(self, world, verdict):
        return verdict

    asks_to_move_on = property(lambda self: self.r["intent"] == "asks what happens next")
    goes_on = property(lambda self: bool(self.r["goes_to"] or self.passing()))
    wraps_up = property(lambda self: self.r["intent"] == "ends the scene")

    @property
    def leaves(self):
        return bool(self.r["goes_to"])

    def scene_over(self, verdict):
        return self.wraps_up  # read from the line itself; the Referee ended scenes over a cloak put on

    def own_action(self, assertion):
        """The line without what was made up: its own and spoken parts."""
        keep = [str(p.get("quote", "")).strip(" ,;") for p in self.j["parts"] if p.get("kind") in ("own", "speech", "known")]
        return " ".join(k[:1].upper() + k[1:] + ("" if k[-1:] in ".!?…\"”" else ".") for k in keep if k)

    def refused_in_story(self, world, verdict, action):
        """A claim about how someone here reacts is refused by them, in the story."""
        if not any(p.get("kind") == "other" for p in self.j["parts"]):
            return False
        text = self.line.lower()
        return any(agents._mention_positions(text, n) for n in world.present_npcs())

    def may_move(self, verdict):
        """Waiting until dawn, the narration may wander out of the door; the
        character doesn't, unless they said so or the scene was cut."""
        return bool(self.r["goes_to"] or self.wraps_up or self.asks_to_move_on or verdict.get("move_on"))

    @property
    def looks(self):
        return self.r["looks"]

    @property
    def task(self):
        return bool(self.r["looks"] or self.r["goes_to"] or (self.r["risky"] and not self._speaks()))

    def brings(self, world, old_location, were_here):
        moved = []
        for name in self.r["goes_with"]:
            npc = world.npcs.get(name)
            if npc and npc.important and (name in were_here if were_here is not None else npc.location == old_location):
                npc.location = world.location
                world.join_party(name, by="player")
                moved.append(name)
        return moved

    def passing(self):
        """How far this line moves the clock: a timeflow step, or None."""
        r = self.r
        if r["days"]:
            return timeflow.step(days=r["days"])
        if r["until"] or r["next_day"]:
            return timeflow.step(r["until"] or "morning", r["next_day"])
        return timeflow.step() if r["takes_hours"] else None

    def time(self, action, narration, update):
        """From the player's line, else from the tracker, which read the narration."""
        if self.r["until"] or self.r["next_day"]:
            return self.r["until"] or "morning", self.r["next_day"]
        part = str((update or {}).get("time") or "")
        if part in reader.PARTS_OF_DAY or (update or {}).get("next_day") is True:
            return (part if part in reader.PARTS_OF_DAY else "morning"), (update or {}).get("next_day") is True
        return None
