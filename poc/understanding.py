"""What the player's line means for the game, whatever language it is in.

The orchestrator asks these questions; it never looks at words itself:

    u = understanding.of(world, line, asked)     # one per turn
    u.addressee(world), u.arrival(world), u.leavers(world), u.ruling(world) ...

Two ways to answer them:
- EnglishRules: the patterns in agents.py, tuned on months of English play,
  and the claim judge. Used only for sessions in English, so English plays
  exactly as it did before there were other languages.
- ModelReading: one model call (reader.py), for every other language. A new
  language needs nothing here.
"""
import agents
import reader


def of(world, line: str, asked: str = ""):
    return ModelReading(world, line, asked) if agents.LANG else EnglishRules(world, line, asked)


def nothing(world, line: str):
    """No player's line this turn (a /dm request moved the story on)."""
    if not agents.LANG:
        return EnglishRules(world, line)
    u = ModelReading.__new__(ModelReading)
    u.raw, u.line, u.r = line, line, reader.neutral()
    return u


class EnglishRules:
    def __init__(self, world, line, asked=""):
        self.raw, self.line = line, line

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
        return agents.judge_claim(world, self.line)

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

    def time(self, action, narration, update):
        return agents.time_passed(action, narration)


class ModelReading:
    def __init__(self, world, line, asked=""):
        self.raw = self.line = agents.LANG.quotes(line)
        self.r = reader.read(world, self.raw, asked, language=agents.LANG.english_name)
        print(f"[reader] {self.raw[:80]!r}: " + ", ".join(
            f"{k}={v}" for k, v in self.r.items() if v and k not in ("parts", "not_true")), flush=True)

    def confirm(self):
        words = agents.LANG.yes_or_no(self.raw)
        return words or {"says yes": "yes", "says no": "no"}.get(self.r["intent"], "")

    def play(self, world, line=None):
        if line is not None:  # the action the player just said yes to: read when it was first said
            asked_for = dict(world.pending_reading or {})
            self.line, self.r = line, {**reader.neutral(), **asked_for, "claim": None}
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
        return any(p.get("kind") == "speech" for p in self.r["parts"])

    def ruling(self, world):
        return {"claim": self.r["claim"], "parts": self.r["parts"]}

    def simple(self, world):
        return not self.r["risky"] and self.r["intent"] == "plays on" and not self.r["claim"]

    def to_active(self, world):
        active = world.npcs.get(world.active_npc)
        return bool(active and active.important and world.is_present(active) and self.r["talks_to"] == active.name)

    def shift(self, world):
        return bool(self.r["goes_to"])

    def without_ruling(self, world, verdict):
        return verdict

    asks_to_move_on = property(lambda self: self.r["intent"] == "asks what happens next")
    goes_on = property(lambda self: bool(self.r["goes_to"] or self.r["until"] or self.r["next_day"]))
    wraps_up = property(lambda self: self.r["intent"] == "ends the scene")

    def own_action(self, assertion):
        """The line without what was made up: its own and spoken parts."""
        keep = [str(p.get("quote", "")).strip(" ,;") for p in self.r["parts"] if p.get("kind") in ("own", "speech", "known")]
        return " ".join(k[:1].upper() + k[1:] + ("" if k[-1:] in ".!?…\"”" else ".") for k in keep if k)

    def refused_in_story(self, world, verdict, action):
        """A claim about how someone here reacts is refused by them, in the story."""
        if not any(p.get("kind") == "other" for p in self.r["parts"]):
            return False
        text = self.line.lower()
        return any(agents._mention_positions(text, n) or n.name == self.r["talks_to"] for n in world.present_npcs())

    def may_move(self, verdict):
        return bool(verdict.get("scene_shift") or self.r["goes_to"])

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

    def time(self, action, narration, update):
        """From the player's line, else from the tracker, which read the narration."""
        if self.r["until"] or self.r["next_day"]:
            return self.r["until"] or "morning", self.r["next_day"]
        part = str((update or {}).get("time") or "")
        if part in reader.PARTS_OF_DAY or (update or {}).get("next_day") is True:
            return (part if part in reader.PARTS_OF_DAY else "morning"), (update or {}).get("next_day") is True
        return None
