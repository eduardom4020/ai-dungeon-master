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
                       {"type": "creator", "kind": "done", "world"}
                       {"type": "creator", "kind": "error", "text"}
    window -> service  {"type": "creator_answer", "id", "value"}
                       (review: {"pick": "k"|"f"|"o"|"", "text": "..."})
                       {"type": "creator_cancel"}

Nothing in the Creator's logic changes: it never knows which one it talks to.
"""
import itertools
import queue
import re


class Cancelled(Exception):
    """The person closed the Creator in the window."""


class RemoteInterviewer:
    auto = False

    def __init__(self, send):
        self.send = send
        self.answers = queue.Queue()
        self._ids = itertools.count(1)

    # ---- the window's answers (service.py routes them here)
    def answer(self, msg_id, value):
        self.answers.put((msg_id, value))

    def cancel(self):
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
            self._out("step", text=m.group(1).strip())
        elif text.strip():
            self._out("say", text=text.strip())

    def ask(self, question: str, default: str = "") -> str:
        i = next(self._ids)
        self._out("ask", id=i, question=question.strip(), default=default)
        value = self._wait(i)
        return str(value).strip() if value is not None and str(value).strip() else default

    def choose(self, question: str, options: dict, default: str) -> str:
        i = next(self._ids)
        self._out("choose", id=i, question=question.strip(), options=options, default=default)
        value = str(self._wait(i) or "")
        return value if value in options else default

    def review(self, c: dict) -> None:
        from create_session import apply_review
        i = next(self._ids)
        self._out("review", id=i, card={k: c.get(k, "") for k in
                                        ("title", "provenance", "sources", "answer", "note", "proposal")})
        value = self._wait(i) or {}
        apply_review(c, str(value.get("pick", "")), str(value.get("text", "")).strip())

    def gap(self, g: dict, default: str) -> str:
        i = next(self._ids)
        self._out("gap", id=i, card={"kind": g.get("kind", ""), "why": g.get("why", "")}, default=default)
        value = str(self._wait(i) or "")
        return value if value in ("g", "o", "s") else default

    def show_theme(self, theme: dict, demo: str) -> None:
        self._out("theme", theme=theme, demo=demo)

    def done(self, world_id: str) -> None:
        self._out("done", world=world_id)


def run(mode: str, io: RemoteInterviewer, name: str = "", wiki: str = "", world: str = "") -> str:
    """Make a world (mode "new" or "wiki"), or restyle one ("style").
    Returns the world id. A world left half-made by a cancel is removed."""
    import shutil
    from pathlib import Path

    import campaign
    import create_session
    import creator_style

    if mode == "style":
        camp = campaign.load(world)
        creator_style.choose_style(camp, io, camp.canon_text())
        io.done(world)
        return world
    world_id = create_session.new_world_id(name or (Path(wiki).name if wiki else "quick"))
    try:
        if mode == "wiki":
            if not Path(wiki).is_dir():
                raise ValueError(f"no folder at {wiki}")
            create_session.develop(world_id, Path(wiki).resolve(), io)
        else:
            create_session.new_without_wiki(world_id, io)
    except BaseException:
        out = campaign.world_dir(world_id)
        if out.exists() and not (out / "initial_state.json").exists():
            shutil.rmtree(out, ignore_errors=True)
        raise
    return world_id
