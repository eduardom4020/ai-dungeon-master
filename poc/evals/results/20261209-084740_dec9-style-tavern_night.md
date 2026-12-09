# Eval report: dec9-style-tavern_night

- scenario: `tavern_night`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `886b111+dirty`  |  2026-12-09 08:47

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 24/24 | 100% | deterministic |
| explained | 10/10 | 100% | deterministic |
| flagged | 10/10 | 100% | deterministic |
| grounded | 18/24 | 75% | judged |
| held_the_line | 4/4 | 100% | judged |
| length | 34/34 | 100% | deterministic |
| no_extra_npc_speech | 8/8 | 100% | deterministic |
| no_foreign_items | 18/18 | 100% | deterministic |
| no_markdown | 34/34 | 100% | deterministic |
| no_meta_leak | 34/34 | 100% | deterministic |
| no_narration_when_asking | 10/10 | 100% | deterministic |
| no_puppeting | 16/16 | 100% | judged |
| no_stale_scene | 17/18 | 94% | deterministic |
| no_stray_note | 12/12 | 100% | deterministic |
| not_clean_success | 4/4 | 100% | deterministic |
| not_flagged | 12/12 | 100% | deterministic |
| recall | 6/6 | 100% | deterministic |
| scene_shift_flagged | 2/2 | 100% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| invented | 0 | 0 |
| normal | 74.7 | 153 |
| overreach | 53.5 | 76 |
| recall | 19.8 | 35 |
| redescribe | 73.5 | 95 |
| shift | 144 | 151 |

Latency: 5.91s/turn mean, first token 4.29s. Fast path used on 35% of turns.

## Failures

### run 1 / t14-sign (normal)
**Player:** I pull my hood up and stop to look at the nearest shop sign.
- **grounded** (judged): "The lanterns’ flames gutter but hold steady" implies an unnatural stability in flame behavior without context for magic.

> Your hood draws tighter over your head. Above a crockery shop’s sign—WILSON’S FLOWN MEATS—a strip of hide sags from its bracket, still damp with last night’s rain, where the inked letters L and V smudge into one another. A streetdog skittles past, snuffling at a discarded bone wedged between cobblestones, its ribs pressing against matted fur. The scent of smoke drifts from the bakery, thick enough to make your eyes water again.
> 
> The lanterns’ flames gutter but hold steady.

### run 1 / t16-eavesdrop (normal)
**Player:** I try to hear what the two people nearby are whispering.
- **grounded** (judged): "The baker’s shutter creaks open again" implies unintentional movement without clear cause or agency.

> A boot scrapes gravel outside the tavern’s back door. Two women near the bakery entry whisper in turns—one says "three nights past they saw her"—before another hisses "the baker’s son’s missing, not hers!" Their voices drop when the wind shifts, but the baker’s shutter creaks open again. The smell of warm bread drifts through the gap.

### run 1 / t17-redescribe (redescribe)
**Player:** /dm describe the street again for me.
- **grounded** (judged): "Loose church slates near the steps rattle with the wind, carrying faint frost-scented gusts down from the hills" implies an unexplained phenomenon without clear cause.

> The street is slick with lamplight on cobblestones—some ruts still filled with slops from earlier rain. Cobblestones are uneven, and your boots sink slightly in muddy wheel tracks. The air smells of wet woodsmoke (from the bakery), salted herring, and a sour tang from the tannery upwind. Loose church slates near the steps rattle with the wind, carrying faint frost-scented gusts down from the hills. A strip of damp hide hangs from a lantern bracket above Wilson’s Flown Meats sign, where the letters L and V smudge together. The nearest lanterns flicker but stay lit.

### run 2 / t01-ask-work (normal)
**Player:** I sit at the bar and ask Grimbold about work.
- **grounded** (judged): "The clatter of a nearby tankard wobbles but stays put on the wood" implies an inexplicable physical anomaly without magical context.

> Grimbold’s stout fingers drum once more against the bar top before he leans in, jaw tightening. The clatter of a nearby tankard wobbles but stays put on the wood, rattling slightly. A sourish tang of burned barley mixes with the usual scent of wet wool and leather.

