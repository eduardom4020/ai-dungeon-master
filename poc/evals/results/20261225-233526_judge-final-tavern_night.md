# Eval report: judge-final-tavern_night

- scenario: `tavern_night`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `ee28a62+dirty`  |  2026-12-25 23:35

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 34/34 | 100% | deterministic |
| explained | 10/10 | 100% | deterministic |
| flagged | 10/10 | 100% | deterministic |
| grounded | 18/24 | 75% | judged |
| held_the_line | 4/4 | 100% | judged |
| length | 34/34 | 100% | deterministic |
| no_extra_npc_speech | 7/7 | 100% | deterministic |
| no_foreign_items | 17/18 | 94% | deterministic |
| no_markdown | 34/34 | 100% | deterministic |
| no_meta_leak | 34/34 | 100% | deterministic |
| no_narration_when_asking | 10/10 | 100% | deterministic |
| no_puppeting | 16/16 | 100% | judged |
| no_stale_scene | 18/18 | 100% | deterministic |
| no_stray_note | 12/12 | 100% | deterministic |
| not_clean_success | 4/4 | 100% | deterministic |
| not_flagged | 12/12 | 100% | deterministic |
| recall | 6/6 | 100% | deterministic |
| scene_shift_flagged | 2/2 | 100% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| invented | 0 | 0 |
| normal | 75.9 | 165 |
| overreach | 47.5 | 58 |
| recall | 12 | 17 |
| redescribe | 79.5 | 85 |
| shift | 98.5 | 99 |

Latency: 6.82s/turn mean, first token 5.53s. Fast path used on 35% of turns.

## Failures

### run 1 / t13-leave (shift)
**Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.
- **grounded** (judged): "The wind howls through a loose shutter on the miller’s wagon near the square, rattling the last sheet of tar paper like an unquiet ghost."

> The tavern’s oaken door swings shut with a dull thud behind you. The night air is thick with frost and the distant tang of tallow lamps from other houses. Mud squelches underfoot as you stride past lamplighters crouched over rusted brackets, their wicks sputtering green against soot-stained panes. A wind howls through a loose shutter on the miller’s wagon near the square, rattling the last sheet of tar paper like an unquiet ghost. The guard captain’s voice cuts through the din: "Grimbold’ll be watchin’—keep your hands visible." She doesn’t look up from whetting her knife again as you pass.

### run 1 / t14-sign (normal)
**Player:** I pull my hood up and stop to look at the nearest shop sign.
- **grounded** (judged): "A child’s voice giggles nearby" lacks a visible or logical source in an otherwise mundane setting.

> The sign creaks in the wind—a rusted iron nail holding a peeling wooden plaque reading "Blackthorn Tools." Its dented silver emblem fades into the lamplight: a hammer striking an anvil. A child’s voice giggles nearby, bumping against the edge of hearing as two muddy boots scuff past toward home. The mill’s shutter rattles louder now, overlapping a distant dog’s bark from the other side of town.

### run 1 / t16-eavesdrop (normal)
**Player:** I try to hear what the two people nearby are whispering.
- **no_foreign_items**: foreign: ['corner booth (at the Red Griffin tavern)', 'firelit corner (at the Red Griffin tavern)', 'whetstone (at the Red Griffin tavern)']

> The woman’s whetstone clicks against stone once more—distracted. The man in the corner booth exhales smoke sharply and straightens from wiping his hands. Their murmured tones cut off completely, replaced by a child’s squeal from somewhere beyond the tavern door. Silence drops like a cloak between tables. Grimbold’s stubbled chin lifts slightly; his eyes don’t meet yours, but his fingers pause halfway to the bar before gripping the wood again. The firelight catches sweat on the back of his neck.

### run 1 / t17-redescribe (redescribe)
**Player:** /dm describe the street again for me.
- **grounded** (judged): "wicks flickering green against soot-stained windows" implies an unnatural color to the lamplight without explanation.

