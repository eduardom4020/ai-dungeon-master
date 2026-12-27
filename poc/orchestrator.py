"""Wires the four agents together for one player turn.

Routing is decided by the single Rules Referee call (agents.judge_action) --
its JSON output says which of {NPC, Worldbuilder} this turn actually needs.
Both are independent of each other, so when both are needed they run
concurrently instead of sequentially.
"""
import concurrent.futures
import time

import agents
import invention
import knowledge
import timeflow
import understanding
from world_state import WorldState

META_PREFIX = "/dm"  # explicit, deterministic escape hatch to talk to the DM
                      # out-of-character -- see CLAUDE.md "Verdict-skip
                      # experiment". Replaces trying to *guess* whether a
                      # question is a meta-request or in-character dialogue
                      # (a raw "?" check misfires on lines like "I enter the
                      # tavern and ask: Is there someone here?", which is
                      # dialogue, not a meta-request) -- the player just says
                      # which one they mean.

# On a refused claim, say what is not so and play only the rest of the line, or
# ask for another line when nothing is left. The player can't confirm a claim
# (CLAUDE.md, "What the player makes up"). False = the older behaviour: narrate
# the whole line with the claim filtered out.
ASK_AFTER_REFUSED_CLAIM = True

# The player line recorded when a /dm request moved the story on.
MOVE_ON_INPUT = "(the player asks the DM to move the story on)"


def _strip_meta_prefix(player_input: str) -> tuple[str, bool]:
    """Returns (cleaned_input, is_meta). Strips a leading "/dm" (any case,
    optional ":" after it) so the actual question reads naturally."""
    stripped = player_input.strip()
    if not stripped.lower().startswith(META_PREFIX):
        return player_input, False
    rest = stripped[len(META_PREFIX):].lstrip()
    if rest.startswith(":"):
        rest = rest[1:].lstrip()
    return rest, True


def open_session(world, stream_cb=None) -> str:
    """The DM opens every new session by introducing the narrative (the
    user, Nov 30), following the Creator's opening if the wiki has one, and
    asking the players who they are if nobody said. Only on a fresh session."""
    if world.recent_history:
        return ""
    agents.set_player(world)
    text = agents.opening_narration(world, stream_cb=stream_cb)
    world.log("The session began.", [n.name for n in world.present_npcs()])
    world.add_turn("(the session begins)", text)
    if getattr(world, "campaign", "") and world.session:
        try:
            import campaign
            campaign.load(world.campaign, world.session).index_log(world, world.session)
        except Exception:  # noqa: BLE001
            pass
    return text


