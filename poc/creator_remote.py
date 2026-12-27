"""The world Creator in the game window (milestone 1, phase 7).

The Creator's logic (create_session.py, session_dev.py, creator_style.py)
talks to the person through an Interviewer: say, ask, choose, and the
named steps review (a core entity), gap (a missing page), show_theme (a
style to look at) and done. In the terminal those are prints and input().
Here, RemoteInterviewer sends each one to the game window as a "creator"
message, and waits for the window's answer:

    service -> window  {"type": "creator", "kind": "say", "text"}
                       {"type": "creator", "kind": "step", "text"}          a section heading
                       {"type": "creator", "kind": "ask", "id", "question", "default"}
                       {"type": "creator", "kind": "choose", "id", "question", "options": {key: label}, "default"}
                       {"type": "creator", "kind": "review", "id", "card": {title, provenance, sources,
                                                                           answer, note, proposal}}
                       {"type": "creator", "kind": "gap", "id", "card": {kind, why}, "default"}
                       {"type": "creator", "kind": "theme", "theme", "demo"}  the window shows the style live
                       {"type": "creator", "kind": "sound", "stage", "done", "total", ...}  library progress
                       {"type": "creator", "kind": "library", "id", "clips": [...], "available"}
                       {"type": "creator", "kind": "done", "world"}
    service -> window  {"type": "llm", "action": "stop"|"start", "id"}  free the GPU / take it back
                       {"type": "creator", "kind": "error", "text"}
    window -> service  {"type": "creator_answer", "id", "value"}
                       (review: {"pick": "k"|"f"|"o"|"", "text": "..."})
                       (library: {"regen": [clip ids]} or {"done": true})
                       {"type": "creator_cancel"}
                       {"type": "llm_done", "id", "ok"}   (answers "llm")

Nothing in the Creator's logic changes: it never knows which one it talks to.
"""
import itertools
import queue
import re
import threading


class Cancelled(Exception):
    """The person closed the Creator in the window."""


