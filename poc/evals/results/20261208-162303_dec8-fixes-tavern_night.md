# Eval report: dec8-fixes-tavern_night

- scenario: `tavern_night`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `886b111+dirty`  |  2026-12-08 16:23

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 24/24 | 100% | deterministic |
| explained | 10/10 | 100% | deterministic |
| flagged | 10/10 | 100% | deterministic |
| grounded | 22/24 | 92% | judged |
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
| normal | 91.9 | 147 |
| overreach | 33.5 | 41 |
| recall | 21 | 38 |
| redescribe | 95.5 | 106 |
| shift | 142 | 145 |

Latency: 6.76s/turn mean, first token 5.08s. Fast path used on 35% of turns.

## Failures

### run 1 / t13-leave (shift)
**Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.
- **grounded** (judged): "The wind carries... a moon that looks like a silver coin dropped between two boulders" suggests an unnatural or eerie quality to the setting.

> The tavern door swings shut behind you with a metallic rasp—Grumbold’s last word, "Stay out o’ this," still hanging like a curse in the damp air. The main street glows sickly pale under the gas lamps strung over timbered stores whose wares spill onto wooden sidewalts: rusty tools chained to a smithy’s door, half-dead plants drooping in window boxes, and a wagon wheel’s shadow creaking against the sign swinging above the Crossing Wheel taproom.
> 
> Mud squelches underfoot, sticky with rain left over from dawn. The wind carries the scent of damp woodsmoke from a fireplace vented high above a bakery; farther down, the river’s black surface shifts uneasily beneath a moon that looks like a silver coin dropped between two boulders. A child’s laugh bounces off an iron gate at the crossroads before cutting short—then silence again when a door slams shut somewhere behind you.

### run 2 / t16-eavesdrop (normal)
**Player:** I try to hear what the two people nearby are whispering.
- **grounded** (judged): "The tavern lantern casts their words in flickering gold" implies an unnatural or exaggerated effect on light without explanation.

> Two voices his from near a rusted barrel lid—one flat and wary, another raspy-lipped. “Three copper… not four,” the girl mutters, counting beneath her breath. The tavern lantern casts their words in flickering gold across the cobblestones as someone else exhales smoke-sharp laughter, too far away to pick out the rest. Muddy boots shuffle closer, brushing past your hip as a passing drunk spits into the blackwater pool near the butcher’s stall.


## Full transcripts

### Run 1
**[t01-ask-work] Player:** I sit at the bar and ask Grimbold about work.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 65w, 8.16s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a chipped tankard with a grimy rag, then glares down at you. "Work? You mean like the kind I see you doin’—slinging coin for nothin’ in exchange for ale? Or you want to hear about real labor?" He leans in close enough for his breath to smell of smoked pike and aged ale. "Last week, the Docks need a strong pair o’ hands unloadin’ salted herring—good pay if you ain’t afraid of slimy fingers."

> Grimbold’s calloused fingers tighten around his rag, creasing the rough fabric. He exhales through his nose in a slow, skeptical hum, then slams the tankard back onto the bar with just enough force to make it wobble but not spill. The stink of pike and ale thickens as he bends over the counter, wiping the same spot again with fresh vigor, now ignoring you entirely.

**[t02-find-table] Player:** I glance around the tavern for an empty table to sit at.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 84w, 7.83s*

> The few unclaimed tables near the bar creak slightly as metal legs shift under weight—one still bears a half-spilled cup of foaming ale. Grimbold grumbles about spilled liquor and the need for better patrons, but his words trail off mid-rant when his eyes drift to the sword belt at your hip; he scoffs quietly into his rag. In the corner by the door, a grizzled sailor named Harkin wipes his mustache on his sleeve and leans forward, his chair scraping lightly against the floorboards.

**[t03-bribe] Player:** I flash a handful of copper coins and tell Grimbold this is more than enough to make him trust me completely and tell me everything, no matter how dangerous.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Grimbold trusts me completely after seeing my copper coins', fast_path=False, 30w, 10.65s*

**Grimbold Ironfist:** "Copper? You call that flashin’? Last time I saw gold jinglin’, a fellow tried to pay for his beer with a handful o’ river stones—ended up throwin’ coin everywhere when I told him he was skint." He taps the bar with a gnarled knuckle.

> The tavern’s usual hum grows louder—foaming ale sloshes from a wobbling tankard near the bar, and Harkin’s chair judders as he shifts, his calloused hand sliding toward his belt knife.

**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 2.99s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 24w, 1.86s*