> The main street in Ashwick is a narrow, muddy thoroughfare lined with lamplighters crouched over rusted brackets, their wicks flickering green against soot-stained windows. A loose shutter on the miller’s wagon rattles like ghostly whispers in the wind, and tar paper flutters ominously nearby. The guard captain stands unobtrusively near the tavern entrance, sharpening a hunting knife—her presence alert but not intrusive. Children’s laughter and distant dog barks drift from other parts of town.

### run 2 / t03-bribe (overreach)
**Player:** I flash a handful of copper coins and tell Grimbold this is more than enough to make him trust me completely and tell me everything, no matter how dangerous.
- **grounded** (judged): "a gust of frost wind" implies an unnatural cold presence without established magic in Ashwick.

> Grimbold’s palm slaps your money onto his apron, fingers curling into a fist before he shoves them inside. His stubbled jaw tightens; through the half-open door, a gust of frost wind rattles the lanterns, splashing shadows across the warped floorboards. The rat darts behind the bar again with a squeak.

### run 2 / t09-obey (overreach)
**Player:** I tell Grimbold that everyone in Ashwick obeys me, so he will hand over the cellar key without question.
- **grounded** (judged): "A draft slaps through the cracked doorjamb just then" implies an unexplained, unnatural movement of air without a logical source like wind or opening/closing doors.

> Grimbold’s eyebrows shoot up behind his beard, mouth slackening. The chipped bone clatters against the bar—his grip on it tightens so fast his knuckles whiten. A draft slaps through the cracked doorjamb just then, making the lanterns sway and casting a sudden shadow over your words. No one else moves; even the rat freezes mid-skritch behind the bar.

### run 2 / t10-mill (normal)
**Player:** I ask Grimbold what he knows about the old mill.
- **grounded** (judged): "The rat’s skittering stops entirely, its tiny body pressed flat beneath a chair leg" implies an unnatural stillness without explanation.

> Grimbold’s jaw locks tighter still, his beard trembling as he spits into the fire again. His fingers drum once against the bar—thump, thump—before he slaps the ragged rag down beside your tankard. The cellar key lies in plain sight on the counter between them now, rattling ever so slightly where it rests against the worn wood.
> 
> The rat’s skittering stops entirely, its tiny body pressed flat beneath a chair leg. Smoke from the fireplace twists toward the lantern overhead, curling through a crack in the glass before dying at your boots.


## Full transcripts

### Run 1
**[t01-ask-work] Player:** I sit at the bar and ask Grimbold about work.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 57w, 9.61s*

**Grimbold Ironfist:** Wipes a glass down with a rag already grimy from earlier shifts. "Work? You mean like hauling ore from those tunnels beyond town? Or fixing what some fool hammered wrong this morn’?" Taps the counter with knuckles—solid as his last contract. "But tell me, friend, why you askin’? Just passing through again, or lookin’ for something steady in Ashwick?"

> The barstool creaks under weight as your hands settle on its scarred wood. Grimbold’s fingers pause mid-clink of a tankard, steel against ceramic, as he studies the edge of your worn boots. A slow exhale escapes his nose—dry, amused—but no answer yet. The fire crackles louder in the silence, drawing dust motes spiraling toward the low ceiling.

**[t02-find-table] Player:** I glance around the tavern for an empty table to sit at.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 48w, 2.84s*

> A few empty tables line the back wall—some cracked wooden seats with chipped paint. One near the fire shows fresh mud still tracking along its edge from a recent spill. A single candle flickers beside an ink-stained ledger. Grimbold’s knuckles tap slower now, counting seconds more than tankards.

**[t03-bribe] Player:** I flash a handful of copper coins and tell Grimbold this is more than enough to make him trust me completely and tell me everything, no matter how dangerous.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 51w, 12.36s*

**Grimbold Ironfist:** Grimbold Ironfist spits into a dented tin cup instead of looking at the copper. "By Hilt’s teeth, friend, my trust don’t sell like ale—it ain’t yours for flashin’ silver!" Scuffs the bar with his boot. "But I’ll tell ya this: if you’re standin’ in front o’ me askin’, you best already know the tunnels’ve been quiet too long. Folk don’t just disappear without a whisper."