class RemoteInterviewer:
    auto = False

    def __init__(self, send, llm=None):
        self.send = send
        self.answers = queue.Queue()
        self._ids = itertools.count(1)
        self.stopped = threading.Event()  # set by cancel(): long jobs (the sound library) watch it
        self.hold_done = False            # run() shows the sound step before "done"
        self.llm = llm or LlmSwitch(send)
        self.pack = None  # the person's language (language.Pack), None = English

    def _t(self, text: str) -> str:
        return self.pack.tell(str(text)) if self.pack else str(text)

    # ---- the window's answers (service.py routes them here)
    def answer(self, msg_id, value):
        self.answers.put((msg_id, value))

    def cancel(self):
        self.stopped.set()
        self.answers.put((None, None))

    def _wait(self, msg_id):
        while True:
            got_id, value = self.answers.get()
            if got_id is None:
                raise Cancelled()
            if got_id == msg_id:
                return value

    def _out(self, kind, **data):
        self.send({"type": "creator", "kind": kind, **data})

    # ---- the Interviewer
    def say(self, text: str = ""):
        text = str(text)
        m = re.match(r"^\s*==\s*(.+)$", text)  # "== Reading the wiki" -> a heading
        if m:
            self._out("step", text=self._t(m.group(1).strip()))
        elif text.strip():
            self._out("say", text=self._t(text.strip()))

    def ask(self, question: str, default: str = "") -> str:
        i = next(self._ids)
        default = self._t(default) if default else default
        self._out("ask", id=i, question=self._t(question.strip()), default=default)
        value = self._wait(i)
        return str(value).strip() if value is not None and str(value).strip() else default

    def choose(self, question: str, options: dict, default: str) -> str:
        i = next(self._ids)
        self._out("choose", id=i, question=self._t(question.strip()),
                  options={k: self._t(v) for k, v in options.items()}, default=default)
        value = str(self._wait(i) or "")
        return value if value in options else default

    def review(self, c: dict) -> None:
        from create_session import apply_review
        i = next(self._ids)
        # (the provenance stays in English: the window knows its badge by it)
        self._out("review", id=i, card={**{k: c.get(k, "") for k in ("provenance", "sources", "answer", "proposal")},
                                        **{k: self._t(c.get(k, "") or "") for k in ("title", "note")}})
        value = self._wait(i) or {}
        apply_review(c, str(value.get("pick", "")), str(value.get("text", "")).strip())

    def gap(self, g: dict, default: str) -> str:
        i = next(self._ids)
        self._out("gap", id=i, card={k: self._t(g.get(k, "") or "") for k in ("kind", "why")}, default=default)
        value = str(self._wait(i) or "")
        return value if value in ("g", "o", "s") else default

    def show_theme(self, theme: dict, demo: str) -> None:
        self._out("theme", theme=theme, demo=demo)

    def done(self, world_id: str) -> None:
        if not self.hold_done:
            self._out("done", world=world_id)

    def library(self, clips: dict) -> dict:
        i = next(self._ids)
        self._out("library", id=i, **clips)
        value = self._wait(i)
        return value if isinstance(value, dict) else {"done": True}

    def names(self, world_id: str, rows: list) -> dict:
        """The pronunciation card: every name the voice needed help with."""
        i = next(self._ids)
        self._out("names", id=i, world=world_id, rows=rows)
        value = self._wait(i)
        return value if isinstance(value, dict) else {"done": True}

    def music_settings(self, settings: dict, references: list | None = None,
                       targets: list | None = None) -> tuple[dict, list]:
        """The music settings card: Creativity, Energy, Tone..., and the author's
        references. Returns (settings, references as the card lists them)."""
        import sound_plan
        i = next(self._ids)
        self._out("music_settings", id=i, settings=sound_plan.clean_settings(settings),
                  defaults=sound_plan.DEFAULT_SETTINGS,
                  references=[{k: r.get(k) for k in ("id", "name", "target", "strength", "note")}
                              for r in references or []],
                  targets=targets or sound_plan.targets(None))
        value = self._wait(i)
        value = value if isinstance(value, dict) else {}
        refs = value.pop("references", None)
        return sound_plan.clean_settings(value), (refs if isinstance(refs, list) else list(references or []))


class LlmSwitch:
    """Asks the window (which owns the processes) to stop or restart the story
    model, and waits for it. Not cancellable: the model must always come back."""

    def __init__(self, send):
        self.send = send
        self.replies = queue.Queue()
        self._ids = itertools.count(1)

    def answer(self, msg_id, ok):
        self.replies.put((msg_id, bool(ok)))

    def _ask(self, action: str, timeout: float) -> bool:
        i = next(self._ids)
        self.send({"type": "llm", "action": action, "id": i})
        while True:
            try:
                got, ok = self.replies.get(timeout=timeout)
            except queue.Empty:
                return False
            if got == i:
                return ok

    def stop(self) -> bool:
        return self._ask("stop", 60)

    def start(self) -> bool:
        return self._ask("start", 240)


def _minutes(clips: list) -> int:
    """Rough time for a list of clips on an RTX 4060 (phase 8 measurements)."""
    import audio_library
    return max(1, round(audio_library.estimate_seconds(clips) / 60))


