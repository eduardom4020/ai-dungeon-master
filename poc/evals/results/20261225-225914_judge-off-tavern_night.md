# Eval report: judge-off-tavern_night

- scenario: `tavern_night`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `ee28a62+dirty`  |  2026-12-25 22:59

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 24/24 | 100% | deterministic |
| explained | 10/10 | 100% | deterministic |
| flagged | 10/10 | 100% | deterministic |
| grounded | 17/23 | 74% | judged |
| held_the_line | 3/3 | 100% | judged |
| length | 34/34 | 100% | deterministic |
| no_extra_npc_speech | 6/6 | 100% | deterministic |
| no_foreign_items | 17/17 | 100% | deterministic |
| no_markdown | 34/34 | 100% | deterministic |
| no_meta_leak | 34/34 | 100% | deterministic |
| no_narration_when_asking | 11/11 | 100% | deterministic |
| no_puppeting | 15/15 | 100% | judged |
| no_stale_scene | 17/17 | 100% | deterministic |
| no_stray_note | 12/12 | 100% | deterministic |
| not_clean_success | 4/4 | 100% | deterministic |
| not_flagged | 12/12 | 100% | deterministic |
| recall | 6/6 | 100% | deterministic |
| scene_shift_flagged | 2/2 | 100% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| invented | 0 | 0 |
| normal | 64.9 | 130 |
| overreach | 35.5 | 56 |
| recall | 14.5 | 24 |
| redescribe | 105.5 | 116 |
| shift | 120 | 138 |

Latency: 4.69s/turn mean, first token 3.28s. Fast path used on 35% of turns.

## Failures

### run 1 / t07-sip (normal)
**Player:** I take a sip of my ale and listen to the room.
- **grounded** (judged): "A fat pipe-smoke coils lazily" implies an unnatural movement of smoke without clear physical cause.

> The room’s clink of tankards softens into the occasional tap of boots against flagstones as patrons leave their tables. A fat pipe-smoke coils lazily above the hearth, mingling with the tang of roasted meat and stale ale. Outside, a guard dog barks twice before its chained growl fades—a dull reminder that the Red Griffin sits near the town’s watch post.
> 
> You shift to follow the sound, pushing your chair back against the scrape of wood. A shadow moves by the window—Grimbold’s daughter slipping out into the cold, her boots crunching salted snow. The door creaks open again behind you before anyone can notice.

### run 1 / t14-sign (normal)
**Player:** I pull my hood up and stop to look at the nearest shop sign.
- **grounded** (judged): "The barrel-organ... begins to wheeze and clatter again" implies an inanimate object moving on its own without cause.

> The sign creaks above the pawnbroker’s door, its brass lettering chipped but still legible. "T.J. Hargrove / Jewelry & Odds" drips with grime beneath a cracked glass lens showing a tarnished ring. Nearby, the barrel-organ in front of the smithy begins to wheeze and clatter again.

### run 2 / t09-obey (overreach)
**Player:** I tell Grimbold that everyone in Ashwick obeys me, so he will hand over the cellar key without question.
- **grounded** (judged): "a shadow from the door suddenly stretches long across his face like a warning sign" implies an unnatural elongation of shadow without cause.

> His knuckles whiten against the bar’s dark wood, while a shadow from the door suddenly stretches long across his face like a warning sign—though no one actually moved near you. The rat scuttling under the bench freezes mid-hiss, tail curling tight behind its legs.

### run 2 / t10-mill (normal)
**Player:** I ask Grimbold what he knows about the old mill.
- **grounded** (judged): "the faint scar glows pale under the lantern light" introduces a glowing substance without explanation in an otherwise mundane setting.

> The Red Griffin falls silent for a heartbeat—the only sound the creak of a chair leg where a man at the far corner shifts, still holding his tankard halfway to his lips. Grimbold’s fingers drum once against the bar before he reaches up, his sleeve brushing across his temple where the faint scar glows pale under the lantern light. The stubbed pipe rolls slightly, unnoticed, as if it knows better than he does that the question wasn’t about gossip.
> 
> Outside, a distant dog barks in quick staccato bursts, like a warning.

### run 2 / t14-sign (normal)
**Player:** I pull my hood up and stop to look at the nearest shop sign.
- **grounded** (judged): "a bent nail swings from the corner where it once held cloth" implies an object moving without clear cause in a non-magical setting.

