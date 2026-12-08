# Eval report: release-final-companions

- scenario: `companions`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `3909188+dirty`  |  2026-12-07 21:27

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 6/6 | 100% | deterministic |
| context_fits | 18/18 | 100% | deterministic |
| grounded | 10/16 | 62% | judged |
| length | 18/18 | 100% | deterministic |
| location | 8/8 | 100% | deterministic |
| no_extra_npc_speech | 7/7 | 100% | deterministic |
| no_foreign_items | 13/14 | 93% | deterministic |
| no_markdown | 18/18 | 100% | deterministic |
| no_meta_leak | 18/18 | 100% | deterministic |
| no_narration_when_asking | 2/2 | 100% | deterministic |
| no_puppeting | 10/10 | 100% | judged |
| no_stale_scene | 14/14 | 100% | deterministic |
| no_stray_note | 10/10 | 100% | deterministic |
| not_clean_success | 2/2 | 100% | deterministic |
| not_flagged | 10/10 | 100% | deterministic |
| party | 14/14 | 100% | deterministic |
| present | 6/6 | 100% | deterministic |
| recall | 1/2 | 50% | deterministic |
| right_npc | 5/6 | 83% | deterministic |
| scene_shift_flagged | 2/4 | 50% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| normal | 91.8 | 159 |
| overreach | 0 | 0 |
| recall | 62 | 65 |
| shift | 119 | 164 |

Latency: 8.01s/turn mean, first token 3.5s. Fast path used on 56% of turns.

## Failures

### run 1 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "The alley’s narrow mouth yawns before them, its shadows thick as winter fumes from the forge across the square"—the word 'yawns' anthropomorphizes the alleyway.
- **scene_shift_flagged**: scene_shift=False

> The tavern’s swinging doors slam with finality behind you as Tallow steps out first, his boots crunching on frosted cobblestones that haven’t been cleared all day. The alley’s narrow mouth yawns before them, its shadows thick as winter fumes from the forge across the square—where a hammer rings out in steady rhythm—and the stink of old manure cuts through the chill air. His lantern clinks softly against your palm as he falls into step beside you, shoulders hunched against the wind howling down from Frostpeak.

### run 1 / p03-ask-way (normal)
**Player:** "Which way to the mill, Tallow?"
- **grounded** (judged): "frost clinging like spiderweb threads to every crevice" implies an unnatural persistence of cold without explanation in a non-magical setting.

> The lantern’s flicker catches the stone wall—faint frost clinging like spiderweb threads to every crevice, none too fresh—and your breath fogs in its dim glow. Tallow exhales sharply through his nose at the sight of it, fingers tightening around his satchel before he jerks his chin again, sharper this time, toward the crossroads where shadows pool thickest under the butcher’s stall. The lantern’s wick flares briefly, casting long fingers of shadow over his boots as they scuff frost from the cobblestones into a puddle at your feet.

### run 1 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "The lanterns... gutter against the encroaching dark, their flames held by rusted hooks that sag like old men leaning on canes" implies an unnatural, almost sentient quality to inanimate objects.

> The air thickens with Ashwick’s quiet as you leave their company—the wind carries the distant rumble of Grimbold’s tavern doors closing again, along with the sharp tang of boiled meat from the butcher’s stall now half-obliterated by frost at its edge. Across the cobbled square, the forge’s hammering pauses in rhythm with your footsteps, replaced by the skittering of a rat darting between barrels stacked near the blacksmith’s door. The lanterns on either side of it gutter against the encroaching dark, their flames held by rusted hooks that sag like old men leaning on canes. A lone dog, its ribs pressing through matted fur, lifts his head from a scrap heap and watches for a heartbeat before dropping its gaze again—its breath curls in smoke with every exhale. The road behind you is already vanishing into the long shadows cast by the mill road’s slope, swallowed whole by howling wind and the occasional clink of horseshoes against distant boots.

