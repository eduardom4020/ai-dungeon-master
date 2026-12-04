"""The DM's stylist inside the game service (service.Game), end to end with
the real model: a session is opened, the DM's tracker adds characters (as
agents.py does when the narration brings someone in), and after the turn
the stylist runs. Checks: the client is sent their look, it is saved with
the session, a resumed session sends it again, with the speaker's lines.

    python poc/evals/probe_stylist_service.py <world id>/<session id>

The session is copied first: the original is never written to.
"""
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")
sys.argv = sys.argv[:2]  # service.py reads --log from argv

import campaign  # noqa: E402
import service  # noqa: E402
import speaker_style  # noqa: E402
from world_state import NPC, WorldState  # noqa: E402

failures = 0


def check(label, got, want):
    global failures
    ok = got == want
    failures += not ok
    print(f"{'ok ' if ok else 'BAD'} {label:72} -> {got!r}" + ("" if ok else f" (want {want!r})"))


class FakeConn:
    def __init__(self):
        self.sent = []

    def send(self, data):
        if isinstance(data, str):
            self.sent.append(json.loads(data))


ref = sys.argv[1] if len(sys.argv) > 1 else ""
if not ref or not campaign.session_path(ref).exists():
    raise SystemExit("usage: probe_stylist_service.py <world id>/<session id> (an existing session with turns)")
world_id, session = ref.split("/")
copy = f"{session}-stylistprobe"
src_dir, dst_dir = campaign.session_path(ref).parent, campaign.session_path(ref).parent.parent / copy
shutil.copytree(src_dir, dst_dir)
ref2 = f"{world_id}/{copy}"
try:
    conn = FakeConn()
    game = service.Game(conn, voice_enabled=False)
    world = WorldState.load(campaign.session_path(ref2))
    game.open(world, ref2)
    check("the session opens without a new opening (it has turns)",
          [m["type"] for m in conn.sent][:1], ["opened"])
    groups = conn.sent[0]["theme"]["overrides"].get("groups", {})
    world_speakers = sorted(conn.sent[0]["theme"]["overrides"].get("speakers", {}))
    print("   groups in the world:", list(groups))
    # the DM's tracker brings three people in (agents.py: world.add_npc(..., important=True))
    world.add_npc(NPC(name="Lady Morwen", important=True, location=world.location,
                      persona="An ancient vampire who rules the port's night court; she wants the ledger and "
                              "will hunt Kael for the rest of the story."))
    world.add_npc(NPC(name="Officer Duarte", important=True, location=world.location,
                      persona="A young officer of the carabineros watching the docks at night, nervous and by the book."))
    world.add_npc(NPC(name="Candle seller", important=True, location=world.location,
                      persona="A bored woman selling candles on the corner of the stairs, met in passing."))
    conn.sent.clear()
    game._style_new_characters()
    game._wait_stylist()
    styles = {m["speaker"]: m["key"] for m in conn.sent if m["type"] == "speaker_style"}
    print("   speaker_style messages:", styles)
    check("the antagonist gets a look of her own", styles.get("Lady Morwen"), "speaker:Lady Morwen")
    if groups:
        check("the officer joins the world's group by its words",
              (styles.get("Officer Duarte") or "").startswith("group:"), True)
    check("the candle seller keeps the usual look", "Candle seller" in styles, False)
    saved = speaker_style.load_session(dst_dir)
    check("her look is saved with the session", "Lady Morwen" in saved["speakers"], True)
    check("  and the stylist's decisions, with reasons", sorted(saved["decisions"]),
          sorted(["Lady Morwen", "Candle seller"] + ([] if groups else ["Officer Duarte"])))
    print("   her look:", json.dumps(saved["speakers"].get("Lady Morwen", {}).get("colors")),
          saved["speakers"].get("Lady Morwen", {}).get("note", "")[:90])
    check("  the stylist isn't asked twice about the same people",
          (game._style_new_characters(), game.stylist_thread is None or not game.stylist_thread.is_alive())[1], True)
    # her lines carry her look, now and after a resume
    conn.sent.clear()
    game._sentence("Lady Morwen", "\"You have something of mine.\"", "")
    check("her lines are sent with her look", conn.sent[-1].get("style"), "speaker:Lady Morwen")
    world.save(campaign.session_path(ref2))
    conn2 = FakeConn()
    game2 = service.Game(conn2, voice_enabled=False)
    game2.open(WorldState.load(campaign.session_path(ref2)), ref2)
    over = conn2.sent[0]["theme"]["overrides"]
    check("a resumed session sends her look with the theme", "Lady Morwen" in over.get("speakers", {}), True)
    check("  and the world's own character looks still", sorted(k for k in over.get("speakers", {}) if k != "Lady Morwen"),
          world_speakers)
finally:
    shutil.rmtree(dst_dir, ignore_errors=True)
    print(f"\n{'ALL OK' if not failures else f'{failures} FAILURE(S)'}")
