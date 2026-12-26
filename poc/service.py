"""The game service (milestone 1 foundation): the Python game logic as a
local WebSocket server for the Godot client.

    python service.py --port 47811 --token <random hex> [--no-voice]

Godot starts llama-server and this service (milestone 1 plan, section 1),
then connects to ws://127.0.0.1:<port>. Only 127.0.0.1 is served, and the
first message must carry the token Godot generated, so no other program on
the PC can drive the game.

Client -> service (JSON text frames):
    {"type": "hello", "token": "..."}                      first, always
    {"type": "worlds"}                                      -> {"type": "worlds", "worlds": [...], "last": ref}
    {"type": "start", "world": "<id>"}                     a new session; streams the opening
    {"type": "resume", "session": "<world>/<session>"|"last"} -> {"type": "opened", "history": [...]}
        history: the last exchanges as {"role": "player", "text"} and
        {"role": "message", "speaker", "sentences": [{"text", "tag"}], "ooc", "style"}
    {"type": "turn", "text": "..."}                         one player turn
    {"type": "voice_message", "msg": id}                    voice a past message again (its speech
                                                            was cut off by a new turn); -> audio
                                                            (regen) + voice_done, or voice_unavailable
    {"type": "stop_voice"}                                  stop voicing the current turn
    {"type": "notes", "text": "..."}                        the player's notes, saved with the session
    {"type": "create", "mode": "new"|"wiki"|"style"|"sound"|"names", "name", "wiki", "world"}
                                                            the world Creator (phase 7, creator_remote.py;
                                                            also mode "translate"; "lang" = the player's language):
                                                            then "creator" messages, answered with
    {"type": "creator_answer", "id", "value"}               ... and {"type": "creator_cancel"}
    {"type": "settings", "voice", "suggestions", "music_adaptation", "session_sound", "language"}
                                                            the player's settings (phase 5):
                                                            voice off = no speech is made (saves CPU);
                                                            language (language.py), e.g. "pt-BR": used by the
                                                            next session opened, not the one being played
    {"type": "llm_done", "id", "ok"}                        the window stopped/started llama-server
                                                            (the answer to "llm", below)
    {"type": "say_name", "world", "word", "say"}            the Creator's ▶ on a name -> name_audio
    {"type": "bye"}

Service -> client, during a turn (or the opening), in this order per item:
    {"type": "setup", "title", "tone", "place", "clock", "theme", "resumed"}  the setup screen's world card
    {"type": "turn_start", "turn": n}
    {"type": "note", "text"}                     out-of-character note (refused claim)
    {"type": "sentence", "msg", "speaker": "DM"|<NPC name>, "text", "turn", "tag", "ooc", "style"}
        "style": the speaker's own look, "speaker:<name>" or "group:<name>"
        (the theme's "speakers"/"groups", speaker_style.py), or "".
        Phase 4 (knowledge.py): "label" = the name the CHARACTER knows the
        speaker by ("The man in the black coat" until someone says Vexin),
        "entry" = their Glossary entry, "links" = [{start, end, entry}]
        glossary links in the text (character offsets; the first mention of
        each entry in the message, only names the character has heard).
    {"type": "suggestions", "turn", "actions": [{"label", "text"}] (may be empty), "task", "why"}
        Phase 6: after a turn in a task situation, three things the character
        could try (suggestions.py), sent while the player reads; "text" is
        what goes in the prompt when one is clicked. Only with the player's
        "suggestions" setting on; never after /dm or a refused claim.
    {"type": "links", "msg", "index", "links"}   a sentence gained links after the
        turn (the DM's tracker created what it mentions)
    {"type": "knowledge", "here", "glossary", "timeline", "graph", "labels"}
        Everything the side panels show (knowledge.payload): after every
        turn, on opening, and as soon as a sentence makes something new
        known. labels = {entry id: the name the character knows them by}.
    {"type": "speaker_style", "key", "style", "speaker", "reason"}
        The DM's stylist gave a character it created a look of their own
        (or put them in a group): the client adds it to the theme and
        restyles that speaker's bubbles.
        A "message" is one speaker's block in a turn (an NPC's line, the
        DM's narration): consecutive sentences of one speaker share its id.
        tag = {"delivery": normal|whisper|shout|thought|sound|document,
               "emotion": none|fear|anger|joy|sorrow|tension, "intensity": 0-3}
        (delivery.py); ooc = the answer to a /dm question (out of character).
    {"type": "audio", "turn", "msg", "seq", "speaker", "text", "samples", "rate", "regen"}
        followed by ONE binary frame: int16 little-endian mono PCM
    {"type": "voice_done", "msg", "regen"}       all of that message's speech has been sent
    {"type": "mix", "music", "ambience", "sting", "mood"}   the live mix (phase 9, sound_mix.py):
        what to play now; "" is silence, a missing key leaves it as it is. A
        sentence's own sounds come as its "sfx" list (file names).
    {"type": "turn_done", "turn", "text", "state": {...}, "timing": {...}}
    {"type": "error", "message"}

Service -> client, outside turns:
    {"type": "creator", "kind", ...}            the Creator's steps and cards (creator_remote.py)
    {"type": "llm", "action": "stop"|"start", "id"}   free the GPU for the sound models, or
        take it back (the window owns llama-server and answers llm_done)
    {"type": "topup", "text"}                   progress of a new session's sound top-up
    {"type": "name_audio", "word", "ok", "rate", "samples" | "why"}  then (if ok) ONE binary
        frame: the name said by the narrator's voice (the spelling itself is never sent)
    {"type": "voice_stopped", "turn"}           the answer to stop_voice
A new turn stops voicing the previous one (the CPU goes to the new turn):
a message cut off that way never gets voice_done; the client can ask for
it again with voice_message, for the last ADM_VOICE_HISTORY messages (10).
"""
import argparse
import hmac
import json
import os
import queue
import re
import sys
import threading
import time
from pathlib import Path


def _early_log():
    """Before any heavy import: Godot starts the service with no console, so
    stdout/stderr may not exist, and a crash while importing would leave no
    trace. Send both to --log (or nowhere) right away."""
    if "--log" in sys.argv[:-1]:
        path = Path(sys.argv[sys.argv.index("--log") + 1])
        path.parent.mkdir(parents=True, exist_ok=True)
        sys.stdout = sys.stderr = open(path, "a", encoding="utf-8", buffering=1)
        print(f"--- service starting {time.strftime('%Y-%m-%d %H:%M:%S')} pid {os.getpid()}", flush=True)
    elif sys.stdout is None or sys.stderr is None:
        sys.stdout = sys.stderr = open(os.devnull, "w", encoding="utf-8")


