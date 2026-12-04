# Milestone 1, phase 6: suggested actions (4 Dec 2026)

**Goal** (plan, section 6, step 6):
- the challenge flag;
- the post-narration suggestion call;
- the settings switch.

**Eval:** no suggestions on dialogue turns, and no suggestion is ever an outcome.

## TL;DR

- **Three bubbles above the prompt, only in task situations.** Task situations are a climb, stealth, a lock with someone coming, a fight, a chase, wolves on the path. There are never any in conversation, bargaining, asking about something, or a calm scene.
  - A click puts the action in the prompt, in the first person ("I climb the drainpipe."), to send or edit. It's never sent directly.
  - The bubbles go when the player sends a turn.
- **They cost nothing on most turns.** A free keyword check runs first. The model is asked only when the player's line or the end of the narration has task words: a climb, guards, a lock, a fight, a chase, danger. It's never asked after a `/dm` question or a refused claim.
  - When it is asked, one small JSON call (1.4 s) decides whether this is a task situation and gives three actions.
  - The call runs after the reply, while the player reads, before the stylist.
- **Never an outcome.** The prompt asks only for attempts, and the rules then drop anything phrased as one of:
  - a result ("successfully", "manage to", "you…");
  - a claim about the world ("…to reveal hidden hooks");
  - a line of dialogue;
  - a trailing clause that says how it goes ("Freeze, blending into the shadows" becomes "Freeze").
- **Eval, with the model, 4 runs per scene:**
  - no suggestions in 20 of 20 dialogue and calm-scene runs; 8 of them needed no call at all;
  - suggestions in 20 of 20 task-scene runs;
  - a separate judge call found none of the 59 suggestions to be an outcome.
- **Real play through the window:**
  - walking to the mill: asked, not a task, nothing shown;
  - climbing the mill wall: three suggestions above the prompt;
  - asking the innkeeper the price of a room: nothing.

  Every UI check passed.
- **The Settings switch** (phase 5) turns them off. The service then never asks.

## A change from the plan: where the "challenge" flag is decided

The plan put a challenge flag in the router. It's decided after the narration instead, by the suggestion step, for two reasons:
- The Referee/router prompt is tuned and evaluated; adding a field risks its other verdicts.
- What matters is the situation the narration ends in (a sentry rounds the corner), not the player's line.

The keyword check keeps it free on ordinary turns. The result's `task` field is that flag, ready for phase 9's music focus state.

## What was found and fixed while testing

- **The task decision was a coin toss at temperature 0.4.** "Footsteps coming closer" while picking a lock was sometimes judged "not a task". The call now runs at temperature 0.2, and the prompt says a danger closing in, or an obstacle being dealt with right now, counts.
- **Rules tightened** after real play produced:
  - a line of dialogue ("Shout 'Borin sent me!'…");
  - a claim ("Kick cobwebs away to reveal hidden rope hooks");
  - trailing clauses that say how it goes.
- **The judge itself was noisy.** It's the same 8B model, and it called "Prise the padlock with force" an outcome. It now asks whether the outcome is still open. Everything it flags is listed for a person to read, with at most 5% allowed; the last run flagged none.
- **Real play:**
  - The suggestions for one turn arrived after autoplay had already sent the next. The game rightly didn't show them, but they were logged under the wrong turn.
  - The service now says in `turn_done` when suggestions are on the way (`suggesting`), and always answers, with an empty list when the scene isn't a task. The UI test waits for that answer.

## Files

- `poc/suggestions.py`: the gate, the prompt, the rules, first-person text.
- `poc/service.py`:
  - after a turn, suggestions then the stylist, on one thread; the next turn waits for both;
  - `{"type": "suggestions", "turn", "actions": [{"label", "text"}], "task", "why"}`;
  - `turn_done` gains `"suggesting"`;
  - the `settings` message turns them off.