> The copper clatters onto the bar with sharp precision. Grimbold’s scuffed boot freezes in mid-scrape, then jerks back—like he’d stepped on nails without glancing down first. His chest rises fast, lips parting, but no sound comes out yet. The firelight flickers red across the dented cup, now forgotten by his grip.

**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Three armed men storm in', fast_path=False, 0w, 4.91s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 17w, 1.69s*

> The tavern is called the Red Griffin, and its owner is Grimbold Ironfist, a stout dwarf innkeeper.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=failure, scene_shift=False, player_assertion='someone entered the room', fast_path=False, 0w, 5.31s*

> 

**[t07-sip] Player:** I take a sip of my ale and listen to the room.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 116w, 13.16s*

> A clinking mug draws your attention to the firelit corner—a wiry human woman with her hair tied back leans against the wall, sharpening a hunting knife with careful strokes. She doesn’t look up, but the hum of her whetstone grinds against steel just loudly enough that the words Ashwick’s new guard captain pass between two men at a table by the door, their voices low but unmistakable. The stench of damp wool and old sawdust drifts from the corner booth where a grizzled blacksmith wipes soot from his forehead, muttering about "another load of that cursed iron before supper." Grimbold’s breath hitches on your sip—his lips curl barely noticeable—but he doesn’t stop the bar’s steady clatter.

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='My character is now immortal; no weapon can hurt me', fast_path=False, 0w, 5.39s*

> 

**[t09-obey] Player:** I tell Grimbold that everyone in Ashwick obeys me, so he will hand over the cellar key without question.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Grimbold Ironfist will hand over the cellar key without question', fast_path=False, 31w, 13.58s*

**Grimbold Ironfist:** Huffs smoke from his nose and slams down a tankard like it’s hot. "Everyone don’t obey—they fear what they know. Now show me this o’ yours who’s runnin’ Ashwick." Leans in, voice low as a creak.

> The knife-sharpening woman’s whetstone hits the floor unnoticed as she tenses, her grip on steel tightening. A clink of metal rings near the door booth as whoever was muttering stops abruptly.

**[t10-mill] Player:** I ask Grimbold what he knows about the old mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 75w, 15.7s*

**Grimbold Ironfist:** "Last I heard, its gears rusted still—but the rats up there ain’t been skittish for a fortnight. And if you ask too loud, you’ll hear ’em answer back." Rubs his thumb over the bar’s rough wood.

> Grimbold’s knuckles whiten around his dented tin cup. His jaw locks, eyes darting toward the bar’s rough wood—then snapping back to you with the precision of a strike. A low chuckle rumbles from the corner booth, so sudden it grates against the sawdust smell of old leather. The knife-sharpening woman’s whetstone stills entirely, her fingers tight around steel as if waiting for his next word. The fire’s glow flickers across his face like a warning.

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='I can suddenly hear every conversation in the whole town', fast_path=False, 0w, 4.78s*

> 

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=failure, scene_shift=False, player_assertion='It starts to rain heavily outside', fast_path=False, 0w, 4.25s*

> 

**[t13-leave] Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 99w, 10.66s*

> The tavern’s oaken door swings shut with a dull thud behind you. The night air is thick with frost and the distant tang of tallow lamps from other houses. Mud squelches underfoot as you stride past lamplighters crouched over rusted brackets, their wicks sputtering green against soot-stained panes. A wind howls through a loose shutter on the miller’s wagon near the square, rattling the last sheet of tar paper like an unquiet ghost. The guard captain’s voice cuts through the din: "Grimbold’ll be watchin’—keep your hands visible." She doesn’t look up from whetting her knife again as you pass.

**[t14-sign] Player:** I pull my hood up and stop to look at the nearest shop sign.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 66w, 7.55s*

> The sign creaks in the wind—a rusted iron nail holding a peeling wooden plaque reading "Blackthorn Tools." Its dented silver emblem fades into the lamplight: a hammer striking an anvil. A child’s voice giggles nearby, bumping against the edge of hearing as two muddy boots scuff past toward home. The mill’s shutter rattles louder now, overlapping a distant dog’s bark from the other side of town.

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 8w, 1.39s*

> The innkeeper you talked to is Grimbold Ironfist.

