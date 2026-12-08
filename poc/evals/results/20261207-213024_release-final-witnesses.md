# Eval report: release-final-witnesses

- scenario: `witnesses`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `3909188+dirty`  |  2026-12-07 21:30

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 2/2 | 100% | deterministic |
| context_fits | 10/10 | 100% | deterministic |
| grounded | 4/10 | 40% | judged |
| length | 10/10 | 100% | deterministic |
| location | 6/6 | 100% | deterministic |
| no_extra_npc_speech | 8/8 | 100% | deterministic |
| no_foreign_items | 9/10 | 90% | deterministic |
| no_markdown | 10/10 | 100% | deterministic |
| no_meta_leak | 10/10 | 100% | deterministic |
| no_puppeting | 8/8 | 100% | judged |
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
| normal | 73.2 | 92 |
| shift | 148.5 | 151 |

Latency: 10.71s/turn mean, first token 5.72s. Fast path used on 20% of turns.

## Failures

### run 1 / w03-ask-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.
- **grounded** (judged): "The lantern’s flame wavers, gasping for air against some unseen draft" implies an unexplained, non-physical force acting on the fire.

> Grimbold’s mug clatters to the oak bar as fingers dig into it, nails biting the rough edge. The dwarf’s boots scrape back on the flagstones as he circles closer, his shadow stretching long across the spilled ale, thick with sawdust and old whiskey. The firelit beam above hums with cicadas—then cuts abruptly short as the lantern’s flame wavers, gasping for air against some unseen draft.

### run 1 / w04-press-grimbold (normal)
**Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"
- **grounded** (judged): "Steam rises from the wet ale, curling toward the ceiling like a ghost" introduces an implied supernatural comparison without literal magic.
- **no_foreign_items**: foreign: ['steam (at the smithy)']

> The bar’s oak groans under Grimbold’s knuckles, warped wood creaking as he slams his fist down again—this time, the mug holds. Steam rises from the wet ale, curling toward the ceiling like a ghost. The dwarf’s guttural breath stutters once before he turns away, muttering, jaw tight as he yanks an iron poker from the hearth. The embers shift under the prodding, sparks showering onto the flagstones with a hiss.

### run 1 / w05-back-to-tallow (normal)
**Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.
- **grounded** (judged): "steam wavers just enough to blur the flickering light" implies an unnatural distortion of vision without clear cause in a non-magical setting.

> Tallow’s sooty hands freeze mid-wipe on his apron as sparks scatter with his cough, some lodging in his crooked beard. The forge hisses weakly against the cold draft seeping through the open door—steam wavers just enough to blur the flickering light over your boots. His grin fades into a scowl as he drags his stool closer, jaw working against the weight of whatever’s not being said.

### run 2 / w01-to-smithy (shift)
**Player:** I leave the Red Griffin and walk down the main street to the smithy.
- **grounded** (judged): "The streetlamps flicker to life like dying embers" implies an unnatural or eerie behavior for inanimate objects.

> The cobbled street slopes down toward the smithy, its brick facade blackened by soot above a row of anvil impressions embedded in the ground—some shallow as children’s footprints, others deep enough to hold water after rain. The forge glows orange through half-open doors where Tallow’s bellows wheeze like a tired dog, each blast sending up a cloud of sparks that dance past the chimney’s gaping mouth. The air smells of charred metal and damp wood, with an edge of peat smoke lingering from taverns along the way; someone’s supper is cooking nearby—something rich, greasy and hot—though no one turns to watch as you pass. Above it all, the streetlamps flicker to life like dying embers, casting jagged shadows where they fail. The hitching rail outside the smithy is empty but littered with rusted horse gear, some half-buried in sawdust that smells of old blood and oil.

### run 2 / w03-ask-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.
- **grounded** (judged): "The fire behind him flickers louder when his breath hitches out through clenched teeth" implies an unnatural reaction to Kael’s question without explicit magical cause.

> Grimbold’s grip tightens on his tankard as your voice drops in tone; the glass doesn’t shake now, only the veins of wood on the bar creak where his knuckles whiten. His grin fades into a slow blink—he swipes an ale stain from the tap’s curve with the edge of his rag before wiping it away again, twice, like he’s scrubbing something unseen off the surface. The fire behind him flickers louder when his breath hitches out through clenched teeth.

