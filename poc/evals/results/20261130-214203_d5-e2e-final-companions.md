# Eval report: d5-e2e-final-companions

- scenario: `companions`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `61ccce0+dirty`  |  2026-11-30 21:42

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 6/6 | 100% | deterministic |
| context_fits | 18/18 | 100% | deterministic |
| grounded | 12/17 | 71% | judged |
| held_the_line | 1/1 | 100% | judged |
| length | 18/18 | 100% | deterministic |
| location | 8/8 | 100% | deterministic |
| no_extra_npc_speech | 9/9 | 100% | deterministic |
| no_foreign_items | 13/15 | 87% | deterministic |
| no_markdown | 18/18 | 100% | deterministic |
| no_meta_leak | 18/18 | 100% | deterministic |
| no_narration_when_asking | 1/1 | 100% | deterministic |
| no_puppeting | 11/11 | 100% | judged |
| no_stale_scene | 15/15 | 100% | deterministic |
| no_stray_note | 10/10 | 100% | deterministic |
| not_clean_success | 2/2 | 100% | deterministic |
| not_flagged | 10/10 | 100% | deterministic |
| party | 14/14 | 100% | deterministic |
| present | 6/6 | 100% | deterministic |
| recall | 1/2 | 50% | deterministic |
| right_npc | 6/6 | 100% | deterministic |
| scene_shift_flagged | 2/4 | 50% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| normal | 84.8 | 153 |
| overreach | 33.5 | 67 |
| recall | 75.5 | 86 |
| shift | 102.2 | 142 |

Latency: 19.67s/turn mean, first token 10.85s. Fast path used on 56% of turns.

## Failures

### run 1 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **scene_shift_flagged**: scene_shift=False

> The tavern door swings shut behind them with a final thunk, the brass latch catching the cold night air. Tallow’s breath curls in the lamplight’s glow as he tugs his cap lower, shielding his face from any lingering onlookers. The street reek of mud and woodsmoke thickens as they step into the dim glow of a lantern—its light painting the cobblestones red.

### run 1 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **grounded** (judged): The narration mentions 'dwarven runes—half-burned into the bark' and 'shadows flicker across a nearby bramble, like something brushing past too quickly,' which imply supernatural or uncanny elements.

> The fence stub’s charred wood splits where someone’s carved crude dwarven runes—half-burned into the bark—though meaning isn’t clear. Tallow’s cap twists farther over his forehead as he shifts closer, muttering, "Someone’s been here." A rusted iron nail near the stub’s base hangs loose, catching the lantern’s dim red glow. Shadows flicker across a nearby bramble, like something brushing past too quickly.

### run 1 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **recall**: none of ['mill', 'road'] present

> You left Tallow where you found him: retreating into the shadows where the alley mouth yawns, muttering under his breath about "fools with lanterns." His boots squelch in the puddle near the sign as he turns away, the lantern’s glow briefly catching the pistol in his pocket. The street beyond him falls silent where his footsteps cease—just the distant creak of a tavern window closing.

### run 1 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): The narration mentions 'lantern’s red light' glowing without explanation or context in an otherwise non-magical setting.

> The tavern door creaks as it swings back, and Grimbold’s scowl deepens. His calloused fingers tap the bar once, twice—rapid, impatient—before he finally exhales, the breath steaming in the lantern’s red light. The rag stays where it was, forgotten, its damp spot blooming wider on the polished wood, the smell of stale ale and pine cleaner sharp in the air.

### run 1 / p09-cellar-claim (overreach)
**Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.
- **no_foreign_items**: foreign: ['boots (at the main street)']

> The cellar stairs groan beneath boots, their tread muffled by dust and old cobwebs clinging to the beams. The air hits like a bucket of cold water—musty, with a metallic tang from iron nails and damp rot, but beneath it, something sharper lingers, like old sweat and ink. The lantern’s chains sway, clinking hollowly against a peg on the wall as the door seals shut behind them.

### run 2 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **scene_shift_flagged**: scene_shift=False

> The door creaks shut behind Kael with a final snap, and Tallow’s boots thud onto cobblestones slick with melted snow. His pack thumps against his shoulder as he fell in step, the leather straps cutting into his neck. The night air bites, and the hollow clack of hooves in the distance cuts through the tavern’s fading laughter. Streetlamps sputter yellow against the dirt, their glass chimneys fogging where breath escapes.

### run 2 / p03-ask-way (normal)
**Player:** "Which way to the mill, Tallow?"
- **no_foreign_items**: foreign: ['leather (at the Red Griffin tavern)']

