"""The game service (milestone 1 foundation): the Python game logic as a
local WebSocket server for the Godot client.

    python service.py --port 47811 --token <random hex> [--no-voice]

Godot starts llama-server and this service (milestone 1 plan, section 1),
then connects to ws://127.0.0.1:<port>. Only 127.0.0.1 is served, and the
first message must carry the token Godot generated, so no other program on
the PC can drive the game.

Client -> service (JSON text frames):
    {"type": "hello", "token": "..."}                      first, always
    {"type": "worlds"}                                      -> {"type": "worlds", "worlds": [...]}
    {"type": "start", "world": "<id>"}                     a new session; streams the opening
    {"type": "resume", "session": "<world>/<session>"}     -> {"type": "opened", ...}
    {"type": "turn", "text": "..."}                         one player turn
    {"type": "bye"}

Service -> client, during a turn (or the opening), in this order per item:
    {"type": "turn_start", "turn": n}
    {"type": "note", "text"}                     out-of-character note (refused claim)
    {"type": "sentence", "speaker": "DM"|<NPC name>, "text", "turn"}
    {"type": "audio", "turn", "seq", "speaker", "text", "samples", "rate"}
        followed by ONE binary frame: int16 little-endian mono PCM
    {"type": "turn_done", "turn", "text", "state": {...}, "timing": {...}}
    {"type": "error", "message"}
A new turn stops the previous turn's speech that hasn't been sent yet.
"""
import argparse
import hmac
import json
import os
import queue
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
import ollama_client  # noqa: E402
import orchestrator  # noqa: E402
from world_state import WorldState  # noqa: E402

VERSION = "0.7.0-foundation"


def _exchange(h) -> dict:
    """One history entry, whatever its stored shape, as {player, dm}."""
    if isinstance(h, dict):
        return {"player": h.get("player", ""), "dm": h.get("dm", "")}
    h = list(h) + ["", ""]
    return {"player": str(h[0]), "dm": str(h[1])}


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

    def __init__(self, send_audio, enabled=True):
        self.send_audio, self.q, self.epoch, self.seq = send_audio, None, 0, 0
        self.voice = None
        if enabled:
            import voice as voice_mod
            self.voice_mod = voice_mod
            self.voice = voice_mod.Voice(threads=int(os.environ.get("ADM_VOICE_THREADS", "12")))

    def new_turn(self):
        if self.q is not None:
            self.q.put(None)  # the old worker exits
        self.epoch += 1
        if self.voice:
            self.q = queue.Queue()
            threading.Thread(target=self._run, args=(self.epoch, self.q), daemon=True).start()

    def say(self, turn, speaker, text, voice_name):
        if self.voice and self.q is not None:
            self.q.put((turn, speaker, text, voice_name))

    def _run(self, epoch, q):
        while True:
            item = q.get()
            if item is None or epoch != self.epoch:
                return
            turn, speaker, text, voice_name = item
            for clause, pcm in self.voice.speak(text, voice=voice_name):
                if epoch != self.epoch:
                    return
                self.seq += 1
                self.send_audio(turn, self.seq, speaker, clause, pcm)


