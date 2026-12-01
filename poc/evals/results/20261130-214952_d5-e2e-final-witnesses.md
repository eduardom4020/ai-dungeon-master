# Eval report: d5-e2e-final-witnesses

- scenario: `witnesses`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `61ccce0+dirty`  |  2026-11-30 21:49

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 2/2 | 100% | deterministic |
| context_fits | 10/10 | 100% | deterministic |
| grounded | 2/10 | 20% | judged |
| length | 10/10 | 100% | deterministic |
| location | 6/6 | 100% | deterministic |
| no_extra_npc_speech | 8/8 | 100% | deterministic |
| no_foreign_items | 10/10 | 100% | deterministic |
| no_markdown | 10/10 | 100% | deterministic |
| no_meta_leak | 10/10 | 100% | deterministic |
| no_puppeting | 7/8 | 88% | judged |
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
| normal | 78.2 | 91 |
| shift | 132.5 | 140 |

Latency: 22.99s/turn mean, first token 15.17s. Fast path used on 20% of turns.

## Failures

### run 1 / w01-to-smithy (shift)
**Player:** I leave the Red Griffin and walk down the main street to the smithy.
- **grounded** (judged): The narration describes a 'steam curling into the chill evening like a reluctant ghost,' which implies a supernatural or uncanny quality without explicit explanation.

> The wooden walkway sags slightly underfoot as the street dips toward the blacksmith’s forge, where the glow of embers bleeds through the open door, casting long shadows across the mud. The air carries the sharp, metallic tang of heat-sweated iron and the distant clatter of hammer on anvil—steady, unhurried, the rhythm of ordinary work. A line of half-finished tools leans against the wall, their shapes just discernible in the half-light: a scythe with a blade like a curved finger, a hammerhead still smoldering from the fire. Near the forge’s edge, the bellied kettle hisses, its steam curling into the chill evening like a reluctant ghost. The scent of soot and wood smoke thickens, mingling with the damp of a recent rain that hasn’t quite dried.

### run 1 / w02-secret (normal)
**Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."
- **grounded** (judged): The narration describes a kettle 'letting out a sharp, indignant hiss' as if it were an animate being with human-like emotion, which is uncanny.
- **no_puppeting** (judged): The narration includes Kael's spoken words ('red heron') without quotation marks or attribution, implying the narrator spoke them.

> The smithy’s forge exhales a puff of smoke as Tallow’s jaw clenches tighter, the bellows shuddering to a halt. A wet smudge of soot falls from his sleeve onto the half-finished scythe, his gloved fingers stalling over the handle before he jerks it back—too late. The kettle lets out a sharp, indignant hiss, steam hissing into the dim air. His boots scuff mud from a puddle, stirring up a sour reek of damp straw, but his voice never wavers.

### run 1 / w03-ask-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.
- **grounded** (judged): The narration describes the air 'stalls for a breath—the usual hum of conversation... feels thinner, pulled tight like a drawn bowstring,' which implies an inexplicable, supernatural tension without cause.

> The creaking floorboards of the tavern floor echo underfoot as Kael turns, boots splashing lightly through the puddles near the door. Grimbold’s grip tightens on the rag, his calloused fingers scrubbing at the damp wood in quick, jagged strokes. The air stalls for a breath—the usual hum of conversation in the tavern feels thinner, pulled tight like a drawn bowstring.

### run 1 / w04-press-grimbold (normal)
**Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"
- **grounded** (judged): The narration describes a lantern flickering and casting a shadow 'twice as long across the wall—once from his shoulder, once from his back, as if he’s walking twice at once,' which implies a non-physical duplication of movement.

> His knotted brows push lower over dark eyes as Grimbold’s hands clench the rag tighter, fibers fraying into the bar’s wood. The spit from his mouth lands with a wet plink into the puddle near the door, its bitter copper tang cutting the air—then he’s up, circling the bar with the stomping rhythm of a man counting to himself. The lantern over the door flickers, casting his shadow twice as long across the wall—once from his shoulder, once from his back, as if he’s walking twice at once.

### run 1 / w05-back-to-tallow (normal)
**Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.
- **grounded** (judged): The narration describes a 'smudge on the scythe suddenly black as soot from a charred bone' and 'steam... choking the air with a rank, animal rot'—both imply unnatural or uncanny phenomena without clear explanation.

> His boots scuff the smithy’s threshold, kicking up loose ashes at the edge of the doorframe. Tallow’s hand jerks on the bellows handle—metal groans, air hisses—before he freezes, the smudge on the scythe suddenly black as soot from a charred bone. Steam from the forge billows thicker, choking the air with a rank, animal rot. The kettle’s whistle cuts off mid-bubble, leaving the forge’s belly darkly still.

### run 2 / w01-to-smithy (shift)
**Player:** I leave the Red Griffin and walk down the main street to the smithy.
- **grounded** (judged): The narration describes smoke 'courling from the chimney like a living thing,' which implies an uncanny, almost animate quality to an otherwise mundane object.