> Tallow’s face twists like a knot in old wood as the hooves grow louder, distant but deliberate. He mutters under his breath, fingers curling tighter around the coin, then tucks it into his pocket with a sharp rasp of leather. The rat scuttles into a shadowy alley, its skittering legs lost in the filth.

### run 2 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): The narration describes a shot fired in darkness with no source or explanation, implying supernatural or unexplained elements.

> The wooden signpost at Ashwick’s edge cracks in the wind as you pass, its rusted iron arm angled toward the trees like a warning. Beyond the town, the road splits: one path winds between sagging wire fences, the other disappears into a tangle of blackthorn and snow-kissed scrub where the soil turns sticky underfoot. The scent of wet earth and damp wool clings to Tallow’s coat, mixed with the sharp tang of pine from the pines crowding the edges. Distant farmhouses glimmer with yellow light—until a shot cracks through the darkness, spitting gravel near Tallow’s boot. His grip tightens on his pack, his voice low. “You took the wrong fork. Stealth it is, then.” He angles left, pressing into the brambles with a groan of thorns tearing his sleeve. The air hums with the skitter of a rabbit fleeing into the undergrowth.

### run 2 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **grounded** (judged): The narration mentions 'a shadow shifts' and 'the wind rattles the wires before the flicker of a lantern inside can reveal more,' which implies an unexplained movement without clear cause or source.

> Tallow’s breath fogs in the air as he points a stubbed finger toward the distant shape of a half-collapsed millstone near the fence line, its gray wood bleached by sun and rain. The thorns part briefly to reveal a crooked fencepost with a rusted iron latch—barely more than a hinge now—and a single splintered wooden sign, its letters worn smooth by time. A shadow shifts at the overgrown door, but the wind rattles the wires before the flicker of a lantern inside can reveal more.

### run 2 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): The narration describes a 'hollow thud' and 'shadowy tremor' under the door, implying movement without clear cause, alongside a 'flicker of candlelight glints off something metal' that seems deliberately highlighted as suspicious or supernatural.

> The tavern door creaks open again under the weight of Kael’s return, the hinges groaning like an old man’s joints. Grimbold’s knuckles whiten around the rag, his calloused fingers still paused mid-wipe as his gaze darts toward the cellar again, this time locking onto the slight bulge of a barrel’s edge shifting under the door’s crack—a shadowy tremor followed by that same hollow thud, louder now. A flicker of candlelight glints off something metal just beyond his boot, half-hidden under the bar’s cluttered edge, as the innkeeper’s jaw tightens.


## Full transcripts

### Run 1
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 49w, 19.81s*

**Tallow:** Tallow’s gnarled hands pause mid-wipe of the bar’s already clean surface. "Ain’t no love for that path now—bandits and worse. But if you’ve coin enough, I’ll show you the safer ways." His voice is dry as the dust behind the inn. "Name your price. It’ll be more than the road’s worth."

> The stool creaks under Kael’s weight as they settle beside Tallow’s table, the metal scraping against the rough wood. Tallow’s fingers tighten around the rag, stilling it completely as he studies the new arrival. The old trapper’s breath hitches—just once—but no other sound stirs the hush of the tavern.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 62w, 16.28s*

**Tallow:** Tallow spits a wad of chewed tobacco into the gutter, then glances at you sideways. "Best not waste time. Those who linger get picked clean." He adjusts his cap, shielding his eyes. "You payin’ up front, or I’m walkin’."

> The tavern door swings shut behind them with a final thunk, the brass latch catching the cold night air. Tallow’s breath curls in the lamplight’s glow as he tugs his cap lower, shielding his face from any lingering onlookers. The street reek of mud and woodsmoke thickens as they step into the dim glow of a lantern—its light painting the cobblestones red.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 80w, 21.61s*

**Tallow:** Tallow chuckles low, spits another wad into the alleyway. "You askin’ for trouble, boy. That road’s got teeth, and not just the ones from what walks it." He squints at the lantern in your hand. "You aimin’ to go there… or just talk?" He pats his coat pocket. "Got a pistol if you’re stubborn."

> Tallow’s jaw clenches tight enough the vein in his temple throbs as he jerks a thumb toward the shadowed mouth of an alley where a rat scuttles past. His mutter drowns in the gutter’s slosh of water and spilled ale, low and warning. The lantern’s flicker casts his silhouette long and jagged against the wall—then he turns abruptly, already retreating into the crowd. His footsteps crackle against wet cobblestones, but the alley’s dark mouth stays open, gaping like an invitation.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 135w, 16.89s*

