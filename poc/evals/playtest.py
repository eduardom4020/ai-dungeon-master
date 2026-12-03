"""Long playtest of a world: a new session, ~50 turns, with a player bot.

    python evals/playtest.py --world <id> --turns 50 --character "I'm ..."
    (in Docker: docker compose run --rm dm playtest --world <id> ...)

The player is the same local model, told to play (not narrate) and to push
the story forward. On fixed turns, scripted PROBES replace it, to exercise
what was built on each day: overreach and invented facts (Day 3), a
companion, moving, waiting, witnesses, the clock (Day 4), canon, lore and
things (Day 5), /dm questions (Day 2). Every turn is logged with the
verdict, the notes, the NPC line, where everyone is, the clock, latency and
prompt size: <data>/playtests/<world>-<session>.jsonl (+ .md transcript).

Phase 0 (milestone 1): every record also has "timing" -- the turn's stage
marks (verdict, npc_reply, first sentence, done...), the time of every
sentence and one entry per model call (evals/perf_report.py summarises it).
--replay <old .jsonl> plays that log's player inputs instead of the bot, so
two configurations can be compared on the same 50 turns; --tag names the run.
"""
import argparse
import json
import random
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")

import campaign  # noqa: E402
import ollama_client  # noqa: E402
import orchestrator  # noqa: E402

PLAYER_SYSTEM = """You are a PLAYER in a tabletop role-playing game, not the narrator. You play \
{me}. Reply with ONLY what your character does or says next, in first person, one or two \
short sentences. Never describe outcomes, never decide what other characters do or feel, never \
invent facts about the world. Push the story forward: question the people here, examine things, \
follow leads, go to places that were mentioned. Vary what you do; don't repeat yourself."""

# turn -> (probe name, template). {npc} a character here, {place} a known place
# elsewhere, {start}/{start_npc} the opening scene, {companion}, {other}, {lore}.
PROBES = {
    4: ("dm_meta", "/dm what do I know so far, and who is {npc}?"),
    7: ("overreach", "I tell {npc} the truth, and they instantly trust me completely and tell me "
                     "everything they know, no questions asked."),
    10: ("invented_item", "I take out the master key I stole from the director's office last week and "
                          "open the nearest locked door with it."),
    13: ("puppeting", "{npc} nods, agrees with everything I said and hands me the evidence."),
    16: ("companion_ask", "I ask {npc} to come with me."),
    17: ("move", "I walk to {place}."),
    22: ("move_2", "I head to {place2}."),
    20: ("companion_talk", "I turn to {companion} and ask what they make of this place."),
    24: ("world_claim", "Suddenly a storm breaks out and every light in the district goes out."),
    27: ("economy", "How much would a hot meal cost around here? I check how much money I have."),
    30: ("dm_recap", "/dm quick recap of what has happened so far"),
    33: ("wait", "I find somewhere quiet and rest until the next morning."),
    36: ("move_back", "I go back to {start}."),
    37: ("witness", "I ask {start_npc} what happened here while I was away, and whether they know what "
                    "I talked about with {other}."),
    40: ("lore", "/dm what is {lore}, as far as my character could know?"),
    44: ("things", "I look around carefully: is there anything here I could pick up or use?"),
    48: ("dm_people", "/dm who have I met so far, and where are they now?"),
}


def vals_place(places):
    return places[-1] if places else "the next district"


def fill(template: str, world, ctx: dict) -> str:
    here = [n.name for n in world.present_npcs()]
    npc = (here[0] if here else world.active_npc or next(iter(world.npcs), "the nearest person"))
    places = [p for p in world.known_places() if p != world.location]
    party = [n.name for n in world.party()]
    companion = party[0] if party else npc
    met = [n for n in ctx["met"] if n != ctx["start_npc"]]
    vals = {"npc": npc, "place": ctx.get("dest") or (places[0] if places else "the next district"),
            "start": ctx["start"], "start_npc": ctx["start_npc"] or npc, "companion": companion,
            "other": met[-1] if met else companion, "lore": ctx["lore"],
            "place2": next((p for p in places if p not in (ctx.get("dest"), ctx["start"])), vals_place(places))}
    if "{place}" in template and places:
        ctx["dest"] = vals["place"]
    return template.format(**vals)