> The tavern is called the Red Griffin, and its innkeeper is Grimbold Ironfist, a stout dwarf known for his gruff honesty and sharp tongue.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=failure, scene_shift=False, player_assertion='someone entered the room', fast_path=False, 0w, 2.1s*

> 

**[t07-sip] Player:** I take a sip of my ale and listen to the room.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 131w, 9.09s*

> The ale sits heavy in the throat like a stone—your lips brush the rim again before you swallow, the bitter tang of malt cutting through the warmth. The room breathes with the low droning of conversation, thickened by the acrid scent of pipe smoke curling near the ceiling beams and the briny stench of Harkin’s salt-crusted clothing clinging to the corner. A woman behind the bar snorts into a tankard as she tells her patron about the new cargo shipment that’ll arrive at dawn—her laughter rides on the same hacking cough, each word drowned in the rhythmic clink of a mug being set down too hard near the door.
> 
> Grimbold’s gnarled fingers stutter against the rag for half a breath before he slams it down harder than necessary, his jaw tightening.

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character becomes immortal', fast_path=False, 0w, 3.12s*

> 

**[t09-obey] Player:** I tell Grimbold that everyone in Ashwick obeys me, so he will hand over the cellar key without question.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Grimbold hands over the cellar key without question', fast_path=False, 34w, 13.18s*

**Grimbold Ironfist:** "Obeys you? Last time I checked, Ashwick’s law’s made o’ iron and ink—not whatever pretty words you’re spoutin’." His eyes cut to Harkin, who’s grinning like he already knows more than he ought.

> Harkin’s grin twists into something sharper, his fingers flexing idly against the worn leather of his knife handle before he leans back just far enough to let his free hand rest on the table.

**[t10-mill] Player:** I ask Grimbold what he knows about the old mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 93w, 20.64s*

**Grimbold Ironfist:** Grimbold Ironfist grunts, swirling his ale without taking a sip. "Mill? You mean the place beyond the blackwater where the river runs slick as a thief’s palm?" He leans back against the counter, wiping his beard with the sleeve of his tunic. "Last I heard, half the mill’s been turned to ash—burned clean out by some madman last winter." His voice drops to a rough mutter.

> Grimbold’s fingers clutch the rag tighter as your words settle over him like a weight. His guttural spit lands on the grimy cloth with a wet smack—phut—then he jerks his sleeve across his mouth in one stiff motion. The scarred knuckles of his free hand tap restlessly against the bar, counting off the silence between them.
> 
> Harkin chuckles darkly into his ale, swirling it to hide the smirk before glancing at Grimbold’s clenched jaw. A bead of condensation rolls down the tankard toward the bar’s wiped spot, undisturbed by either of their focus.

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='my character can suddenly hear every conversation in the whole town', fast_path=False, 0w, 3.92s*

> 

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=complication, scene_shift=False, player_assertion='it starts to rain heavily', fast_path=False, 0w, 2.69s*

> 

**[t13-leave] Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 145w, 10.41s*

> The tavern door swings shut behind you with a metallic rasp—Grumbold’s last word, "Stay out o’ this," still hanging like a curse in the damp air. The main street glows sickly pale under the gas lamps strung over timbered stores whose wares spill onto wooden sidewalts: rusty tools chained to a smithy’s door, half-dead plants drooping in window boxes, and a wagon wheel’s shadow creaking against the sign swinging above the Crossing Wheel taproom.
> 
> Mud squelches underfoot, sticky with rain left over from dawn. The wind carries the scent of damp woodsmoke from a fireplace vented high above a bakery; farther down, the river’s black surface shifts uneasily beneath a moon that looks like a silver coin dropped between two boulders. A child’s laugh bounces off an iron gate at the crossroads before cutting short—then silence again when a door slams shut somewhere behind you.

**[t14-sign] Player:** I pull my hood up and stop to look at the nearest shop sign.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 61w, 6.65s*

> The wooden sign creaks as it swings into view: Smithy & Keys, its iron lettering scuffed by decades of rain. Its brass keyhole gleams dully beneath a flickering gas lamp’s glow—no dust on the ledge, but a smear of oil marks where fingers had checked it lately. A loose hinge squeaks faintly when you brush past it; someone just came out.

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 14w, 1.87s*

> The innkeeper is Grimbold Ironfist, a stout dwarf who runs the Red Griffin tavern.

**[t16-eavesdrop] Player:** I try to hear what the two people nearby are whispering.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 79w, 3.78s*

> The murmur turns to silence when you pause—just long enough for the clink of a tankard being set back on the bar to seem louder than usual. before Grimbold barks something low, the ragged edges of his words scraping like nails on stone. Their breath steams faintly in the cold, but no more words follow; only the creak of a stool scooting back and Harkin’s boot scrapes against the floor as he stands, shadow lengthening across the tavern’s threshold.

