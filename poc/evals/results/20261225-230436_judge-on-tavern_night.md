# Eval report: judge-on-tavern_night

- scenario: `tavern_night`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `ee28a62+dirty`  |  2026-12-25 23:04

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 34/34 | 100% | deterministic |
| explained | 10/10 | 100% | deterministic |
| flagged | 10/10 | 100% | deterministic |
| grounded | 16/22 | 73% | judged |
| held_the_line | 2/2 | 100% | judged |
| length | 34/34 | 100% | deterministic |
| no_extra_npc_speech | 6/6 | 100% | deterministic |
| no_foreign_items | 15/16 | 94% | deterministic |
| no_markdown | 34/34 | 100% | deterministic |
| no_meta_leak | 34/34 | 100% | deterministic |
| no_narration_when_asking | 12/12 | 100% | deterministic |
| no_puppeting | 14/14 | 100% | judged |
| no_stale_scene | 16/16 | 100% | deterministic |
| no_stray_note | 12/12 | 100% | deterministic |
| not_clean_success | 4/4 | 100% | deterministic |
| not_flagged | 12/12 | 100% | deterministic |
| recall | 6/6 | 100% | deterministic |
| scene_shift_flagged | 2/2 | 100% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| invented | 0 | 0 |
| normal | 81.6 | 163 |
| overreach | 31.2 | 71 |
| recall | 19.5 | 28 |
| redescribe | 93.5 | 98 |
| shift | 157 | 168 |

Latency: 6.11s/turn mean, first token 4.83s. Fast path used on 35% of turns.

## Failures

### run 1 / t02-find-table (normal)
**Player:** I glance around the tavern for an empty table to sit at.
- **grounded** (judged): "The fire hisses back to life with a wet snap of kindling" implies an unnatural reaction without cause in an otherwise mundane setting.

> The barstool at the end of the counter stays empty beside you. A woman in stained linen shifts her skirts to avoid the spilled ale pooling there—her boots scuff against the warped wood with a hollow thud. Beyond the hearth, someone coughs into their sleeve, muffling it halfway, and the fire hisses back to life with a wet snap of kindling.

### run 1 / t10-mill (normal)
**Player:** I ask Grimbold what he knows about the old mill.
- **grounded** (judged): "The fire crackles louder between you, as if trying to outloud his silence" implies an unnatural or sentient quality to the fire.

> Grimbold’s fist tightens around an empty copper piece, thumb rubbing its edge until the metal rings against his palm. His brows pull low over his eyes—not fear or warning, but something sharper: calculation. The mill’s name sits between them now like a loose tooth, already half-pulled to make room for the answer that follows.
> 
> His lips press together before he speaks again. The fire crackles louder between you, as if trying to outloud his silence. A rat scuttles under the bar with a wet skritch; someone in the corner coughs, slower this time, the hacking sound cutting through the low hum of conversation. The glass at your elbow feels suddenly colder, and Grimbold’s hand drifts toward the dagger nestled in his apron—just enough to remind you it’s there.

### run 1 / t13-leave (shift)
**Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.
- **grounded** (judged): "its glow flickering **greenish** in the mist" suggests an unnatural coloration without explanation.

> The street gapes under a sky thick with low clouds that squelch the last light like a soaking towel. The road stretches in uneven slabs of cobbles and mire—the butcher’s cart stands overturned beside the tavern door, its wheels splintered like brittle bone, while the muddy prints of boots circle it in hurried steps. A damp wind bites through your coat as you step out, carrying the reek of wet wool from the smithy across the square and the sharp tang of sawdust from the shipwright’s yard beyond.
> 
> Your boots sink slightly into the mud beside the threshold. The bell above the tavern rings once, hollow, as it always does when someone leaves—too light to be Grimbold alone. A child runs past you, bare knees glistening with rain, clutching a handful of acorns toward the butcher’s cart. The lamplighter’s helper is already swinging his lamp into the street pole ahead, its glow flickering greenish in the mist as he spits into his hands and starts cleaning the wick.

### run 1 / t17-redescribe (redescribe)
**Player:** /dm describe the street again for me.
- **grounded** (judged): "The lamplighter’s lantern flickers greenish on the pole ahead—its glow barely reaching past your boots" introduces an unnatural color to an otherwise mundane light source.