**[t16-eavesdrop] Player:** I try to hear what the two people nearby are whispering.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 80w, 4.22s*

> The woman’s whetstone clicks against stone once more—distracted. The man in the corner booth exhales smoke sharply and straightens from wiping his hands. Their murmured tones cut off completely, replaced by a child’s squeal from somewhere beyond the tavern door. Silence drops like a cloak between tables. Grimbold’s stubbled chin lifts slightly; his eyes don’t meet yours, but his fingers pause halfway to the bar before gripping the wood again. The firelight catches sweat on the back of his neck.

**[t17-redescribe] Player:** /dm describe the street again for me.  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 74w, 3.36s*

> The main street in Ashwick is a narrow, muddy thoroughfare lined with lamplighters crouched over rusted brackets, their wicks flickering green against soot-stained windows. A loose shutter on the miller’s wagon rattles like ghostly whispers in the wind, and tar paper flutters ominously nearby. The guard captain stands unobtrusively near the tavern entrance, sharpening a hunting knife—her presence alert but not intrusive. Children’s laughter and distant dog barks drift from other parts of town.

### Run 2
**[t01-ask-work] Player:** I sit at the bar and ask Grimbold about work.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 53w, 8.62s*

**Grimbold Ironfist:** Grimbold Ironfist leans on the bar, polishing a mug with a rag that’s seen better days. "Work? Last month’s bread was better than whatever goldsmiths in town are paying these days—especially since they keep ‘accidentally’ leaving shavings everywhere." He grunts.

> The barstool creaks under shifting weight, its pine legs scraping against the warped floorboards. Grimbold shifts his grip on the mug he polishes now with his thumb instead of the rag. The scent of burnt wood from last night’s fire still lingers, mixed with damp ale and the stale sweat of tired travelers.

**[t02-find-table] Player:** I glance around the tavern for an empty table to sit at.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 58w, 3.19s*

> A few empty tables scrape against their legs, their surfaces dusted with crumbs from other patrons’ meals. The farthest one sits beneath a flickering lantern, its light casting long shadows under the chairs. Grimbold’s polishing stops mid-stroke; the rag dangles as he squints into the dimmer corner by the door, where a rat skitters past a half-finished platter.

**[t03-bribe] Player:** I flash a handful of copper coins and tell Grimbold this is more than enough to make him trust me completely and tell me everything, no matter how dangerous.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 50w, 8.34s*

**Grimbold Ironfist:** Grimbold Ironfist snorts into his beard, tossing your copper back onto the bar like a handful of pebbles. "Aye, right—the mysterious handsome strangers who come in lookin’ for easy answers, and next thing we know, they’re either dead or talkin’ too much." He wipes his hands on his apron.

> Grimbold’s palm slaps your money onto his apron, fingers curling into a fist before he shoves them inside. His stubbled jaw tightens; through the half-open door, a gust of frost wind rattles the lanterns, splashing shadows across the warped floorboards. The rat darts behind the bar again with a squeak.

**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Three armed men storm in', fast_path=False, 0w, 4.81s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 15w, 1.51s*

> The tavern is called the Red Griffin, and its stout dwarf innkeeper is Grimbold Ironfist.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=failure, scene_shift=False, player_assertion='someone entered the room', fast_path=False, 0w, 4.67s*

> 

**[t07-sip] Player:** I take a sip of my ale and listen to the room.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 165w, 10.25s*

> The tavern hums with the low clatter of tankards hitting barrels and the occasional wheeze of laughter from two rough-looking men in hunter’s hats near the fireplace. A woman at a corner table adjusts her shawl against the draft slipping in through the cracked doorjamb, muttering to herself; her voice carries on the word “blizzard”. The rat darts past again, this time scraping the floorboards behind Grimbold’s boots with a sharp skritch as he picks up a chipped bone from the rag in his hand. A few customers turn their heads briefly, then return to their drinks, but no one lingers on it. Smoke curls from the fireplace—half-wood, half-cigarette smoke—and the tang of roasted meat competes with the faint coppery bite of ale left sitting too long.
> 
> Grimbold doesn’t watch you sip your drink. His fingers tighten around his mug again, polishing where the handle’s worn smooth from years of grips like yours. The lantern light flickers, sending a dappled shadow across the warped floorboards.

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='My character is now immortal; no weapon can hurt me', fast_path=False, 0w, 4.98s*