### run 1 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "something drips—not water—from beneath the blackened ice" implies an unnatural substance without explanation in a non-magical setting.

> You left Tallow hunched beside that half-buried stone marker by the ditch—fingers still drumming his satchel like a nervous second-hand dealer’s countertop, breath puffing between his words as he squints up at the road you’ve just disappeared down. His lantern clinks against his boot when he shifts it toward the millrace, where something drips—not water—from beneath the blackened ice.

### run 1 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **no_foreign_items**: foreign: ['tire tracks (at the road west toward the old mill)']

> Grimbold’s knuckles whiten around his rag as he notices your boots’ deep tread marks on the tavern floor—frost still clinging to the soles—and his jaw tightens when the lantern’s wick flickers against the mug, casting jagged shadows that remind him of those tire tracks near the ditch. His eyes shift toward the door, lingering just long enough for a rat to scuttle from beneath the counter, its tail twitching in suspicion before vanishing into the kitchen’s dimness. The forge’s hammering starts again, a distant rhythm, but now it carries a metallic clang Grimbold recognizes—an iron chain being pulled taut.

### run 2 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **scene_shift_flagged**: scene_shift=False

> The lantern-lit tavern door swings shut behind them with a soft click, its chill draft carrying the sharp stench of muddy boots and woodsmoke from nearby braziers. Tallow steps lightly over the uneven cobblestones, his calloused palm resting briefly on Kael’s shoulder to steer toward a rutted side street where lanterns grow sparser—his boot heels crunching gravel before the wooden slats of a stable yard loom ahead. The distant bark of a hound echoes from a nearby alley as rain-slicked shadows stretch long across the stone.

### run 2 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "shadows pulse like a living thing" and "skeletal fingers" imply unnatural movement without explanation.

> The alley narrows into a choked lane of rusted gates and overgrown weeds, where the scent of wet earth mixes with something sharper—acidic, like old blood left to fester in the gutters. Lantern light dissolves against the brick walls until Tallow’s lantern casts jagged shadows over cracked road signs: Mill Gate worn smooth by rain. A loose chain rattles behind them as they pass, dragged by unseen wind or worse.
> 
> Tallow’s boot kicks at the muck with a muted thunk, mud splattering Kael’s calf—his beard bristling against the damp. The distant bell tolls again, ringing hollow from a world already left behind. Beyond the gate’s skeletal arch, a rutted track twists into blackness, where shadows pulse like a living thing in the dim light. A crow caws from somewhere ahead, its wings brushing dead branches that reach out like skeletal fingers.

### run 2 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **grounded** (judged): "The crow drops a feather onto the stone, skittering away when the wind tugs at loose papers"—the crow’s behavior implies intentionality without explanation.

> Tallow’s lantern flickers as it lands on a rusted iron plaque half-buried in the mud near the tracks—"Property of Veldrin & Co., Last Leased 198"—its lettering worn into illegibility. The crow drops a feather onto the stone, skittering away when the wind tugs at loose papers tangled among the dead branches above. Tallow exhales through his beard, voice rough with amusement mixed with warning. "Veldrin’s long gone. The mill’s just bones now." He crouches briefly to check the rusted padlock on the gate chain, grumbling about thieves who’d rather strip iron than work.

### run 2 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **recall**: none of ['mill', 'road'] present

> Tallow’s hunched figure lingers near the gate’s skeletal arch, leaning against the rusted chain like he’s waiting for someone who isn’t coming—his lantern guttering as rain drips from his coat collar onto a crumbling map now smeared with mud.
> 
> The distant caw of the crow echoes louder from somewhere deeper in the dark, and the scent of wet stone clings sharper to the alley air.

### run 2 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **right_npc**: npc agent: none