def run_turn(world: WorldState, player_input: str, stream_cb=None, verbose=False,
             on_timing=None, on_thinking=None, on_note=None, on_npc_line=None,
             on_npc_sentence=None, on_verdict=None, on_meta_answer=None, _rest_of: str = ""):
    """on_timing(event:str, elapsed_s:float), called at key points in the turn
    (elapsed_s is measured from the start of this call):
      'judged'      -- the claim judge has ruled (did the player invent a fact?)
      'verdict'     -- the Referee/Router's judgment + routing decision is
                        done (the "thought" behind the scene, never shown to
                        the player)
      'worldbuild'  -- the Worldbuilder call finished (only if it ran)
      'npc_reply'   -- the NPC call finished (only if it ran)
      'first_token' -- the first token of the DM's streamed narration has
                        been produced (when the visible answer starts)
      'done'        -- narration finished

    on_thinking() -- called once, only if this turn needs a tool (NPC and/or
    Worldbuilder) before the DM can narrate, so the caller can show a
    "Thinking..." placeholder. Never fires on fast-path turns (recall of
    already-known facts, ordinary actions) -- those go straight to narration.

    on_note(text) -- called once, BEFORE any narration, when the player's claim
    about the world was not accepted (see agents.correction_note). Plain
    out-of-character text explaining why; it is also stored in
    verdict["correction_note"] but is deliberately not part of the returned
    narration or the story history.

    on_npc_line(name, text) -- called once, BEFORE the narration, when an NPC
    agent replied this turn. The DM is told the player has already read this
    line and continues from it, so callers must show it. Also stored in
    verdict["npc_name"] / verdict["npc_line"] and in the story history.

    on_meta_answer(text) -- a /dm line is answered out of character first
    (agents.answer_ooc); if the player asked to move on, the story then
    continues as a normal turn, streamed to stream_cb.

    After the narration, verdict["scene_update"] holds what the scene tracker
    changed (location, new NPCs) when it ran, else None.
    """
    t0 = time.monotonic()
    agents.set_player(world)  # the campaign's player character name (Day 5)

    def mark(event):
        if on_timing:
            on_timing(event, time.monotonic() - t0)

    def judged(v):  # the verdict, before the narration (phase 9: its stinger plays as it starts)
        v["task"] = u.task
        if on_verdict:
            try:
                on_verdict(v)
            except Exception:  # noqa: BLE001 -- sound is a bonus: never break a turn
                pass

    player_input, is_meta = _strip_meta_prefix(player_input)

    # The players were asked who they are (open_session): this line is their
    # character. Not judged by the Referee: who your own character is is the
    # player's to say. The DM brings them into the opening scene.
    me = world.graph.node("C0")
    if me.get("awaiting_character") and not is_meta:
        char = agents.read_character(player_input)
        me.update(name=char["name"] or "the stranger", summary=char["summary"], awaiting_character=False)
        agents.set_player(world)
        text = agents.character_intro_narration(world, player_input, stream_cb=stream_cb)
        world.log(f"{world.player_name} joined the story: {char['summary']}",
                  [n.name for n in world.present_npcs()])
        world.add_turn(player_input, text)
        return text, {"character_created": char, "player_assertion": "", "rationale": "character creation"}

    # Answer to a refusal_question() from the previous turn. A plain "yes"
    # plays the saved action; a plain "no" just asks again; anything else is
    # the player rephrasing, played as a normal new turn.
    pending, world.pending_action = world.pending_action, ""
    played_pending = ""
    # What the line means, in whatever language it is (understanding.py). A /dm
    # question isn't a move, so nothing is read from it.
    # _rest_of: this line is what was left of one with a refused claim: judged already.
    if _rest_of:
        pending, played_pending = "", player_input
        u = understanding.nothing(world, player_input)
    else:
        u = None if is_meta else understanding.of(world, player_input, asked=(
            f"Shall the story move on by that long? {pending}" if pending else ""))
    if pending and not is_meta:
        reply = u.confirm()
        if reply == "yes":
            player_input = played_pending = pending
        elif reply == "no":
            note = agents.say(f"Alright. What does {agents.PLAYER_NAME.split()[0]} do instead?")
            if on_note:
                on_note(note)
            return "", {"player_assertion": "", "correction_note": note,
                        "awaiting_player": True, "rationale": "declined the pending action"}

    # A /dm line (Dec 8): answered out of character, never narrated. If the
    # player asked to go on ("I feel lost", "what happens next?"), the story
    # then moves on by itself in a normal turn.
    move_on = False
    if is_meta:
        ans = agents.answer_ooc(world, player_input)
        if ans["needs_lore"]:
            try:
                lore = agents.worldbuild(world, player_input)
                world.add_fact(lore)
                ans = {**agents.answer_ooc(world, player_input, new_lore=lore), "needs_lore": False}
            except Exception:  # noqa: BLE001 -- answer with what is known
                pass
        if ans.get("time_is") and not ans["move_on"] and ans["time_is"] != world.clock["part"]:
            # the player was right that the hour makes no sense: the clock is put right
            world.clock["part"] = ans["time_is"]
            world.log(f"Time passed: it is now {world.clock['part']}.", [n.name for n in world.present_npcs()])
        mark("verdict")
        if on_meta_answer:
            on_meta_answer(ans["answer"])
        elif stream_cb:
            stream_cb(ans["answer"] + "\n\n")
        world.add_turn(player_input, ans["answer"], ooc=True)
        if not ans["move_on"]:
            mark("done")
            return ans["answer"], {"player_assertion": "", "turn_type": "info_request", "ooc_answer": ans["answer"],
                                   "rationale": "/dm: answered out of character"}
        player_input, is_meta, move_on = MOVE_ON_INPUT, False, True
        u = understanding.nothing(world, player_input)
    else:
        player_input = u.play(world, played_pending or None)

    # A name the character hasn't heard (the user, Dec 27). One nobody ever gave,
    # not even the narration, can't be used; someone called by it to their face
    # wonders how it is known; one the player read in the narration may be used
    # to say who is meant.
    called_by_name = None
    if not move_on:
        for node, form, level, called in knowledge.names_used(world, player_input):
            if called:
                called_by_name = (node, form)
            elif not level:
                me_name = agents.PLAYER_NAME.split()[0]
                note = agents.say(f'{me_name} hasn\'t heard the name "{form}" yet. Describe who you mean, or ask someone '
                                  f"for the name. What does {me_name} do?")
                if on_note:
                    on_note(note)
                return "", {"player_assertion": "", "correction_note": note, "awaiting_player": True,
                            "rationale": "a name the character hasn't heard"}

    # The party (Day 4): companions the player leaves behind stop following
    # BEFORE any move this turn. Heading to a known place by name to talk to
    # someone who is there moves Kael first, so that NPC's agent answers.
    # Both are undone if the turn ends in a refusal question.
    start_location = world.location
    were_here = {n.name for n in world.present_npcs()}
    left_behind = [] if move_on else u.leavers(world)
    for name in left_behind:
        world.leave_party(name)
    party_before = {n.name for n in world.party()}
    early_place = "" if move_on else u.arrival(world)
    if early_place:
        world.move_to(early_place)

    # Decide who the player is talking to BEFORE anything else reads
    # world.active_npc (fast-path check, Referee's TALKING WITH line, NPC
    # agent). Only NPCs present in the scene can be picked.
    addressee = None if move_on else u.addressee(world)
    found_npc = None
    if addressee:
        world.active_npc = addressee
        if not world.npcs[addressee].location:
            # Called out on arrival and found here (see resolve_addressee).
            world.npcs[addressee].location = world.location
            found_npc = addressee

    # Did the player invent something about the world? Asked first, on every
    # turn (judge.py). An action the player just confirmed was already judged.
    ruling = None
    if not move_on:
        ruling = {"claim": None} if played_pending else u.ruling(world)
        mark("judged")

    # Ordinary background the player gave their character ("I'm from
    # Plainsland, a quiet town") is true from now on (invention.py).
    if u.invented and not (ruling and ruling["claim"]):
        invention.commit(world, u.invented, player_input)

    # How far this turn moves the clock is decided here, by code, before anything
    # is narrated (timeflow.py). A long skip is the DM's to confirm first.
    step = None if move_on else u.passing()
    if step and step["days"] >= timeflow.ASK_FROM_DAYS and not played_pending and not (ruling and ruling["claim"]):
        world.pending_action = player_input
        if early_place:
            world.move_to(start_location)
        for name in left_behind:
            world.join_party(name, by="player")
        note = agents.say(timeflow.question(step["days"]))
        if on_note:
            on_note(note)
        return "", {"player_assertion": "", "correction_note": note, "pending_action": player_input, "awaiting_player": True,
                    "time_step": step, "rationale": "asked before skipping days"}

    # EXPERIMENTAL -- see CLAUDE.md "Verdict-skip experiment". Skips the
    # Referee/Router call entirely for turns the heuristic judges simple.
    # NPC-addressing is decided separately/deterministically either way, so
    # mundane dialogue still gets a real NPC reply even on the fast path.
    # A "/dm ..." turn always forces the full call -- it needs known_to_dm
    # (is this fact already established?), which only the real Referee/
    # Router can judge; the heuristic has no basis for that distinction.
    if move_on:
        verdict = {"turn_type": "action", "known_to_dm": True, "addresses_npc": False, "scene_shift": True,
                   "player_assertion": "", "outcome": "success", "twist": "",
                   "rationale": "/dm: the player asked the story to move on"}
        mark("verdict")
        judged(verdict)
    elif not (ruling and ruling["claim"]) and u.simple(world):
        addresses_npc_fast = u.to_active(world)
        verdict = {
            "turn_type": "dialogue" if addresses_npc_fast else "action",
            "known_to_dm": True,
            "addresses_npc": addresses_npc_fast,
            "scene_shift": u.shift(world),
            "player_assertion": "",
            "outcome": "success", "twist": "",
            "rationale": "heuristic: skipped verdict call, judged simple",
        }
        mark("verdict")
        judged(verdict)
        if verbose:
            print(f"\n[router+referee] SKIPPED (heuristic: simple) {verdict}\n")
    elif ruling and ruling["claim"] and ASK_AFTER_REFUSED_CLAIM and not u.refused_in_story(
            world, {"player_assertion": ruling["claim"]["assertion"]}, u.own_action(ruling["claim"]["assertion"])):
        # The player is only asked about it: no Referee's ruling is used, so none
        # is waited for (~1.5 s).
        verdict = agents.apply_ruling({"turn_type": "action", "known_to_dm": True, "addresses_npc": False,
                                       "outcome": "failure", "twist": "", "rationale": "refused: the player is asked"}, ruling)
        mark("verdict")
        judged(verdict)
    else:
        verdict = agents.judge_action(world, player_input)
        verdict = (agents.apply_ruling(verdict, ruling) if ruling
                   else u.without_ruling(world, verdict))
        mark("verdict")
        judged(verdict)
        if verbose:
            tag = " (forced: /dm)" if is_meta else ""
            print(f"\n[router+referee]{tag} {verdict}\n")

    # The story moves on by itself (playtest Dec 8): "ok, then what now?"
    # hands it to the DM; "I'll sleep now" is carried through this turn.
    if not verdict.get("player_assertion") and not is_meta:
        if move_on or u.asks_to_move_on:
            verdict.update(move_on=True, scene_shift=True, turn_type="action", addresses_npc=False)
        elif u.goes_on or step:
            # waiting until dawn is no reason to end up somewhere else
            verdict.update(follow_through=True, scene_shift=True, stays=bool(step) and not u.leaves)
        # The DM reads when a scene is over without being asked (the user,
        # Dec 8): the Referee's scene_over, or the player's own goodbye.
        elif u.scene_over(verdict):
            verdict.update(scene_over=True, scene_shift=True)
        # ...and when the story has gone quiet for too long.
        elif world.quiet_turns >= agents.QUIET_LIMIT and verdict.get("turn_type") != "dialogue":
            verdict["stalled"] = True

    # Refused claim: say what is not so, then play the rest of the line as if
    # the player had written only that. The claim never reaches the story, the
    # history or any NPC's thread, and no answer of the player's can bring it back.
    # Exception: a claim about how a present NPC reacts is refused in the
    # story instead (the NPC pushes back), see agents.refusal_stays_in_world.
    action = u.own_action(verdict["player_assertion"]) if verdict.get("player_assertion") else ""
    action = invention.without(action, verdict, world)  # a "yes" must not bring the refused part back
    if (ASK_AFTER_REFUSED_CLAIM and verdict.get("player_assertion") and not is_meta
            and not u.refused_in_story(world, verdict, action)):
        if early_place:
            world.move_to(start_location)
        for name in left_behind:
            world.join_party(name, by="player")
        note = agents.say(agents.refusal_question(verdict, action))
        if on_note:
            on_note(note)
        refused = {k: verdict.get(k, "") for k in ("player_assertion", "not_true")} | {"correction_note": note}
        if not action:
            verdict.update(refused, awaiting_player=True)
            return "", verdict
        text, verdict = run_turn(world, action, stream_cb=stream_cb, verbose=verbose, on_timing=on_timing, on_thinking=on_thinking,
                                 on_npc_line=on_npc_line, on_npc_sentence=on_npc_sentence, on_verdict=on_verdict,
                                 _rest_of=player_input)
        return text, {**verdict, **refused}

    if is_meta and verdict.get("player_assertion"):
        # A /dm question is out of character: it asserts nothing about the
        # world. "/dm what is Money and prices, as far as my character could
        # know?" got a correction note and no answer (sci-fi playtest, Nov 30).
        verdict["rationale"] = (str(verdict.get("rationale", "")) +
                                f" | cleared: /dm question ({verdict['player_assertion']!r})")
        verdict["player_assertion"], verdict["not_true"] = "", ""
    note = agents.say(agents.correction_note(verdict))
    if note:
        verdict["correction_note"] = note
        if on_note:
            on_note(note)

    needs_worldbuild = (
        verdict.get("turn_type") == "info_request"
        and not verdict.get("known_to_dm", True)
    )
    active_npc = world.npcs.get(world.active_npc)
    if called_by_name and active_npc and active_npc.id == called_by_name[0]:
        verdict["called_by_name"] = called_by_name[1]
        verdict["addresses_npc"] = True
    needs_npc = bool(
        verdict.get("addresses_npc") and active_npc and active_npc.important
        and world.is_present(active_npc)
    )

    if (needs_worldbuild or needs_npc) and on_thinking:
        on_thinking()

    npc_line = None
    new_lore = None

    if needs_worldbuild or needs_npc:
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            futures = {}
            if needs_worldbuild:
                futures["worldbuild"] = pool.submit(agents.worldbuild, world, player_input)
            if needs_npc:
                # On a refused-claim turn the NPC, like the DM, only hears
                # the character's own attempt, not the invented part.
                npc_input = player_input
                if verdict.get("player_assertion"):
                    npc_input = action or "(Kael says and does nothing you can perceive.)"
                def npc_sentence(text, _name=active_npc.name):
                    mark("npc_first_sentence")  # on_timing keeps the first only
                    if on_npc_sentence:
                        on_npc_sentence(_name, text)
                futures["npc"] = pool.submit(
                    agents.npc_reply, active_npc, world, agents.npc_view_of_turn(npc_input, verdict),
                    on_sentence=npc_sentence, assertion=verdict.get("player_assertion") or "")

            if "worldbuild" in futures:
                new_lore = futures["worldbuild"].result()
                world.add_fact(new_lore)
                mark("worldbuild")
                if verbose:
                    print(f"[worldbuilder] {new_lore}\n")
            if "npc" in futures:
                # Shown to the player verbatim now, so drop the markdown
                # emphasis the model adds despite being told not to.
                npc_line = futures["npc"].result().replace("*", "").strip()
                if verdict.get("player_assertion"):
                    npc_line = agents.drop_claim_sentences(npc_line, verdict["player_assertion"]) or None
                mark("npc_reply")
                if npc_line and verdict.get("called_by_name"):
                    knowledge.heard(world, active_npc.id, verdict["called_by_name"])  # they answered to it
                if npc_line:
                    verdict["npc_name"], verdict["npc_line"] = active_npc.name, npc_line
                    if on_npc_line:
                        on_npc_line(active_npc.name, npc_line)
                    elif verbose:
                        print(f"[{active_npc.name}] {npc_line}\n")

    if verdict.get("player_assertion"):
        step = None
    verdict["time_step"] = step
    first_token_marked = False

    def wrapped_stream_cb(piece):
        nonlocal first_token_marked
        if not first_token_marked:
            first_token_marked = True
            mark("first_token")
        if stream_cb:
            stream_cb(piece)

    # Force streaming whenever timing is requested, even with no visible
    # stream_cb, since first-token time can only be measured via the stream.
    dm_text = agents.narrate(
        world, player_input, verdict, npc_line=npc_line, new_lore=new_lore,
        stream_cb=wrapped_stream_cb if (stream_cb or on_timing) else None,
        npc_name=active_npc.name if npc_line else None,
        own_action=action if verdict.get("player_assertion") else None,
    )
    mark("done")

    # Scene bookkeeping, after the narration so it never delays the first
    # token. Gated on cheap signals (movement words, scene_shift, a name the
    # world doesn't know yet) so most ordinary turns skip the call.
    verdict["scene_update"] = None
    if agents.scene_may_have_changed(u, verdict, npc_line, dm_text, world):
        update = agents.track_scene(
            world, player_input, dm_text, npc_line=npc_line,
            npc_name=active_npc.name if npc_line else None,
        )
        if update:
            verdict["scene_update"] = agents.apply_scene_update(
                world, update,
                exclude_from=player_input if verdict.get("player_assertion") else "",
                source_text=f"{npc_line or ''}\n{dm_text}",
                # Not on a refused-claim turn (Day 4 play session: "I follow
                # her out" with "Silas leads you out" refused; the narration
                # kept everyone inside, but the tracker moved Kael and Silas).
                # Nor when the player named a known destination (early_place):
                # the narration often only gets as far as the first step ("you
                # step out into the main street") and the tracker moved Kael
                # back there, away from the market square he walked to.
                allow_move=(u.may_move(verdict)
                            and not verdict.get("player_assertion") and not early_place and not verdict.get("stays")),
            )
            if verbose:
                print(f"\n[scene tracker] {update} -> {verdict['scene_update']}")
        mark("tracked")
    if world.location != start_location:
        # Companions already followed (world.move_to moves the party). NPCs
        # the player says they go with now join it.
        came = [n.name for n in world.party() if n.name not in left_behind]
        came += [n for n in u.brings(world, start_location, were_here)
                 if n not in came]
        found = world.npcs.get(found_npc)
        if found and found.location == start_location:
            found.location = world.location  # found at the place Kael arrived at
            came.append(found_npc)
        verdict["scene_update"] = verdict["scene_update"] or {"moved_to": world.location, "added": []}
        verdict["scene_update"]["came_along"] = came
    verdict["invented"] = u.invented
    verdict["party"] = [n.name for n in world.party()]
    verdict["task"] = u.task  # something to do rather than to say: suggestions.py, the mix's success sting
    # Pacing (Dec 8): a turn where nothing new happened adds to the quiet
    # count; a move, a new character, a twist, new lore or a scene cut resets
    # it; a conversation turn leaves it alone.
    upd = verdict.get("scene_update") or {}
    if (upd.get("moved_to") or upd.get("added") or verdict.get("twist") or new_lore
            or any(verdict.get(k) for k in ("move_on", "follow_through", "scene_over", "stalled"))):
        world.quiet_turns = 0
    elif not npc_line and verdict.get("turn_type") != "dialogue":
        world.quiet_turns += 1
    verdict["quiet_turns"] = world.quiet_turns
    if left_behind:
        verdict["left_behind"] = left_behind
    # The flagged claim only protects THIS turn's narration. The raw player
    # text then sits in RECENT HISTORY, where later turns read it as plain
    # story ("three armed men storm in" -> a later recap narrated "three
    # defeated men slumped against the wall"; found by the eval harness). So
    # record it with an explicit note that it did not happen.
    history_text = player_input
    if verdict.get("player_assertion"):
        history_text += (
            f' [NOT TRUE: the player claimed "{verdict["player_assertion"]}", '
            "which did NOT happen in the story]"
        )
    # Keep the NPC's actual words in the story history too: later turns (and
    # the DM's recaps) need to know what was said, not only the reactions.
    history_dm = f"{active_npc.name}: {npc_line}\n{dm_text}" if npc_line else dm_text
    # Who witnessed this turn: everyone with Kael at the start (they saw him
    # leave) or at the end (they saw him arrive). NPC agents only hear the
    # events they witnessed.
    witnesses = were_here | {n.name for n in world.present_npcs()}
    # The timeline log (Day 4): built from what the code knows, not the prose.
    # /dm questions are out of character and not logged; on a refused-claim
    # turn only Kael's own action (claim stripped) is logged.
    if not is_meta:
        agents.log_turn(
            world, action=action if verdict.get("player_assertion") else player_input,
            npc_name=active_npc.name if npc_line else "", npc_line=npc_line or "",
            start_location=start_location, were_here=were_here, left_behind=left_behind,
            party_before=party_before, scene_update=verdict.get("scene_update"), narration=dm_text,
            arrived_first=bool(early_place),
            # only a story handed to the DM ("what now?") lets the narration set the time
            passed=(u.time(player_input, dm_text, verdict.get("scene_update")) if verdict.get("move_on") else
                    (step["part"], step["next_day"], step["days"]) if step else None),
        )
    world.add_turn(history_text, history_dm, witnesses=sorted(witnesses), ooc=is_meta)
    # Day 5: the log is the only campaign document written during play.
    if getattr(world, "campaign", "") and world.session:
        try:
            import campaign
            campaign.load(world.campaign, world.session).index_log(world, world.session)
        except Exception as e:  # noqa: BLE001
            if verbose:
                print(f"[log not indexed: {e}]")
    if played_pending:
        verdict["played_pending"] = played_pending
    return dm_text, verdict