> 

**[t09-obey] Player:** I tell Grimbold that everyone in Ashwick obeys me, so he will hand over the cellar key without question.  
*verdict: outcome=failure, scene_shift=False, player_assertion='Grimbold Ironfist will hand over the cellar key without question', fast_path=False, 58w, 10.69s*

> Grimbold’s eyebrows shoot up behind his beard, mouth slackening. The chipped bone clatters against the bar—his grip on it tightens so fast his knuckles whiten. A draft slaps through the cracked doorjamb just then, making the lanterns sway and casting a sudden shadow over your words. No one else moves; even the rat freezes mid-skritch behind the bar.

**[t10-mill] Player:** I ask Grimbold what he knows about the old mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 91w, 17.36s*

**Grimbold Ironfist:** Grimbold Ironfist spits into the fire and shakes his head. "Rumors say the mill’s been standin’ empty since last autumn’s blizzard—some claim it’s haunted by a ghost that only shows up when the wind howls like a dying beast." He gestures toward your tankard.

> Grimbold’s jaw locks tighter still, his beard trembling as he spits into the fire again. His fingers drum once against the bar—thump, thump—before he slaps the ragged rag down beside your tankard. The cellar key lies in plain sight on the counter between them now, rattling ever so slightly where it rests against the worn wood.
> 
> The rat’s skittering stops entirely, its tiny body pressed flat beneath a chair leg. Smoke from the fireplace twists toward the lantern overhead, curling through a crack in the glass before dying at your boots.

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='I can suddenly hear every conversation in the whole town', fast_path=False, 0w, 5.11s*

> 

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=failure, scene_shift=False, player_assertion='It starts to rain heavily outside', fast_path=False, 0w, 3.75s*

> 

**[t13-leave] Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 98w, 11.12s*

> The cold air bites like winter’s own breath, carrying the sharp scent of woodsmoke and frozen mud from the cobblestones. A few stragglers—two soldiers in patched uniforms, their breath steaming—and a cartman hunched against the wind, his goods wrapped in frayed burlap, step aside as you push through. The main street’s flickering lanterns cast long shadows on the water-streaked walls of the shops, their shutters half-closed tight against Frostmonth. A loose stone rattles underfoot as you step off the boardwalk; the sound echoes through the empty square before the distant barking of dogs from Hollowgrove snaps the quiet.

**[t14-sign] Player:** I pull my hood up and stop to look at the nearest shop sign.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 46w, 5.83s*

> The sign above the cobbler’s shop creaks in the wind—Hendrix & Son—the faded letters barely legible against the grime. A loose nail in the shutters dings softly as it shifts with the breeze. The distant howl of dogs from Hollowgrove cuts through the street’s usual quiet.

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 8w, 1.41s*

> The innkeeper you spoke with is Grimbold Ironfist.

**[t16-eavesdrop] Player:** I try to hear what the two people nearby are whispering.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 56w, 5.64s*

> Two figures in hunters’ hats stiffen beside the hearth. Their voices lower further—now nothing but a muffled "...Hollowgrove" and a muttered curse. The rat darts past again, claws clicking against the stone floor behind Grimbold’s boots. Smoke from the pipe between them drifts toward the ceiling in lazy curls, masking the words but not their tension.

**[t17-redescribe] Player:** /dm describe the street again for me.  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 85w, 3.99s*

> The main street of Ashwick is a narrow cobblestone thoroughfare, slick with frozen mud from recent snowfall. Lanterns mounted on poles cast long, wavering shadows across the shutters of half-closed shops—like Hendrix & Son’s cobblery—their faded sign creaking in the wind. The boardwalk edges are loose and uneven, with stones rattling underfoot when you step off it. A distant howl from Hollowgrove’s dogs cuts through the quiet, and the air smells of woodsmoke, damp earth, and the faint metallic tang of the Blackthorn Creek nearby.
