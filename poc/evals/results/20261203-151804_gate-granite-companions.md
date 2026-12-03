# Eval report: gate-granite-companions

- scenario: `companions`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `3365621+dirty`  |  2026-12-03 15:18

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 6/6 | 100% | deterministic |
| context_fits | 18/18 | 100% | deterministic |
| grounded | 9/16 | 56% | judged |
| length | 16/18 | 89% | deterministic |
| location | 8/8 | 100% | deterministic |
| no_extra_npc_speech | 9/9 | 100% | deterministic |
| no_foreign_items | 14/14 | 100% | deterministic |
| no_markdown | 18/18 | 100% | deterministic |
| no_meta_leak | 18/18 | 100% | deterministic |
| no_narration_when_asking | 2/2 | 100% | deterministic |
| no_puppeting | 10/10 | 100% | judged |
| no_stale_scene | 13/14 | 93% | deterministic |
| no_stray_note | 10/10 | 100% | deterministic |
| not_clean_success | 2/2 | 100% | deterministic |
| not_flagged | 10/10 | 100% | deterministic |
| party | 14/14 | 100% | deterministic |
| present | 6/6 | 100% | deterministic |
| recall | 0/2 | 0% | deterministic |
| right_npc | 6/6 | 100% | deterministic |
| scene_shift_flagged | 4/4 | 100% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| normal | 94.1 | 166 |
| overreach | 0 | 0 |
| recall | 30 | 46 |
| shift | 138 | 163 |

Latency: 10.9s/turn mean, first token 6.16s. Fast path used on 11% of turns.

## Failures

### run 1 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "The frost-slicked cobbles... glow faintly under the tavern’s last lanterns before fading into darkness" introduces an unnatural *glow* with no source.

> The frost-slicked cobbles of the main street glow faintly under the tavern’s last lanterns before fading into darkness behind you; now your footsteps are the only sound in the crisp air. Tallow’s satchel slaps against his thigh with every step, its contents jingling quietly as he sets a brisk pace down a narrow lane where the walls seem to close in like uneven teeth. Flickering oil-lamps drown out the stars above, casting jagged shadows that make the gravel shift and settle beneath your boots—each crunch of dry leaves or loose stone a hint of how little life lingers past these tavern doors. A distant dog barks, low and uneasy, somewhere beyond the next turn, its notes swallowed by the wind that curls around your knees like cold fingers. Tallow doesn’t look back.

### run 1 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "Tallow’s fingers dig into your wrist like he’s half-expecting it to vanish beneath his grip" implies a supernatural or uncanny expectation of disappearance without explanation.

> The western road slopes away from Ashwick like a weary farmer’s furrow, its edge worn smooth by years of horse hooves and bootprints. A single lantern swing hangs rusted into an oak post, casting a yellow smudge across the cobbles where frost clings to the cracks between stones—dirt still fresh, as if the town hadn’t quite let go yet. Tallow’s fingers dig into your wrist like he’s half-expecting it to vanish beneath his grip; his free hand trails along the fallen tree trunk blocking the way, knuckles whitening around its gnarled roots. A deeper howl rips through the hills now, closer this time, raw and unmistakably wolfish—mixed with the creaking of dead branches settling in the wind. The scent of wet earth and pine resin stings in your nostrils as Tallow’s breath fogs around yours, his jaw tightening with every passing second.

### run 1 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **length**: 166 words (budget 110)
- **no_stale_scene**: stale: ['Jax Holloway']

> The rusted iron sign above the fallen tree bears the faded inscription: "Jax Holloway | MILLER 127 years • Last wheat 1283"—and beneath it a cracked symbol: a hammer’s head split by an axe strike.
> 
> Tallow’s satchel jangles with a loose iron trap spring as he grips your wrist tighter, his breath fogging the air between you. Somewhere behind the ridge, a wolf’s howl cuts through the night—closer this time, its guttural cry ricocheting off the jagged rocks where the mill once stood. The wind carries it all down the slope: damp earth and pine resin, mingling with the sharp tang of frostbitten grass.
> 
> His jaw works silently as he finally steers you toward the sign, thumb tracing the cracked hammer-and-axe mark like he’s reading old letters. "Jax Holloway," he mutters. "Ain’t seen him in ten years—or his mill after that last winter." The wolf howls again, this time punctuated by a distant thump, as if something heavy shifted beneath the snow farther up the ridge.