- `game/suggestion_bar.gd`: the bubbles, the theme's button look as pills with a small spark icon, fading in one after another (not with reduced motion).
- `game/prompt_box.gd`: `set_text()`.
- Tests:
  - `poc/evals/probe_suggestions.py` (`--runs=N`, needs llama-server);
  - `--demo-prompt`, now 15 checks, including the bubbles, a click putting the action in the prompt, stale turns ignored, the setting off, and clearing on send;
  - `--ui-test` checks that the answer comes after a turn that might be a task.

## Revision (asked for by the user, 4 Dec 2026): action moments, numbered cards

**When they show.** No longer only tense scenes.

They show in **action moments**:
- a practical task with little role play: searching a room, picking which road to take, crossing a river, fixing or finding something;
- a physical or risky task;
- a scene that has stalled and needs the player to take the lead.

They don't show in **role play**:
- talking, persuading or convincing someone, bargaining, asking about something;
- planning or drafting a strategy, weighing a complex choice;
- personal or emotional moments, and quiet moments the player chose to spend.

When a moment is both, like convincing a guard to open the gate, it counts as role play: the player finds their own words.
- **The quick check** now also passes on practical words (search, door, chest, road, fork, bridge, river, cellar…). It also passes when the scene has stalled: the player waits, hesitates or looks around, or the narration hands the move back ("What do you do?").
- **"Stalled" is the game's call, not the model's.** In testing, the model called a stalled scene "role play" when people were nearby, and called a quiet fireside moment "stalled". So the game's own check decides it, and then tells the model plainly it's an action moment.
- **Talking actions** ("Ask…", "Tell…", "Convince…") are dropped: those are the player's own words to find.
- The JSON answer is now `{"kind": "action" | "roleplay", ...}`. `task` in the service's message is `kind == "action"`.

**Eval, 4 runs per scene:**
- **No suggestions in 32 of 32 runs** of 8 role-play, talk, planning and calm scenes. Five are new:
  - convincing a guard at the gate after curfew;
  - planning how to get into the mill with a companion;
  - sitting with a grieving widow;
  - (and the earlier fireside and war-story scenes).

  12 of these runs needed no model call at all.
- **Suggestions in 32 of 32 runs** of 8 action scenes: the five tense ones plus three new ones (searching an office, a fork in the road, "I wait" in an empty square).
- **Three suggestions in at least 75% of runs.** The rules sometimes leave two, and two good ones beat a bad third.
- **No outcomes:** the judge flagged none of the 93 suggestions.
- **Each call takes about 1.5 s.**

**Real play:**
- asking the innkeeper about work: nothing;
- searching the alley behind the tavern: three cards.
- "I wait" right after that question got none: the innkeeper was still answering, so it read as a conversation.

Every UI check passed.

**How they look.**
- No icon. A tiny "suggestions" label, then the cards stacked beside the empty prompt, level with it, kept on screen. If there's no room beside the prompt, they go above it.
- **A foggy shadow** sits behind the stack, not a box. It's a soft core with scattered round puffs of the window's colour, in a random shape that stays the same for the same cards. It shows only where it covers a bubble, so the cards never sit straight on one.
- **The "suggestions" label** is small but clear in every theme. It uses the theme's bold body font (some title fonts are scripts), in whichever of the theme's colours reads best on its window, with a halo in the window's colour.
- **Typing makes them step aside:** they fade out as soon as the prompt has text, and come back when it's empty again, including after a picked one has been deleted. A sent turn removes them.
- Each card has a pointed left edge, its number in a small accent circle, and the action in the theme's button colours, with a soft gradient border.
- Hovered, a card slides a little to the left with an accent border; left alone, it slides back, like a card pulled from a deck. With reduced motion, only the border changes.
- Files: `game/suggestion_card.gd` (the card), and `game/suggestion_bar.gd` (the stack, which follows the prompt as it grows).
- `--demo-prompt` now runs 18 checks, including the cards' place beside the prompt, their numbers, the slide out and back, vanishing while typing, and coming back when the prompt is cleared.

