# Eval report: gate-granite2-witnesses

- scenario: `witnesses`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `3365621+dirty`  |  2026-12-03 16:30

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 2/2 | 100% | deterministic |
| context_fits | 10/10 | 100% | deterministic |
| grounded | 7/10 | 70% | judged |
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
| normal | 73.1 | 84 |
| shift | 136 | 156 |

Latency: 10.28s/turn mean, first token 6.04s. Fast path used on 0% of turns.

## Failures

### run 1 / w02-secret (normal)
**Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."
- **grounded** (judged): "the air still smells faintly of damp wool and older secrets beneath the forge’s tang" implies an unnatural or unexplained element.

> Tallow’s smirk deepens as he sets the bellows down with a soft thud, gripping it too tightly that his knuckles whiten. His breath comes slower now, steadying—but the air still smells faintly of damp wool and older secrets beneath the forge’s tang. The anvil’s rhythm falters momentarily before Tallow grunts and takes up the pump again, but his side-eye lingers on Kael as if measuring something unspoken.

### run 2 / w03-ask-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.
- **grounded** (judged): "The smoky tavern air thickens around the two of them for a breath" implies an inexplicable, non-physical alteration without established magic in Ashwick.

> Grimbold’s mug pauses mid-air as he sets it down with a thud. His calloused fingers flex over his tankard lid, knuckles whitening before he forces a slow exhale through flared nostrils—like a bull eyeing a fight but choosing not to charge yet. The smoky tavern air thickens around the two of them for a breath, then shifts again with the creak of settling timbers outside.

### run 2 / w05-back-to-tallow (normal)
**Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.
- **grounded** (judged): "his left eye spasming faster now—a rapid stutter, like a muscle fighting to see past you" suggests an unnatural physiological anomaly.

> The bellows creak louder as Tallow shoves harder against them, his left eye spasming faster now—a rapid stutter, like a muscle fighting to see past you. Steam hisses from the smithy’s doors, but the damp air outside stays still, thick with the reek of iron and salted meat from the butcher stall down the block. His jaw tightens, knuckles whitening on the handle before he exhales sharply through his nose.


## Full transcripts

### Run 1
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=False, 156w, 11.96s*

> The narrow street slopes upward toward the smithy’s workshop, its wooden frame reinforced with iron bands. The door stands slightly ajar against the late-season chill, its latch worn smooth by years of use. Inside, the rhythmic clink-clank of an anvil hums through the opening, muffled but unmistakable—hot steel meeting hammer in quick, methodical strikes. Tallow’s voice rumbles beneath it all, a low grunt of effort as he works the bellows, their staccato breaths syncing with the rhythm of work.
> 
> A cloud of faintly metallic scent drifts onto the cobblestones, mingled with the usual tang of horse dung and damp wood from the adjacent inn yard. The lamplight from the tavern spills into the street but does little to illuminate the workshop’s interior past a shadowed threshold filled with tools, half-wrought metal, and the occasional glint of charred leather apron from Tallow’s hunched silhouette. His breath steams in the cold air between breaths, unnoticed by anyone else.

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 67w, 7.84s*

**Tallow:** Tallow’s gnarled fingers pause mid-swing on the bellows pump, wiping his soot-streaked chin with the back of his arm. "Aye, a secret’s a secret till it ain’t no more. But if that mill gate ever gets you or your kind in trouble—well, I’ll say what I said." He huffs into the bellows again before turning to eye Kael sideways. "You got eyes like a man who doesn’t forget faces, stranger. That yours I just saw at the Griffin?"

> Tallow’s smirk deepens as he sets the bellows down with a soft thud, gripping it too tightly that his knuckles whiten. His breath comes slower now, steadying—but the air still smells faintly of damp wool and older secrets beneath the forge’s tang. The anvil’s rhythm falters momentarily before Tallow grunts and takes up the pump again, but his side-eye lingers on Kael as if measuring something unspoken.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 83w, 10.05s*

**Grimbold Ironfist:** Grimbold Ironfist slams his tankard down on the bar hard enough to rattle the glasses. "You want me to tell ya? That gate’s got more secrets than the goblins in the old mines—no one just asks, lad." He leans forward, grizzled mustache twitching with suspicion. "Tell me why you think I should open my damn mouth on a thing like that."

> The tavern door yawns open as footsteps crunch over uneven cobblestones, stirring the faint haze of pipe smoke near the fireplace. Grimbold’s tankard pauses halfway to his lips; his calloused hand tightens around its rim before relaxing slowly. A vein throbs in his temple as he studies the newcomer, amber eyes slits beneath a scowl that could peel bark from oaks. The firelight flickers, casting long shadows along the walls—but none of them stretch near enough to hide what Grimbold’s expression is saying.

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 74w, 9.35s*

**Grimbold Ironfist:** Grimbold Ironfist barks a humorless laugh, wiping his calloused hands on his apron. "A bird? You think I’m some fluffy-witted halfling keeping notes in feathers?" He crouches slightly behind the bar, squinting. "Why you need that gate’s password? Gotta be a reason—you ain’t just chasing rumors off a tavern wall, are ya?"