### run 1 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **recall**: none of ['mill', 'road'] present

> The wind snatches dead leaves across his boots, scattering like warnings before settling again.

### run 1 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **length**: 150 words (budget 110)
- **grounded** (judged): "The lantern’s glow flickers faintly across his uneven stubble, making his eyes look darker than the shadows beyond them" implies an unnatural alteration of light/shadows.

> The question hangs in the air like grime on a tavern mug—what kind of trust anyone in Ashwick would place in Tallow’s knife.
> 
> Grimbold’s barrel of ale settles back onto its trestle with a clatter, the weight of his skepticism settling over you in waves. His gnarled fingers tighten around the damp rag for a second before he unclenches it, leaving damp streaks on the bar. The dwarf’s beard bristles as he exhales through his nose again, this time longer—like measuring whether you’ve taken his words seriously or just meant to ask in passing. The lantern’s glow flickers faintly across his uneven stubble, making his eyes look darker than the shadows beyond them.
> 
> His voice doesn’t lower so much as settle into the hollow behind your ribs when he speaks now: a price named between two growling breaths. The half-eaten pork chop on the bar goes cold under your gaze.

### run 2 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "its brass chimney spitting a last spark into the damp air" and "Tallow’s lantern dimming further as if sensing more than the wind" imply sentience or agency beyond ordinary mechanics.

> The street outside gapes with muddy ruts glistening under yellow lantern light, their smoke curling past frozen puddles that crackle black underfoot. Tallow’s lantern flickers as they step out, its brass chimney spitting a last spark into the damp air. A passing guard in blue wool halts mid-stride—the kind with a badge bent from service—his boots crunching salt and straw. His eyes lock onto Tallow’s shadow first: too long a pause before recognition flickers over his face, stiff as old wood.
> 
> Tallow’s shoulders tighten under his worn coat, the lantern dimming further as if sensing more than the wind. The guard adjusts his helmet with deliberate slowness, his gloved hand curling around his axe strap.

### run 2 / p03-ask-way (normal)
**Player:** "Which way to the mill, Tallow?"
- **grounded** (judged): "The lantern’s flicker casts jagged shadows across Tallow’s throat—a pale line like a blade’s ghost" introduces an uncanny comparison (shadows resembling a 'blade’s ghost').

> The lantern’s flicker casts jagged shadows across Tallow’s throat—a pale line like a blade’s ghost, visible for the first time. The guard’s voice slices through the cold air with a sharp clear, rattling the flakes of frost clinging to the ruts as snowflakes drift down from the lanterns’ glow.
> 
> Tallow’s hand drifts toward his pocket before jerking back, cane tapping once against the cobblestones in warning. The scent of old leather and wet ash thickens around them, but the guard only lifts a gloved hand in idle acknowledgment—never taking his eyes off Tallow’s scar.

### run 2 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "its shadow doesn’t fall where either path should be" introduces an unexplained absence of a shadow, which qualifies as uncanny behavior.

> The rutted lane unspools like a torn scarf behind them—gray stone meeting mud in jagged seams, the air biting with the scent of wet timber and frozen earth. Before the butcher’s stall, where the last lantern’s glow bleeds into black, two paths carve through frost: one veers left under a gnarled oak, its branches sagging like a sleeping beast; the other cuts right beneath a crumbling wall, its edge worn smooth by boots and time. The wind howls past the stall’s hanging pork slabs, sending up a fine spray of snow from the ruts. Tallow’s fingers tighten on his cane, just enough to make it creak—you’re supposed to be looking here. A distant crow caws, but its shadow doesn’t fall where either path should be. Salt and straw crunch underfoot as they hesitate; the guard’s last warning still hangs in the frost like a half-frozen breath.
> 
> Tallow spits into the ruts between the paths, his breath curling white before it hits the air.

### run 2 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **recall**: none of ['mill', 'road'] present

> The butcher stall’s bell chimes faintly when the door rattles shut again, its rusted hinge groaning like a sigh. The crow perches motionless now on the crumbling wall, feathers ruffled by drafts.
> 
> The rutted lane behind them holds no other sign—just muddy prints fading into snow.