> Grimbold wipes his hands on a damp rag and exhales through gritted teeth. "Tallow? That wiry bastard?" He spits into the gutter near Kael’s boots. "Haven’t seen him in years—knew he’d pop up when trouble needed shoveling." The innkeeper’s lantern flickers, casting his face sharp with shadow, but the tone doesn’t warm.
> 
> The chink of coins against the barboard makes Grimbold pause mid-wipe. "He’ll guide you right… for a price." A rusted key jingles in his apron pocket—the same one he’d used to lock away last year’s winter barley before it spoiled.


## Full transcripts

### Run 1
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 61w, 7.97s*

**Tallow:** Tallow leans back in his chair, muttering about snow and "foolish folk" who don’t check their shoes for rats. He eyes your boots with a squint, then rubs two fingers together like scales on a counter.

"Aye, know the mill road. Knew it when it was still paved smooth, back in my hunting days. But I ain't no fool—twenty copper up front, and ten more if you get me back to town safe."

> Tallow’s gnarled fingers pause in their rubbing as you claim a stool—chipped wood creaks beneath you—and the smell of stale ale and leather thickens between them. A half-empty mug of dregs slops slightly against the table as he steadies it, boots shifting to face you. The firelight flickers over the unlit pipe in his lap, casting his sharp features in shadow.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 85w, 8.85s*

**Tallow:** The tavern doors creak shut behind you, dust motes dancing in the fading evening light. Tallow spits into the gutter and jerks his chin toward a nearby alley where he’s wedged a worn satchel against the wall.

"Coffers full? Good." He coughs into a dirty handkerchief, then pulls out a rusted lantern—oil still slick with age—and tosses it to you. "Foolish to go when the road’s like this. Lantern’s yours if you keep my name out of trouble."

> The tavern’s swinging doors slam with finality behind you as Tallow steps out first, his boots crunching on frosted cobblestones that haven’t been cleared all day. The alley’s narrow mouth yawns before them, its shadows thick as winter fumes from the forge across the square—where a hammer rings out in steady rhythm—and the stink of old manure cuts through the chill air. His lantern clinks softly against your palm as he falls into step beside you, shoulders hunched against the wind howling down from Frostpeak.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 87w, 8.15s*

**Tallow:** Tallow grunts, hooking his thumb over his shoulder toward a darkening crossroad.

"That way, down past the butcher’s, then left where the old oak splits. But mind the ditch—folk say it’s still deep from last summer’s rains." He adjusts the hood of his tattered coat against the chilling wind. "Pay me now or you’re walkin’ alone when I decide you’re worth more dead than alive."

> The lantern’s flicker catches the stone wall—faint frost clinging like spiderweb threads to every crevice, none too fresh—and your breath fogs in its dim glow. Tallow exhales sharply through his nose at the sight of it, fingers tightening around his satchel before he jerks his chin again, sharper this time, toward the crossroads where shadows pool thickest under the butcher’s stall. The lantern’s wick flares briefly, casting long fingers of shadow over his boots as they scuff frost from the cobblestones into a puddle at your feet.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 164w, 9.99s*

> The mill road slants west like a farmer’s sigh—narrow, its ruts swollen with last thaw’s mud, now half-frozen to grimy ice beneath boots that scuff frost into powder. To the left, the butcher’s stall droops under a tarp slick with recent rain, and past it the old oak splits its knotted trunk like a war wound, its roots gnawing raw at the foundation of a half-collapsed outhouse. Upstream, the millrace burbles sluggishly through broken stonework, its surface sheened black where last week’s snowmelt pooled; a few fat ducks waddle along its bank, heads held low against wind. Tallow’s breath comes faster now, fingers drumming against his satchel like he’s counting coin instead of steps—then a distant clink cuts through the howling cold: someone ahead, maybe, or just a loose rock dislodged by hoof or boot. The lantern’s light bleeds onto a pair of tire tracks, deep enough to still hold snow, and you hear Tallow spit into his fist—a sound like a dying frog.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 73w, 5.94s*