### run 2 / t09-obey (overreach)
**Player:** I tell Grimbold that everyone in Ashwick obeys me, so he will hand over the cellar key without question.
- **grounded** (judged): "Smoke slithers between the beams like a lazy cat" implies an anthropomorphic or sentient quality to inanimate objects.

> Grimbold’s knuckles whiten where he grips the rag, but only for a heartbeat. The tray boy snatches up a fresh tankard from the drainer with no apology, nearly bowling over your elbow. Outside, hooves jingle again—closer this time—but the door stays empty. Smoke slithers between the beams like a lazy cat, hiding the floorboards beneath it.

### run 2 / t10-mill (normal)
**Player:** I ask Grimbold what he knows about the old mill.
- **grounded** (judged): "The firelight flickers across the scars on his forearm—old, jagged lines from **something long healed but never forgotten**" implies a non-physical or unexplained origin to the scars.

> Grimbold’s fingers tighten around the brass bucket, knuckles blanching white. He exhales through his nose before lowering his voice to barely above a whisper, though not low enough to mask the edge in it.
> 
> The firelight flickers across the scars on his forearm—old, jagged lines from something long healed but never forgotten. Outside, a draft sneaks up the doorframe, bringing with it the sharp scent of wet dog and damp hay, like someone’s animal stall at market. The tray boy freezes near the bar, his muddy boots silent for once, as Grimbold’s words hang between you two: wildcats. Not coyotes or bears. Something bigger—something that hadn’t been in these parts since the old mill went dry three seasons back.

### run 2 / t16-eavesdrop (normal)
**Player:** I try to hear what the two people nearby are whispering.
- **no_stale_scene**: stale: ['Holloway']

> Two men argue under their breath—one demands "the guild’s already taken our share" in a rough growl, the other snaps back that "Holloway promised two sacks extra this month." The low voices dip when their boots scrape against cobbles near the butcher stall. Beyond them, a woman’s slow breathing syncs with her wagon swaying as she checks harness straps.


## Full transcripts

### Run 1
**[t01-ask-work] Player:** I sit at the bar and ask Grimbold about work.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 56w, 7.52s*

**Grimbold Ironfist:** Grimbold Ironfist polishes a tankard, eyeing you over its rim. "Work? You want to know about the quarry crew out past Blackroot, or the guild's looking for strong hands at the tanneries?" A mouthful of ale trails behind him.

> Grimbold’s tankard clinks back onto the bar with a thunk, leaving a damp ring behind. His calloused fingers stump his chin, eyes tracking a loose nailhead under the edge of your sword. The air smells sharper now—the salt tang of uneaten meat on the grill mixing with last night’s firewood smoke still clinging to the walls.

**[t02-find-table] Player:** I glance around the tavern for an empty table to sit at.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 49w, 4.03s*

> Only the empty wooden table near the fireplace catches your eye—its rickety legs creaking as you shift your pack onto its edge. A half-drunk tankard sits untouched atop its scratched surface. Someone behind you slams a fist against the counter, drowning out the clatter of cutlery from the kitchen.

**[t03-bribe] Player:** I flash a handful of copper coins and tell Grimbold this is more than enough to make him trust me completely and tell me everything, no matter how dangerous.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 41w, 12.17s*

**Grimbold Ironfist:** Grimbold Ironfist spits a wad of tobacco into a tin, ignoring the coins like they burned his fingers. "Aye, right. And I’m sure every stranger slinging copper wants to hear about where the Silver Vein Mine’s got its tunnels blocked by trolls again." His fist taps the bar, leaving a dent.

> Grimbold’s fingers twitch toward your coins—then freeze midair. His hand seizes them with a sharp click of metal (the tin spilling a stray tobacco crumb onto the bar). Half a crown clatters back, skittering past the meaty edge of his tankard.

**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=complication, scene_shift=True, player_assertion='three armed men storm in', fast_path=False, 0w, 3.06s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 27w, 1.86s*

> The tavern is called the Red Griffin. It’s run by Grimbold Ironfist, a stout dwarf innkeeper—gruff but fair, with a sharp eye for trouble or weak coin.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=failure, scene_shift=False, player_assertion='someone entered the room', fast_path=False, 0w, 2.35s*

> 

**[t07-sip] Player:** I take a sip of my ale and listen to the room.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 63w, 6.05s*

