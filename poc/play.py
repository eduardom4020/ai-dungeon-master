"""CLI entry point for the multi-agent RPG PoC.

    python play.py --world <world id>       a NEW session in a world
    python play.py --resume <session id>    continue a session ("last" = the latest)
    python play.py --sessions [world id]    list worlds and their sessions
    python play.py                          continue the last session, else a new
                                            session in the default world (ashwick)
    python play.py --no-campaign            the original hand-written Ashwick seed

A world is what the Creator made with create_session.py (it prints the world
id). Every session starts from the world's initial state, with its own copy
of the world's wiki (campaigns/<world>/sessions/<session>/), so the world
itself stays exactly as the Creator left it and can be replayed from there.
"""
import argparse
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

import agents
import ollama_client
import orchestrator
from world_state import WorldState, NPC

# Only the --no-campaign seed; world sessions live in <data>/session-<world>/plays/.
import campaign as _campaign  # noqa: E402
LEGACY_STATE_PATH = _campaign.DATA_DIR / "session-no-campaign" / "state.json"


DEFAULT_CAMPAIGN = "ashwick"


def seed_world(campaign_name: str = "") -> WorldState:
    """A new session. With a campaign (Day 5), the world comes from its wiki
    (campaigns/<name>/wiki): characters, places, links, clock, start scene.
    Without one, the original hand-written seed (the eval scenarios use it,
    so their results stay comparable)."""
    if campaign_name:
        import campaign
        world = campaign.load(campaign_name).seed_world()
        world.add_fact("Kael carries a sword and modest travel gear; no known magic or renown.")
        return world
    world = WorldState(
        scene_summary=(
            "Kael, a former soldier turned sellsword, has just arrived in "
            "the border town of Ashwick as night falls, looking for work."
        ),
    )
    # The world's own calendar (free text year/month), see world_state.DEFAULT_CLOCK.
    world.clock = {"year": "Year 200", "month": "Frostmonth", "day": 14, "part": "evening"}
    world.move_to("Ashwick -- the Red Griffin tavern")
    world.add_npc(NPC(
        name="Grimbold Ironfist",
        persona=(
            "Stout dwarf innkeeper of the Red Griffin. Gruff but fair, "
            "knows every rumor in town, protective of his regulars, not "
            "impressed by flashy strangers or easy coin."
        ),
        important=True,
        location=world.location,
        aliases=["the dwarf", "the innkeeper", "the barkeep", "the bartender"],
    ))
    world.active_npc = "Grimbold Ironfist"
    world.add_fact("Kael carries a sword and modest travel gear; no known magic or renown.")
    return world


_SENTENCE = re.compile(r'.+?(?:[.!?…]+["”’]?(?=\s|$)|$)', re.S)


def print_help():
    print(
        "\nCommands:\n"
        "  /state              show current world state\n"
        "  /graph              show the world graph (node ids, values, edges)\n"
        "  /graph events       ...including every turn and who witnessed it\n"
        "  /npc <name>         set which important NPC is active in the scene\n"
        "  /worldbuild <topic> invent new lore and add it to established facts\n"
        "  /verbose            toggle showing referee verdicts and raw NPC lines\n"
        "  /reset              start a new session from the world's initial state\n"
        "                      (this one stays saved; resume it with --resume)\n"
        "  /session            show this session's id\n"
        "  /quit\n"
        "\nTip: start a line with /dm to ask the DM something out-of-character\n"
        "(e.g. '/dm what was the innkeeper's name again?') instead of playing\n"
        "it in-character -- this always gets a full, careful answer.\n"
    )


def list_worlds():
    import campaign
    print("Worlds (python play.py --world <id>):")
    for w in campaign.worlds():
        ss = campaign.sessions(w)
        print(f"  {w}" + (f"  -- sessions: {', '.join(ss)}" if ss else ""))