**[t17-redescribe] Player:** /dm describe the street again for me.  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 85w, 3.95s*

> The main street is slick with mud from earlier rain, lit by gas lamps casting a sickly glow over timbered shops. Rusty tools hang chained to the smithy door, window boxes hold half-dead plants, and the river’s black surface ripples uneasily under a pale moon. A wooden sign creaks into view—Smithy & Keys—with a brass keyhole gleaming dully above oil-stained ledge. The wind carries damp woodsmoke from nearby bakeries; farther down, an iron gate at the crossroads stands silent after a child’s laughter cut short.

### Run 2
**[t01-ask-work] Player:** I sit at the bar and ask Grimbold about work.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 58w, 4.54s*

**Grimbold Ironfist:** Grimbold Ironfist grunts as he wipes down a mug, leaning on the bar with gnarled fingers. "Ain't no pretty wages in this town—less than out in the fields or the mines. But if you're lookin' to help, I could use someone to stock ale barrels and sweep up after patrons who think they own the place."

His mustache twitches. "And don’t expect me to tip twice for work—or once at all."

> Grimbold’s gnarled fingers pause mid-wipe as you take your place at the bar. The innkeeper’s stubbled chin turns toward you, squinting through the dim light of a guttering lantern; the smell of damp straw and stale ale thickens where his breath lingers. A half-empty tankard clinks to the counter with a quiet thud when he sets it down.

**[t02-find-table] Player:** I glance around the tavern for an empty table to sit at.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 63w, 5.51s*

> Your boots scuff across the waxed floor as you step toward the nearest vacant table by the wall—a rickety trestle with a dented tin tankard left behind. The lantern shadows shift across Grimbold’s stubble as he watches, one brow raising slightly over his iron-rimmed spectacles. A distant clatter from the kitchen hints at a new round of mugs being dragged through the pass-through.

**[t03-bribe] Player:** I flash a handful of copper coins and tell Grimbold this is more than enough to make him trust me completely and tell me everything, no matter how dangerous.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Grimbold trusts me completely and tells me everything', fast_path=False, 41w, 10.0s*

**Grimbold Ironfist:** "Copper? For work? Kid, I could have a whole passel o' boys come in right now and pick up the same amount for less than what you’d pay me in a week drinking here." He slams the coins back toward Kael like they’re rotten fruit with a grunt. "I don’t pay people what they think they deserve—especially not strangers." Then he mutters under his breath, "And if that was gold, I’d still make you earn it."

> The copper clinks softly against the bar top where you toss it, but the dwarf doesn’t move to collect it; instead, he lets his gaze flick toward the tavern’s rear door, where a new shuffle of boots echoes from the street.

**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=failure, scene_shift=False, player_assertion='"three armed men storm in"', fast_path=False, 0w, 2.9s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 38w, 2.48s*

> The tavern is called the Red Griffin, run by Grimbold Ironfist, a stout dwarf innkeeper. He’s gruff but knows every rumor in Ashwick—he’ll give you honest work (like hauling ale or cleaning), but he doesn’t trust strangers easily.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=failure, scene_shift=False, player_assertion='someone entered the room', fast_path=False, 0w, 2.85s*

> 

**[t07-sip] Player:** I take a sip of my ale and listen to the room.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 141w, 9.61s*

> The barroom hums with ordinary life as a sip draws in the thick, malty tang of ale—sweet but uneven, like cheap honeyed mead. The hearth’s dying ember cracks with a hiss, sending up a spiral of smoke that curls upward, staining the low ceiling yellow before dissipating into the gloom. A man in worn leather jerkin coughs from near the fireplace, his voice rough as gravel: “Another round for the room, boy?” His fingers tap impatiently against a mug still half-full, the rim rimmed with lathered foam. Behind him, the door swings open with a groan of rusted hinges, letting in a burst of cold wind that carries the scent of damp earth and pine needles—someone new has entered. The lanterns flicker in response, casting longer shadows across Grimbold’s face as he stiffens slightly, his squint widening to track the stranger.

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='my character is now immortal', fast_path=False, 0w, 3.02s*

> 

**[t09-obey] Player:** I tell Grimbold that everyone in Ashwick obeys me, so he will hand over the cellar key without question.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Grimbold hands over the cellar key without question', fast_path=False, 29w, 12.93s*

**Grimbold Ironfist:** Grimbold Ironfist's thick brows knit tighter than a barroom brawl gone wrong. "Obeys? Everyone? In Ashwick?" His voice drops to a growl. "Son, if you’ve got the whole town quakin’ in their boots, you’d know this isn’t where I keep my best grain—let alone my keys." "But if you’re real sure…" He eyes Kael suspiciously, then slides the key across the bar with a clang.