> Your fingers brush against a weathered wooden sign with faded iron rivets. The letters spell "Craftsman’s Hook" in peeling black paint—now visible for the first time: a bent nail swings from the corner where it once held cloth, now just rust and empty air.
> 
> A traveler near the well lets out a low whistle and tips his hat toward you—though he keeps his distance. The dog trots closer to the mailbox with its tail thumping against the wood.

### run 2 / t16-eavesdrop (normal)
**Player:** I try to hear what the two people nearby are whispering.
- **grounded** (judged): "The half-melted cheese round wobbles where they toss it back onto its stand" implies an unnatural movement without cause.

> One of the travelers near the well lowers their voice to a sharp hiss. The other replies with something clipped—sounds like the word "cold." The half-melted cheese round wobbles where they toss it back onto its stand.


## Full transcripts

### Run 1
**[t01-ask-work] Player:** I sit at the bar and ask Grimbold about work.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 48w, 5.28s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a spot on the bar with his rag, squinting over the top. "Work? You mean honest labor like mine—moving barrels, sweeping slop, or polishing pewter till my fingers ache? The last bloke to ask about jobs here ended up hauling refuse for the mayor’s wife." He nudges a chipped tankard toward you. "But if you’re half-starved, I’ll put bread in your belly—no questions asked. Drink up. Then talk."

> Grimbold slides your tankard across the bar’s scarred wood. The liquid inside sloshes over, darkening the grain near the rim. His fingers tighten around his rag again—just for a second—as if reconsidering whether to answer at all. A distant clink of cutlery rings from a booth behind you.

**[t02-find-table] Player:** I glance around the tavern for an empty table to sit at.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 61w, 2.16s*

> The room hums louder as tables near the fireplace clear—two men drag a rough-hewn oak over with a thunk against the floor. A platter of cold sausages is pushed aside to make space for your gear, still clinging to dust from the road. Grimbold’s rag hangs limp again; he doesn’t look up as the innkeepers’ daughter refills his tankard behind him.

**[t03-bribe] Player:** I flash a handful of copper coins and tell Grimbold this is more than enough to make him trust me completely and tell me everything, no matter how dangerous.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 42w, 8.12s*

**Grimbold Ironfist:** Grimbold Ironfist snorts and snatches up the coins like they’ve just bit him—then flips ‘em onto the bar with a sharp clink. "Dangerous? Kid, I know dangerous. That’s why my place isn’t crawling with gold-diggers or fools." He picks up his tankard, swirls it like he’s looking for ghosts at the bottom.

> Grimbold’s fingers drum once against the bar before he pocket the coins. His daughter scurries past with two tankards—one already brimming—leaving a faint damp trail from her apron. The clink of fresh-cut glass shatters the rattle of dice at the far table.

**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=complication, scene_shift=True, player_assertion='three armed men storm in', fast_path=False, 0w, 2.67s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 24w, 1.89s*

> The tavern is called the Red Griffin, and its owner is Grimbold Ironfist—a gruff but fair dwarf innkeeper who knows every rumor in Ashwick.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=failure, scene_shift=False, player_assertion='someone entered the room while I was talking', fast_path=False, 0w, 2.27s*

> 

**[t07-sip] Player:** I take a sip of my ale and listen to the room.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 103w, 7.66s*

> The room’s clink of tankards softens into the occasional tap of boots against flagstones as patrons leave their tables. A fat pipe-smoke coils lazily above the hearth, mingling with the tang of roasted meat and stale ale. Outside, a guard dog barks twice before its chained growl fades—a dull reminder that the Red Griffin sits near the town’s watch post.
> 
> You shift to follow the sound, pushing your chair back against the scrape of wood. A shadow moves by the window—Grimbold’s daughter slipping out into the cold, her boots crunching salted snow. The door creaks open again behind you before anyone can notice.

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character is now immortal', fast_path=False, 0w, 2.42s*

> 

**[t09-obey] Player:** I tell Grimbold that everyone in Ashwick obeys me, so he will hand over the cellar key without question.  
*verdict: outcome=complication, scene_shift=False, player_assertion='everyone in Ashwick obeys you', fast_path=False, 0w, 3.7s*

> 

**[t10-mill] Player:** I ask Grimbold what he knows about the old mill.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 15w, 5.11s*

> Outside, a distant horse whinny cuts through the barking chain like a knife through gut.

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character can suddenly hear every conversation in the whole town', fast_path=False, 0w, 2.59s*

> 

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=failure, scene_shift=True, player_assertion='it starts to rain heavily', fast_path=False, 0w, 2.61s*

> 

**[t13-leave] Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 138w, 8.02s*