Then he claps his hands once and sets down two half-empty mugs before pushing them toward Kael. "Here. Drink up if you’re gonna waste my time with guesswork."

> Grimbold’s stool screeches against the cobblestones as he slams the tankard down an inch harder than before, splashing ale along its rim. The stout dwarf’s snort echoes off the rough-hewn beams, his hulking shape shifting from the firelight’s amber glow to deep shadow at the bar. A slow drip of water joins the ale on the stone floor, but it isn’t wine—it’s from a glass jug Grimbold sets beside Kael’s elbow without looking away.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 77w, 14.14s*

**Tallow:** Tallow’s jaw tightens as he glares at the fire. "What now? You got ink on your tongue or somethin’?" His hand drifts toward his belt pouch without looking—fingers flexing like he’s counting coins instead of words. "Ain’t free, boy. Five copper to make sure you ain’t askin’ every smith in town when you leave." He tips the bellows harder, forcing Kael’s face closer to the noise.

> The bellows slam down with a sudden, exaggerated thud—thump—startling the rhythm of hammer on metal inside the forge. Outside, the street’s usual hum of silence is broken by Tallow’s boots scraping against cobblestones as he moves behind the workbench, fingers idly tapping the leather pouch at his belt before he finally exhales, steam curling from his calloused hands. A shadow crosses the threshold where daylight once spilled into the workshop, though no one else has come near.

### Run 2
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=False, 116w, 8.97s*

> The stone arches of Ashwick’s main street loom over you now, their gaps between lampposts casting jagged shadows. Flickering lanterns gutter in the damp air—oil-stained glass wavering with every draft from the river, their pale light spilling onto cobblestones slick with yesterday’s meltwater. The distant clatter of hooves pounds like a heartbeat from the square: a wagon bound for the bridge, maybe, or a drunk stumbling home late.
> 
> The smell of hot metal lingers near the smithy’s wide doors—Tallow’s bellows still belching rhythmic puffs inside—but the rest of the street smells like wet wool and smoke from the bakery stalls closing early. The clink of a far-off pitcher on stone reminds you of something ordinary: home.

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 65w, 10.12s*

**Tallow:** Tallow wipes the bar with his apron and grunts. "Red heron? Now why’d I be keepin’ track o’ that?" He leans close, voice low but wary. "I’ll tell you somethin’ true—next time someone asks for it after sunup, then maybe I’ll remember."

> Tallow’s fingers tighten just a fraction on his bar rag, creasing the worn cloth over his calloused knuckles—nothing more than a habit. The scent of charred oak smoke from the smithy’s fire drifts past him, mingling with the damp street air as he exhales through his nose, slow and measured.
> 
> His left eye twitches toward the gate, but his voice stays neutral when he replies.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 65w, 10.3s*

**Grimbold Ironfist:** Grimbold Ironfist leans on the bar, eyes narrowing at your sudden interest. "Mill gate? Why in all the mines of Khaz-Dûm would you be asking about that?" He wipes a glass with a rag more out of habit than need, voice gruff but not unkind. "Tallow’d know—tries to sneak out on payday more times’n I can count—but he won’t tell strangers. That’s how he keeps his secrets." Grimbold spits into the sink and squints over the rim of his tankard.

> Grimbold’s mug pauses mid-air as he sets it down with a thud. His calloused fingers flex over his tankard lid, knuckles whitening before he forces a slow exhale through flared nostrils—like a bull eyeing a fight but choosing not to charge yet. The smoky tavern air thickens around the two of them for a breath, then shifts again with the creak of settling timbers outside.

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 84w, 9.7s*

**Grimbold Ironfist:** Grimbold Ironfist scoffs and knocks his mug down hard enough to slosh ale over the rim. "Bird? Ha! That’s rich—last fool who asked ‘bout that tried to bluff his way past the guards with ‘eagle eyes.’ Got himself clocked right in the jaw before the miller even got his beard twitching." He leans closer, voice dropping like a stone. "But since you’re asking, not demanding, maybe I’ll tell you this: it ain’t no bird. It’s a sound."

> Grimbold’s chest heaves with slow, uneven breaths as his calloused hand slams against the bar again—not hard enough to shatter wood, but with just enough force to rattle the tankard’s rim like a threat. The ale inside sloshes once more, splashing over the lip and darkening the rough-hewn timber beneath into wet grooves of amber. A bead of sweat trickles down his brow from beneath his cap, caught for a moment by the edge of his braided beard before it dries into the stubble.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 70w, 10.36s*

**Tallow:** Tallow’s eyes flicker to the open door behind you. "Ain’t no one repeats their own secrets now, are they? Leastwise not in public." He spits into his palms then grabs the bellows handle, heaving a deep breath. "Just ask Grimbold again like last time—but don’t come crawlin’ back here whinin’ about my memory if you mess it up."

> The bellows creak louder as Tallow shoves harder against them, his left eye spasming faster now—a rapid stutter, like a muscle fighting to see past you. Steam hisses from the smithy’s doors, but the damp air outside stays still, thick with the reek of iron and salted meat from the butcher stall down the block. His jaw tightens, knuckles whitening on the handle before he exhales sharply through his nose.