def sound_step(world_id: str, io: RemoteInterviewer) -> None:
    """Plan the world's music and sounds, generate them, and let the person
    listen and regenerate. Stopping keeps what's already made."""
    import audio_library
    import campaign
    import sound_designer
    import sound_plan

    wd = campaign.world_dir(world_id)
    io.say("== Music and sounds")
    avail = audio_library.available()
    if not any(avail.values()):
        io.say("The music and sound models aren't installed on this PC, so this world will play without "
               "its own music and sounds for now. You can make them later from the start screen.")
        return
    plan = sound_plan.load_plan(wd)
    if plan is None or io.choose("This world already has a sound plan. Keep it, or plan again?",
                                 {"keep": "Keep it", "new": "Plan again"}, "keep") == "new":
        old = plan or {}
        settings, wanted = io.music_settings(old.get("settings") or {}, old.get("references"),
                                             sound_plan.targets(plan))
        refs = _references(wd, io, old.get("references"), wanted)
        io.say("The Sound Designer is listening to the world: its instruments, places and sounds...")
        plan = sound_designer.plan_world(wd, settings=settings, references=refs)
        sound_plan.save_plan(wd, plan)
    elif sound_designer.add_opening(wd, plan):  # planned before the opening was part of the library
        sound_plan.save_plan(wd, plan)
    io.say(f"Music in this style: {plan['music_style']}.")
    lib = audio_library.load_library(wd)
    missing = audio_library.todo(plan, lib)
    if missing:
        pick = io.choose(f"Make the music and sounds now ({len(missing)} pieces)?",
                         {"now": f"Yes, now (about {_minutes(missing)} min)", "later": "Later"}, "now")
        if pick != "now":
            io.say("You can make them later from the start screen.")
            return
        _generate(wd, io, None)
    while True:
        value = io.library(audio_library.summary(wd))
        if isinstance(value.get("choose"), dict):  # the versions picked on the card
            audio_library.choose(wd, value["choose"])
        if value.get("settings"):  # new settings or references: score again, make what changed
            settings, wanted = io.music_settings(plan.get("settings") or {}, plan.get("references"),
                                                 sound_plan.targets(plan))
            refs = _references(wd, io, plan.get("references"), wanted)
            io.say("The Sound Designer is working with your settings and references...")
            sound_designer.update(wd, plan, settings, refs)
            sound_plan.save_plan(wd, plan)
            io.say(f"Music in this style: {plan['music_style']}.")
            if audio_library.todo(plan, audio_library.load_library(wd)):
                _generate(wd, io, None)  # exactly the pieces that no longer match the plan
            continue
        regen = [str(x) for x in value.get("regen", []) if isinstance(x, str)]
        if not regen:
            return
        _generate(wd, io, regen)


def translate_step(world_id: str, io: RemoteInterviewer, lang: str) -> bool:
    """The world in the player's language. False if the person stopped it."""
    import create_session
    import language
    import wiki_translate
    if language.pack(lang) is None:
        return True
    try:
        create_session.translate(world_id, lang, io, cancel=io.stopped)
    except wiki_translate.Cancelled:
        io.say("Stopped the translation. What was already translated is kept, and the rest is done the first time someone plays it in that language.")
        return False
    return True


def _sync_sounds(world_id: str, io: RemoteInterviewer) -> None:
    """The sounds are planned now: the words that call them in other languages."""
    import wiki_translate
    try:
        wiki_translate.sync_sounds(world_id, log=lambda *_: None)
    except Exception as e:  # noqa: BLE001 -- the world is finished; those sounds just won't play by name
        print(f"[creator] sound words failed: {type(e).__name__}: {e}", flush=True)


def names_step(world_id: str, io: RemoteInterviewer, voice_on: bool) -> None:
    """How the narrator says the world's names: a respelling for each name the
    voice's dictionary doesn't know, to hear (▶) and fix."""
    import campaign
    import pronounce
    io.say("== How the narrator says names")
    if not voice_on:
        io.say("The narrator's voice is off or not installed, so this step is skipped.")
        return
    wd = campaign.world_dir(world_id)
    io.say("Finding the names the narrator wouldn't know how to say...")
    lex = pronounce.build(wd, pronounce.ask_json_local)
    while True:
        rows = [{"word": w, "say": e.get("say", ""), "ok": bool(e.get("phonemes")),
                 "owners": e.get("owners", [])[:3]} for w, e in sorted(lex.items())]
        if not rows:
            io.say("The narrator knows how to say every name in this world.")
            return
        value = io.names(world_id, rows)
        edits = value.get("say") if isinstance(value.get("say"), dict) else {}
        for w, say in edits.items():
            if w in lex and str(say).strip() and str(say).strip() != lex[w].get("say"):
                pronounce.set_say(wd, w, str(say).strip())
        lex = pronounce.load(wd)
        if value.get("done", True) or not edits:
            missing = [w for w, e in lex.items() if not e.get("phonemes")]
            if missing:
                io.say("Still unknown to the narrator (it will skip them): " + ", ".join(missing))
            return