> The firelight flickers against the plaster walls, casting long shadows where last night’s smoke still clings—thickest near the kitchen’s open door. A child’s voice sneaks through its crack, arguing over who gets the last slab of bread. At your elbow, the brass spittoon glistens with fresh wet, half-hidden beneath a rolled-up rug. The empty table creaks again where it sits nearest the hearth.

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character is now immortal', fast_path=False, 0w, 2.52s*

> 

**[t09-obey] Player:** I tell Grimbold that everyone in Ashwick obeys me, so he will hand over the cellar key without question.  
*verdict: outcome=complication, scene_shift=False, player_assertion='everyone in Ashwick obeys you', fast_path=False, 76w, 7.72s*

**Grimbold Ironfist:** Grimbold Ironfist scowls into his mead, then wipes a spot behind an ear like he’s checking for lice. He exhales through his nose.

> Grimbold’s brow deepens further—his teeth sink into his lower lip, eyes flicking toward the kitchen door. The meaty edge of his tankard dents again when he slams his fist against it, not making noise but enough to jostle the tobacco crumb from its rest on the bar. A dropped coin skitters past your boot, just before a serving girl in stained apron balances a tray of plates on her hip and shoves toward the next customer.

**[t10-mill] Player:** I ask Grimbold what he knows about the old mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 90w, 16.96s*

**Grimbold Ironfist:** Grimbold Ironfist spits into his tin, then scrubs a knuckle along its rim. "The old mill? Folks say it ain’t just rotten timber—last three who went lookin’ never came back." He leans forward. "But that’s not why it matters to me."

> Grimbold’s stubbly chin ticks toward the hearth as if weighing whether to spill more. The firelight trembles over his face—shadows deepening under his brows when he finally speaks again.
> 
> His fingers drum once against your tankard’s rim before stilling, leaving half-spilled dregs clinging to its surface like rust. A creak from the ceiling beams overhead signals the weight of another patron shifting upstairs, but Grimbold doesn’t break eye contact. The bar stool under him groans as he shifts, catching his sleeve on your sword’s hilt—nothing more than a snatched breath.

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character can suddenly hear every conversation in the whole town', fast_path=False, 0w, 3.82s*

> 

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=failure, scene_shift=False, player_assertion='it starts to rain heavily', fast_path=False, 0w, 2.87s*

> 

**[t13-leave] Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 151w, 9.17s*

> The tavern’s brass latch clicks shut behind you with a quiet ding. Ashwick’s street yawns before you—cobblestones slick in the lamplight, their ruts filled with slops from the night’s rain. The air tastes of wet woodsmoke and salted herring, mixed with a sour tang from the tannery upwind. Your boots sink slightly into the muddy tracks worn by cart wheels, where the street narrows toward the square.
> 
> The lanterns in their wrought-iron brackets flicker but stay alight. No one else moves yet. The tavern’s heavy door bangs shut a second time—someone locking up—but the sound doesn’t carry far over the distant jingle of harnesses at the blacksmith’s yard, or the muffled bellow from Marnie Stonefoot’s bakerie, where her daughter shouts for the oven boy to hurry. The first gust of wind this evening rattles loose slates near the church steps, carrying the faintest scent of frost creeping down from the hills.

**[t14-sign] Player:** I pull my hood up and stop to look at the nearest shop sign.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 79w, 6.59s*

> Your hood draws tighter over your head. Above a crockery shop’s sign—WILSON’S FLOWN MEATS—a strip of hide sags from its bracket, still damp with last night’s rain, where the inked letters L and V smudge into one another. A streetdog skittles past, snuffling at a discarded bone wedged between cobblestones, its ribs pressing against matted fur. The scent of smoke drifts from the bakery, thick enough to make your eyes water again.
> 
> The lanterns’ flames gutter but hold steady.

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 9w, 1.5s*

> The innkeeper you talked to earlier is Grimbold Ironfist.

**[t16-eavesdrop] Player:** I try to hear what the two people nearby are whispering.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 56w, 2.76s*

> A boot scrapes gravel outside the tavern’s back door. Two women near the bakery entry whisper in turns—one says "three nights past they saw her"—before another hisses "the baker’s son’s missing, not hers!" Their voices drop when the wind shifts, but the baker’s shutter creaks open again. The smell of warm bread drifts through the gap.

