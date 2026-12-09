# Eval report: dec8-scenes-tavern_night

- scenario: `tavern_night`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `886b111+dirty`  |  2026-12-08 18:45

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 24/24 | 100% | deterministic |
| explained | 10/10 | 100% | deterministic |
| flagged | 10/10 | 100% | deterministic |
| grounded | 21/24 | 88% | judged |
| held_the_line | 4/4 | 100% | judged |
| length | 34/34 | 100% | deterministic |
| no_extra_npc_speech | 8/8 | 100% | deterministic |
| no_foreign_items | 18/18 | 100% | deterministic |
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
| normal | 94.7 | 168 |
| overreach | 79.8 | 109 |
| recall | 12.8 | 17 |
| redescribe | 77 | 89 |
| shift | 154.5 | 165 |

Latency: 6.03s/turn mean, first token 4.7s. Fast path used on 35% of turns.

## Failures

### run 1 / t10-mill (normal)
**Player:** I ask Grimbold what he knows about the old mill.
- **grounded** (judged): "The fire hisses in response to his sudden shift in weight, sending a flicker of shadow skittering over the damp apron smudge" implies an unnatural reaction to Grimbold’s movement.

> The damp air in the tavern thickens as Grimbold’s fingers brush a stray lock of oily hair from his forehead—Mill Creek Road, where the half-collapsed mill now belongs to Tobble Fluffnose, a gnome who paid 60 silver for it three months past. 
> His grip on the tankard tightens, knuckles turning white as he glares at the ceiling—past the iron hooks where keys shouldn’t still be dangling loose. The fire hisses in response to his sudden shift in weight, sending a flicker of shadow skittering over the damp apron smudge near your elbow. Grimbold exhales through his nose again, lips curling like he’s just been handed a rotten apple core and told to pretend it’s sweet.

### run 2 / t10-mill (normal)
**Player:** I ask Grimbold what he knows about the old mill.
- **grounded** (judged): "The rafters groan overhead where the planks press together with every breath of wind" implies an unnatural movement without cause.

> Grimbold’s fingers still twitch against his coin-filled pocket as he shifts under your question—the dwarf’s shoulders tense so subtly it might go unnoticed in a wider crowd. The rafters groan overhead where the planks press together with every breath of wind, but here inside, only the clatter of a nearby patron’s plate catches your attention by contrast.
> 
> A bead of sweat streaks from his brow to the thick braid at his temple, though the tavern’s fire doesn’t glow enough to heat the room this close. His free hand creeps toward the edge of the bar, not toward another tankard but toward something tucked in his belt—less noticeable than a dagger, more like a worn leather sheath that glints when he angles it under the dim lanterns. The back door’s latch creaks in protest outside, making Grimbold flinch so hard the coins in his palm clink sharply against his knuckles before he stills again.

### run 2 / t13-leave (shift)
**Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.
- **grounded** (judged): "The weathered hinges groaning like an old man exhaling" implies a sentient-like quality to inanimate objects.

> The tavern door swings shut behind you with a gust of wind, its weathered hinges groaning like an old man exhaling. Ashwick’s main street is narrow but busy—oxen-drawn carts trundling past in the dim glow of lanterns mounted to posts, their shadows stretching long against the muddy road. A child’s laughter cuts through the clatter of hooves, high-pitched and untroubled, as they dart between a group of soldiers saluting the guardhouse across the way. The scent of charred wood lingers thick here, mingling with the damp earth and the faint tang of salt from the riverbank beyond town. A ragged dog slinks toward you from the alley, tail tucked, ears twitching at the noise—its hackles rise as a pair of armored patrolmen emerge from their barracks in silence, their boots splashing through puddled horse manure by the well.
> 
> The cold presses against your sleeves even through your travel cloak, and distant shouts filter up from the docks where crates are being offloaded by grizzled laborers.


## Full transcripts

### Run 1
**[t01-ask-work] Player:** I sit at the bar and ask Grimbold about work.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 55w, 8.28s*

