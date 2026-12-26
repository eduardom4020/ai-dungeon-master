"""Drive the game service (service.py) like the Godot client would, and
measure it at the WebSocket: when each turn's first text, first DM
sentence and first audio arrive, after the client sent the turn.

    python evals/service_client.py --port 47811 --token T --world <id> \\
        --replay <playtest.jsonl> --turns 10 [--out log.jsonl] [--wav-dir dir]

The player's lines come from an earlier playtest log (--replay). Each turn
is sent as soon as the previous one is done (no waiting for the speech to
finish), as an impatient player would. Prints a summary; --out keeps one
JSON line per turn, --wav-dir writes each turn's speech as a .wav file.
"""
import argparse
import json
import statistics
import sys
import time
import wave
from pathlib import Path

from websockets.sync.client import connect

sys.stdout.reconfigure(encoding="utf-8")


def run_turn(ws, send_msg):
    t0 = time.monotonic()
    ws.send(json.dumps(send_msg))
    rec = {"sentences": [], "audio_s": 0.0, "pcm": bytearray()}
    pending_audio = None
    while True:
        raw = ws.recv(timeout=300)
        now = time.monotonic() - t0
        if isinstance(raw, bytes):
            if pending_audio is not None:
                rec.setdefault("first_audio", now)
                rec["pcm"] += raw
                rec["audio_s"] += len(raw) / 2 / pending_audio["rate"]
                rec.setdefault("clips", []).append((now, len(raw) / 2 / pending_audio["rate"], pending_audio["index"], pending_audio["msg"]))
                pending_audio = None
            continue
        msg = json.loads(raw)
        kind = msg["type"]
        if kind in ("sentence", "note"):
            rec.setdefault("first_text", now)
            if kind == "sentence":
                rec["sentences"].append((round(now, 3), msg["speaker"], msg["text"]))
                if msg["speaker"] == "DM":
                    rec.setdefault("first_dm_sentence", now)
        elif kind == "audio":
            pending_audio = msg
        elif kind == "turn_done":
            rec["done"] = now
            rec["server_timing"] = msg["timing"]
            rec["state"] = msg["state"]
            return rec
        elif kind == "error":
            rec["error"] = msg["message"]
            return rec


def drain_audio(ws, rec, seconds=1.5):
    """Collect the speech still arriving after turn_done (for the .wav)."""
    end, t0 = time.monotonic() + seconds, time.monotonic() - rec.get("done", 0.0)
    pending = None
    while time.monotonic() < end:
        try:
            raw = ws.recv(timeout=max(0.05, end - time.monotonic()))
        except TimeoutError:
            break
        if isinstance(raw, bytes) and pending:
            rec["pcm"] += raw
            rec["audio_s"] += len(raw) / 2 / pending["rate"]
            rec.setdefault("clips", []).append((time.monotonic() - t0, len(raw) / 2 / pending["rate"], pending["index"], pending["msg"]))
            end = time.monotonic() + seconds
        elif isinstance(raw, str):
            m = json.loads(raw)
            pending = m if m["type"] == "audio" else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("--token", required=True)
    ap.add_argument("--world", required=True)
    ap.add_argument("--replay", required=True)
    ap.add_argument("--turns", type=int, default=10)
    ap.add_argument("--out")
    ap.add_argument("--wav-dir")
    ap.add_argument("--silent", action="store_true", help="no voice")
    ap.add_argument("--lang", help="play in this language, e.g. pt-BR; the replayed lines are then in it")
    a = ap.parse_args()
    inputs = [json.loads(l)["input"] for l in Path(a.replay).read_text(encoding="utf-8").splitlines()
              if l.strip() and json.loads(l).get("input")][:a.turns]
    out = open(a.out, "w", encoding="utf-8") if a.out else None
    recs = []
    with connect(f"ws://127.0.0.1:{a.port}", max_size=None) as ws:
        ws.send(json.dumps({"type": "hello", "token": a.token}))
        assert json.loads(ws.recv(timeout=10))["type"] == "hello"
        ready = json.loads(ws.recv(timeout=60))
        print("ready:", ready)
        if a.lang or a.silent:
            ws.send(json.dumps({"type": "settings", "language": a.lang or "en", "voice": not a.silent, "suggestions": False}))
        opening = run_turn(ws, {"type": "start", "world": a.world})
        # "start" answers with "opened" first, then the opening turn.
        print(f"opening: first text {opening.get('first_text', 0):.2f}s, first audio "
              f"{opening.get('first_audio', 0):.2f}s, done {opening.get('done', 0):.1f}s")
        for i, text in enumerate(inputs, 1):
            rec = run_turn(ws, {"type": "turn", "text": text})
            if rec.get("clips") and not a.silent:
                drain_audio(ws, rec, 2.5)
                # played one after the other as they arrive: how long is it silent between clips?
                end, gaps = 0.0, []
                for at, secs, *_ in rec["clips"]:
                    if end:
                        gaps.append(max(0.0, at - end))
                    end = max(end, at) + secs
                rec["gap"] = max(gaps or [0.0])
            if a.wav_dir and i <= 3:
                drain_audio(ws, rec)
                Path(a.wav_dir).mkdir(parents=True, exist_ok=True)
                with wave.open(str(Path(a.wav_dir) / f"turn{i:02d}.wav"), "wb") as w:
                    w.setnchannels(1), w.setsampwidth(2), w.setframerate(24000)
                    w.writeframes(bytes(rec["pcm"]))
            rec.pop("pcm", None)
            rec.update(turn=i, input=text)
            recs.append(rec)
            if out:
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                out.flush()
            print(f"turn {i:>2}: text {rec.get('first_text', -1):5.2f}s  dm {rec.get('first_dm_sentence', -1):5.2f}s  "
                  f"audio {rec.get('first_audio', -1):5.2f}s  done {rec.get('done', -1):5.1f}s  "
                  f"{len(rec['sentences'])} sentences  {rec.get('error', '')}", flush=True)
        ws.send(json.dumps({"type": "bye"}))

    def med(k):
        xs = [r[k] for r in recs if k in r]
        return f"{statistics.median(xs):.2f}" if xs else "n/a"
    gap = [r["first_audio"] - r["first_text"] for r in recs if "first_audio" in r and "first_text" in r]
    print(f"\nmedians over {len(recs)} turns: first text {med('first_text')} s, first DM sentence "
          f"{med('first_dm_sentence')} s, first audio {med('first_audio')} s, turn done {med('done')} s; "
          f"audio after first text: median {statistics.median(gap) if gap else float('nan'):.2f} s; "
          f"longest silence inside a turn: median {med('gap')} s, worst {max([r.get('gap', 0) for r in recs] or [0]):.2f} s; "
          f"errors {sum(1 for r in recs if r.get('error'))}")


if __name__ == "__main__":
    main()