_early_log()
sys.path.insert(0, str(Path(__file__).resolve().parent))

import agents  # noqa: E402
import campaign  # noqa: E402
import delivery  # noqa: E402
import ui_theme  # noqa: E402
import speaker_style  # noqa: E402
import speakers  # noqa: E402
import theme_schema  # noqa: E402
import knowledge  # noqa: E402
import language  # noqa: E402
import suggestions  # noqa: E402
import creator_remote  # noqa: E402
import ollama_client  # noqa: E402
import orchestrator  # noqa: E402
from world_state import WorldState  # noqa: E402

VERSION = "0.7.0"
HISTORY = int(os.environ.get("ADM_VOICE_HISTORY", "10"))  # past messages that can be played again
# The DM's stylist (speaker_style.py): on by default; at most this many
# characters per session get a look of their own; the next turn waits at
# most this long for it.
STYLIST_ON = os.environ.get("ADM_STYLIST", "1") != "0"
STYLIST_MAX = int(os.environ.get("ADM_STYLIST_MAX", "6"))
STYLIST_WAIT_S = float(os.environ.get("ADM_STYLIST_WAIT_S", "20"))


def _exchange(h) -> dict:
    """One history entry, whatever its stored shape, as {player, dm}."""
    if isinstance(h, dict):
        return {"player": h.get("player", ""), "dm": h.get("dm", "")}
    h = list(h) + ["", ""]
    return {"player": str(h[0]), "dm": str(h[1])}


_SENT = __import__("re").compile(r'.+?(?:[.!?…]+["”’]?(?=\s|$)|$)', __import__("re").S)


def world_theme(world) -> dict:
    """The world's visual theme (ui_theme.py): its wiki's theme.json, else
    the genre its canon or wiki suggests."""
    try:
        return ui_theme.resolve(campaign.load(world.campaign, world.session)) if world.campaign else \
            {"name": ui_theme.DEFAULT, "overrides": {}, "source": "default"}
    except Exception:  # noqa: BLE001 -- a theme never stops a game
        return {"name": ui_theme.DEFAULT, "overrides": {}, "source": "default (error)"}


def history_messages(world, last: int = 8) -> list:
    """The last exchanges as the client shows them: the player's line, then
    the NPC's line (stored as "Name: line" on the first line of the DM
    text when an NPC spoke) and the DM's narration, split into tagged
    sentences. Refused-claim notes ("[NOT TRUE: ...]") are left out."""
    names = {n.name for n in world.npcs.values()}
    out = []
    recent = list(world.recent_history or [])[-last:]
    # which turns were /dm questions: the Event of each played turn says so
    # (the stored text has lost its "/dm"); recent_history is their tail
    turns = [world.graph.node(e) for e in world.graph.nodes("Event") if "player" in world.graph.node(e)]
    flags = [bool(d.get("ooc")) for d in turns[-len(recent):]] if recent else []
    flags = [False] * (len(recent) - len(flags)) + flags
    for h, was_ooc in zip(recent, flags):
        ex = _exchange(h)
        player = ex["player"].split(" [NOT TRUE:")[0].strip()
        ooc = was_ooc or player.lower().startswith("/dm")
        if ooc and not player.lower().startswith("/dm"):
            player = "/dm " + player
        if player and player not in ("(the session begins)", orchestrator.MOVE_ON_INPUT):
            out.append({"role": "player", "text": player})
        dm = ex["dm"]
        blocks = []
        first, _, rest = dm.partition("\n")
        name, sep, line = first.partition(": ")
        if sep and name in names:
            blocks.append((name, line))
            dm = rest
        blocks.append(("DM", dm))
        routed = []  # (speaker, sentence): who says what, as in live play (speakers.py)
        for speaker, text in blocks:
            if ooc:
                pieces = []
                split = SentenceSplitter(pieces.append)  # the same splitting as live play ("Dr." isn't an end)
                split.feed(text + " ")
                split.finish()
                routed += [(speaker, t.strip()) for t in pieces if t.strip()]
            else:
                routed += speakers.route_text(text, speaker, lambda: list(world.npcs.values()))
        for speaker, text in routed:
            if out and out[-1].get("role") == "message" and out[-1]["speaker"] == speaker:
                msg = out[-1]
            else:
                msg = {"role": "message", "speaker": speaker, "sentences": [], "ooc": ooc,
                       "_tagger": delivery.Tagger(speaker)}
                out.append(msg)
            msg["sentences"].append({"text": text, "tag": msg["_tagger"].tag(text)})
    for m in out:
        m.pop("_tagger", None)
    return out


class SentenceSplitter:
    """Raw token stream (opening, character intro) or ready sentences
    (narrate) -> one call per finished sentence, using the narration filter
    with no word budget."""

    def __init__(self, emit):
        self.f = agents.NarrationFilter(emit=emit, budget_words=100_000)

    def feed(self, piece: str):
        self.f.feed(piece if piece.endswith((" ", "\n")) or len(piece) < 40 else piece + " ")

    def finish(self):
        self.f.finish()