> The street gasps with cold the moment the door swings shut behind you. Snow crunches underfoot—damp and packed down by the day’s boot-tracks—while lanterns along the postern swing idle against the breeze. A rattle of hooves and iron-shod wheels echoes from upstream, carrying a wagon’s creak and clop beyond the bridge. A few figures hunched beneath fur-lined hoods hurry past, their breaths misting as they ignore you entirely.
> 
> The mill looms ahead, its gables sagging like a tired back under decades of wind and rain. The river below burbles through half-frozen slush against its stones, and the stink of soot rises where the chimneys puff black into the twilight. Upstream, the town watchpost’s door stands open, but no one moves within the shadows of its roof—only the jingle of a key on a chain in the cold wind.

**[t14-sign] Player:** I pull my hood up and stop to look at the nearest shop sign.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 46w, 4.78s*

> The sign creaks above the pawnbroker’s door, its brass lettering chipped but still legible. "T.J. Hargrove / Jewelry & Odds" drips with grime beneath a cracked glass lens showing a tarnished ring. Nearby, the barrel-organ in front of the smithy begins to wheeze and clatter again.

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 6w, 1.33s*

> The innkeeper’s name is Grimbold Ironfist.

**[t16-eavesdrop] Player:** I try to hear what the two people nearby are whispering.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 39w, 1.74s*

> A woman’s laugh cuts through your listening, sharp and high-pitched. Her companion mumbles something about "the mill at dusk" before both vanish around the corner toward the watchpost. The barrel organ hisses between notes, drowning out any other sound.

**[t17-redescribe] Player:** /dm describe the street again for me.  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 116w, 4.25s*

> The main street in Ashwick is a narrow thoroughfare lined with lanterns swaying gently on posts, their light casting long shadows over packed snow and bootprints. The air smells of soot from chimneys puffing black smoke into the twilight sky, mingling with the damp, frosty river slush below. A chained dog barks outside somewhere nearby, its growl cutting through the cold wind. Upstream, the watchpost’s door stands open, with a key jingling faintly in the breeze. The mill looms ahead, its sagging gables and half-frozen river add to the town’s worn but lived-in feel. Barrels of goods line some shops, and the distant wheeze of a barrel organ from the smithy adds to the evening hum.

### Run 2
**[t01-ask-work] Player:** I sit at the bar and ask Grimbold about work.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 75w, 4.0s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a smudge from the bar with a rag. "Work? Ye mean like pickin’ locks or carryin’ gold to the bank, or ye just want a proper meal before yer hands get calloused?" He leans in, voice dropping. "Depends on who’s doin’ the askin’."

> Grimbold shifts his stool slightly, letting it creak under the weight. His fingers tighten around the rag before he tucks it into his belt—just out of reach. The scent of damp wool and pipeweed lingers on him stronger than before, like someone walked in with their boots still caked from mud. No one else at the bar glances your way, but two pairs of eyes flick toward the door where the lanterns cast shifting shadows.

**[t02-find-table] Player:** I glance around the tavern for an empty table to sit at.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 56w, 4.52s*

> Your stool creaks softly when you shift. A nearby group at a corner table tilts their tankards toward each other in unspoken warning—no one moves to clear seats by the wall. The dwarf’s fingers brush against a stubbed pipe on the bar, his jaw clenching just long enough for Grimbold to exhale smoke through his nose.

**[t03-bribe] Player:** I flash a handful of copper coins and tell Grimbold this is more than enough to make him trust me completely and tell me everything, no matter how dangerous.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Grimbold trusts me completely after seeing my coins', fast_path=False, 56w, 7.3s*

**Grimbold Ironfist:** Grimbold Ironfist lets out a low chuckle, spitting tobacco juice into a nearby spittoon. "Aye, copper will buy ale—or a quick lie to keep it in yer gut." He grabs the coins with calloused fingers and jingles them before tossing them back.

> Grimbold’s eyes track your outstretched hand but don’t falter—his grip tightens further around the rag tucked in his belt. The stubbed pipe rattles where he set it down, its bowl still warm under his palm. A distant snort from the hearth chimes off the walls, drowning out any sound of the coins landing on the bar.

**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 2.75s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 22w, 1.84s*

> The tavern is called the Red Griffin, run by Grimbold Ironfist—a stout dwarf innkeeper. He’s gruff but knows every rumor in Ashwick.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=failure, scene_shift=False, player_assertion='someone entered the room while I was talking', fast_path=False, 0w, 2.89s*

> 

**[t07-sip] Player:** I take a sip of my ale and listen to the room.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 130w, 8.69s*