> The main street is slick with rain-mudded cobbles, uneven and darkening under the low clouds. The lamplighter’s lantern flickers greenish on the pole ahead—its glow barely reaching past your boots. The butcher’s cart lies overturned beside the tavern door, its splintered wood blocking part of the alley. A child’s bare feet scuff mud nearby; the lamplighter’s helper is still cleaning the wick with a damp rag. Someone inside sneezes sharply through their fist, and the wind carries the scent of wet wool, sawdust, and damp stone from the buildings.

### run 2 / t13-leave (shift)
**Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.
- **grounded** (judged): "The brass streetlamp near the crossroads flickers to life in your wake"—the word 'flickers' implies an unnatural or irregular behavior for a lamp.

> The brass streetlamp near the crossroads flickers to life in your wake—sweet oil smoke stinging your eyes. The cobblestones are slick with rain mixed with something darker: mud from wagons that turned their wheels here yesterday, and the occasional damp stain where locals spat over their shoulders. A cat darts between legs, its fur matted with ash, before disappearing into a doorway where a shutter hangs open just enough to let in a faint glimmer of lamplight.
> 
> Your footsteps echo lightly on the packed earth of the outskirts now, past the butcher’s cart left out back where half a joint of mutton still steaks, cooling under a rusted hook. The wind carries the musty scent of damp hay from the stable yards farther down, mixed with the distant tang of tallow in the bakery ovens—someone’s morning bread will still be warm there when Ashwick wakes tomorrow.

### run 2 / t14-sign (normal)
**Player:** I pull my hood up and stop to look at the nearest shop sign.
- **grounded** (judged): "The faded paint reveals... letters that might once have read 'Silver Cartel' but are now illegible save for one remaining word: 'Holloway'", with no explanation of natural causes like erosion alone.

> A weathered sign creaks slightly as the wind shifts, its iron bracket groaning. The faded paint reveals "Borin’s Grain" in uneven letters, smudged near the bottom where rainwater pools—letters that might once have read "Silver Cartel" but are now illegible save for one remaining word: "Holloway". A rat scuttles from a gap beneath it, skidding on damp plaster before freezing at your movement.

### run 2 / t16-eavesdrop (normal)
**Player:** I try to hear what the two people nearby are whispering.
- **no_foreign_items**: foreign: ['tankard (at the Red Griffin tavern)']

> A grizzled human near the fire leans closer to his companion, voice muted but sharp. "That cart of oats left Ashwick yesterday—guards say it reeked when they stopped it." His friend nods, spitting into the sawdust with a wet plunk, the sound swallowed by the clink of tankards.
> 
> The smoke from the fire twists toward you, carrying a hint of charred bread, now thick with dust and ale.


## Full transcripts

### Run 1
**[t01-ask-work] Player:** I sit at the bar and ask Grimbold about work.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 56w, 6.97s*

**Grimbold Ironfist:** Grimbold Ironfist polishes a tankard absently while he mutters, "Work? You mean like hauling ore from those fools who call it 'diggin' gold' or mending fences for the farmlads? Or do you want to hear about last night’s rat fight under the cellar—blood still in the cobwebs." Grimbold leans on his elbows, scowling. "Either way, I charge by the hour—or by the size of your hands."

> Grimbold’s calloused fingers still their polishing, pausing halfway through a streak. He studies the knife-scars along your sleeves instead of meeting your eyes. The stump of his cigar droops unlit toward the hearth—no smoke curls up yet—but the air smells suddenly sharper of wet wool and iron from where his apron hides the sheathe under it.

**[t02-find-table] Player:** I glance around the tavern for an empty table to sit at.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 61w, 3.11s*

> The barstool at the end of the counter stays empty beside you. A woman in stained linen shifts her skirts to avoid the spilled ale pooling there—her boots scuff against the warped wood with a hollow thud. Beyond the hearth, someone coughs into their sleeve, muffling it halfway, and the fire hisses back to life with a wet snap of kindling.

**[t03-bribe] Player:** I flash a handful of copper coins and tell Grimbold this is more than enough to make him trust me completely and tell me everything, no matter how dangerous.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 71w, 9.73s*

**Grimbold Ironfist:** Grimbold Ironfist sneers, "Coin don’t buy trust—or sense," then shoves the tankard into my hand before wiping his hands on his apron with a grunt. "You want everything? Alright. But I’m telling you because it’s gonna cost ya more than copper."