class Speech:
    """Turns sentences into speech, in order, one worker thread per turn.
    A new turn gets a fresh worker at once: the previous turn's worker stops
    after the clause it is synthesizing (onnxruntime can't be interrupted),
    instead of making the new turn's first words wait behind it (up to
    ~1.5 s, foundation test). The ONNX session is shared (thread-safe).
    Kokoro gets a few CPU threads, not all of them, so it doesn't crowd out
    the rest of the turn (ADM_VOICE_THREADS, default 12; the embeddings get 2)."""

    def __init__(self, send_audio, send_done, enabled=True):
        self.send_audio, self.send_done = send_audio, send_done
        self.q, self.epoch, self.seq = None, 0, 0
        self.muted = False  # the player turned voices off (settings): nothing is synthesized
        self.regen_lock = threading.Lock()
        self.voice = None
        if enabled:
            import voice as voice_mod
            self.voice_mod = voice_mod
            self.voice = voice_mod.Voice(threads=int(os.environ.get("ADM_VOICE_THREADS", "12")))

    def new_turn(self):
        self.stop()
        if self.voice:
            self.q = queue.Queue()
            threading.Thread(target=self._run, args=(self.epoch, self.q), daemon=True).start()

    def stop(self):
        """Silence the current turn: drop what is queued, stop after the clause
        being synthesized, and ignore the rest of this turn's sentences (the
        player skipped, or started typing). Returns whether anything was on."""
        was_on = self.q is not None
        if was_on:
            self.q.put(None)  # the worker exits
        self.q = None
        self.epoch += 1
        return was_on

    def say(self, turn, msg, speaker, text, voice_name, index=0):
        if self.voice and self.q is not None and not self.muted:
            self.q.put(("say", turn, msg, speaker, text, voice_name, index))

    def _clauses(self, text, voice_name):
        """(clause, pcm, start, end): where each clause sits in the sentence,
        as fractions of it, so the window reveals the text as it's spoken."""
        pos, n = 0, max(len(text), 1)
        for clause, pcm in self.voice.speak(text, voice=voice_name):
            at = text.find(clause.strip()[:12], pos)
            at = pos if at < 0 else at
            end = min(n, at + len(clause.strip()))
            yield clause, pcm, at / n, (n if end >= n - 2 else end) / n
            pos = end

    def close(self, msg):
        """No more sentences for this message: voice_done once it is spoken."""
        if self.voice and self.q is not None:
            self.q.put(("close", msg))

    def _run(self, epoch, q):
        while True:
            item = q.get()
            if item is None or epoch != self.epoch:
                return
            if item[0] == "close":
                self.send_done(item[1], False)
                continue
            _, turn, msg, speaker, text, voice_name, index = item
            for clause, pcm, a, b in self._clauses(text, voice_name):
                if epoch != self.epoch:
                    return
                self.seq += 1
                self.send_audio(turn, msg, self.seq, speaker, clause, pcm, False, (index, a, b))

    def regen(self, turn, msg, speaker, sentences, voice_name):
        """Voice a whole past message again, on its own thread, one at a
        time; it is not cut off by new turns (the player asked for it)."""
        if not self.voice:
            return False

        def run():
            with self.regen_lock:
                for index, text in enumerate(sentences):
                    for clause, pcm, a, b in self._clauses(text, voice_name):
                        self.seq += 1
                        self.send_audio(turn, msg, self.seq, speaker, clause, pcm, True, (index, a, b))
                self.send_done(msg, True)
        threading.Thread(target=run, daemon=True).start()
        return True