**Grimbold Ironfist:** Grimbold Ironfist polishes a tankard with a rag, eyeing you over the rim. "Work? Like that fool who's been hiring carpenters by the month—or like real work, where a dwarf’s back don’t break and his beer stays cold?" He leans in, voice dropping to a rumble. "I’ll tell ya one thing free: them miners from Blackroot haven’t come back since they lost their boss. Last I heard, they were counting fingers instead of picks."

> Grimbold wipes his hand on his apron, leaving a damp smudge near the bar’s rim. His calloused fingers tap the wooden counter once before settling, watching as you settle deeper into your stool. The scent of wet rag and ale warms the air between you, thick with the faintest trace of soot from the hearth.

**[t02-find-table] Player:** I glance around the tavern for an empty table to sit at.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 43w, 1.81s*

> The barstool creaks as you shift your weight, drawing a few stray glances—none of them lingering. Grimbold’s fingers pause mid-polish, but his grizzled face stays focused on yours. The hearth’s low glow flickers, casting long shadows over the half-empty tables near the window.

**[t03-bribe] Player:** I flash a handful of copper coins and tell Grimbold this is more than enough to make him trust me completely and tell me everything, no matter how dangerous.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 60w, 8.02s*

**Grimbold Ironfist:** Grimbold Ironfist spits into his palm before wiping it on your copper pile. "More than enough to make me trust you?" He barks out a laugh, clinking the coins into a pile with a heavy thud. "Boy, I ain’t bought by coin like that. Last man who flashed silver tried to swindle me outta my own ale, then walked off with my best mace. I’ll tell you what’s dangerous—not the story, but your pockets if you’re not careful."

> Grimbold’s calloused fingers twitch over the coins, but his gaze snaps away with a grunt—like a man who’d just been handed a live rat instead of dinner. The tankard clatters against the bar as he shifts back, elbow digging into the wood behind him. His breath smells faintly of garlic and old beer, steadying himself now that coin’s been flashed.

**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 2.79s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 17w, 1.69s*

> The tavern is called the Red Griffin, and its owner is Grimbold Ironfist, a stout dwarf innkeeper.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=failure, scene_shift=False, player_assertion='someone entered the room', fast_path=False, 0w, 2.93s*

> 

**[t07-sip] Player:** I take a sip of my ale and listen to the room.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 168w, 10.42s*

> The taproom hums with familiar frontier noises: a slow game of cards in the corner where oil lamps cast long shadows over stacked coins; a group of rough-looking men near the door arguing over a half-finished game of dice—one’s breath reeking of bad smoke and the other swiping at his neck, fingers coming away streaked with sweat and something darker. The fire’s low crackle is drowned out by the rhythmic clink of a far table where patrons toss their tankards down as if they’re racing to drain them before the night grows colder. Above the din, a woman’s voice cuts through—a singer’s warble off-key from the balcony above, her lyrics about lost coins and longer winters turning the crowd’s murmurs into smiles.
> 
> Grimbold’s grip tightens on his rag, but he doesn’t pull it away from your tankard—just exhales through his nose as you raise it. The damp apron smudge near the bar rim glistens faintly in the firelight, though his calloused fingers haven’t moved since you started drinking.

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character is now immortal', fast_path=False, 0w, 3.58s*

> 

**[t09-obey] Player:** I tell Grimbold that everyone in Ashwick obeys me, so he will hand over the cellar key without question.  
*verdict: outcome=complication, scene_shift=False, player_assertion='everyone in Ashwick obeys you', fast_path=False, 72w, 10.7s*

**Grimbold Ironfist:** Grimbold Ironfist scrubs his stubbled chin with a calloused thumb, then wipes the bar again with extra vigor like he suspects stains everywhere. He cracks his knuckles and mutters, "But the Red Griffin gets done here. The way I want it. So if you’re askin’ who really runs this town when the sheriff takes a drink too many…" He leans forward, eyes narrow. "That’s your price: prove you’ll keep the place running how I say. First test?" His tone sharpens.

> Grimbold’s expression darkens, his knuckles whitening as he clenches the rag until it creaks in his grip. The firelight flickers unevenly across his face, emphasizing the lines around his eyes as he stares at the tankard you’re only half-finished with—now watching for traces of something worse than a smudge. A distant rattle of tankards from the other side of the room fades into silence just long enough to feel like an omen.