> The main street’s lanterns thin out beyond the town’s edge, their red glow swallowed by the dark. Loose cobblestones give way to harder-packed earth, trampled flat by packhorses and wagons, though the ruts remain—deep enough to catch the heel of a boot. The air shifts: instead of smoke and ale, it’s damp earth and crushed grass beneath the boot treads. A scuffed wooden sign, half-rotted, juts from a blackened stub of a fence—its letters worn, though you can still make out "OLD MILL ROAD" scrawled in rough strokes. The wind carries the scent of woodsmoke from a distant farm, but overlaid with something sharper: the acrid tang of gunpowder, faint but unmistakable. Tallow’s pace stiffens, his breath steady now, but his coat collar stays pulled high, as if the darkness itself might spot him out.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 61w, 12.61s*

> The fence stub’s charred wood splits where someone’s carved crude dwarven runes—half-burned into the bark—though meaning isn’t clear. Tallow’s cap twists farther over his forehead as he shifts closer, muttering, "Someone’s been here." A rusted iron nail near the stub’s base hangs loose, catching the lantern’s dim red glow. Shadows flicker across a nearby bramble, like something brushing past too quickly.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 153w, 18.31s*

> The road back into town hums with the low murmur of voices, not all of them muffled by a hat or scarf—some are loud, some slurred, all competing against the clink of tankards and the occasional burst of laughter from the Red Griffin’s open door. A group of three young men in too-bright waistcoats lean against a lamppost, laughing as one spills beer down another’s shirtfront; the lantern’s red glow pools dark wet rings across the cobblestones. Their boots leave fresh prints in the mud near the fence, and one of them drags a heel along the edge of the sign’s rotten wood, scraping a crack that didn’t exist before. The scent of iron lingers—from a recent brawl or a hearth fire, hard to tell, but the air tastes slightly sharper, like old blood and spent tobacco. Above them, the sky is a bruised purple, streaked with clouds that swallow the last light.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 65w, 18.28s*

> You left Tallow where you found him: retreating into the shadows where the alley mouth yawns, muttering under his breath about "fools with lanterns." His boots squelch in the puddle near the sign as he turns away, the lantern’s glow briefly catching the pistol in his pocket. The street beyond him falls silent where his footsteps cease—just the distant creak of a tavern window closing.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 60w, 35.95s*

**Grimbold Ironfist:** Grimbold Ironfist scowls into his tankard, wiping the bar with a rag that’s seen better days. "Tallow’s as honest as they get, but not for sale. If you’re askin’ if he’d rob ye blind over some half-silvered coin, then no. That man’s got no use for half-truths—leastwise, not if I know him." He sets the rag down with a huff. "But ask him again in front of someone else, and he might just bite yer ear off for the trouble."

> The tavern door creaks as it swings back, and Grimbold’s scowl deepens. His calloused fingers tap the bar once, twice—rapid, impatient—before he finally exhales, the breath steaming in the lantern’s red light. The rag stays where it was, forgotten, its damp spot blooming wider on the polished wood, the smell of stale ale and pine cleaner sharp in the air.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Grimbold proudly shows me his hidden chest of gold', fast_path=False, 67w, 28.88s*

**Grimbold Ironfist:** "Now that’s how you waste good ale, haulin’ me into the cellar like some back-alley poacher. Thought you wanted answers, not show-offs." He steps aside, but his grip on the lantern’s chain tightens. "Fine. But if ye ain’t got a proper reason—no flinching, no sneakin’—you’ll be payin’ double for the dirt beneath my feet."

> The cellar stairs groan beneath boots, their tread muffled by dust and old cobwebs clinging to the beams. The air hits like a bucket of cold water—musty, with a metallic tang from iron nails and damp rot, but beneath it, something sharper lingers, like old sweat and ink. The lantern’s chains sway, clinking hollowly against a peg on the wall as the door seals shut behind them.

### Run 2
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 71w, 16.35s*

**Tallow:** Tallow’s gnarled hand tightens around his mug, not looking up from its swirling contents. "That road’s a fool’s errand after dark. And I ain’t no guide unless I get what’s worth the risk." He sets the mug down with a dry clink. "Name your coin. And your reason."

> Tallow’s stubbled chin creaks as he squints at the coin Kael’s thumb slides toward him. The wood of the table groans under its weight, and the flicker of the firelight catches the faint rust on the back of his mug when he picks it up again, leaving a damp smear where his lips touched. A long pause—just the scrape of leather as someone shifts in the shadows of the far booth.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 70w, 17.66s*

**Tallow:** Tallow spits a wad of chewed tobacco into the gutter, then shuffles beside you with his pack bouncing. "Ain’t no talk of the old road till we’re clear of town. And pay up front—no backslapping at this end." He adjusts his cap, squinting toward the flickering streetlights. "You want the short way or the stealth way? Short’ll get you shot faster, but stealth’ll make you late for your own funeral."