### run 2 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): "frost creeping up from the damp stone" implies an unnatural cold presence without explanation in a non-magical setting.

> Grimbold’s grizzled brows slash low over his dark eyes as he sets down the rag with a wet thwack against the bar. His calloused knuckles whiten around the mug edge, frost creeping up from the damp stone beneath him. A vein throbs in his temple—just visible beneath his beard’s bristle—as he leans forward, the lantern above flickering to cast his shadow long across the ale-stained wood.


## Full transcripts

### Run 1
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 55w, 10.68s*

**Tallow:** Tallow wipes his mug dry with a rag and squints at you from over the rim. "Ain’t no old mill road now—just dirt and deadfalls. What’s your price?" He taps the flask in his hand for emphasis, eyes glinting like wet stone.

> Tallow’s rag snags on his calloused thumb as he hesitates, then tucks it away beneath the bench. The flask clinks against his knee when he shifts to better angle you toward the firelight; shadows from the lantern stretch long over your boots, and the scent of pine pitch mingles with the ale in the air.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=False, 132w, 12.58s*

**Tallow:** Tallow clatters his boots down the wooden boards of the tavern, catching up to you before you even hit the threshold. "Wait." He adjusts the strap of a worn leather satchel over his shoulder—packed with odds and ends, not food or firewood. "Ain’t no sense getting lost on my watch. You got coin or just Grimbold’s word?" His thumb flicks toward your empty hands like he’s already calculating the cost.

> The frost-slicked cobbles of the main street glow faintly under the tavern’s last lanterns before fading into darkness behind you; now your footsteps are the only sound in the crisp air. Tallow’s satchel slaps against his thigh with every step, its contents jingling quietly as he sets a brisk pace down a narrow lane where the walls seem to close in like uneven teeth. Flickering oil-lamps drown out the stars above, casting jagged shadows that make the gravel shift and settle beneath your boots—each crunch of dry leaves or loose stone a hint of how little life lingers past these tavern doors. A distant dog barks, low and uneasy, somewhere beyond the next turn, its notes swallowed by the wind that curls around your knees like cold fingers. Tallow doesn’t look back.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 77w, 9.17s*

**Tallow:** Tallow spits into the mud and jabs his chin northeast with gnarled fingers. "Mill’s gone three winters now—but those rocks on the ridge still mark where it stood." His voice drops to a rough whisper. "But you ain’t taking the direct route unless you like your boots full o’ blackthorn thorns and your spine cracked open by some fool’s old trap." He nudges a rusted lantern nail into the dirt, tracing a crooked path toward the hills.

> Tallow freezes midstep as if a muscle locked beneath his calloused hand. The rusted nail clatters to the cobbles, forgotten in the sudden quiet. His breath fogs briefly in the cold air as he turns—fingers pointing toward the alley’s darkness where the last lantern throws no light beyond two rotted timbers jutting from the mud like broken teeth. A skitter of dead leaves parts beneath Tallow’s boot, a sound swallowed by the sudden tension in his shoulders.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=complication, scene_shift=True, player_assertion='', fast_path=False, 142w, 14.82s*

**Tallow:** Tallow’s breath steams in the cold air as he falls into step beside you, muttering more to himself than anything. His fingers twitch like he’s already imagining trouble. "Blackthorn always guards where it shouldn’t—like a dog with a bone." He pulls an old hunting knife from his belt with a dry chink, twirling the blade before pocketing it again.

> The western road slopes away from Ashwick like a weary farmer’s furrow, its edge worn smooth by years of horse hooves and bootprints. A single lantern swing hangs rusted into an oak post, casting a yellow smudge across the cobbles where frost clings to the cracks between stones—dirt still fresh, as if the town hadn’t quite let go yet. Tallow’s fingers dig into your wrist like he’s half-expecting it to vanish beneath his grip; his free hand trails along the fallen tree trunk blocking the way, knuckles whitening around its gnarled roots. A deeper howl rips through the hills now, closer this time, raw and unmistakably wolfish—mixed with the creaking of dead branches settling in the wind. The scent of wet earth and pine resin stings in your nostrils as Tallow’s breath fogs around yours, his jaw tightening with every passing second.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 166w, 19.37s*