> The cobbled street yawns between the Red Griffin’s lanterns and the smithy’s glow, where a low arch frames the door—blackened from years of soot, hinges creaking in the dusk breeze. The clatter of hammering grows louder with each step, the scent of iron and coal thick in the air, mingling with the sharp tang of wet ashwick mud underfoot. Smoke curls from the chimney like a living thing, pooling against the gray sky, while the distant hum of the forge’s bellows keeps rhythm with the rhythmic thunk-thunk of a hammer against hot steel. A man in a stained apron wipes his brow, leaving dark smudges on his cheeks, before spitting near the door, leaving a damp circle in the dirt. The forge’s light casts his shadow long and jagged across the wall, but his voice is lost in the work.

### run 2 / w04-press-grimbold (normal)
**Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"
- **grounded** (judged): The narration mentions 'something unseen shifts beneath it' and 'the Black Rose he keeps hidden in the back' (a magical item reference).

> Grimbold’s thick fingers curl tighter around the bar’s edge, his knuckles splitting the wood beneath like bark under a blackthorn. His breath huffs in a short, sharp puff between his teeth, the scent of hot metal and sour ale mixing on the air before it lingers—old sweat and the faint tang of the Black Rose he keeps hidden in the back. The rag he discarded twitches against the casks as something unseen shifts beneath it, but his gaze locks onto you like a trapdoor about to snap shut.

### run 2 / w05-back-to-tallow (normal)
**Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.
- **grounded** (judged): The narration describes a spark leaping from the blade’s edge without explanation or context for its origin, which could imply a magical or supernatural element in an otherwise ordinary setting.

> The bellows shudder as Tallow’s arm jerks, his knife clattering against the anvil—clink—before he catches the hilt, fingers white-knuckling the handle. A spark leaps from the blade’s edge, skittering across the hot iron, and the scent of iron and copper bites the air. Smoke from the forge hisses up, tangling with the damp cold of the street, as Tallow’s breath stalls before he exhales sharply, spitting near his boot.


## Full transcripts

### Run 1
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 125w, 19.34s*

> The wooden walkway sags slightly underfoot as the street dips toward the blacksmith’s forge, where the glow of embers bleeds through the open door, casting long shadows across the mud. The air carries the sharp, metallic tang of heat-sweated iron and the distant clatter of hammer on anvil—steady, unhurried, the rhythm of ordinary work. A line of half-finished tools leans against the wall, their shapes just discernible in the half-light: a scythe with a blade like a curved finger, a hammerhead still smoldering from the fire. Near the forge’s edge, the bellied kettle hisses, its steam curling into the chill evening like a reluctant ghost. The scent of soot and wood smoke thickens, mingling with the damp of a recent rain that hasn’t quite dried.

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 79w, 18.97s*

**Tallow:** Tallow squints, spitting through gritted teeth. "Ain’t my secret to guard, laddie." He reaches for the bellows handle, dragging it with a grunting groan. "But if it’s for the mill, that’s coin in my pocket—or a fine shovel blade if you’re handy with the hammer." His voice dips lower. "Not for free."

> The smithy’s forge exhales a puff of smoke as Tallow’s jaw clenches tighter, the bellows shuddering to a halt. A wet smudge of soot falls from his sleeve onto the half-finished scythe, his gloved fingers stalling over the handle before he jerks it back—too late. The kettle lets out a sharp, indignant hiss, steam hissing into the dim air. His boots scuff mud from a puddle, stirring up a sour reek of damp straw, but his voice never wavers.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 60w, 23.41s*

**Grimbold Ironfist:** Grimbold Ironfist wipes the bar with a rag and scowls. "Passwords ain’t for sale, lad. That gate’s got teeth—literally. Last time folk prattled on about it, they ended up with a sack of barbed wire round their necks." He leans in, voice dropping. "But if you’ve a mind to walk through, I’ll ask no questions. Just don’t expect me to hand you the key."

> The creaking floorboards of the tavern floor echo underfoot as Kael turns, boots splashing lightly through the puddles near the door. Grimbold’s grip tightens on the rag, his calloused fingers scrubbing at the damp wood in quick, jagged strokes. The air stalls for a breath—the usual hum of conversation in the tavern feels thinner, pulled tight like a drawn bowstring.

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 88w, 23.64s*

**Grimbold Ironfist:** Grimbold Ironfist’s eyebrows knit together like knotted ropes. "A bird, eh? Well, no one talks about birds around here—not the ones that fly, anyhow." He spits into the spittoon. "But I’ll tell you this—if it’s about the mill gate, you ain’t asking the right folk." He leans back, arms crossed. "And if you do walk through those gates with no permission, you won’t be the first to get tangled in the wires."

> His knotted brows push lower over dark eyes as Grimbold’s hands clench the rag tighter, fibers fraying into the bar’s wood. The spit from his mouth lands with a wet plink into the puddle near the door, its bitter copper tang cutting the air—then he’s up, circling the bar with the stomping rhythm of a man counting to himself. The lantern over the door flickers, casting his shadow twice as long across the wall—once from his shoulder, once from his back, as if he’s walking twice at once.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 67w, 27.55s*