def main():
    import campaign
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--world", help="start a new session in this world (the id create_session.py printed)")
    ap.add_argument("--resume", metavar="SESSION", help='continue a session: "<world>/<session>" or "last"')
    ap.add_argument("--sessions", nargs="?", const="", metavar="WORLD", help="list worlds and sessions")
    ap.add_argument("--campaign", help=argparse.SUPPRESS)  # the Day 5 name of --world
    ap.add_argument("--no-campaign", action="store_true", help="the original hand-written seed")
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument("--lang", metavar="CODE", help="play in this language, e.g. pt-BR (language.py)")
    args = ap.parse_args()
    verbose = args.verbose
    lang = None
    if args.lang:
        import language
        lang = language.pack(args.lang)
        if lang is None and args.lang.lower() != "en":
            ap.error(f"no language {args.lang!r}; there is: {', '.join(language.codes()[1:])}")
    if args.sessions is not None:
        if args.sessions:
            print("\n".join(campaign.sessions(args.sessions)) or f"no sessions in {args.sessions}")
        else:
            list_worlds()
        return
    world_id = args.world or args.campaign
    if world_id and world_id not in campaign.worlds():
        print(f"No world called {world_id!r}.")
        list_worlds()
        return
    resume = args.resume
    if resume == "last" or (not world_id and not resume and not args.no_campaign):
        last = campaign.LAST_SESSION.read_text(encoding="utf-8").strip() if campaign.LAST_SESSION.exists() else ""
        if last and campaign.session_path(last).exists():
            resume = last
        elif resume:
            print("No session to resume yet.")
            return
        else:
            world_id = DEFAULT_CAMPAIGN

    print("[warming up model...]")
    ollama_client.warmup()

    state = {"path": LEGACY_STATE_PATH, "ref": ""}

    def new_session(wid):
        world, ref = campaign.start_session(wid)
        if not campaign.load(wid).config.get("canon"):
            # A world without session development (Ashwick's hand-written
            # wiki): the hero is Kael, as in the original seed.
            world.add_fact("Kael carries a sword and modest travel gear; no known magic or renown.")
        state.update(path=campaign.session_path(ref), ref=ref)
        print(f"[new session {ref} in world {wid}: its own copy of the wiki, starting where the Creator left it]")
        return world

    if args.no_campaign:
        if LEGACY_STATE_PATH.exists():
            world = WorldState.load(LEGACY_STATE_PATH)
            print(f"[loaded existing session: {world.location}]")
        else:
            world = seed_world()
            print("[new session started]")
    elif resume:
        path = campaign.session_path(resume)
        if not path.exists():
            print(f"No session {resume!r}.")
            list_worlds()
            return
        world = WorldState.load(path)
        world_id = resume.partition("/")[0]
        state.update(path=path, ref=resume)
        campaign.LAST_SESSION.write_text(resume, encoding="utf-8")
        print(f"[resumed session {resume}: {world.location}]")
    else:
        world = new_session(world_id)

    print_help()

    def transcript(who: str, text: str):
        """A plain-text log of the play-through, next to its state.json."""
        try:
            import time as _t
            with open(Path(state["path"]).parent / "transcript.log", "a", encoding="utf-8") as f:
                f.write(f"[{_t.strftime('%Y-%m-%d %H:%M:%S')} | {world.clock_text()} | {world.location}] "
                        f"{who}:\n{text.strip()}\n\n")
        except OSError:
            pass

    def open_if_new():
        # The DM opens every new session by introducing the narrative (Day 5).
        if world.campaign and not world.recent_history:
            print()
            pieces = []

            def show(p):
                pieces.append(p)
                if not tr:
                    print(p, end="", flush=True)
            orchestrator.open_session(world, stream_cb=show)
            if tr:
                show_translated("".join(pieces))
                tr.save()
            print()
            transcript("DM", "".join(pieces))
            world.save(state["path"])

    def translator():
        import wiki_translate
        if world.campaign and not wiki_translate.has_names(world.campaign, lang.code):
            print(f"[{lang.preparing}]")
            wiki_translate.translate_world(world.campaign, lang.code, names_only=True)
        return language.Translator(lang, campaign.world_dir(world.campaign) if world.campaign else None,
                                   Path(state["path"]).parent / f"language-{lang.code}.json")

    tr = translator() if lang else None

    def show_translated(text: str, speaker: str = ""):
        """The terminal shows a finished text at once, translated a few sentences per call."""
        parts = [s.strip() for s in _SENTENCE.findall(text) if s.strip()]
        tr.prime([(s, speaker) for s in parts])
        print(" ".join(tr.text(s, speaker) for s in parts))

    open_if_new()

    while True:
        try:
            player_input = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not player_input:
            continue
        if player_input == "/quit":
            break
        if player_input == "/state":
            print("\n" + world.context_brief())
            continue
        if player_input in ("/graph", "/graph events"):
            print("\n" + world.graph.describe(events=player_input.endswith("events")))
            continue
        if player_input == "/verbose":
            verbose = not verbose
            print(f"[verbose={verbose}]")
            continue
        if player_input == "/reset":
            if args.no_campaign:
                world = seed_world()
                if LEGACY_STATE_PATH.exists():
                    LEGACY_STATE_PATH.unlink()
                print("[session reset]")
            else:
                # Back to where the Creator left the world: a new session
                # with a fresh copy of its wiki (this one stays saved).
                print(f"[session {state['ref']} saved; resume it with --resume {state['ref']}]")
                world = new_session(world_id)
            tr = translator() if lang else None
            open_if_new()
            continue
        if player_input == "/session":
            print(f"[session: {state['ref'] or 'legacy (--no-campaign)'}]")
            continue
        if player_input.startswith("/npc "):
            name = player_input[len("/npc "):].strip()
            if name in world.npcs:
                world.active_npc = name
                print(f"[active NPC: {name}]")
            else:
                print(f"[no known NPC named {name!r}; known: {list(world.npcs)}]")
            continue
        if player_input.startswith("/worldbuild "):
            topic = player_input[len("/worldbuild "):]
            print("\n[worldbuilder is thinking...]")
            lore = agents.worldbuild(world, topic)
            print(f"\n{lore}\n")
            world.add_fact(lore)
            world.save(state["path"])
            continue

        print()

        def on_token(piece):
            if not tr:
                print(piece, end="", flush=True)

        def on_thinking():
            print("[thinking...]\n")

        def on_note(note):
            print(f"[DM, out of character] {tr.text(note) if tr else note}\n")

        def on_npc_line(name, line):
            if tr:
                print(f"{tr.name(name) or name}: ", end="")
                show_translated(line, name)
                print()
            else:
                print(f"{name}: {line}\n")

        said = player_input
        if tr:
            if world.graph.node("C0").get("awaiting_character"):
                tr.own["about"] = player_input[:240]
            player_input = tr.to_engine(player_input)

        dm_text, verdict = orchestrator.run_turn(
            world, player_input, stream_cb=on_token, verbose=verbose,
            on_thinking=on_thinking, on_note=on_note, on_npc_line=on_npc_line,
        )
        if tr:
            show_translated(dm_text or "")
            tr.save()
        print()
        transcript("PLAYER", player_input if said == player_input else f"{player_input}  ({said})")
        npc = f"{verdict.get('npc_name')}: {verdict.get('npc_line')}\n" if (verdict or {}).get("npc_line") else ""
        transcript("DM", npc + (dm_text or ""))
        world.save(state["path"])


if __name__ == "__main__":
    main()