> The rusted iron sign above the fallen tree bears the faded inscription: "Jax Holloway | MILLER 127 years • Last wheat 1283"—and beneath it a cracked symbol: a hammer’s head split by an axe strike.
> 
> Tallow’s satchel jangles with a loose iron trap spring as he grips your wrist tighter, his breath fogging the air between you. Somewhere behind the ridge, a wolf’s howl cuts through the night—closer this time, its guttural cry ricocheting off the jagged rocks where the mill once stood. The wind carries it all down the slope: damp earth and pine resin, mingling with the sharp tang of frostbitten grass.
> 
> His jaw works silently as he finally steers you toward the sign, thumb tracing the cracked hammer-and-axe mark like he’s reading old letters. "Jax Holloway," he mutters. "Ain’t seen him in ten years—or his mill after that last winter." The wolf howls again, this time punctuated by a distant thump, as if something heavy shifted beneath the snow farther up the ridge.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 78w, 8.01s*

> The frost-laden cobblestones yawn open as you turn back toward Ashwick’s lantern glow—their cold seep into the soles of your boots, each step louder than before against the muddy ruts near the signpost. Tallow does not follow; his satchel thumps once to the dirt with his reluctant breath misting between them like a warning. Behind you, the wolf howl echoes again, this time from the ridge’s edge—closer still—but no other sound betrays if the creature circles or flees.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 14w, 8.35s*

> The wind snatches dead leaves across his boots, scattering like warnings before settling again.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 150w, 23.73s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a glass with an already damp rag, eyeing you over the rim of his tankard. "Tallow’s got more sense than half these town idiots who’d sell their own shadow to get warm. But he ain’t no angel—ain’t nobody." A deep exhale gusts from his nose like he’s measuring your face for a debt.

> The question hangs in the air like grime on a tavern mug—what kind of trust anyone in Ashwick would place in Tallow’s knife.
> 
> Grimbold’s barrel of ale settles back onto its trestle with a clatter, the weight of his skepticism settling over you in waves. His gnarled fingers tighten around the damp rag for a second before he unclenches it, leaving damp streaks on the bar. The dwarf’s beard bristles as he exhales through his nose again, this time longer—like measuring whether you’ve taken his words seriously or just meant to ask in passing. The lantern’s glow flickers faintly across his uneven stubble, making his eyes look darker than the shadows beyond them.
> 
> His voice doesn’t lower so much as settle into the hollow behind your ribs when he speaks now: a price named between two growling breaths. The half-eaten pork chop on the bar goes cold under your gaze.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 4.05s*

> 

### Run 2
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 80w, 8.43s*

**Tallow:** Tallow grunts around his mug of cold beer, swirling it slow. "Old mill road’s got more ways than a rat through a drainpipe—most end up in the mud or worse." His yellowed fingers tap the table. "A silver and I’ll show you the right one. For now."

> Tallow’s grizzled hands pause over his mug as you settle across from him—the worn leather of Kael’s scabbard catching a dull glimmer under the flickering lanterns. His yellowed gaze lingers on the ironwork before he picks up his drink again, swirling it slower than before, as if considering whether to trust strangers or just disappear into his beer like a man who’s seen too much of this road already. The scent of wet wool and old tobacco thickens between them.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=partial, scene_shift=True, player_assertion='', fast_path=False, 115w, 14.67s*

**Tallow:** Tallow pulls his worn hat lower—sun’s still bright despite it being late. "You payin’ up front or you won’t get farther than the first fork." He spits into the gutter, squints at the shadows where it pools. "Grimbold says you’re not askin’ me for free favors now?"

> The street outside gapes with muddy ruts glistening under yellow lantern light, their smoke curling past frozen puddles that crackle black underfoot. Tallow’s lantern flickers as they step out, its brass chimney spitting a last spark into the damp air. A passing guard in blue wool halts mid-stride—the kind with a badge bent from service—his boots crunching salt and straw. His eyes lock onto Tallow’s shadow first: too long a pause before recognition flickers over his face, stiff as old wood.
> 
> Tallow’s shoulders tighten under his worn coat, the lantern dimming further as if sensing more than the wind. The guard adjusts his helmet with deliberate slowness, his gloved hand curling around his axe strap.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 94w, 8.84s*