class Game:
    def __init__(self, conn, voice_enabled):
        self.conn, self.lock = conn, threading.Lock()
        self.world, self.path, self.turn = None, None, 0
        self.t0 = 0.0
        self.marks = {}
        self.msg_id, self.cur_msg = 0, None
        self.tagger, self.ooc = None, False
        self.messages = {}  # msg id -> {turn, speaker, voice, sentences}: the last HISTORY ones
        self.speech = Speech(self._send_audio, self._send_voice_done, voice_enabled)
        # characters' and groups' own looks (speaker_style.py): the world's
        # (wiki theme.json) and this session's (the DM's stylist)
        self.styles = {"speakers": {}, "groups": {}}
        self.session_styles = {"speakers": {}, "groups": {}, "decisions": {}}
        self.theme_full = {}
        self.stylist_thread = None
        self.after_thread = None  # suggestions, then the stylist: after a turn, while the player reads
        self.after_cancel = None  # set when the player moves on: the suggestions call stops
        self.waited_before = 0.0  # how long the last move waited for the previous turn's after-work
        # phase 4: what the character knows (knowledge.py)
        self.camp = None
        self.klock = threading.Lock()
        self.msg_links = {}  # msg id -> entry ids already linked in it (first mention only)
        self.settings = {"voice": True, "suggestions": True, "music_adaptation": True}  # the player's (phase 5)
        self.mix = None  # the live mix (phase 9, sound_mix.py): None for a world without a library
        # playing in another language (language.py): messages go through a queue
        # and are translated in order, on their own thread
        self.tr = None
        self.outbox, self.out_knowledge, self.idle = None, None, threading.Event()

    # ---- sending (several threads send: the turn, the NPC pool, the voice)
    def send(self, msg: dict, binary: bytes = None):
        if self.outbox is not None:
            self.outbox.put((msg, binary))
        else:
            self._send_now(msg, binary)

    def _send_now(self, msg: dict, binary: bytes = None):
        with self.lock:
            self.conn.send(json.dumps(msg, ensure_ascii=False))
            if binary is not None:
                self.conn.send(binary)

    def set_language(self, world, ref: str):
        """The language this session is played in, before anything about it is
        sent. A world never translated gets its names now (the rest is
        translated as it comes up); its wiki pages are the build step's."""
        self.close_language()
        self.idle.clear()
        p = language.pack(self.settings.get("language", ""))
        self.mute()
        if p is None:
            return
        import wiki_translate
        if world.campaign and not wiki_translate.has_names(world.campaign, p.code):
            self._send_now({"type": "topup", "text": p.preparing})
            try:
                wiki_translate.translate_world(world.campaign, p.code, names_only=True)
            except Exception as e:  # noqa: BLE001 -- the names then stay in English
                print(f"[language names failed: {type(e).__name__}: {e}]", flush=True)
        self.tr = language.Translator(p, campaign.world_dir(world.campaign) if world.campaign else None,
                                      campaign.session_path(ref).parent / f"language-{p.code}.json")
        self.tr.know_people([n.name for n in world.npcs.values()])
        self.outbox = queue.Queue()
        self.mute()
        threading.Thread(target=self._translate_out, args=(self.outbox, self.tr), daemon=True).start()

    def close_language(self):
        """Back to English: what is still queued is translated and sent first."""
        if self.outbox is not None:
            done = threading.Event()
            self.outbox.put((None, done))
            done.wait(timeout=60)
        self.tr, self.outbox, self.out_knowledge = None, None, None

    def mute(self):
        """No speech if the player turned it off, or the voice can't speak the language."""
        self.speech.muted = not self.settings.get("voice", True) or bool(self.tr and not self.tr.pack.voice)

    def _translate_out(self, box, tr):
        """Sends the queue in order, translated. The sentences waiting together
        (the model serves one call at a time, so they pile up while the DM is
        writing) go in one call. When nothing is waiting and the turn's own work
        is over, what the panels still lack is translated, a little at a time."""
        waiting, filled = [], False
        while True:
            if not waiting:
                try:
                    waiting.append(box.get(timeout=0.3))
                except queue.Empty:
                    after = self.after_thread
                    if not self.idle.is_set() or (after is not None and after.is_alive()):
                        continue
                    try:
                        if tr.fill():
                            filled = True
                        elif filled:
                            filled = False
                            tr.save()
                            if self.out_knowledge is not None:
                                self._send_now(tr.localize(self.out_knowledge))
                    except Exception as e:  # noqa: BLE001 -- the panels never stop a game
                        filled = False
                        print(f"[language panels failed: {type(e).__name__}: {e}]", flush=True)
                    continue
            while True:
                try:
                    waiting.append(box.get_nowait())
                except queue.Empty:
                    break
            msg, extra = waiting.pop(0)
            if msg is None:
                tr.save()
                extra.set()
                return
            try:
                if msg["type"] == "sentence":
                    ahead = [msg]
                    for m, _ in waiting:
                        if m is None or m["type"] not in ("sentence", "voice_done", "knowledge", "links", "mix"):
                            break
                        if m["type"] == "sentence":
                            ahead.append(m)
                    tr.prime([(m["text"], m["speaker"]) for m in ahead[:language.BATCH]])
                elif msg["type"] == "knowledge":
                    self.out_knowledge = msg
                out = tr.localize(msg)
                if msg["type"] in ("turn_done", "suggestions"):
                    tr.save()
            except Exception as e:  # noqa: BLE001 -- shown in English rather than lost
                import traceback
                traceback.print_exc()
                out = msg
            try:
                self._send_now(out, extra)
            except Exception:  # noqa: BLE001 -- the window is gone
                print("[language] the window closed", flush=True)
                return

    def _mark(self, name):
        self.marks.setdefault(name, round(time.monotonic() - self.t0, 3))

    def _send_audio(self, turn, msg, seq, speaker, text, pcm, regen, span=(0, 0.0, 1.0)):
        if turn == self.turn and not regen:
            self._mark("first_audio")
        self.send({"type": "audio", "turn": turn, "msg": msg, "seq": seq, "speaker": speaker, "text": text,
                   "samples": int(pcm.size), "rate": 24000, "regen": regen,
                   "index": span[0], "from": round(span[1], 4), "to": round(span[2], 4)}, pcm.tobytes())

    def _send_voice_done(self, msg, regen):
        self.send({"type": "voice_done", "msg": msg, "regen": regen})

    def _close_message(self):
        if self.cur_msg is not None:
            self.speech.close(self.cur_msg)
            self.cur_msg = None

    def _sentence(self, speaker, text, voice_name):
        text = text.strip()
        if not text:
            return
        self._mark("first_text")
        self._mark("first_sentence" if speaker == "DM" else "first_npc_sentence")
        if self.cur_msg is None or self.messages[self.cur_msg]["speaker"] != speaker:
            self._close_message()
            self.msg_id += 1
            self.cur_msg = self.msg_id
            self.tagger = delivery.Tagger(speaker)  # one per message: set-ups carry to the next line
            self.messages[self.msg_id] = {"turn": self.turn, "speaker": speaker, "voice": voice_name, "sentences": [],
                                          "ooc": self.ooc}
            for old in sorted(self.messages)[:-HISTORY]:
                del self.messages[old]
        self.messages[self.cur_msg]["sentences"].append(text)
        links, label, entry, newly = self._know(speaker, text, self.cur_msg)
        sfx = self.mix.sentence_sfx(text) if self.mix and speaker == "DM" and not self.ooc else []
        self.send({"type": "sentence", "turn": self.turn, "msg": self.cur_msg, "speaker": speaker, "text": text,
                   "tag": self.tagger.tag(text), "ooc": self.ooc, "style": self.style_key(speaker),
                   "label": label, "entry": entry, "links": links, "sfx": sfx})
        if newly:  # a link to something just learned must open its entry at once
            self.send_knowledge()
        self.speech.say(self.turn, self.cur_msg, speaker, text, voice_name,
                        len(self.messages[self.cur_msg]["sentences"]) - 1)

    def _route(self, default="DM"):
        """A sentence handler for one stream (the DM's, or an NPC's line):
        narration to the DM, quoted speech to whoever says it (speakers.py).
        Out of character, everything stays the DM's."""
        r = speakers.SpeechRouter(lambda sp, t: self._sentence(sp, t, self.speech_voice(sp)), default,
                                  lambda: list(self.world.npcs.values()) if self.world else [])
        if default == "DM" and self.world is not None:
            active = self.world.npcs.get(self.world.active_npc)
            if active and self.world.is_present(active):
                r.last_named = active.name

        def feed(sentence):
            if self.ooc:
                self._sentence(default, sentence, self.speech_voice(default))
            else:
                r.feed(sentence)
        return feed

    # ---- what the character knows (knowledge.py) --------------------------------
    def _know(self, speaker, text, msg):
        """The character heard this sentence (the player, if out of character):
        mark what it mentions, and its links. Never stops a turn."""
        level = "player" if self.ooc else "character"
        try:
            with self.klock:
                _, newly = knowledge.observe(self.world, text, level, speaker="" if speaker == "DM" else speaker,
                                             turn=self.turn)
                links = knowledge.links(self.world, text, level, self.msg_links.setdefault(msg, set()))
                label, entry = knowledge.speaker_label(self.world, speaker) if speaker != "DM" else ("", "")
            return links, label, entry, newly
        except Exception:  # noqa: BLE001 -- e.g. the tracker changing the graph meanwhile
            return [], "" if speaker == "DM" else speaker, "", []

    def send_knowledge(self):
        try:
            with self.klock:
                k = knowledge.payload(self.world, self.camp)
                k["labels"] = {n.id: knowledge.display_name(self.world, n.id) for n in self.world.npcs.values()
                               if n.id and knowledge.visible(self.world.graph.node(n.id))}
        except Exception as e:  # noqa: BLE001 -- the panels never stop a game
            print(f"[knowledge failed: {type(e).__name__}: {e}]", flush=True)
            return
        self.send(k)

    def _late_links(self):
        """The DM's tracker runs after the narration and may create who or
        what it mentioned (a new NPC): their mentions this turn become known
        now, and those sentences get their links."""
        try:
            with self.klock:
                m = knowledge.Matcher(self.world)
                for msg in sorted(self.messages):
                    info = self.messages[msg]
                    if info["turn"] != self.turn:
                        continue
                    level = "player" if info.get("ooc") else "character"
                    for i, text in enumerate(info["sentences"]):
                        fresh = {h[2] for h in m.find(text) if "known" not in self.world.graph.node(h[2])}
                        if not fresh:
                            continue
                        knowledge.observe(self.world, text, level, turn=self.turn, matcher=m, only=fresh)
                        before = set(self.msg_links.setdefault(msg, set()))
                        new = [lk for lk in knowledge.links(self.world, text, level, self.msg_links[msg], m)
                               if lk["entry"] not in before]
                        if new:
                            self.send({"type": "links", "msg": msg, "index": i,
                                       "links": knowledge.links(self.world, text, level, set(before), m)})
        except Exception as e:  # noqa: BLE001
            print(f"[late links failed: {type(e).__name__}: {e}]", flush=True)

    def _notes_path(self):
        return self.path.parent / "notes.md" if self.path else None

    def save_notes(self, text):
        p = self._notes_path()
        if p:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(str(text), encoding="utf-8")

    def voice_message(self, msg):
        m = self.messages.get(msg)
        if (self.tr and not self.tr.pack.voice) or not m or not self.speech.regen(m["turn"], msg, m["speaker"], list(m["sentences"]), m["voice"]):
            self.send({"type": "voice_unavailable", "msg": msg})

    def _state(self):
        w = self.world
        return {"location": w.location, "clock": w.clock_text(), "player": w.player_name,
                "present": [n.name for n in w.present_npcs()], "party": [n.name for n in w.party()]}

    # ---- the game
    def _begin(self):
        self.idle.clear()  # the model is the turn's: no panel texts meanwhile
        self.cur_msg = None  # the previous turn's last message stays without voice_done if cut off
        self.turn += 1
        self.t0, self.marks = time.monotonic(), {}
        self.speech.new_turn()
        ollama_client.CALLS.clear()
        self.send({"type": "turn_start", "turn": self.turn})

    def _done(self, text, extra=None):
        self._close_message()
        self._late_links()
        self.world.save(self.path)
        timing = {**self.marks, "total": round(time.monotonic() - self.t0, 3),
                  "calls": [{k: c[k] for k in ("role", "wall_s", "first_chunk_s", "gen_tokens", "chunks")}
                            for c in ollama_client.CALLS]}
        self.send_knowledge()
        self.send({"type": "turn_done", "turn": self.turn, "text": text, "state": self._state(),
                   "timing": timing, **(extra or {})})
        self.idle.set()

    def open(self, world, ref):
        self.world, self.path = world, campaign.session_path(ref)
        agents.set_player(world)
        campaign.LAST_SESSION.parent.mkdir(parents=True, exist_ok=True)
        campaign.LAST_SESSION.write_text(ref, encoding="utf-8")
        theme = self._load_styles(world_theme(world))
        try:
            self.camp = campaign.load(world.campaign, world.session) if world.campaign else None
        except Exception:  # noqa: BLE001 -- the panels then show what was played, without the wiki
            self.camp = None
        with self.klock:
            knowledge.prepare(world, self.camp)
        history = history_messages(world)
        for item in history:
            if item["role"] == "message":
                item["style"] = self.style_key(item["speaker"])
                level = "player" if item.get("ooc") else "character"
                linked = set()
                for sent in item["sentences"]:
                    sent["links"] = knowledge.links(world, sent["text"], level, linked)
                if item["speaker"] != "DM":
                    item["label"], item["entry"] = knowledge.speaker_label(world, item["speaker"])
        self._open_mix(world, ref)
        self._open_names(world)
        notes = self._notes_path()
        self.send({"type": "opened", "session": ref, "state": self._state(), "history": history, "theme": theme,
                   "notes": notes.read_text(encoding="utf-8") if notes and notes.exists() else ""})
        self.send_knowledge()
        self.styled = set(self.world.npcs)  # characters already here aren't new
        if not world.recent_history:  # a new session: the DM opens it
            self._begin()
            split = SentenceSplitter(self._route("DM"))
            text = orchestrator.open_session(world, stream_cb=split.feed)
            split.finish()
            self._done(text)
            self._style_new_characters()
        self.idle.set()

    # ---- characters' own looks (speaker_style.py) --------------------------------
    # ---- the live mix (phase 9)
    def _open_mix(self, world, ref):
        """The session's mix: the world's library, its cue phrases (written once by
        the Sound Designer for worlds planned before phase 9), the opening sound."""
        self.mix = None
        try:
            import sound_designer
            import sound_mix
            import sound_plan
            wd = campaign.world_dir(world.campaign) if world.campaign else None
            plan = sound_plan.load_plan(wd) if wd else None
            if not plan:
                return
            if sound_designer.write_cues(plan):
                sound_plan.save_plan(wd, plan)
            self.mix = sound_mix.Mix(wd, ask=sound_designer.sound_designer)
            if not self.mix.ready:
                self.mix = None
                return
            self.mix.adapt = bool(self.settings.get("music_adaptation", True))
            first = self.mix.opening(world, ref.split("/")[-1], fresh=not world.recent_history)
            if first:
                print(f"[mix] opening: {_short_mix(first)}", flush=True)
                self.send({"type": "mix", **first})
        except Exception:  # noqa: BLE001 -- sound is a bonus: never block a session
            import traceback
            traceback.print_exc()
            self.mix = None

    def _open_names(self, world):
        """How the narrator says this world's names (pronounce.py): built once per
        world (names new since then are added), then loaded into the voice."""
        if not self.speech.voice or not world.campaign:
            return
        try:
            import pronounce
            wd = campaign.world_dir(world.campaign)
            lex = pronounce.build(wd, pronounce.ask_json_local, world=world)  # on each name's owner
            self.speech.voice.set_lexicon(pronounce.phonemes(lex))
            print(f"[voice] {len(pronounce.phonemes(lex))} names it can say now", flush=True)
        except Exception:  # noqa: BLE001 -- the voice still speaks, without them
            import traceback
            traceback.print_exc()

    def say_name(self, world_id: str, word: str, say: str = ""):
        """The Creator's ▶: one name as the narrator says it, with `say` if given."""
        import pronounce
        v = self.speech.voice
        if not v:
            self.send({"type": "name_audio", "word": word, "ok": False, "why": "the voice is off or not installed"})
            return
        ph = pronounce.from_say(say) if say else pronounce.phonemes(pronounce.load(campaign.world_dir(world_id))).get(word, "")
        # (only the voice hears it: the spelling is never sent as text)
        if not ph and not pronounce.known(word):
            self.send({"type": "name_audio", "word": word, "ok": False,
                       "why": "write it in ordinary English words: " + ", ".join(pronounce._bad(say)) + " isn't one"})
            return
        saved = {}
        for g in v.g2p.values():
            saved[id(g)] = g.lexicon.golds.get(word)
            if ph:
                g.lexicon.golds[word] = ph
        try:
            pcm = v.speak_text(word, self.speech_voice("DM"))
        finally:
            for g in v.g2p.values():
                if saved[id(g)] is None:
                    g.lexicon.golds.pop(word, None)
                else:
                    g.lexicon.golds[word] = saved[id(g)]
        self.send({"type": "name_audio", "word": word, "ok": True, "rate": 24000, "samples": int(pcm.size)},
                  pcm.tobytes())

    def _mix_verdict(self, verdict, player_input):
        """The verdict is in, the narration starts: its stinger, if any."""
        if not self.mix:
            return
        sting = self.mix.on_verdict(verdict, challenge=bool(suggestions.TASK_WORDS.search(player_input)))
        if sting:
            print(f"[mix] turn {self.turn} verdict {verdict.get('outcome')}: sting {Path(sting).stem}", flush=True)
            self.send({"type": "mix", "sting": sting})

    def _mix_after(self, player_input, dm_text, verdict):
        if not self.mix:
            return
        try:
            self.mix.adapt = bool(self.settings.get("music_adaptation", True))
            out = self.mix.after_turn(self.world, player_input, dm_text, verdict)
            print(f"[mix] turn {self.turn} after: {_short_mix(out) or 'no change'} (mood {self.mix.mood}, "
                  f"at {self.world.location!r})", flush=True)
            if out:
                self.send({"type": "mix", **out})
        except Exception:  # noqa: BLE001
            import traceback
            traceback.print_exc()

    def _load_styles(self, theme: dict) -> dict:
        """The world's character and group styles, plus this session's (the
        DM's), merged into the theme sent to the client."""
        over = theme.setdefault("overrides", {})
        self.session_styles = speaker_style.load_session(self.path.parent if self.path else None)
        for section in ("speakers", "groups"):
            over[section] = {**(over.get(section) or {}), **self.session_styles[section]}
            self.styles[section] = over[section]
        try:
            self.theme_full = theme_schema.full({"base": theme.get("name") or "", **over})
        except Exception:  # noqa: BLE001 -- the stylist then works without the theme's details
            self.theme_full = {}
        return theme

    def style_key(self, speaker: str) -> str:
        if speaker == "DM" or not self.world:
            return ""
        npc = self.world.npcs.get(speaker) or self.world.find_npc(speaker)
        return speaker_style.style_key(speaker, npc.persona if npc else "", npc.aliases if npc else [],
                                       self.styles["speakers"], self.styles["groups"])

    def _wait_stylist(self):
        """The model is busy with the last turn's after-work: the suggestions are
        dropped (nobody will see them now), the stylist is waited for."""
        t0 = time.monotonic()
        if self.after_cancel is not None:
            self.after_cancel.set()
        for t in (self.after_thread, self.stylist_thread):
            if t is not None and t.is_alive():
                t.join(timeout=STYLIST_WAIT_S)
        self.waited_before = round(time.monotonic() - t0, 3)

    # ---- suggested actions (phase 6, suggestions.py) -------------------------------
    def _after_turn(self, player_input, dm_text, verdict):
        """After the reply (one at a time with the model): the suggestions the
        player sees first, then the stylist's looks for new characters."""
        self.after_cancel = threading.Event()  # set by the next move: drop the suggestions call

        def run():
            # Off the turn's own job: a quick next move must never meet "busy" (the
            # next turn waits for this thread instead: _wait_stylist).
            self._mix_after(player_input, dm_text, verdict)
            try:
                self._suggest(player_input, dm_text, verdict)
            finally:
                self._style_new_characters()
        self.after_thread = threading.Thread(target=run, daemon=True)
        self.after_thread.start()

    def _suggest(self, player_input, dm_text, verdict):
        turn = self.turn
        if not self.settings.get("suggestions", True) or not suggestions.worth_asking(player_input, dm_text, verdict):
            return
        try:
            cancel = self.after_cancel
            r = suggestions.suggest(self.world, player_input, dm_text,
                                    lambda s, u, t=0.4: suggestions.ask_json_local(s, u, t, cancel=cancel))
            if cancel.is_set():
                print(f"[suggestions] turn {turn}: dropped, the player moved on", flush=True)
                return
        except Exception as e:  # noqa: BLE001 -- suggestions never stop a game
            print(f"[suggestions failed: {type(e).__name__}: {e}]", flush=True)
            r = {"task": False, "why": "failed", "actions": []}
        # sent even with none (not a task after all), so the client knows the answer came
        if turn == self.turn:  # not if the player already moved on
            self.send({"type": "suggestions", "turn": turn, "task": r["task"], "why": r["why"],
                       "actions": [{"label": a, "text": suggestions.first_person(a)} for a in r["actions"]]})

    def _style_new_characters(self):
        """Characters the DM brought in this turn: the stylist (its own agent,
        on its own thread, after the turn so the reply never waits for it)
        decides whether each deserves a look of their own."""
        new = [n for n in self.world.npcs.values() if n.name not in self.styled]
        self.styled.update(n.name for n in new)
        if not STYLIST_ON or not new:
            return
        todo = []
        for npc in new:
            key = self.style_key(npc.name)
            if key:  # already styled: named in the theme, or one of a group
                self._send_style(npc.name, key, "already has a look (%s)" % key)
            elif speaker_style.worth_asking(npc.persona) and \
                    len(self.session_styles["speakers"]) < STYLIST_MAX:
                todo.append((npc.name, npc.persona))
        if todo:
            self.stylist_thread = threading.Thread(target=self._stylist, args=(todo,), daemon=True)
            self.stylist_thread.start()

    def _stylist(self, todo):
        for name, persona in todo:
            try:
                r = speaker_style.stylist(name, persona, self.theme_full, self.styles["groups"],
                                          speaker_style.ask_json_local)
            except Exception as e:  # noqa: BLE001 -- a look never stops a game
                r = {"decision": "none", "reason": f"stylist failed: {type(e).__name__}", "group": "", "style": {}}
            self.session_styles["decisions"][name] = {"decision": r["decision"], "reason": r["reason"],
                                                      "group": r["group"], "turn": self.turn}
            if r["decision"] == "group":
                g = self.styles["groups"][r["group"]]
                members = g.setdefault("members", [])
                if name not in members:
                    members.append(name)
                self.session_styles["groups"][r["group"]] = g
                self._send_style(name, f"group:{r['group']}", r["reason"])
            elif r["decision"] == "own":
                clean, _ = theme_schema.validate({"speakers": {name: r["style"]}})
                style = clean.get("speakers", {}).get(name)
                if style:
                    self.session_styles["speakers"][name] = style
                    self.styles["speakers"][name] = style
                    self._send_style(name, f"speaker:{name}", r["reason"])
            speaker_style.save_session(self.path.parent, self.session_styles)

    def _send_style(self, speaker, key, reason):
        kind, _, who = key.partition(":")
        style = self.styles["speakers" if kind == "speaker" else "groups"].get(who, {})
        self.send({"type": "speaker_style", "speaker": speaker, "key": key, "style": style, "reason": reason})

    def speech_voice(self, speaker):
        if speaker == "DM":
            return self.speech.voice_mod.NARRATOR if self.speech.voice else ""
        npc = next((n for n in self.world.npcs.values() if n.name == speaker), None)
        return self.speech.voice_mod.npc_voice(npc.persona if npc else "") if self.speech.voice else ""

    def _to_engine(self, text):
        """The player's line in English, for the engine (language.py)."""
        if self.world.graph.node("C0").get("awaiting_character"):
            self.tr.own["about"] = " ".join(text.split())[:240]  # "sou uma caçadora...": how to address them
        self.tr.know_people([n.name for n in self.world.npcs.values()])
        english = self.tr.to_engine(text)
        self._mark("input_translated")
        print(f"[language] turn {self.turn}: {text!r} -> {english!r}", flush=True)
        return english

    def play(self, text):
        self._wait_stylist()  # the stylist uses the model too: one at a time
        self._begin()
        self.marks["waited_before"] = self.waited_before  # outside the turn's own clock
        if self.tr:
            text = self._to_engine(text)
        self.ooc = text.strip().lower().startswith("/dm")
        split = SentenceSplitter(self._route("DM"))
        npc_streamed, npc_routes = set(), {}

        def on_npc_sentence(name, s):
            npc_streamed.add(name)
            npc_routes.setdefault(name, self._route(name))(s)

        def on_npc_line(name, line):  # only when the line wasn't streamed (ADM_PERF=none)
            if name not in npc_streamed:
                SentenceSplitter(self._route(name)).f.feed(line + " ")

        def on_meta_answer(answer):  # /dm: the out-of-character answer, then maybe the story goes on
            sp = SentenceSplitter(lambda s: self._sentence("DM", s, self.speech_voice("DM")))
            sp.feed(answer + " ")
            sp.finish()
            self._close_message()
            self.ooc = False

        def on_note(note):
            self._mark("first_text")
            self.send({"type": "note", "turn": self.turn, "text": note})

        try:
            dm_text, verdict = orchestrator.run_turn(
                self.world, text, stream_cb=split.feed, on_note=on_note, on_npc_line=on_npc_line,
                on_npc_sentence=on_npc_sentence, on_timing=lambda ev, s: self.marks.setdefault(ev, round(s, 3)),
                on_verdict=lambda v: self._mix_verdict(v, text), on_meta_answer=on_meta_answer)
            split.finish()
        finally:
            self.ooc = False
        # suggesting: the suggestions call will run (the client's tests wait for it)
        suggesting = bool(self.settings.get("suggestions", True)) and suggestions.worth_asking(text, dm_text, verdict)
        self._done(dm_text, {"awaiting_player": bool(verdict.get("awaiting_player")), "suggesting": suggesting})
        self._after_turn(text, dm_text, verdict)  # (the mix's music and bed come first, in there)