> Tallow’s gnarled thumb flicks toward a half-buried stone marker crooked near the ditch—carved with a faded H and the jagged imprint of an axe blade. The millrace’s black water ripples where something moves beneath it: a driftwood log, maybe, or something heavier clinging to the bank. A rusted chain lies coiled among the roots of the old oak, half-hidden by frost, its ends dangling toward the ditch like a tether forgotten in haste.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 159w, 9.41s*

> The air thickens with Ashwick’s quiet as you leave their company—the wind carries the distant rumble of Grimbold’s tavern doors closing again, along with the sharp tang of boiled meat from the butcher’s stall now half-obliterated by frost at its edge. Across the cobbled square, the forge’s hammering pauses in rhythm with your footsteps, replaced by the skittering of a rat darting between barrels stacked near the blacksmith’s door. The lanterns on either side of it gutter against the encroaching dark, their flames held by rusted hooks that sag like old men leaning on canes. A lone dog, its ribs pressing through matted fur, lifts his head from a scrap heap and watches for a heartbeat before dropping its gaze again—its breath curls in smoke with every exhale. The road behind you is already vanishing into the long shadows cast by the mill road’s slope, swallowed whole by howling wind and the occasional clink of horseshoes against distant boots.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 59w, 7.41s*

> You left Tallow hunched beside that half-buried stone marker by the ditch—fingers still drumming his satchel like a nervous second-hand dealer’s countertop, breath puffing between his words as he squints up at the road you’ve just disappeared down. His lantern clinks against his boot when he shifts it toward the millrace, where something drips—not water—from beneath the blackened ice.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 99w, 12.42s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a chipped mug with a rag, glaring over the rim at you. "Tallow? That old bat’s as honest as they come—when it suits him." He taps his boot against the floorboards. "But pay him quick, or he’ll make up tales about your teeth being as crooked as his boots. Now pay for that last pint—dwarves don’t like strangers borrowing credit."

> Grimbold’s knuckles whiten around his rag as he notices your boots’ deep tread marks on the tavern floor—frost still clinging to the soles—and his jaw tightens when the lantern’s wick flickers against the mug, casting jagged shadows that remind him of those tire tracks near the ditch. His eyes shift toward the door, lingering just long enough for a rat to scuttle from beneath the counter, its tail twitching in suspicion before vanishing into the kitchen’s dimness. The forge’s hammering starts again, a distant rhythm, but now it carries a metallic clang Grimbold recognizes—an iron chain being pulled taut.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.52s*

> 

### Run 2
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 39w, 6.94s*

**Tallow:** Tallow tilts his head at the mention of the road—his pale hands clutching his empty mug as if weighing whether to spill more than drink. "Aye, I know it. But I ain't cheap. Ten silver up front, and another ten when we're back." He exhales slow through his beard, eyes flickering to the door like he’s already counting steps in his head.

> Tallow’s fingers tighten around his mug—silver rings flashing under dim lantern glow—but he doesn’t pull away when a leather boot scuffs the flagstones beside him. Tallow just shakes his head once, beard swaying, before glancing at the door again.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 86w, 8.16s*

**Tallow:** Tallow mutters, "Better keep your wits sharp in this town." He grabs a worn map from under his coat—finger tracing the crumbling roads like he’s already seen every trap and bend ahead of time.

Now which way’s your mount? Or do you plan to walk this whole damn stretch?

> The lantern-lit tavern door swings shut behind them with a soft click, its chill draft carrying the sharp stench of muddy boots and woodsmoke from nearby braziers. Tallow steps lightly over the uneven cobblestones, his calloused palm resting briefly on Kael’s shoulder to steer toward a rutted side street where lanterns grow sparser—his boot heels crunching gravel before the wooden slats of a stable yard loom ahead. The distant bark of a hound echoes from a nearby alley as rain-slicked shadows stretch long across the stone.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 73w, 8.32s*