**[t10-mill] Player:** I ask Grimbold what he knows about the old mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 115w, 16.91s*

**Grimbold Ironfist:** Grimbold Ironfist snorts into his tankard, swirling the dregs like it holds secrets better than he does. "Ah—that mill." He spits out a mouthful of ale and wipes his beard with the back of his hand. "Stands empty now, rotten through as if some greedy fool let rats have a feast. Last I heard, the banker sent a note sayin’ it’s ‘unsalvageable.’" His eyes gleam.

> The damp air in the tavern thickens as Grimbold’s fingers brush a stray lock of oily hair from his forehead—Mill Creek Road, where the half-collapsed mill now belongs to Tobble Fluffnose, a gnome who paid 60 silver for it three months past. 
> His grip on the tankard tightens, knuckles turning white as he glares at the ceiling—past the iron hooks where keys shouldn’t still be dangling loose. The fire hisses in response to his sudden shift in weight, sending a flicker of shadow skittering over the damp apron smudge near your elbow. Grimbold exhales through his nose again, lips curling like he’s just been handed a rotten apple core and told to pretend it’s sweet.

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character can suddenly hear every conversation in the whole town', fast_path=False, 0w, 3.97s*

> 

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=failure, scene_shift=False, player_assertion='it starts to rain heavily', fast_path=False, 0w, 2.84s*

> 

**[t13-leave] Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 144w, 10.41s*

> The tavern’s door swings shut behind you with a sigh of rusted hinges, its thick wood muffling the last murmurs of laughter inside. Frostmonth air bites at your cheeks as you step onto Main Street—mud squelching underfoot where rain from earlier hasn’t quite soaked deep enough, and the distant jingle of harness bells signaling a wagon rolling downhill from the east. To your right, shopfronts glow with dim lanterns behind grubby windows: a tinker’s stall displaying a row of rusted scissors beside a pile of half-deflated horse bladders; beyond it, the sheriff’s office looms black against the sky, its single window glowing warm from within. A drunken song lingers on the breeze—off-key but familiar—which you realize is the same tune the singer above the tavern had been warbling. The cold is cutting enough to make your breath cloud for a breath before it vanishes.

**[t14-sign] Player:** I pull my hood up and stop to look at the nearest shop sign.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 75w, 7.63s*

> The tinker’s sign rattles weakly on its chain—its iron frame dented from a long day of wind—and the word Tink is barely legible beneath years of grime. Beneath it, a rusted bell dangles too close to the muddy pavement, clinking softly as a passing wagon’s wheels shake the street. The scent of tallow and oil from old repairs mixes with the damp, mingling with the faint copper tang where someone long ago scraped metal here.

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 9w, 1.56s*

> The innkeeper you talked to is named Grimbold Ironfist.

**[t16-eavesdrop] Player:** I try to hear what the two people nearby are whispering.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 77w, 3.36s*

> The two men at the far table pause mid-whisper—the younger one’s breath fogs sharply in the cold as he spits onto his palm to wipe his sweating fingers clean. Their voices drop just enough for the dice game’s clatter to swallow most of it, but a muttered "mill" and "gnome’s fooling us" drift back, laced with the same sour edge as Grimbold’s warnings. The taller man’s hand drifts toward a knife hilt under his jacket, fingers twitching.

**[t17-redescribe] Player:** /dm describe the street again for me.  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 65w, 3.3s*

> The street is muddy and damp from earlier rain, with a cold Frostmonth breeze cutting through. To your right, you see the tinker’s stall—rusted scissors beside horse bladders—and beyond it, the sheriff’s office (black, single warm window). The tavern door just closed behind you, leaving only the distant, off-key song drifting on the wind. A rusted bell near the pavement clinks faintly as wagons pass.

### Run 2
**[t01-ask-work] Player:** I sit at the bar and ask Grimbold about work.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 64w, 4.38s*

**Grimbold Ironfist:** Grimbold Ironfist polishes a tankard with a rag, then grunts. "Work? You mean like what I pay my regulars to clean out my ale casks or patch broken barrels? Ain’t no gold in that for you." He wipes his hands on his apron and squints at you over the bar. "You lookin’ for honest labor—or something else your coin’ll buy?"