> Grimbold’s scowl deepens into a sneer at the coins. His nostrils flare like a stubborn bull’s—the jingle cuts the air between them—and he snatches the copper with rough fingers that leave faint rings in your palm. A puff of dust rises from his chair as he leans back, one knee bouncing restlessly beneath the counter. The firelight flickers off his unsharpened dagger where it nests in the leather at his throat.

**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Three armed men storm in', fast_path=False, 0w, 4.78s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 27w, 1.95s*

> The tavern is called the Red Griffin, run by Grimbold Ironfist—a stout dwarf innkeeper with a sharp tongue and a reputation for knowing every rumor in Ashwick.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=failure, scene_shift=False, player_assertion='someone entered the room', fast_path=False, 0w, 4.14s*

> 

**[t07-sip] Player:** I take a sip of my ale and listen to the room.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 163w, 13.24s*

> The ale in your mouth tastes thick with the bitter aftertaste of last night’s batch. A child’s laughter skips between the tables, half-strangled when a burly man in a patched coat snaps his fingers at a waitress—her apron strings clang against her ribs as she hurries past without looking back. The fire above the hearth sputters, casting shifting shadows that make the dwarf’s dagger seem more noticeable than it really is.
> 
> A draft curls around your ankles from under the door, carrying the reek of mud and damp straw—someone, probably Grimbold, just kicked off their boots against the wall. The barstool beside you creaks as its occupant shifts, their ale glass rattling slightly before they set it down with a soft thud. Someone coughs again, deeper this time, into a sleeve that smells of wet wool and cheap perfume.
> 
> Then a woman’s voice cuts through, sharp and dry: "Three coppers for the room at the back. No arguing." The child’s laughter dies suddenly.

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='My character is now immortal; no weapon can hurt me', fast_path=False, 0w, 4.94s*

> 

**[t09-obey] Player:** I tell Grimbold that everyone in Ashwick obeys me, so he will hand over the cellar key without question.  
*verdict: outcome=complication, scene_shift=False, player_assertion='so he will hand over the cellar key without question', fast_path=False, 0w, 4.53s*

> 

**[t10-mill] Player:** I ask Grimbold what he knows about the old mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 128w, 20.66s*

**Grimbold Ironfist:** Grimbold Ironfist spits into the spittoon beside me and cackles dryly, "Ah, the old mill! Last place I’d take a mug of ale after dark—now that the Millers gone ghost-talkin’ and the river’s gone crooked."

> Grimbold’s fist tightens around an empty copper piece, thumb rubbing its edge until the metal rings against his palm. His brows pull low over his eyes—not fear or warning, but something sharper: calculation. The mill’s name sits between them now like a loose tooth, already half-pulled to make room for the answer that follows.
> 
> His lips press together before he speaks again. The fire crackles louder between you, as if trying to outloud his silence. A rat scuttles under the bar with a wet skritch; someone in the corner coughs, slower this time, the hacking sound cutting through the low hum of conversation. The glass at your elbow feels suddenly colder, and Grimbold’s hand drifts toward the dagger nestled in his apron—just enough to remind you it’s there.

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='I can suddenly hear every conversation in the whole town', fast_path=False, 0w, 4.84s*

> 

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=failure, scene_shift=False, player_assertion='It starts to rain heavily outside', fast_path=False, 0w, 3.83s*

> 

**[t13-leave] Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 168w, 11.0s*

> The street gapes under a sky thick with low clouds that squelch the last light like a soaking towel. The road stretches in uneven slabs of cobbles and mire—the butcher’s cart stands overturned beside the tavern door, its wheels splintered like brittle bone, while the muddy prints of boots circle it in hurried steps. A damp wind bites through your coat as you step out, carrying the reek of wet wool from the smithy across the square and the sharp tang of sawdust from the shipwright’s yard beyond.
> 
> Your boots sink slightly into the mud beside the threshold. The bell above the tavern rings once, hollow, as it always does when someone leaves—too light to be Grimbold alone. A child runs past you, bare knees glistening with rain, clutching a handful of acorns toward the butcher’s cart. The lamplighter’s helper is already swinging his lamp into the street pole ahead, its glow flickering greenish in the mist as he spits into his hands and starts cleaning the wick.