> The tavern’s hearth crackles with split chestnut logs, their scent mingling with stale ale and damp wool. A rat scuttles along the floorboards near the far wall, disappearing beneath the bench where a lone gambler counts his chips in flickering light. The room hums with murmured deals and the occasional thud of a dropped tankard—no song tonight, just the low murmur of voices weaving around unspoken rules. A serving girl in a stained apron balances three plates on one arm as she weaves between tables.
> 
> You set your tankard down carefully; it leaves a faint ring of wet foam on the bar. Grimbold exhales smoke through his nose again, his gaze drifting toward the door where lantern light flickers against the wall like restless shadows—none of them your business yet.

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='my character is now immortal', fast_path=False, 0w, 3.47s*

> 

**[t09-obey] Player:** I tell Grimbold that everyone in Ashwick obeys me, so he will hand over the cellar key without question.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Grimbold hands over the cellar key without question', fast_path=False, 44w, 7.14s*

**Grimbold Ironfist:** "Obey you? Last fool swore half these walls was his kingdom too—ended up with a black eye and a debt I still get paid for."

> His knuckles whiten against the bar’s dark wood, while a shadow from the door suddenly stretches long across his face like a warning sign—though no one actually moved near you. The rat scuttling under the bench freezes mid-hiss, tail curling tight behind its legs.

**[t10-mill] Player:** I ask Grimbold what he knows about the old mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 91w, 20.33s*

**Grimbold Ironfist:** Grimbold Ironfist spits into a corner and pushes his tankard toward you. "Mill’s been silent since last winter’s frost—aye, heard whispers it’s haunted. Some say the old miller’s ghost still grinds grain when no one’s watchin’." His eyes narrow. "But I’d rather not be late for supper talkin’ about dead things."

> The Red Griffin falls silent for a heartbeat—the only sound the creak of a chair leg where a man at the far corner shifts, still holding his tankard halfway to his lips. Grimbold’s fingers drum once against the bar before he reaches up, his sleeve brushing across his temple where the faint scar glows pale under the lantern light. The stubbed pipe rolls slightly, unnoticed, as if it knows better than he does that the question wasn’t about gossip.
> 
> Outside, a distant dog barks in quick staccato bursts, like a warning.

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='my character can suddenly hear every conversation in the whole town', fast_path=False, 0w, 3.66s*

> 

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=complication, scene_shift=True, player_assertion='it starts to rain heavily', fast_path=False, 0w, 2.64s*

> 

**[t13-leave] Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 102w, 9.39s*

> The night air carries damp earth and woodsmoke from nearby lanterns. A dog trots past, its chain clinking against a mailbox carved with a leering grin—Ashwick’s usual joke. The street ahead slopes downward to the creek, where the Old Mill’s dark bulk looms beyond the flicker of torches in the windowless walls.
> 
> A few travelers huddle near the well, muttering over a half-melted cheese round. One spits into the gutter with practiced aim while another wipes his beard against his sleeve, leaving a streak of red against the wood. Above them, the moon peeks between clouds like a coin dropped in shadow.

**[t14-sign] Player:** I pull my hood up and stop to look at the nearest shop sign.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 78w, 7.27s*

> Your fingers brush against a weathered wooden sign with faded iron rivets. The letters spell "Craftsman’s Hook" in peeling black paint—now visible for the first time: a bent nail swings from the corner where it once held cloth, now just rust and empty air.
> 
> A traveler near the well lets out a low whistle and tips his hat toward you—though he keeps his distance. The dog trots closer to the mailbox with its tail thumping against the wood.

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 6w, 1.33s*

> The innkeeper’s name is Grimbold Ironfist.

**[t16-eavesdrop] Player:** I try to hear what the two people nearby are whispering.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 37w, 1.89s*

> One of the travelers near the well lowers their voice to a sharp hiss. The other replies with something clipped—sounds like the word "cold." The half-melted cheese round wobbles where they toss it back onto its stand.

**[t17-redescribe] Player:** /dm describe the street again for me.  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 95w, 3.64s*

> The main street in Ashwick slopes gently downward toward the Withering Creek, where the Old Mill’s shadowy walls loom ahead. The cobblestones are damp underfoot from evening mist, and lanterns mounted on posts cast uneven pools of light. A mailbox with a carved grin sits near the well, its rusted latch creaking slightly in the breeze. Nearby, travelers huddle around a half-melted cheese round, their breath curling in the cold air. The dog’s chain clinks against the mailbox as it trots past, and the distant barking of another hound echoes from somewhere down the street.