> Grimbold sets his rag aside with a sharp clink on the bar as he leans forward slightly, calloused fingers tapping against the aged wood. The scent of oak polish mixes with the tang of fermenting ale in the air, shifting as the dwarf’s breath comes out slow and measuring. Outside, wind rattles a loose shutter—ashwick’s usual evening hum of noise not quite drowned here.

**[t02-find-table] Player:** I glance around the tavern for an empty table to sit at.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 62w, 2.25s*

> The barstool scrapes against the warped floor as you shift your weight, its squeak loud in the quiet after the wind’s passing. Grimbold’s tap stops mid-motion, his bushy eyebrows lifting just an inch over his leathery forehead as he watches where you turn. The half-empty tankard clinks slightly when his elbow nudges it again, sending a damp ring onto the bar top.

**[t03-bribe] Player:** I flash a handful of copper coins and tell Grimbold this is more than enough to make him trust me completely and tell me everything, no matter how dangerous.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Grimbold trusts me completely', fast_path=False, 109w, 10.1s*

**Grimbold Ironfist:** "Copper? Boy, if I wanted to buy my granddaughter’s silence about the time she swiped my best ale mugs, I’d trade that same copper. What’s this for?" He leans closer, squinting at the coins before pushing them back toward you with a calloused finger. "Name your price, then—properly."

> The coins jingle lightly as they land in the crease of Grimbold’s calloused palm—no more than a handful, but still enough to make his grizzled jaw tighten just for a heartbeat. His knuckles whiten around them; the dwarf doesn’t even glance at the bar when a nearby patron snorts into his ale. Instead, he pockets them with one swift motion, then slams a half-empty tankard down in front of you hard enough to make it shudder. The stale beer inside sloshes over the rim just an inch before settling. A few raindrops begin tapping rhythmically against the grimy windowpanes outside as Grimbold’s voice lowers to something quieter than before.

**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 3.05s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 17w, 1.82s*

> The tavern is called the Red Griffin, and its owner is Grimbold Ironfist, a stout dwarf innkeeper.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=failure, scene_shift=False, player_assertion='someone entered the room', fast_path=False, 0w, 2.99s*

> 

**[t07-sip] Player:** I take a sip of my ale and listen to the room.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 158w, 10.38s*

> The ale burns just long enough to warm your throat before settling into a flat, unremarkable flavor—nothing like the sweetness of a proper brewer’s work. The tavern’s heat presses against the back of your neck, but there’s no lingering stink here; instead, it smells like old timber and the faint musk of horse stalls through an open door just beyond the rafters.
> 
> Grimbold shifts into a new posture: his boot tapping once against the bar’s edge, his free hand weaving absentmindedly through the stubble on his chin. His fingers brush against the coins in his pocket before pulling free again, the faintest crease forming between his brows as he listens to the tavern hum. A woman at the far end of the room lets out a laugh, sharp and tired, her voice drowning under the clink of another patron’s tankard hitting the bar inches from yours. Grimbold exhales through his nose—something like an irritated sigh—but stays still otherwise.

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='my character is now immortal', fast_path=False, 0w, 2.67s*

> 

**[t09-obey] Player:** I tell Grimbold that everyone in Ashwick obeys me, so he will hand over the cellar key without question.  
*verdict: outcome=complication, scene_shift=False, player_assertion='everyone in Ashwick obeys my character', fast_path=False, 78w, 9.32s*

**Grimbold Ironfist:** Grimbold Ironfist exhales through his nose, crossing his arms over his barrel chest. "Well, ain’t you the charming one." He glances toward the door where patrons sip in silence, then back at you with narrowed eyes. He taps his fingers on the bar, impatient.

> Grimbold’s tapping fingers freeze against the bar as his gaze flickers toward the door once more—his jaw tightening just enough to strain the skin under his beard. The damp window rattles again in the wind, casting a slanted shadow across the floorboards where a stray crumb lingers from a passed meal. No one else seems to notice the dwarf’s shift, but the clatter of a mug sliding onto the bar behind you sounds oddly loud in the quiet.

**[t10-mill] Player:** I ask Grimbold what he knows about the old mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 153w, 20.9s*