**Tallow:** Tallow scoffs, wiping blackened hands on his apron. "Repeat it yourself, then. What was it you whispered—red heron? Fine, but I ain’t no parrot." He turns the bellows with a sharp huff of air into the forge. "Try to remember it yourself, or you’ll be learning it the hard way."

> His boots scuff the smithy’s threshold, kicking up loose ashes at the edge of the doorframe. Tallow’s hand jerks on the bellows handle—metal groans, air hisses—before he freezes, the smudge on the scythe suddenly black as soot from a charred bone. Steam from the forge billows thicker, choking the air with a rank, animal rot. The kettle’s whistle cuts off mid-bubble, leaving the forge’s belly darkly still.

### Run 2
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 140w, 16.04s*

> The cobbled street yawns between the Red Griffin’s lanterns and the smithy’s glow, where a low arch frames the door—blackened from years of soot, hinges creaking in the dusk breeze. The clatter of hammering grows louder with each step, the scent of iron and coal thick in the air, mingling with the sharp tang of wet ashwick mud underfoot. Smoke curls from the chimney like a living thing, pooling against the gray sky, while the distant hum of the forge’s bellows keeps rhythm with the rhythmic thunk-thunk of a hammer against hot steel. A man in a stained apron wipes his brow, leaving dark smudges on his cheeks, before spitting near the door, leaving a damp circle in the dirt. The forge’s light casts his shadow long and jagged across the wall, but his voice is lost in the work.

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 84w, 18.71s*

**Tallow:** Tallow’s hands stutter on the bellows’ handles, then reset with a grunt. "Ain’t my mill, laddie, but the way I see it—you owe me coin now, or I don’t repeat it." He leans in, voice dropping to a growl. "But mark my words: a man who’d share that kind of password’s got enemies."

> His tone shifts—less growl, more sigh—as he scrapes dirt from under his nails with the blade of his knife. The bellows' rhythm falters, as if something just stuck, but only for a moment; then the thunk-thunk resumes, steady as always. The forge’s light flickers off his face for half a second, just enough to see his shoulders relax slightly before he turns back to pumping. A cloud of heat shivers through the door, and the iron stench sharpens in your face like a warning.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 91w, 25.58s*

**Grimbold Ironfist:** Grimbold Ironfist wipes the bar with a rag, sniffing at the liquid before sloshing it back into the decanter with a grunt.

"Mill gate ain't for just anyone askin', lad. Three coppers and a name of someone who works there. But if you're lookin' for trouble—that's what I charge." He leans in, voice dropping. "You know who you're askin’ for, though, don’t ya?"

> The clink of the mug against the bar rattles the ice in the glass, sending a single, lazy drop onto the oak planks below. Grimbold’s fingers flex around the rag, knuckles whitening as he stares at the bar’s grain, then suddenly tosses it aside with a snatch. The air smells suddenly sharper—damp wool and leather, like someone just left a coat draped over a hook. A distant door creaks shut upstairs, but the inn’s quiet hum doesn’t change. Not until your boots scuff dirt against the doorway as you move away.

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 88w, 29.8s*

**Grimbold Ironfist:** Grimbold Ironfist crosses his arms, the rag clutched tight in his fist.

"Birds? Pfft—ain’t no password I’d give out to some fancied-up fool like you. Last man who asked was a city slicker with pretty words and less coin. Left with a black eye and a tale worse than his manners." He leans back, glaring. "If you’re not here for work or business, you’re here to waste my time. Four coppers."

> Grimbold’s thick fingers curl tighter around the bar’s edge, his knuckles splitting the wood beneath like bark under a blackthorn. His breath huffs in a short, sharp puff between his teeth, the scent of hot metal and sour ale mixing on the air before it lingers—old sweat and the faint tang of the Black Rose he keeps hidden in the back. The rag he discarded twitches against the casks as something unseen shifts beneath it, but his gaze locks onto you like a trapdoor about to snap shut.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 69w, 26.88s*

**Tallow:** Tallow jerks his head up, jaw tightening. "Who’s askin’? Not the last time, is it?" He wipes soot-streaked hands on his apron, then leans closer, voice low and sharp. "If you got another mouth piecing words for you, then that’s on them, not me." His gaze flickers to the anvil, where a half-finished pick waits. "Five coppers’d make me whisper it—quiet—but I won’t speak louder than a breath."

> The bellows shudder as Tallow’s arm jerks, his knife clattering against the anvil—clink—before he catches the hilt, fingers white-knuckling the handle. A spark leaps from the blade’s edge, skittering across the hot iron, and the scent of iron and copper bites the air. Smoke from the forge hisses up, tangling with the damp cold of the street, as Tallow’s breath stalls before he exhales sharply, spitting near his boot.