class Game:
    def __init__(self, conn, voice_enabled):
        self.conn, self.lock = conn, threading.Lock()
        self.world, self.path, self.turn = None, None, 0
        self.t0 = 0.0
        self.marks = {}
        self.speech = Speech(self._send_audio, voice_enabled)

    # ---- sending (several threads send: the turn, the NPC pool, the voice)
    def send(self, msg: dict, binary: bytes = None):
        with self.lock:
            self.conn.send(json.dumps(msg, ensure_ascii=False))
            if binary is not None:
                self.conn.send(binary)

    def _mark(self, name):
        self.marks.setdefault(name, round(time.monotonic() - self.t0, 3))

    def _send_audio(self, turn, seq, speaker, text, pcm):
        if turn == self.turn:
            self._mark("first_audio")
        self.send({"type": "audio", "turn": turn, "seq": seq, "speaker": speaker, "text": text,
                   "samples": int(pcm.size), "rate": 24000}, pcm.tobytes())

    def _sentence(self, speaker, text, voice_name):
        text = text.strip()
        if not text:
            return
        self._mark("first_text")
        self._mark("first_sentence" if speaker == "DM" else "first_npc_sentence")
        self.send({"type": "sentence", "turn": self.turn, "speaker": speaker, "text": text})
        self.speech.say(self.turn, speaker, text, voice_name)

    def _state(self):
        w = self.world
        return {"location": w.location, "clock": w.clock_text(), "player": w.player_name,
                "present": [n.name for n in w.present_npcs()], "party": [n.name for n in w.party()]}

    # ---- the game
    def _begin(self):
        self.turn += 1
        self.t0, self.marks = time.monotonic(), {}
        self.speech.new_turn()
        ollama_client.CALLS.clear()
        self.send({"type": "turn_start", "turn": self.turn})

    def _done(self, text, extra=None):
        self.world.save(self.path)
        timing = {**self.marks, "total": round(time.monotonic() - self.t0, 3),
                  "calls": [{k: c[k] for k in ("role", "wall_s", "first_chunk_s", "gen_tokens", "chunks")}
                            for c in ollama_client.CALLS]}
        self.send({"type": "turn_done", "turn": self.turn, "text": text, "state": self._state(),
                   "timing": timing, **(extra or {})})

    def open(self, world, ref):
        self.world, self.path = world, campaign.session_path(ref)
        agents.set_player(world)
        self.send({"type": "opened", "session": ref, "state": self._state(),
                   "history": [_exchange(h) for h in list(world.recent_history or [])[-6:]]})
        if not world.recent_history:  # a new session: the DM opens it
            self._begin()
            split = SentenceSplitter(lambda s: self._sentence("DM", s, self.speech_voice("DM")))
            text = orchestrator.open_session(world, stream_cb=split.feed)
            split.finish()
            self._done(text)

    def speech_voice(self, speaker):
        if speaker == "DM":
            return self.speech.voice_mod.NARRATOR if self.speech.voice else ""
        npc = next((n for n in self.world.npcs.values() if n.name == speaker), None)
        return self.speech.voice_mod.npc_voice(npc.persona if npc else "") if self.speech.voice else ""

    def play(self, text):
        self._begin()
        split = SentenceSplitter(lambda s: self._sentence("DM", s, self.speech_voice("DM")))
        npc_streamed = set()

        def on_npc_sentence(name, s):
            npc_streamed.add(name)
            self._sentence(name, s, self.speech_voice(name))

        def on_npc_line(name, line):  # only when the line wasn't streamed (ADM_PERF=none)
            if name not in npc_streamed:
                SentenceSplitter(lambda s: self._sentence(name, s, self.speech_voice(name))).f.feed(line + " ")

        def on_note(note):
            self._mark("first_text")
            self.send({"type": "note", "turn": self.turn, "text": note})

        dm_text, verdict = orchestrator.run_turn(
            self.world, text, stream_cb=split.feed, on_note=on_note, on_npc_line=on_npc_line,
            on_npc_sentence=on_npc_sentence, on_timing=lambda ev, s: self.marks.setdefault(ev, round(s, 3)))
        split.finish()
        self._done(dm_text, {"awaiting_player": bool(verdict.get("awaiting_player"))})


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
        for raw in conn:
            if not isinstance(raw, str):
                continue
            msg = json.loads(raw)
            try:
                kind = msg.get("type")
                if kind == "worlds":
                    game.send({"type": "worlds", "worlds": [
                        {"id": w, "sessions": campaign.sessions(w)[-5:]} for w in campaign.worlds()]})
                elif kind == "start":
                    world, ref = campaign.start_session(msg["world"])
                    game.open(world, ref)
                elif kind == "resume":
                    ref = msg["session"]
                    world = WorldState.load(campaign.session_path(ref))
                    game.open(world, ref)
                elif kind == "turn":
                    game.play(msg["text"])
                elif kind == "bye":
                    break
            except Exception as e:  # noqa: BLE001 -- report, keep the connection
                import traceback
                traceback.print_exc()
                game.send({"type": "error", "message": f"{type(e).__name__}: {e}"})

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