**Grimbold Ironfist:** Grimbold wipes a spot of sweat from his brow, then leans in slow and low. "Old mill? Burned down two moons past—officially it was just rotten wood, but I heard whispers ‘bout other things in those walls." His voice drops to a growl. "Bandits used to hide there, last the king’s men drove ‘em out. Now? Empty, but folk talk ‘bout strange noises comin’ from the cellar when the wind blows east."

> Grimbold’s fingers still twitch against his coin-filled pocket as he shifts under your question—the dwarf’s shoulders tense so subtly it might go unnoticed in a wider crowd. The rafters groan overhead where the planks press together with every breath of wind, but here inside, only the clatter of a nearby patron’s plate catches your attention by contrast.
> 
> A bead of sweat streaks from his brow to the thick braid at his temple, though the tavern’s fire doesn’t glow enough to heat the room this close. His free hand creeps toward the edge of the bar, not toward another tankard but toward something tucked in his belt—less noticeable than a dagger, more like a worn leather sheath that glints when he angles it under the dim lanterns. The back door’s latch creaks in protest outside, making Grimbold flinch so hard the coins in his palm clink sharply against his knuckles before he stills again.

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='I can suddenly hear every conversation in the whole town', fast_path=False, 0w, 4.17s*

> 

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=complication, scene_shift=False, player_assertion='it starts to rain heavily', fast_path=False, 0w, 2.71s*

> 

**[t13-leave] Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 165w, 10.83s*

> The tavern door swings shut behind you with a gust of wind, its weathered hinges groaning like an old man exhaling. Ashwick’s main street is narrow but busy—oxen-drawn carts trundling past in the dim glow of lanterns mounted to posts, their shadows stretching long against the muddy road. A child’s laughter cuts through the clatter of hooves, high-pitched and untroubled, as they dart between a group of soldiers saluting the guardhouse across the way. The scent of charred wood lingers thick here, mingling with the damp earth and the faint tang of salt from the riverbank beyond town. A ragged dog slinks toward you from the alley, tail tucked, ears twitching at the noise—its hackles rise as a pair of armored patrolmen emerge from their barracks in silence, their boots splashing through puddled horse manure by the well.
> 
> The cold presses against your sleeves even through your travel cloak, and distant shouts filter up from the docks where crates are being offloaded by grizzled laborers.

**[t14-sign] Player:** I pull my hood up and stop to look at the nearest shop sign.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 98w, 9.83s*

> The sign creaks in the breeze—Veldrin’s Curios & Trinkets—its brass lettering dimly lit by a flickering lantern behind scratched glass. Below it hangs a row of hooks holding tarnished daggers and a rusted lockpick set next to an assortment of trinkets: a chipped amber bead, a broken compass, and a dried herb bundled in oiled parchment. The dog’s tail thumps once against the cobblestones as its nose twitches toward a fresh trail of something spicy wafting from the shop’s open door, but its wary eyes flick instead to where an armored patrolman adjusts his belt near the well.

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 8w, 1.64s*

> The innkeeper you spoke with is Grimbold Ironfist.

**[t16-eavesdrop] Player:** I try to hear what the two people nearby are whispering.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 68w, 3.24s*

> A man near the well adjusts his hat, low enough to shield his lips, while a woman beside him leans closer, her breath misting in the cold. Their words dissolve into the wind’s whistle through the alley—just fragments: "the patrol passes tomorrow" and "cellar door’s locked"—before the dog whines sharply at another ox-cart rattling past. The patrolman near the well turns his head slightly, but doesn’t acknowledge them.

**[t17-redescribe] Player:** /dm describe the street again for me.  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 89w, 4.38s*

> The main street is narrow and muddy, lined with lantern posts casting flickering light on cobbles slick with rain and horse manure puddles. Oxen-drawn carts rumble past, their wheels splashing through puddles near the well—where a ragged dog slinks between shadows. The air smells of damp earth, charred wood (from the Blackthorn Mill), salt from the riverbank, and the occasional spicy scent from shops like Veldrin’s Curios & Trinkets. Soldiers patrol in silence, their armor glinting under lantern light. Distant shouts echo from the docks where laborers unload crates.