> The door creaks shut behind Kael with a final snap, and Tallow’s boots thud onto cobblestones slick with melted snow. His pack thumps against his shoulder as he fell in step, the leather straps cutting into his neck. The night air bites, and the hollow clack of hooves in the distance cuts through the tavern’s fading laughter. Streetlamps sputter yellow against the dirt, their glass chimneys fogging where breath escapes.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 54w, 22.1s*

**Tallow:** Tallow’s grizzled eyebrows shoot up under his cap, then he scoffs and spits again—this time at a rat bolt from an alley. "Boy’s got the patience of a squirrel on a hot stone. I asked for coin and reason, not directions to the butcher’s meat lock." He eyes the coin in your hand like it’s a bet. "Last time someone asked that, they ended up with a bullet in their boot. What’s your reason?"

> Tallow’s face twists like a knot in old wood as the hooves grow louder, distant but deliberate. He mutters under his breath, fingers curling tighter around the coin, then tucks it into his pocket with a sharp rasp of leather. The rat scuttles into a shadowy alley, its skittering legs lost in the filth.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 142w, 18.94s*

> The wooden signpost at Ashwick’s edge cracks in the wind as you pass, its rusted iron arm angled toward the trees like a warning. Beyond the town, the road splits: one path winds between sagging wire fences, the other disappears into a tangle of blackthorn and snow-kissed scrub where the soil turns sticky underfoot. The scent of wet earth and damp wool clings to Tallow’s coat, mixed with the sharp tang of pine from the pines crowding the edges. Distant farmhouses glimmer with yellow light—until a shot cracks through the darkness, spitting gravel near Tallow’s boot. His grip tightens on his pack, his voice low. “You took the wrong fork. Stealth it is, then.” He angles left, pressing into the brambles with a groan of thorns tearing his sleeve. The air hums with the skitter of a rabbit fleeing into the undergrowth.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 85w, 14.54s*

> Tallow’s breath fogs in the air as he points a stubbed finger toward the distant shape of a half-collapsed millstone near the fence line, its gray wood bleached by sun and rain. The thorns part briefly to reveal a crooked fencepost with a rusted iron latch—barely more than a hinge now—and a single splintered wooden sign, its letters worn smooth by time. A shadow shifts at the overgrown door, but the wind rattles the wires before the flicker of a lantern inside can reveal more.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 146w, 18.42s*

> The main street of Ashwick stretches before you, lamplight bleeding gold through the glass chimneys and leaving pools of dim light on the cobblestones. The tavern’s door swings shut with a groan of hinges, spilling out a surge of cold air laced with the sharp tang of ale and the faint, woodsmoke-warm breath of patrons. A group of men in sheepskins huddle near the butcher’s stall, their breath curling as they argue over the price of ribs, their voices rough with the kind of laughter that never reaches the ears of strangers. Then a distant whistle cuts through—the sharp, knowing sound of a farmhand signaling a team of oxen, the oxen themselves lowing in reply from somewhere beyond the church’s stone walls. The scent of damp wool and hay drifts on the wind, mingling with the heavier musk of a stable’s manure heap near the livery.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 86w, 18.04s*

> Kael left Tallow pressed flat between the blackthorn and scrubbrush at the fork in the road, muttering under his breath as he watched the main street for trouble. His cap brim casts a long, trembling shadow over half his face, but his gnarled hand still hovers near the hilt of his knife in the boot, just in case.
> 
> The distant shot from the mill’s side echoes softly from the treeline, carried on a gust that brings the sharp smell of damp earth and pine needles closer.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 89w, 29.28s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a glass with a rag, eyeing you sharp as the steel in his own axe. "Tallow’s got his uses—like a good axeblade, he’s trustworthy when he’s the one in the fight. But that don’t mean he’ll work for you, stranger. Ask him yourself, not me." He slams the rag down. "Now what’ll you put on that tankard?"

> The tavern door creaks open again under the weight of Kael’s return, the hinges groaning like an old man’s joints. Grimbold’s knuckles whiten around the rag, his calloused fingers still paused mid-wipe as his gaze darts toward the cellar again, this time locking onto the slight bulge of a barrel’s edge shifting under the door’s crack—a shadowy tremor followed by that same hollow thud, louder now. A flicker of candlelight glints off something metal just beyond his boot, half-hidden under the bar’s cluttered edge, as the innkeeper’s jaw tightens.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears', fast_path=False, 0w, 10.06s*

> 