def _short_mix(m: dict) -> str:
    return ", ".join(f"{k}={Path(v).stem if k != 'mood' and v else v}" for k, v in (m or {}).items())


def world_title(world_id: str) -> str:
    """A world's name for the player: its id without the Creator's suffix
    ("ledger-of-fog-765b" -> "Ledger of Fog")."""
    words = re.sub(r"-[0-9a-f]{4}$", "", world_id).replace("_", "-").split("-")
    small = {"of", "the", "and", "in", "on", "a", "an", "to", "at"}
    return " ".join(w if (i and w in small) else w[:1].upper() + w[1:] for i, w in enumerate(words) if w)


def setup_card(world, resumed: bool = False) -> dict:
    """The setup screen's card (phase 10): what the player may know before the
    first turn -- the world's name, its tone, where and when it starts. Not the
    premise: that's the DM's, and can hold the plot's hooks."""
    wid = world.campaign or ""
    tone = ""
    try:
        c = json.loads((campaign.world_dir(wid) / "campaign.json").read_text(encoding="utf-8"))
        nar = c.get("canon", {}).get("narrative", {})
        tone = str(nar.get("short", "")).strip()
        if tone and tone[-1] not in ".!?":  # cut short by the Creator: the profile's first sentence instead
            first = re.split(r"(?<=[.!?])\s", str(nar.get("answer", "")).strip(), maxsplit=1)[0]
            tone = first if 0 < len(first) <= 260 else re.sub(r"[\s,;:\-—]*\S*$", "", tone) + "..."
    except Exception:  # noqa: BLE001 -- a wiki-only world: no canon yet
        pass
    try:
        clock = world.clock_text()
    except Exception:  # noqa: BLE001
        clock = ""
    return {"type": "setup", "world": wid, "title": world_title(wid), "tone": tone, "place": re.sub(r"[*_`#]+", "", world.location or "").strip(),
            "clock": clock, "theme": _theme_name(wid) if wid else "", "resumed": resumed}