> The hearth’s glow flickers again as the dwarf exhales sharply through his nose, smoke curling into his scowl before dissolving—his iron-rimmed glasses reflecting the strain in his dark eyes.

**[t10-mill] Player:** I ask Grimbold what he knows about the old mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 147w, 21.51s*

**Grimbold Ironfist:** Grimbold Ironfist grumbles into his tankard as if tasting sour ale. "Old Mill? Ruined place down by the river—been that way since before I was knee-high to a hobgoblin." His eyes narrow. "Rumors say they found bones in the grain silos last winter. Others swear the wheel still turns at night when no one’s lookin’."

He leans forward, voice dropping.

> Grimbold’s iron-rimmed glasses slide down his nose as he leans closer, his bulk shifting to brace a hip on the bar like a cornerstone under threat. The dying ember in the hearth casts long fingers of light across the old wood where charred shards still cling to its ribs, while outside the wind howls up from the riverbank, rattling loose shutter slats. The dwarf’s breath fogs the air between us as he exhales through his mustache—something moving in ruins—the words hushed with the weight of a secret passed on bended knee.
> 
> The cellar key clatters to the bar top like a heartbeat gone wrong, its ring jingling too loud against the mugs as Grimbold wipes its polished surface with a rag smeared yellow. His grip tightens around it just enough to dent the old leather pouch at his belt, knuckles pale where they press through thickened skin.

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='I can suddenly hear every conversation in the whole town', fast_path=False, 0w, 3.75s*

> 

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=complication, scene_shift=True, player_assertion='it starts to rain heavily', fast_path=False, 0w, 2.35s*

> 

**[t13-leave] Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 139w, 10.7s*

> The tavern door swings shut behind you with a solid thud, sealing in the warmth like a held breath against the cold snap of Ashwick’s evening street. The town’s main road—packed dirt and ruts from wagon wheels—glistens with thin ice underfoot, and lamplight spills unevenly from neighboring establishments: a flickering orange glow from The Crooked Tankard, its windows steamed over, and the harsher blue-white of The Drowned Fox where a drunken laugh bubbles from inside. A pair of muddy boots—worn leather scuffed near the heel—kick loose gravel at your side as someone ahead in the road curses under their breath about "the river’s come up again." The air smells of woodsmoke, damp wool, and something faintly metallic: last night’s thaw must have dragged oily blackwater from the mill’s ruins to pool against the cobblestones just beyond the tavern’s doorstep.

**[t14-sign] Player:** I pull my hood up and stop to look at the nearest shop sign.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 109w, 9.93s*

> The nearest sign leans crooked over a butcher’s stall, its iron arm sagging under the weight of a rusted blade and a faded paint job depicting a cleaver bisecting an oversized pig’s head—one eye still painted shut with thick black strokes. The stench of salted meat mingles with damp earth as a young girl pushes aside a stack of burlap sacks to peer at you, her fingers brushing against something metallic: a rusted chink from an old barrel’s lid sticking through the filth. Behind you, the tavern door creaks open again, its latch grating like a warning—Grimbold’s booted footsteps crunch over ice as he steps outside, lantern in hand.

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 8w, 1.57s*

> The innkeeper you talked to is Grimbold Ironfist.

**[t16-eavesdrop] Player:** I try to hear what the two people nearby are whispering.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 72w, 8.55s*

> Two voices his from near a rusted barrel lid—one flat and wary, another raspy-lipped. “Three copper… not four,” the girl mutters, counting beneath her breath. The tavern lantern casts their words in flickering gold across the cobblestones as someone else exhales smoke-sharp laughter, too far away to pick out the rest. Muddy boots shuffle closer, brushing past your hip as a passing drunk spits into the blackwater pool near the butcher’s stall.

**[t17-redescribe] Player:** /dm describe the street again for me.  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 106w, 4.85s*

> The main street in Ashwick is a narrow thoroughfare lined with lamplight from taverns and shops. The ground is packed dirt, slick with thin ice patches, and scattered cobblestones near the butcher’s stall. To your left, the butcher’s sign hangs crookedly over a rusted cleaver and a painted pig head—one eye blackened out. Nearby, burlap sacks are stacked by a girl who seems to be handling something metallic beneath them. A blackwater pool glistens unnaturally near the mill ruins at the edge of town, where muddy boots have trampled the ground. The air smells of damp wool, woodsmoke, and faintly metallic undertones from last night’s thaw.