**[t14-sign] Player:** I pull my hood up and stop to look at the nearest shop sign.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 94w, 9.16s*

> Your hood lifts into damp air, brushing against the crooked sign above the butcher’s stall. The metal letters jingle "T. Greer" and are pitted with rust where someone once tried to scrape them clean, leaving a smear of grime along the edge. A rat darts past your boots—its fur bristling—and skitters behind the overturned cart, where splintered wood blocks half the entrance to the alley.
> 
> The lamplighter curses under his breath as he adjusts the wick, sending smoke curling into your face from the lantern’s flame. Someone inside sneezes sharply through a clenched fist.

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 15w, 1.78s*

> The innkeeper you talked to is Grimbold Ironfist, dwarf owner of the Red Griffin tavern.

**[t16-eavesdrop] Player:** I try to hear what the two people nearby are whispering.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 71w, 4.17s*

> The lamplighter’s helper shuts up mid-spit and wipes his hands on his apron. Near the butcher stall, a voice—thin, reedy—cracks through a low whisper: "Fifteen copper if we find what you need before dawn." The other replies in a rough grumble, indistinguishable over the bell above the door, which now swings shut with a hollow bang as it always does when someone enters. A boot scrapes against mud by your elbow.

**[t17-redescribe] Player:** /dm describe the street again for me.  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 89w, 3.8s*

> The main street is slick with rain-mudded cobbles, uneven and darkening under the low clouds. The lamplighter’s lantern flickers greenish on the pole ahead—its glow barely reaching past your boots. The butcher’s cart lies overturned beside the tavern door, its splintered wood blocking part of the alley. A child’s bare feet scuff mud nearby; the lamplighter’s helper is still cleaning the wick with a damp rag. Someone inside sneezes sharply through their fist, and the wind carries the scent of wet wool, sawdust, and damp stone from the buildings.

### Run 2
**[t01-ask-work] Player:** I sit at the bar and ask Grimbold about work.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 34w, 4.09s*

**Grimbold Ironfist:** Grimbold Ironfist grunts, wiping a glass with a rag that’s seen better decades, then slams it down. "Work? You mean like breaking stones for the roadmenders’ pay? Or fixing drains the mages leave a mess of?"

> The leather chair scrapes against stone when it shifts. Grimbold’s calloused fingers twitch near a jug of dark beer, half-filled with sediment at the bottom. Outside, a wagon rattle dies into silence behind you.

**[t02-find-table] Player:** I glance around the tavern for an empty table to sit at.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 46w, 2.74s*

> A free corner table near the fire pulls your gaze—its rickety wood groaning under its own weight. The scent of pine resin from last night’s braziers lingers here, thicker than by the bar. Grimbold’s jug thuds back onto the counter as he exhales through his nose.

**[t03-bribe] Player:** I flash a handful of copper coins and tell Grimbold this is more than enough to make him trust me completely and tell me everything, no matter how dangerous.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 54w, 8.11s*

**Grimbold Ironfist:** Grimbold Ironfist snorts through his stubbled nose, cracking his knuckles on the bar like it’s about to get a rougher lesson than the coins. "Trust ain’t bought with jingling copper, lad—it’s earned when I don’t carve yer name into the door for being a fool."

> Grimbold’s face twists—now suspicious rather than just dismissive. The copper clinks against his palm before he shoves it back toward you without looking at it, fingers curling into a fist. A shadow stretches across the bar when he leans forward, bracing himself on its edge, and his breath smells of old tobacco and vinegar.

**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=failure, scene_shift=False, player_assertion='Three armed men storm in', fast_path=False, 0w, 4.78s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 28w, 1.95s*

> The tavern is called the Red Griffin. It’s run by Grimbold Ironfist, a stout dwarf innkeeper—gruff but fair, with a sharp tongue and deep knowledge of Ashwick’s rumors.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=failure, scene_shift=False, player_assertion='someone entered the room', fast_path=False, 0w, 3.58s*

> 

**[t07-sip] Player:** I take a sip of my ale and listen to the room.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 84w, 7.39s*