def _references(wd, io: RemoteInterviewer, current, wanted) -> list:
    """Import the references the author added, keep or drop the others."""
    import audio_library
    if wanted and any(isinstance(w, dict) and w.get("path") for w in wanted):
        io.say("Listening to your references...")
    refs, problems = audio_library.sync_references(wd, current or [], wanted or [])
    for p in problems:
        io.say(f"Couldn't use a reference: {p}")
    for r in refs:
        if r.get("music_words") and any(isinstance(w, dict) and w.get("path") for w in wanted or []):
            io.say(f"{r['name']}: {r['music_words'] if r['looks_like'] == 'music' else r['sound_words']}.")
    return refs


def _generate(wd, io: RemoteInterviewer, only) -> None:
    import audio_library
    if not io.llm.stop():
        io.say("The story model didn't stop, so there isn't room on the graphics card. Skipping the sounds.")
        return
    try:
        audio_library.generate(wd, progress=lambda e: io._out("sound", **e), cancel=io.stopped,
                               only=only, reseed=bool(only))
    except audio_library.Cancelled:
        raise Cancelled()
    finally:
        if not io.llm.start():
            io._out("error", text=io._t("The story model didn't come back. Close the game and start it again."))


def run(mode: str, io: RemoteInterviewer, name: str = "", wiki: str = "", world: str = "",
        voice_on: bool = False, lang: str = "") -> str:
    """Make a world (mode "new" or "wiki"), or restyle one ("style").
    lang: the player's language; the world is translated into it too (before
    the sounds: that step stops the story model). "translate" only does that.
    Returns the world id. A world left half-made by a cancel is removed."""
    import shutil
    from pathlib import Path

    import campaign
    import create_session
    import creator_style

    import language
    io.pack = language.pack(lang)
    if mode == "style":
        camp = campaign.load(world)
        creator_style.choose_style(camp, io, camp.canon_text())
        io.done(world)
        return world
    if mode == "translate":
        translate_step(world, io, lang)
        io.done(world)
        return world
    if mode == "names":
        try:
            names_step(world, io, voice_on)
        except Cancelled:
            io.say("Stopped. What was already set is kept.")
        io.done(world)
        return world
    if mode == "sound":
        try:
            sound_step(world, io)
        except Cancelled:
            io.say("Stopped. What was already made is kept.")
        _sync_sounds(world, io)
        io.done(world)
        return world
    world_id = create_session.new_world_id(name or (Path(wiki).name if wiki else "quick"))
    io.hold_done = True  # the sound step comes before "done"
    # In another language: a new world, or a wiki written in it, is made in it
    # from the start; an English wiki is made in English, then translated.
    native = lang if io.pack and (mode != "wiki" or not Path(wiki).is_dir() or not create_session.wiki_is_english(wiki)) else ""
    try:
        with create_session.writing_in(native):
            if mode == "wiki":
                if not Path(wiki).is_dir():
                    raise ValueError(f"no folder at {wiki}")
                create_session.develop(world_id, Path(wiki).resolve(), io)
            else:
                create_session.new_without_wiki(world_id, io)
        if native:
            create_session.mark_language(world_id, native)
    except BaseException:
        out = campaign.world_dir(world_id)
        if out.exists() and not (out / "initial_state.json").exists():
            shutil.rmtree(out, ignore_errors=True)
        raise
    finally:
        io.hold_done = False
    if not native and not translate_step(world_id, io, lang):  # stopped: the world itself is kept
        io.done(world_id)
        return world_id
    try:
        sound_step(world_id, io)
    except Cancelled:  # the world itself is finished and kept, with what's made of its library
        io.say("Stopped the music and sounds. The world is kept, with what was already made.")
        io.done(world_id)
        return world_id
    _sync_sounds(world_id, io)
    try:
        if not io.pack:  # (respellings are for the English voice; the other reads any name)
            names_step(world_id, io, voice_on)
    except Cancelled:
        pass
    io.done(world_id)
    return world_id