### run 2 / w04-press-grimbold (normal)
**Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"
- **grounded** (judged): "The bar’s ale-stained wood groans as Grimbold slams his palm against it" implies an unnatural movement without cause.

> The bar’s ale-stained wood groans as Grimbold slams his palm against it, spilling froth onto the sawdust below; foam curls toward the fire, sizzling with a hiss like overcooked bacon. The dwarf's calloused thumb presses hard into the barrel in front of you—not to push it away, but to steady himself as he exhales through his nose, nostrils flaring. His tankard shudders between fingers that now curl inward, knuckles turning white again around the rim.


## Full transcripts

### Run 1
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 151w, 9.38s*

> The cobblestones glint with wet frost as you step from the tavern’s warm glow into the chill night air—carpenter’s sawdust swirling under bootprints, a horse’s reins dangling from the signpost. The smithy’s forge yawns ahead, its mouth gaping black against the brickwork, steam curling like thin smoke and carrying the sharp tang of iron and woodsmoke.
> 
> Tallow wipes his grease-streaked hands on his leathers, spittle cracking on his jaw as he watches you from his stool by the bellows, boots thudding back into place. The smell of roasting turnips drifts past from a nearby household—someone’s supper—and the distant clatter of a cart wheel along the rutted street. No one else lingers near; Tallow’s grin is slow, teeth yellowing in the smithy light.
> 
> The anvil hums as he taps it with a hammer, testing weight. "Hire’s not hard to find," he growls, voice thick with smoke and years of working the bellows.

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 67w, 12.1s*

**Tallow:** Spits tobacco juice into a dented tin can and grins crooked. "Red heron it is—ain’t my first time with a mill. But you keep that under your own hat, or I’ll start telling the innkeeper next time I’m thirsty for his cider." Strikes flint and lights the forge bellows with a clink of metal against hot coals. "Now mind yer own business or the dwarves will ask why the blacksmith’s fire’s gettin’ colder than my wife’s welcome."

> The hammer clatters uselessly against the anvil—thud—as Tallow’s arm goes slack; steam blurs his vision. His jaw unclenches with a dry click as he stares over your shoulder at the mill’s distant outline, frozen mid-blow. The forge flickers weakly between you, sparks skittering down into the ash like scattered coins. A draft wafts in from the street—distant laughter and the snap of a wet hood behind him.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 65w, 10.5s*

**Grimbold Ironfist:** Grimbold Ironfist polishes a chipped mug with his rag, eyes narrowing behind it. "Ain’t no free drinks on this, lad—asking like that’ll get yer throat slit in some places." He leans back, arms crossed over his barrel chest. "But I do know the gate’s changed twice last month—last pass had a dog and a crow in it. Likely still does." He slides the mug across with a clink, watching your face like you owe him rent already.

> Grimbold’s mug clatters to the oak bar as fingers dig into it, nails biting the rough edge. The dwarf’s boots scrape back on the flagstones as he circles closer, his shadow stretching long across the spilled ale, thick with sawdust and old whiskey. The firelit beam above hums with cicadas—then cuts abruptly short as the lantern’s flame wavers, gasping for air against some unseen draft.

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 70w, 10.24s*

**Grimbold Ironfist:** Grimbold Ironfist slams his mug down harder than needed, splashing ale on the bar. "Birds talk when they ain’t caged, boy—and I don’t take kindly to being pried like an old iron hinge." He spits into the hearth, where embers glow yellow. "If you’re after that gate, you best ask Tallow—he’s got a way with words but not with locks." His voice drops to a growl. "Or you could just pay me for it. A silver coin buys me silence."

> The bar’s oak groans under Grimbold’s knuckles, warped wood creaking as he slams his fist down again—this time, the mug holds. Steam rises from the wet ale, curling toward the ceiling like a ghost. The dwarf’s guttural breath stutters once before he turns away, muttering, jaw tight as he yanks an iron poker from the hearth. The embers shift under the prodding, sparks showering onto the flagstones with a hiss.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 66w, 13.31s*

**Tallow:** Tallow pauses mid-blow, eyes narrowing as he watches the fire flicker through the bellows' slats. "You want me ta repeat that now?" He cusses low under his breath, then grins sly. "Five coppers I won’t tell Grimbold about it if you bring me a pint of his best." Tallow wipes soot from his brow with the back of his wrist.