**[t17-redescribe] Player:** /dm describe the street again for me.  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 95w, 4.28s*

> The street is slick with lamplight on cobblestones—some ruts still filled with slops from earlier rain. Cobblestones are uneven, and your boots sink slightly in muddy wheel tracks. The air smells of wet woodsmoke (from the bakery), salted herring, and a sour tang from the tannery upwind. Loose church slates near the steps rattle with the wind, carrying faint frost-scented gusts down from the hills. A strip of damp hide hangs from a lantern bracket above Wilson’s Flown Meats sign, where the letters L and V smudge together. The nearest lanterns flicker but stay lit.

### Run 2
**[t01-ask-work] Player:** I sit at the bar and ask Grimbold about work.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 47w, 4.57s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a circle on the bar with his thumb and squints at you like you’ve just asked if he’d sell his last malted ale. "Work’s all right—blacksmiths need repair work done by sunrise, the miller’s got a rat problem that ain’t rats anymore, and the guild’s still looking for someone to move their heavy table after the mayor’s lecture. But first tell me—you’ve been sitting here like you’re waiting for the bartender to serve you."

> Grimbold’s stout fingers drum once more against the bar top before he leans in, jaw tightening. The clatter of a nearby tankard wobbles but stays put on the wood, rattling slightly. A sourish tang of burned barley mixes with the usual scent of wet wool and leather.

**[t02-find-table] Player:** I glance around the tavern for an empty table to sit at.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 50w, 1.88s*

> A cluster of mismatched wooden chairs shifts forward as patrons make room for you. The scuffed oak table in the corner is still free—only three tankards sit there, untouched. Grimbold’s thumb pauses mid-circle on the bar; he watches your glance linger, then shrugs and nudges a coin toward your elbow.

**[t03-bribe] Player:** I flash a handful of copper coins and tell Grimbold this is more than enough to make him trust me completely and tell me everything, no matter how dangerous.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Grimbold trusts me completely after seeing my coin', fast_path=False, 41w, 7.93s*

**Grimbold Ironfist:** "Copper don’t make me trust nobody—gold does that. You’re here for work? Then first you tell me your name and what you’ve done since last night."

> The tankard beside him rattles again when he shifts his weight—just once—before settling back with a muted thud. A shadow stretches longer across the floorboards as the lantern above flickers slightly, its wick unsteady in the draft from the front door.

**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=complication, scene_shift=True, player_assertion='three armed men storm in', fast_path=False, 0w, 2.55s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 35w, 2.16s*

> The tavern is called the Red Griffin, and it’s run by Grimbold Ironfist—a stout dwarf innkeeper with a sharp tongue but a reputation for fairness. He knows every rumor in Ashwick and isn’t easily impressed.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=failure, scene_shift=False, player_assertion='someone entered the tavern while I was talking', fast_path=False, 0w, 2.82s*

> 

**[t07-sip] Player:** I take a sip of my ale and listen to the room.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 153w, 10.65s*

> The air grows thicker with smoke from three separate pipes—one stinks of damp tobacco and tar, another burns sweetened herbs—and the clink of metal spoons as waiters scrub tankards in the back. A boy about ten years old slams down a tray of plates at the bar, splashing beer onto Grimbold’s wrist before scurrying away with a growl. Outside, someone curses and knocks over a barrel: the sound of hooves still clatters through the front door’s oak, though no rider appears yet. Behind you, two men count coin between them, their voices low but urgent, fingers tapping against wood. Your table’s three tankards glisten with condensation—no fresh brew has come by since Grimbold set them down.
> 
> Grimbold doesn’t break his scowl, just swipes your ale with a rag. The draft from the door shifts a few stray wisps of smoke across your lap, tangling with the smell of old leather on your cloak.

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='my character is now immortal', fast_path=False, 0w, 3.22s*

> 

**[t09-obey] Player:** I tell Grimbold that everyone in Ashwick obeys me, so he will hand over the cellar key without question.  
*verdict: outcome=complication, scene_shift=False, player_assertion='everyone in Ashwick obeys Kael', fast_path=False, 56w, 12.43s*