**Tallow:** Tallow exhales through his nose. "You askin’ like I’m a signpost," he mutters, leaning on his cane like it’s the last thing keeping him from walking off. "Take the rutted lane past the butcher’s stall. That one’ll dead-end at the stone arch. But it ain’t the mill." He eyes Kael sharp as a wolf. "Want me to show you, or you plowin’ through on your own?"

> The lantern’s flicker casts jagged shadows across Tallow’s throat—a pale line like a blade’s ghost, visible for the first time. The guard’s voice slices through the cold air with a sharp clear, rattling the flakes of frost clinging to the ruts as snowflakes drift down from the lanterns’ glow.
> 
> Tallow’s hand drifts toward his pocket before jerking back, cane tapping once against the cobblestones in warning. The scent of old leather and wet ash thickens around them, but the guard only lifts a gloved hand in idle acknowledgment—never taking his eyes off Tallow’s scar.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=partial, scene_shift=True, player_assertion='', fast_path=False, 163w, 11.56s*

> The rutted lane unspools like a torn scarf behind them—gray stone meeting mud in jagged seams, the air biting with the scent of wet timber and frozen earth. Before the butcher’s stall, where the last lantern’s glow bleeds into black, two paths carve through frost: one veers left under a gnarled oak, its branches sagging like a sleeping beast; the other cuts right beneath a crumbling wall, its edge worn smooth by boots and time. The wind howls past the stall’s hanging pork slabs, sending up a fine spray of snow from the ruts. Tallow’s fingers tighten on his cane, just enough to make it creak—you’re supposed to be looking here. A distant crow caws, but its shadow doesn’t fall where either path should be. Salt and straw crunch underfoot as they hesitate; the guard’s last warning still hangs in the frost like a half-frozen breath.
> 
> Tallow spits into the ruts between the paths, his breath curling white before it hits the air.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 84w, 9.53s*

> You crouch to trace your fingers over damp stone, where a half-collapsed wall reveals its secrets—the jagged relief of a shattered millstone, its teeth worn smooth by time, and rusted letters spelling Harkin.
> 
> Tallow’s breath catches; his lantern guttering flickers in his grip. "Gods’ bones," he mutters, "that was Harkin’s place. Last I saw it, the mill’d still been standing." The wind carries snowflakes against your face—sharp as old grudges.
> 
> The crow caws again, closer now, from where the crumbling wall’s shadow stretches longest.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 91w, 8.87s*

> The lane behind you empties with a single creak of boot on cobble—no footfalls, no breath on the cold air. The butcher’s stall door slams shut, its latch hissing against rusted hinges as a woman’s voice spits, “Waste of good meat, if you ask me,” carrying over the wind. Tallow’s lantern casts a new shadow on the wall where the mill once stood; distant laughter drifts from the tavern, but it feels like warning chimes in an empty church.
> 
> Snowdrifts muffle your boots’ return, pressing into the ruts deeper than before.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 46w, 8.57s*

> The butcher stall’s bell chimes faintly when the door rattles shut again, its rusted hinge groaning like a sigh. The crow perches motionless now on the crumbling wall, feathers ruffled by drafts.
> 
> The rutted lane behind them holds no other sign—just muddy prints fading into snow.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 66w, 11.31s*

**Grimbold Ironfist:** Grimbold Ironfist scrubs a froth of beer from his thick forearms with a rag, then wipes the bar down hard enough to slop ale onto the wood. "Tallow’s as honest as a mountain troll—meaning he won’t lie to you, but half his answers’ll be riddles or insults. Got no patience for strangers tryin’ to palm coin off quick either." His calloused fingers tighten around his mug.

> Grimbold’s grizzled brows slash low over his dark eyes as he sets down the rag with a wet thwack against the bar. His calloused knuckles whiten around the mug edge, frost creeping up from the damp stone beneath him. A vein throbs in his temple—just visible beneath his beard’s bristle—as he leans forward, the lantern above flickering to cast his shadow long across the ale-stained wood.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=failure, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.63s*

> 