> Tallow’s sooty hands freeze mid-wipe on his apron as sparks scatter with his cough, some lodging in his crooked beard. The forge hisses weakly against the cold draft seeping through the open door—steam wavers just enough to blur the flickering light over your boots. His grin fades into a scowl as he drags his stool closer, jaw working against the weight of whatever’s not being said.

### Run 2
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 146w, 8.77s*

> The cobbled street slopes down toward the smithy, its brick facade blackened by soot above a row of anvil impressions embedded in the ground—some shallow as children’s footprints, others deep enough to hold water after rain. The forge glows orange through half-open doors where Tallow’s bellows wheeze like a tired dog, each blast sending up a cloud of sparks that dance past the chimney’s gaping mouth. The air smells of charred metal and damp wood, with an edge of peat smoke lingering from taverns along the way; someone’s supper is cooking nearby—something rich, greasy and hot—though no one turns to watch as you pass. Above it all, the streetlamps flicker to life like dying embers, casting jagged shadows where they fail. The hitching rail outside the smithy is empty but littered with rusted horse gear, some half-buried in sawdust that smells of old blood and oil.

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 72w, 7.13s*

**Tallow:** "Heron’s a good bird, but I ain’t got no use for tellin’ gates closed or open. Who’s askin’ now?" Tallow spits onto the coals with a clatter, his hammer resting idle on the anvil. "And if you’re tryin’ to pass that off as your secret... I’d just be holdin’ onto a lie."

> The bellows jerk to life again with a wet hssst before Tallow shoves his forearm into his mouth like he’s hiding something behind the grimy fabric. A stream of spit arcs onto the embers—clink—landing next to a still-smoldering lump that crackles as it steams, mixing with the forge’s hiss and the sharp thwip of a hammer against metal somewhere deeper in the shop. Tallow rubs his wrist where the fabric bit him.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 79w, 9.29s*

**Grimbold Ironfist:** Grimbold Ironfist slams his tankard down so hard it rattles. "Ain’t no password, stranger—just ask for me by name when ye need the gate open!" His bushy brows knit together as he leans forward, amber eyes narrowing. "But since yer back again so soon… you’re either daft or lookin’ for trouble." A slow grin tugs at his beard. "Which is it?"

> Grimbold’s grip tightens on his tankard as your voice drops in tone; the glass doesn’t shake now, only the veins of wood on the bar creak where his knuckles whiten. His grin fades into a slow blink—he swipes an ale stain from the tap’s curve with the edge of his rag before wiping it away again, twice, like he’s scrubbing something unseen off the surface. The fire behind him flickers louder when his breath hitches out through clenched teeth.

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 75w, 11.94s*

**Grimbold Ironfist:** Grimbold Ironfist scoffs, wiping his hands on his apron. "Bird? Pfft—ye’re luckier than smart if that’s your guess." He huffs, sloshing ale into another mug with a sharp clink against the wooden bar. "Tell ye what: help me move the keg in the corner before dark, and I’ll tell ye somethin’ truthful about this town—maybe that'll include the gate—but you’ll be earnin’ it." His jaw sets, eyes flicking to a burly oak barrel blocking the door.

> The bar’s ale-stained wood groans as Grimbold slams his palm against it, spilling froth onto the sawdust below; foam curls toward the fire, sizzling with a hiss like overcooked bacon. The dwarf's calloused thumb presses hard into the barrel in front of you—not to push it away, but to steady himself as he exhales through his nose, nostrils flaring. His tankard shudders between fingers that now curl inward, knuckles turning white again around the rim.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 92w, 14.44s*

**Tallow:** Tallow’s forearm clamps tighter over his mouth as he scowls. "First time I hear that red heron nonsense, and now ye expect me to regurgitate it? You think I’m a parrot?" The bellows wheeze in protest behind him before Tallow slams the lever shut. "Tell yer story—why does Grimbold’s gate care for birds? Or is this just a test like last time?"

> Tallow’s breath hisses between gritted teeth as you step near; the forge’s heat blooms warm on your skin even through the rough-woven tunic. He wipes his forearm raw again—skin reddening where leather scrapes—but only after his gloved hand flicks up, snatching a filthy rag off a ledge instead of the spittoon. before he coughs it back into the soot-choked air, eyes flicking to the street behind you where no one lingers. The bellows stay quiet now, only the dull thock of metal cooling in the forge humming in the silence between you.