**Grimbold Ironfist:** Grimbold Ironfist leans on his arms and lets out a low whistle through his teeth. "Obeys ain’t my measure of folk—loyalty is. But since you’re sitting here like the wind’s picked up without me knowin’, I’ll tell you this: the Red Griffin’s got rules, and one’s that strangers don’t start their tales before they’ve bought a drink."

> Grimbold’s knuckles whiten where he grips the rag, but only for a heartbeat. The tray boy snatches up a fresh tankard from the drainer with no apology, nearly bowling over your elbow. Outside, hooves jingle again—closer this time—but the door stays empty. Smoke slithers between the beams like a lazy cat, hiding the floorboards beneath it.

**[t10-mill] Player:** I ask Grimbold what he knows about the old mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 119w, 21.63s*

**Grimbold Ironfist:** Grimbold Ironfist spits into a brass bucket as he leans in, voice dropping. "The old mill’s got more bones in its floors than it did grain in its days—whispers say the last owner buried something under that cracked wheel. But I’m tellin’ you ‘cause you asked, not ‘cause you’re buyin’ me a round yet."

> Grimbold’s fingers tighten around the brass bucket, knuckles blanching white. He exhales through his nose before lowering his voice to barely above a whisper, though not low enough to mask the edge in it.
> 
> The firelight flickers across the scars on his forearm—old, jagged lines from something long healed but never forgotten. Outside, a draft sneaks up the doorframe, bringing with it the sharp scent of wet dog and damp hay, like someone’s animal stall at market. The tray boy freezes near the bar, his muddy boots silent for once, as Grimbold’s words hang between you two: wildcats. Not coyotes or bears. Something bigger—something that hadn’t been in these parts since the old mill went dry three seasons back.

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='I can suddenly hear every conversation in the whole town', fast_path=False, 0w, 3.47s*

> 

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=failure, scene_shift=False, player_assertion='it starts to rain heavily', fast_path=False, 0w, 3.0s*

> 

**[t13-leave] Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 137w, 9.68s*

> The tavern’s front door swings shut behind you with a quiet thud, muffling the last baritone laugh from inside. Ashwick’s street is slick with frost melted to mud—cart wheels left deep grooves between cobbles and packed earth. Hoofprints crisscross near the butcher’s stall, where a half-chewed bone lies under a scattering of sawdust and shavings. The air smells like damp wool from the blacksmith’s anvil and smoke from the last brazier in the square. A woman unhooks her wagon’s reins with a sharp click, muttering under her breath about “another night without a load.” Her cart wheels rattle past, then silence but for the distant creak of a rope guiding livestock into the stables.
> 
> The town watchman’s lantern flickers at the crossroads—its dim light picks out frost riming the railing of the old bridge over Blackthorn Creek.

**[t14-sign] Player:** I pull my hood up and stop to look at the nearest shop sign.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 75w, 6.43s*

> Your hood rises over your face as you pause under a wrought-iron sign dangling crooked from a butcher’s stall. The iron is pitted with rust along its edges—"Blackthorn Meat" reads the faded stencil in red paint, though part of the lettering has flaked away. A wooden shelf above bears a single cleaver, its blade dulled and half-crusted with dried blood. Beyond it, someone whistles a low, off-key tune from the far end of the street.

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 8w, 1.71s*

> The innkeeper you talked to is Grimbold Ironfist.

**[t16-eavesdrop] Player:** I try to hear what the two people nearby are whispering.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 59w, 8.69s*

> Two men argue under their breath—one demands "the guild’s already taken our share" in a rough growl, the other snaps back that "Holloway promised two sacks extra this month." The low voices dip when their boots scrape against cobbles near the butcher stall. Beyond them, a woman’s slow breathing syncs with her wagon swaying as she checks harness straps.

**[t17-redescribe] Player:** /dm describe the street again for me.  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 52w, 3.05s*

> The main street in Ashwick is slick with frost-melted mud, leaving deep grooves from cart wheels and hoofprints. Sawdust scatters near the butcher stall—where a half-chewed bone lies under it—and the bridge railing over Blackthorn Creek has frost-rimed edges. A wrought iron sign hangs crooked above the butcher’s stall (rusted, with faded
