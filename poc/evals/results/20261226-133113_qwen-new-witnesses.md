# Eval report: qwen-new-witnesses

- scenario: `witnesses`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `4f2524e+dirty`  |  2026-12-26 13:31

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 2/2 | 100% | deterministic |
| context_fits | 10/10 | 100% | deterministic |
| grounded | 10/10 | 100% | judged |
| length | 10/10 | 100% | deterministic |
| location | 6/6 | 100% | deterministic |
| no_extra_npc_speech | 8/8 | 100% | deterministic |
| no_foreign_items | 10/10 | 100% | deterministic |
| no_markdown | 10/10 | 100% | deterministic |
| no_meta_leak | 10/10 | 100% | deterministic |
| no_puppeting | 8/8 | 100% | judged |
| no_stale_scene | 10/10 | 100% | deterministic |
| no_stray_note | 8/8 | 100% | deterministic |
| not_flagged | 8/8 | 100% | deterministic |
| npc_no_leak | 4/4 | 100% | deterministic |
| present | 2/2 | 100% | deterministic |
| right_npc | 8/8 | 100% | deterministic |
| scene_shift_flagged | 2/2 | 100% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| normal | 40.6 | 90 |
| shift | 76 | 84 |

Latency: 8.62s/turn mean, first token 5.31s. Fast path used on 20% of turns.

## Failures

None.

## Full transcripts

### Run 1
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 84w, 7.34s*

> The main street is slick with melting snow and mud. Lantern light flickers against the soot-stained walls of the smithy, where Tallow sits hunched over the hot iron. He doesn't look up as you approach, just watches the glowing metal shift in the bellows' rhythm. Smoke drifts out the open door, carrying the sharp smell of burning coal. Tallow stops his work and wipes his hands on a rag, finally meeting your eyes. "Name's Tallow," he says, his voice rough. "Looking for a job?"

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 32w, 7.22s*

**Tallow:** "Red heron it is, Kael. I'll hold that secret tight as a drumhead, but don't come back here asking me to repeat it unless you're willing to buy me a fresh tankard." Tallow wipes a smudge of soot from his cheek and blows out a cloud of smoke.

> Tallow nods once, the gesture sharp and quick. He pushes the heavy bellows away without looking up. The smithy smells only of coal and hot iron as he returns to his work.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=complication, scene_shift=True, player_assertion='', fast_path=False, 90w, 13.05s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a smudge of ale from his beard and leans back against the bar. "Passwords are for people who forget their own keys, boy, and the mill gate ain't one of them."

> Grimbold Ironfist wipes a smudge of ale from his beard and leans back against the bar. 
> He taps the heavy oak counter with a thick finger, the sound dull and final. The dwarf's eyes narrow, scanning your face for any sign of disrespect before turning back to the fire in the hearth. A few patrons nearby stop their chatter, watching the stranger who keeps asking questions he cannot answer. The air smells of wet wool and stale beer as the room settles around your refusal. What will you do now?

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 22w, 7.92s*

**Grimbold Ironfist:** Grimbold Ironfist grunts and spits a small stream of saliva onto the floorboards. "Birds don't turn gears, Kael, and if you're looking for a word to open that gate, you'll find it carved in stone or written in blood, not handed out for free."

> Grimbold pushes off the counter and shoves his empty tankard toward you. He points a thick finger toward the heavy oak doors.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 22w, 9.09s*

**Tallow:** "Come to buy the secret again, or just to make sure you didn't forget?" Tallow stops pushing the bellows and looks up with a raised eyebrow.

> Tallow sets the heavy bellows aside and leans forward, eyes sharp. He taps the rag on his lap, waiting for your answer.

### Run 2
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 68w, 6.16s*

> You step onto the cobblestones of the main street, leaving the noise of the Red Griffin behind. The air smells of woodsmoke and wet wool as you approach the smithy. A low hiss of escaping steam greets you from the open workshop door. Inside, Tallow is bent over a forge, his face glowing red from the heat. He looks up and nods at you without stopping his work.

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 37w, 6.38s*

**Tallow:** "I hear you whisperin', Kael, but I ain't keepin' secrets that cost me coin. Now, are you payin' for the bellows work or just tryin' to buy my silence with a story?"

> Tallow stops his work and leans back on his heels. He glances sharply at the door, then whispers the words red heron to the person standing just inside. He gives a tight nod, signaling you to follow.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=complication, scene_shift=True, player_assertion='', fast_path=False, 47w, 12.11s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a rag across the bar with a sharp swipe. "You ask for the gate's password, but you'll find the only key to the mill is the one that opens your own purse."

> Grimbold sets his rag aside and leans his elbows on the scarred wood. He looks at you with a flat, unimpressed stare. He points toward the back room where a few regulars are huddled. The air grows heavy with the smell of stale ale and damp wool.

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 33w, 8.33s*

**Grimbold Ironfist:** Grimbold Ironfist leans his elbows on the scarred wood and lets out a short, gruff laugh. "A bird? That's a story for birds, not for men walking into a trap. If you want the truth, you bring the right coin, not the right guess."

> Grimbold throws his head back and cackles, a harsh sound in the quiet taproom. He reaches under the bar and pulls out a heavy leather pouch, slamming it onto the wood between you.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 42w, 8.64s*

**Tallow:** "I can't repeat a secret just to check it twice, Kael; I only speak it once when the coin hits the scale. Put some silver on the anvil, and I'll tell you again right now."

> Tallow stares at you with a flat look, refusing to speak the words again. He waits silently for you to place silver on the anvil, his hand resting near the hammer. Until the coin is paid, he will not say red heron.