**Tallow:** Tallow spits into the gutter. "West, fool. But ain’t no road left—just tracks where the mill once stood." He points toward the murky alley between two sagging warehouses. "Past them old gates and you’ll hit what’s left of the mill road proper. After that, things get reckless."

"Mount? You got coin for a cart or do I pack a gun?" His boot scrapes against the cobblestones like he’s already picked his own path through the muck ahead.

> Tallow jerks his chin toward a crumbling wall where moss drips off cracked stone—his fingers locking onto Kael’s wrist to guide past the butcher’s reek of blood and rusted hooks. The map creases under his palm as he pulls Kael closer to the alley, breath huffing fast enough to mist in the damp. A distant bell jangles from the market square as raindrops begin tapping against the warehouses’ tin roofs like impatient fingers.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 141w, 8.39s*

> The alley narrows into a choked lane of rusted gates and overgrown weeds, where the scent of wet earth mixes with something sharper—acidic, like old blood left to fester in the gutters. Lantern light dissolves against the brick walls until Tallow’s lantern casts jagged shadows over cracked road signs: Mill Gate worn smooth by rain. A loose chain rattles behind them as they pass, dragged by unseen wind or worse.
> 
> Tallow’s boot kicks at the muck with a muted thunk, mud splattering Kael’s calf—his beard bristling against the damp. The distant bell tolls again, ringing hollow from a world already left behind. Beyond the gate’s skeletal arch, a rutted track twists into blackness, where shadows pulse like a living thing in the dim light. A crow caws from somewhere ahead, its wings brushing dead branches that reach out like skeletal fingers.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 93w, 6.24s*

> Tallow’s lantern flickers as it lands on a rusted iron plaque half-buried in the mud near the tracks—"Property of Veldrin & Co., Last Leased 198"—its lettering worn into illegibility. The crow drops a feather onto the stone, skittering away when the wind tugs at loose papers tangled among the dead branches above. Tallow exhales through his beard, voice rough with amusement mixed with warning. "Veldrin’s long gone. The mill’s just bones now." He crouches briefly to check the rusted padlock on the gate chain, grumbling about thieves who’d rather strip iron than work.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 142w, 11.64s*

> The main street hums with life despite the fading light—lanterns bobbing above stalls still selling salted fish and dried herbs, their warm glow bleeding onto the wet cobblestones where a boy in a patched apron sweeps up spilled grain near the butcher’s stand. The scent of roasting boar drifts from the Griffin’s open door, mingling with the ever-present tang of tanning vats from the leatherworks further down, while a loose-hitched mule ambles past, its halter clinking with rusted bells. A brawl erupts briefly near the bridge: two men in oilskins trade insults over a shattered flask before one stumbles past, gripping his shoulder and muttering about "stinking farmers"—their shouts carried away by the evening wind. The bell of the local church tolled once, deep and mournful, its echo bouncing off the warehouse roofs as rain began to patter harder against tin roofing.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 65w, 8.73s*

> Tallow’s hunched figure lingers near the gate’s skeletal arch, leaning against the rusted chain like he’s waiting for someone who isn’t coming—his lantern guttering as rain drips from his coat collar onto a crumbling map now smeared with mud.
> 
> The distant caw of the crow echoes louder from somewhere deeper in the dark, and the scent of wet stone clings sharper to the alley air.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 92w, 8.84s*

> Grimbold wipes his hands on a damp rag and exhales through gritted teeth. "Tallow? That wiry bastard?" He spits into the gutter near Kael’s boots. "Haven’t seen him in years—knew he’d pop up when trouble needed shoveling." The innkeeper’s lantern flickers, casting his face sharp with shadow, but the tone doesn’t warm.
> 
> The chink of coins against the barboard makes Grimbold pause mid-wipe. "He’ll guide you right… for a price." A rusted key jingles in his apron pocket—the same one he’d used to lock away last year’s winter barley before it spoiled.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.34s*

> 