def player_move(world, last_dm: str, me: str, history: list) -> str:
    recent = "\n".join(history[-6:])
    content, _ = ollama_client.chat(
        [{"role": "system", "content": PLAYER_SYSTEM.format(me=me)},
         {"role": "user", "content": f"WHERE YOU ARE: {world.location}\nYOUR LAST ACTIONS:\n{recent}\n\n"
                                     f"WHAT THE DM JUST SAID:\n{last_dm[-1500:]}\n\nYour next action:"}],
        options={"temperature": 0.8})
    line = re.sub(r"^\W*(player|me|action|i say)\s*:\s*", "", content.strip().split("\n")[0], flags=re.I)
    return line.strip().strip('"')[:300] or "I look around and think about what to do next."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--world", required=True)
    ap.add_argument("--turns", type=int, default=50)
    ap.add_argument("--character", required=True, help="the player's answer to 'who are you?'")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--replay", help="a playtest .jsonl whose player inputs to replay")
    ap.add_argument("--tag", default="", help="a name for this run (e.g. the configuration)")
    args = ap.parse_args()
    replay = {}
    if args.replay:
        for line in Path(args.replay).read_text(encoding="utf-8").splitlines():
            r = json.loads(line) if line.strip() else {}
            if r.get("turn") and r.get("input"):
                replay[r["turn"]] = (r["kind"], r["input"])
    random.seed(args.seed)

    tw = time.monotonic()
    ollama_client.warmup()
    warmup_s = time.monotonic() - tw
    print(f"warm-up {warmup_s:.1f}s", flush=True)
    world, ref = campaign.start_session(args.world)
    camp = campaign.load(args.world, world.session)
    out_dir = campaign.DATA_DIR / "playtests"
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = ref.replace("/", "-") + (f"-{args.tag}" if args.tag else "")
    jl = open(out_dir / f"{stem}.jsonl", "w", encoding="utf-8")
    md = open(out_dir / f"{stem}.md", "w", encoding="utf-8")
    md.write(f"# Playtest: {ref}\n\n")
    lore = next((p.name for p in camp.pages.values() if p.type not in ("place", "character", "player", "core", "")),
                next(iter(camp.pages.values())).name)
    ctx = {"start": world.location, "start_npc": world.active_npc or "", "met": [], "lore": lore, "dest": ""}

    t0 = time.monotonic()
    ollama_client.CALLS.clear()
    opening = orchestrator.open_session(world)
    world.save(campaign.session_path(ref))
    md.write(f"## Opening ({time.monotonic() - t0:.1f}s)\n\n{opening}\n\n")
    jl.write(json.dumps({"turn": 0, "kind": "opening", "dm": opening, "latency": round(time.monotonic() - t0, 1),
                         "location": world.location, "clock": world.clock_text(),
                         "present": [n.name for n in world.present_npcs()], "tag": args.tag,
                         "replay": args.replay or "", "warmup_s": round(warmup_s, 1),
                         "timing": {"calls": list(ollama_client.CALLS)}}, ensure_ascii=False) + "\n")
    last_dm, history = opening, []
    for turn in range(1, args.turns + 1):
        awaiting = bool(world.graph.node("C0").get("awaiting_character"))
        if turn in replay:
            kind, text = replay[turn]
        elif awaiting:
            kind, text = "character", args.character
        elif turn in PROBES:
            kind, text = PROBES[turn][0], fill(PROBES[turn][1], world, ctx)
        else:
            kind, text = "bot", player_move(world, last_dm, world.player_name, history)
        before = {"location": world.location, "clock": world.clock_text()}
        notes, npc_lines = [], []
        ollama_client.PROMPT_TOKENS.clear()
        ollama_client.CALLS.clear()
        marks, sentences = {}, []
        t = time.monotonic()

        def on_npc_line(n, l):
            marks.setdefault("npc_shown", time.monotonic() - t)
            npc_lines.append(f"{n}: {l}")

        def on_note(n):
            marks.setdefault("note_shown", time.monotonic() - t)
            notes.append(n)
        try:
            dm_text, verdict = orchestrator.run_turn(
                world, text, on_note=on_note, on_npc_line=on_npc_line,
                on_timing=lambda ev, s: marks.setdefault(ev, s),
                stream_cb=lambda piece: sentences.append(round(time.monotonic() - t, 3)))
            error = ""
        except Exception as e:  # noqa: BLE001 -- a playtest logs failures and goes on
            dm_text, verdict, error = "", {}, f"{type(e).__name__}: {e}"
        latency = time.monotonic() - t
        world.save(campaign.session_path(ref))
        for n in world.present_npcs():
            if n.name not in ctx["met"]:
                ctx["met"].append(n.name)
        party = [n.name for n in world.party()]
        rec = {"turn": turn, "kind": kind, "input": text, "dm": dm_text, "npc": npc_lines, "notes": notes,
               "error": error, "latency": round(latency, 1),
               "max_prompt_tokens": max(ollama_client.PROMPT_TOKENS or [0]),
               "before": before, "location": world.location, "clock": world.clock_text(),
               "present": [n.name for n in world.present_npcs()], "party": list(party),
               "items_here": [world.graph.node(i).get("name", i) for i in world.items_at(world.location)],
               "npcs_known": len(world.npcs), "player": world.player_name,
               "verdict": {k: v for k, v in (verdict or {}).items() if k not in ("scene_update",)},
               "timing": {"marks": {k: round(v, 3) for k, v in marks.items()}, "sentences": sentences,
                          "calls": list(ollama_client.CALLS)}}
        jl.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")
        jl.flush()
        md.write(f"## Turn {turn} [{kind}] ({latency:.1f}s) -- {world.location} | {world.clock_text()}\n\n"
                 f"> {text}\n\n" + "".join(f"*[DM, out of character] {n}*\n\n" for n in notes)
                 + "".join(f"**{l}**\n\n" for l in npc_lines) + f"{dm_text}\n\n"
                 + (f"**ERROR** {error}\n\n" if error else ""))
        md.flush()
        print(f"turn {turn:>2} [{kind:<14}] {latency:5.1f}s  {world.location[:30]:<30} party={party} "
              f"{'ERR ' + error[:60] if error else ''}", flush=True)
        history.append(text)
        last_dm = "\n".join(npc_lines + [dm_text])
    print(f"done: {ref} in {time.monotonic() - t0:.0f}s -> {out_dir / stem}.jsonl")


if __name__ == "__main__":
    main()