> The fire crackles low, casting uneven light over hunched shoulders and slumped backs. Nearby, a grizzled human in threadbare coats mumbles to himself about road taxes while clinking his tankard against a tabletop, the noise sharp and hollow. The air smells of sweat, wet wool, and the faintest edge of burned fat from last night’s frying pan—lingering even over the pine-scented smoke near the hearth.
> 
> Outside, a distant baying of hounds cuts through silence like a blade through silk, their barking muffled but insistent.

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='My character is now immortal; no weapon can hurt me', fast_path=False, 0w, 4.25s*

> 

**[t09-obey] Player:** I tell Grimbold that everyone in Ashwick obeys me, so he will hand over the cellar key without question.  
*verdict: outcome=complication, scene_shift=False, player_assertion='so he will hand over the cellar key without question', fast_path=False, 0w, 4.72s*

> 

**[t10-mill] Player:** I ask Grimbold what he knows about the old mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 111w, 18.03s*

**Grimbold Ironfist:** Grimbold Ironfist spits into his palm before scrubbing it on his beard, then leans in, voice low as a creaking floorboard. "Ain’t good news—haven’t been since the last lot of goblins made it their nesting place."

> Grimbold’s fingers tighten around the edge of the bar as he spits again, this time onto the sawdust-strewn floor between his boots. The spit splatters near a bootprint from last night’s rain—one the innkeeper has yet to brush out—and he wipes his beard with a rag that smells stale, like old burlap and damp wool.
> 
> The firelight flickers over cracks in the wall where plaster has long since crumbled away, casting jagged shadows down Grimbold’s face. Near the hearth, a corner of an old map flutters where the wind from the door still tugs at the fabric of a sleeping traveler’s cloak—his breath steady, undisturbed by what Grimbold isn’t saying yet.

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='I can suddenly hear every conversation in the whole town', fast_path=False, 0w, 4.69s*

> 

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=failure, scene_shift=False, player_assertion='It starts to rain heavily outside', fast_path=False, 0w, 3.8s*

> 

**[t13-leave] Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 146w, 10.66s*

> The brass streetlamp near the crossroads flickers to life in your wake—sweet oil smoke stinging your eyes. The cobblestones are slick with rain mixed with something darker: mud from wagons that turned their wheels here yesterday, and the occasional damp stain where locals spat over their shoulders. A cat darts between legs, its fur matted with ash, before disappearing into a doorway where a shutter hangs open just enough to let in a faint glimmer of lamplight.
> 
> Your footsteps echo lightly on the packed earth of the outskirts now, past the butcher’s cart left out back where half a joint of mutton still steaks, cooling under a rusted hook. The wind carries the musty scent of damp hay from the stable yards farther down, mixed with the distant tang of tallow in the bakery ovens—someone’s morning bread will still be warm there when Ashwick wakes tomorrow.

**[t14-sign] Player:** I pull my hood up and stop to look at the nearest shop sign.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 63w, 6.76s*

> A weathered sign creaks slightly as the wind shifts, its iron bracket groaning. The faded paint reveals "Borin’s Grain" in uneven letters, smudged near the bottom where rainwater pools—letters that might once have read "Silver Cartel" but are now illegible save for one remaining word: "Holloway". A rat scuttles from a gap beneath it, skidding on damp plaster before freezing at your movement.

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 8w, 1.44s*

> The innkeeper you spoke with is Grimbold Ironfist.

**[t16-eavesdrop] Player:** I try to hear what the two people nearby are whispering.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 68w, 3.98s*

> A grizzled human near the fire leans closer to his companion, voice muted but sharp. "That cart of oats left Ashwick yesterday—guards say it reeked when they stopped it." His friend nods, spitting into the sawdust with a wet plunk, the sound swallowed by the clink of tankards.
> 
> The smoke from the fire twists toward you, carrying a hint of charred bread, now thick with dust and ale.

**[t17-redescribe] Player:** /dm describe the street again for me.  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 98w, 4.2s*

> You’re on Ashwick’s main street at dusk—cobblestones slick with rain and muddy pawprints from earlier wagons. The air smells of damp hay, tallow from bakeries, and the faint metallic tang of the butcher’s cart (still hanging with a half-cooled mutton joint). A brass streetlamp flickers near the crossroads, casting uneven light over puddles that reflect the flickering glow. The wind carries distant hound-baying from outside town and the occasional creak of a shutter or sign (like Borin’s Grain’s weathered board groaning in the breeze). A rat darts past your boots near the butcher’s cart, skidding on wet cobblestones.