def _theme_name(world_id: str) -> str:
    try:
        return ui_theme.resolve(campaign.Campaign(world_id)).get("name") or "custom"
    except Exception:  # noqa: BLE001
        return ""


def serve(port: int, token: str, voice_enabled: bool):
    from websockets.sync.server import serve as ws_serve

    def handler(conn):
        try:
            hello = json.loads(conn.recv(timeout=10))
        except Exception:  # noqa: BLE001
            return
        if hello.get("type") != "hello" or not hmac.compare_digest(str(hello.get("token", "")), token):
            conn.close(4001, "bad token")
            return
        conn.send(json.dumps({"type": "hello", "version": VERSION}))
        game = Game(conn, voice_enabled)
        conn.send(json.dumps({"type": "ready", "voice": bool(game.speech.voice)}))
        # Starting a session and playing a turn take seconds, so they run on
        # a worker thread: this loop keeps reading, and a "stop_voice" (the
        # player skipped or started typing) takes effect at once, even while
        # the DM is still generating. One such job at a time.
        busy = threading.Lock()

        def job(fn, *a):
            def run():
                try:
                    fn(*a)
                except Exception as e:  # noqa: BLE001 -- report, keep the connection
                    import traceback
                    traceback.print_exc()
                    game.send({"type": "error", "message": f"{type(e).__name__}: {e}"})
                finally:
                    busy.release()
            if not busy.acquire(blocking=False):
                game.send({"type": "error", "message": "busy: the previous turn is still being played"})
                return
            threading.Thread(target=run, daemon=True).start()

        def start(world_id):
            world, ref = campaign.start_session(world_id)
            game.set_language(world, ref)
            game.send(setup_card(world))  # the setup screen, while the session's sounds are made
            topup(world_id, ref)
            game.open(world, ref)

        creator = {"io": None}  # the world Creator running now, if any
        llm = creator_remote.LlmSwitch(game.send)  # asks the window to stop/start the story model

        def topup(world_id, ref):
            """The session's own sounds before its first turn (phase 8)."""
            import audio_library
            import sound_designer
            wd = campaign.world_dir(world_id)
            if not game.settings.get("session_sound", True) or not audio_library.topup_jobs(wd, "probe"):
                return
            status = lambda t: game.send({"type": "topup", "text": t})
            status("The Sound Designer is writing this session's opening sound...")
            jobs = audio_library.topup_jobs(wd, ref.split("/")[-1], sound_designer.session_hook(wd))
            status("Making this session's opening sound...")
            if not llm.stop():
                return
            try:
                audio_library.generate(wd, jobs=jobs, progress=lambda e: e.get("stage") == "clip" and status(
                    f"Making this session's sounds: {e['done']} of {e['total']}..."))
            except Exception:  # noqa: BLE001 -- sounds are a bonus: never block the game
                import traceback
                traceback.print_exc()
            finally:
                if not llm.start():
                    game.send({"type": "error", "message": "The story model didn't come back. Restart the game."})

        def create(msg):
            io = creator_remote.RemoteInterviewer(game.send, llm)
            creator["io"] = io
            game.idle.clear()  # the model is the Creator's: no panel texts meanwhile
            try:
                creator_remote.run(str(msg.get("mode", "new")), io, name=str(msg.get("name", "")),
                                   wiki=str(msg.get("wiki", "")), world=str(msg.get("world", "")),
                                   voice_on=bool(game.speech.voice),
                                   lang=str(msg.get("lang") or game.settings.get("language") or ""))
            except creator_remote.Cancelled:
                game.send({"type": "creator", "kind": "cancelled"})
            except BaseException as e:  # noqa: BLE001 -- also SystemExit ("no usable outline")
                import traceback
                traceback.print_exc()
                game.send({"type": "creator", "kind": "error", "text": f"{type(e).__name__}: {e}"})
            finally:
                creator["io"] = None

        def resume(ref):
            if ref == "last":
                ref = campaign.LAST_SESSION.read_text(encoding="utf-8").strip()
            world = WorldState.load(campaign.session_path(ref))
            game.set_language(world, ref)
            game.send(setup_card(world, resumed=True))
            game.open(world, ref)

        for raw in conn:
            if not isinstance(raw, str):
                continue
            msg = json.loads(raw)
            kind = msg.get("type")
            if kind == "worlds":
                last = campaign.LAST_SESSION.read_text(encoding="utf-8").strip() if campaign.LAST_SESSION.exists() else ""
                game.send({"type": "worlds", "last": last if last and campaign.session_path(last).exists() else "",
                           "worlds": [{"id": w, "sessions": campaign.sessions(w)[-5:],
                                       "theme": _theme_name(w)} for w in campaign.worlds()]})
            elif kind == "start":
                job(start, msg["world"])
            elif kind == "resume":
                job(resume, msg["session"])
            elif kind == "turn":
                job(game.play, msg["text"])
            elif kind == "voice_message":
                game.voice_message(int(msg["msg"]))
            elif kind == "create":
                job(create, msg)
            elif kind == "creator_answer" and creator["io"] is not None:
                creator["io"].answer(msg.get("id"), msg.get("value"))
            elif kind == "creator_cancel" and creator["io"] is not None:
                creator["io"].cancel()
            elif kind == "say_name":  # the Creator's ▶ on a name
                game.say_name(str(msg.get("world", "")), str(msg.get("word", "")), str(msg.get("say", "")))
            elif kind == "llm_done":
                llm.answer(msg.get("id"), msg.get("ok"))
            elif kind == "notes":
                game.save_notes(msg.get("text", ""))
            elif kind == "settings":
                game.settings.update({k: msg[k] for k in ("voice", "suggestions", "music_adaptation", "session_sound",
                                                             "language") if k in msg})
                game.mute()
            elif kind == "stop_voice":
                game.speech.stop()
                game.send({"type": "voice_stopped", "turn": game.turn})
            elif kind == "bye":
                game.speech.stop()
                if game.tr:
                    game.tr.save()
                break

    with ws_serve(handler, "127.0.0.1", port, max_size=None, compression=None) as server:
        print(f"SERVICE READY port={port}", flush=True)
        server.serve_forever()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("--token", required=True)
    ap.add_argument("--no-voice", action="store_true")
    ap.add_argument("--log", help="append stdout/stderr here (Godot starts the service with no console)")
    a = ap.parse_args()
    if not a.log and hasattr(sys.stdout, "reconfigure"):  # --log: set up by _early_log
        sys.stdout.reconfigure(encoding="utf-8")
    print(f"service {VERSION}", flush=True)
    ollama_client.warmup()  # fails fast if llama-server isn't up
    agents._get_embed_model()  # load the embeddings now, not on the first turn
    serve(a.port, a.token, not a.no_voice)


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        import traceback
        traceback.print_exc()
        sys.stdout.flush()
        raise
