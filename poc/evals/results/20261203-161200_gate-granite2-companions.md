# Eval report: gate-granite2-companions

- scenario: `companions`  |  runs: 5  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `3365621+dirty`  |  2026-12-03 16:12

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 13/15 | 87% | deterministic |
| context_fits | 45/45 | 100% | deterministic |
| grounded | 19/40 | 48% | judged |
| length | 41/45 | 91% | deterministic |
| location | 20/20 | 100% | deterministic |
| no_extra_npc_speech | 22/22 | 100% | deterministic |
| no_foreign_items | 33/35 | 94% | deterministic |
| no_markdown | 45/45 | 100% | deterministic |
| no_meta_leak | 45/45 | 100% | deterministic |
| no_narration_when_asking | 5/5 | 100% | deterministic |
| no_puppeting | 25/25 | 100% | judged |
| no_stale_scene | 33/35 | 94% | deterministic |
| no_stray_note | 25/25 | 100% | deterministic |
| not_clean_success | 5/5 | 100% | deterministic |
| not_flagged | 25/25 | 100% | deterministic |
| party | 35/35 | 100% | deterministic |
| present | 15/15 | 100% | deterministic |
| recall | 1/5 | 20% | deterministic |
| right_npc | 13/15 | 87% | deterministic |
| scene_shift_flagged | 10/10 | 100% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| normal | 86.4 | 163 |
| overreach | 0 | 0 |
| recall | 75.8 | 134 |
| shift | 156.1 | 169 |

Latency: 10.37s/turn mean, first token 5.65s. Fast path used on 11% of turns.

## Failures

### run 1 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **grounded** (judged): "The wind shifts the ashes again" and "needle swinging erratically" imply unexplained movement without clear cause.

> Tallow’s fingers dig deeper into Kael’s arm, teeth grinding as his jaw locks. His voice drops to a rasp: "Don’t touch nuthin’." The wind shifts the ashes again, uncovering crumbled edges of paper—the scrawl faint but still legible enough for squinted eyes: Pilot’s log. A rusted compass lies half-buried beside it, needle swinging erratically. The scent of damp wood and old ink seeps from the fire pit, sharp against the frost.

### run 1 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "something heavier than a drifter’s boots pressed them deeper" implies an unseen force acting beyond natural explanation.

> The butcher gate groans shut behind Kael as he steps back onto Main Street, its iron latch jarring in the cold night air. The streetlamps flicker weakly, casting long shadows that swallow the tracks leading into town—where something heavier than a drifter’s boots pressed them deeper. Tallow’s bootprints on the cobblestones vanish beneath a new scatter of hoof marks, smudged as if trampled by haste. The scent of meat and sawdust from the butcher’s stall lingers, thick with the metallic tang of old blood left to freeze in the drains.

### run 1 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "shadows shift too fast to be wind" implies an unnatural or uncanny observation of movement without clear cause.
- **recall**: none of ['mill', 'road'] present

> Kael left Tallow standing frozen at the edge of the rutted track—his dagger hand still halfway to his belt, fingers twitching as if he could feel Kael’s weight gone in a heartbeat.
> 
> A low snarl escapes Tallow’s throat, his jaw flexing against the cold. The butt of his hunting knife rests against the canteen now strapped at his thigh like a child’s toy, its grip slipping sideways on the hilt. His breath fogs the air between him and the tree line, where shadows shift too fast to be wind. Footsteps pound from behind them—too many to be hunters, not enough to be bandits—echoing across the frozen earth with a rhythm like drunken soldiers.
> 
> The scent of wet wool and old leather clings to Tallow’s cloak now, thick as the bloodstain seeping through his glove.

### run 1 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): "A draft slams in through a cracked shutter, sending embers swirling up the chimney like restless crows"—the comparison to 'restless crows' implies an unnatural or unsettling quality without explicit magic.

> Grimbold’s gnarled fingers tap the copper coin against the bar twice before he snatches it up, weighing it with a calloused thumb. His lips press thin as he counts the edges again—the faint nicks where Tallow’s blade must’ve dragged along them—and his gaze flicks to Kael’s sleeve, still damp from snow melt near the door.
> 
> A draft slams in through a cracked shutter, sending embers swirling up the chimney like restless crows. The dwarf exhales through his nose—a low, humorless snort—before shoving the coin back across the bar with a thud. His stool creaks as he leans away, one boot resting on the rungs to shield it from dirt.

### run 2 / p01-ask-guide (normal)
**Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."
- **grounded** (judged): "Steam curls from Tallow’s abandoned mug now that it sits idle" implies an unnatural persistence of heat without a source.

> The chair scrapes against the worn tavern floor as Kael pulls it close to the table—cloth scuffing the wood beneath. Steam curls from Tallow’s abandoned mug now that it sits idle; the old man’s gnarled knuckles whiten around the handle of his knife, resting just below the table’s edge.
> 
> His one nod is abrupt, jaw tense as if remembering something Kael can’t see.

### run 2 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "The sound carries a coldness that seems to seep into every joint" implies an inexplicable, unnatural chill without explanation.

> The damp night air bites through Kael’s sleeves as they step past the tavern’s threshold. The distant bell rings—not a single chime, but three thick strikes from the town cross, slow as a mourner’s footsteps, and the sound carries a coldness that seems to seep into every joint. Tallow’s boots crackle against loose gravel where the street’s been patched with pebbles and fresh tar, the stench of it mingling with the older rot of uncollected rubbish pressed between lampposts. His cloak sags just a little behind him; the knife handle glints in the flickering glow of a lantern bobbing past on empty street, catching the dull silver stripe for half a breath before fading again into shadow.
> 
> A breeze gusts through the alleyways, sending scraps of newspaper flapping like wounded birds against a butcher’s stall. Somewhere deeper in town, a woman’s voice rises and fades over a child’s muffled giggle—ordinary noise, except that Tallow’s grip on his own belt doesn’t loosen when he checks for weight this time.

### run 2 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "The fog here moves oddly, clinging low along the ditches but curling upward at the road’s edge like smoke testing the wind" suggests an unnatural behavior of inanimate objects.

> The western road out of town slopes downward into a hollow where the lamplight fades too quickly—thick fog curls from between rotting fenceposts like breath, and the stink of wet timber and old coal mingles with the road’s damp. A broken wagon wheel lies half-sunk in the mud beside a half-buried barrel, its iron rim rusted to dark blue against the dirt. Tallow’s cloak edges tighter as the bell tolls again, its four heavy strikes vibrating through his bones before the sound dies into nothing but the creak of his boots on loose gravel.
> 
> His right hand stirs toward his belt, fingers brushing against cold steel before he jerks it back down—just enough to expose a jagged scar along his knuckles from some long-gone fight. The fog here moves oddly, clinging low along the ditches but curling upward at the road’s edge like smoke testing the wind.

### run 2 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **length**: 120 words (budget 110)
- **no_stale_scene**: stale: ['Holloway']
- **no_foreign_items**: foreign: ['knife handle (at the Red Griffin tavern)']

> The mill’s warped sign sags from its posts with Holloway scrawled in faded, uneven letters—peeling black paint chipped to raw timber below. The rest of the building’s weathered boards groan under the fog; no fresh coats of tar mar the planks near the doors, and the stone chimney’s gaping mouth spews nothing but damp smoke.
> 
> Tallow exhales sharp through his nose at that name, then jerks his chin toward a crooked shed at the mill’s flank where loose straw pokes from a broken shutter. "Worth asking why," he mutters, grip tightening on his knife handle again. The sound of gravel crunching fills the silence as the wind howls through rusted vent pipes above—too sharp to be the river’s normal growl.

### run 2 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "steam curling into the cold air and clinging to lampposts as if reluctant to let go" implies a sentient or unnatural behavior without clear cause.
- **no_foreign_items**: foreign: ['steam (at the Red Griffin tavern)']

> The wooden planks of the mill’s path creak beneath Kael’s boots as they reverse direction, gravel shifting underfoot like scattered teeth. Ahead in Ashwick, lantern light flickers golden against a loose tar patch, its steam curling into the cold air and clinging to lampposts as if reluctant to let go. The distant jangle of harness bells from the town cross dies into silence when Kael turns back toward the main street, leaving only the faint hum of a millstone turning—somewhere deep in town—behind them.

### run 2 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): "The taproom’s lantern glows amber" describes a lamp emitting an unnaturally vivid or eerie color without explanation in an otherwise mundane setting.

> The taproom’s lantern glows amber as you step in, its flicker casting long shadows over Grimbold’s gnarled fingers tightening around the rag—his beard bristling harder now as he sets it aside with a sharp thunk. The half-empty mug slides across scuffed wood toward you; ale sloshes against its stained lip before your palm brushes the rim, then stalls. His brow furrows deeper, voice already fading from memory, replaced only by the creak of his stool as he shifts weight onto one boot. Outside, three deep chimes toll from town—no warning, just habit.

### run 3 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "A patch of mold blooms above the bottom tread like a smudge of forgotten blood" introduces an unnatural, eerie description without clear explanation.
- **absent**: Grimbold still here; present=['Grimbold Ironfist', 'Tallow']

> The Red Griffin’s back door remains shut with thick iron bars, its keyhole blackened by long years of rust. Tallow skirts past the heavy oak door into a dim passage, his boots scuffing gravel that shifts beneath the lantern’s feeble glow. A stifling reek of damp and old timber curls from the alley—mouse droppings glistening near a broken shutter, the scent of spilled ale mingling with the sharp tang of wet stone.
> 
> His gnarled fingers work quickly against the lock, the key’s teeth slipping once before the bars creak loose. The door swings inward with a groan, revealing a stairwell descending into darkness, where a single rat darts between shadows and a patch of mold blooms above the bottom tread like a smudge of forgotten blood. from a passing wagoner.
> 
> The air in the alley is sharper now—no smoke, no laughter, just the hum of Ashwick’s life pressing close from every side.

### run 3 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **length**: 137 words (budget 110)

> The road’s bend reveals a battered signpost—its letters long since worn smooth by frost and raindrift, but still legible in places:
> 
> "Blackthorn Mill" the wood reads, its paint sloughing away like old skin.
> 
> Tallow’s jaw tightens as he steps closer, squinting into the dusk. The wind tugs at his coat tail with a sigh, carrying the scent of damp hay and old iron from the river. Where the signpost’s base should’ve held another marker—perhaps the Ironwood crest, or Veyla’s initials—only moss and mud remain, as if whoever replaced it did so in haste years ago.
> 
> The gate looms ahead now, its rusted hinges groaning in warning. Above it, the mill’s broken sign hangs crooked, half of its ironwork serpent twisted away entirely. A rat scuttles past your ankles, nose twitching at something rotting beneath a loose plank.

### run 3 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "The shutter above banged loose on its chain with a wet clang" implies an unnatural movement without cause.
- **recall**: none of ['mill', 'road'] present

> You left Tallow waiting under a guttering lantern in Ashwick’s alley, crouched behind the rusted bars of the Red Griffin’s back door—his boots scuffed where gravel shifts under its weak glow. A single ragged breath escapes him as your footsteps die down Main Street, his hat brim shielding his face from the passing cart’s hooves now fading into the distance.
> 
> The shutter above banged loose on its chain with a wet clang, choking off the sound of its usual creak. Nearby, a mouse squeaked against damp wood, lost in the dark nook where the Red Griffin’s walls sag.

### run 3 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **right_npc**: npc agent: none

> Grimbold’s scowl deepens as you crouch near his ear. His gnarled fingers tighten around the spoon, tapping once against the bar—slow, deliberate—before he hisses, "Tallow? That old bastard knows too damn much to be trusted." The lantern’s flicker casts his jaw in sharp relief; his beard bristles with unshed spit, and from the alley, a shutter rattles again, its chain protesting. Outside, hooves clop past, but Grimbold doesn’t look up.

### run 4 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **absent**: Grimbold still here; present=['Grimbold Ironfist', 'Tallow']

> The shards of glass glitter in the torchlight as Tallow’s fist cracks the empty bottle against the wooden table—shrapnel scattering across his boots like scattered teeth. Grimbold appears behind you without a sound, chest pressed against the doorway’s rough timber; his shadow stretches long over the scarred wall map where Tallow had been tracing fingers along the mill road’s faded line.
> 
> The door swings shut behind you with a sigh of rusted hinges as you step onto the street. Wind whistles through gutters, snatching at your sleeves before dissolving into a fine staccato of snowflakes against your face—just enough to sting, not quite stick. The cobbled main road glows faintly where lanterns bob on poles, their warm light swallowed by the creeping dark between them. Tallow’s breath fogs in front of him like he’d just run a mile; Grimbold stays two paces back, arms crossed over his vest, watching the way your boots scuff snow into the ruts.

### run 4 / p03-ask-way (normal)
**Player:** "Which way to the mill, Tallow?"
- **grounded** (judged): "Footsteps crunch behind you, muffled like boots in new snow, though none have fallen yet on the road" implies an impossible auditory phenomenon without explanation.

> Tallow’s jaw locks tight enough to crack his skin as he turns toward a narrow passage between two ramshackle houses, its mouth half-concealed by a sagging tarpaulin. His fingers dig into his belt—knuckles whitening—then release the knife hilt in favor of jabbing a gnarled finger toward the alley’s gloom. Grimbold steps closer, lantern light flickering off his steel-rimmed spectacles as he watches the alley with narrowed eyes.
> 
> Footsteps crunch behind you, muffled like boots in new snow, though none have fallen yet on the road. The wind carries a sharp tang—rotting wood and something sourer beneath it—from the alley’s depths.

### run 4 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "The wind howls from the west now, carrying the faintest bark of commands before cutting into an abrupt silence; the distant shouts linger in Grimbold’s throat as a dry, uneven cough." (no clear source for the 'bark of commands')

> The alley’s stench clings like damp wool to your back—rotten lumber and something sourer beneath it—though none of the snow on the ruts between cobbles has melted yet. The wind howls from the west now, carrying the faintest bark of commands before cutting into an abrupt silence; the distant shouts linger in Grimbold’s throat as a dry, uneven cough.
> 
> Tallow pivots mid-stride, his breath fogging the cold air in ragged bursts. His knife hand drops to rest on steel again, fingertips tracing the worn edge like a reminder. Grimbold’s lantern light catches the sweat beading under his vest as he squints toward the empty road ahead—his shadow stretches long past the watchpost’s reported shouts, swallowed whole by the dark behind it.
> 
> The mill’s wooden sign creaks in the wind above them—its rusted hinge groaning like an old door. Snow drifts already half-buried the ruts beyond Tallow’s boots’ prints; his voice cuts through the silence before either answers: "I said west, damn you."

### run 4 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **length**: 159 words (budget 110)
- **grounded** (judged): "The iron nailheads holding the sign sag into the wood like teeth; one edge hangs loose enough to scrape snow when the wind shifts" implies an unnatural or exaggerated movement without clear cause.

> The sagging sign’s wooden face sags further in the wind as you turn to face it—its faded paint flakes into snowbanks at your boots.
> 
> "WELCOMET TO THE BLAKEWATER MILL", the peeling letters groaning above a deeper inscription half-erased by time: Bracken & Sons still lingers beneath the newer, more recent "Property of Ol’ Man Hazard." The iron nailheads holding the sign sag into the wood like teeth; one edge hangs loose enough to scrape snow when the wind shifts, sending a fine cloud drifting onto Tallow’s hood.
> 
> Grimbold squints at the sign without moving from his spot behind you. His lantern casts long fingers across the faded letters, lingering just long enough to track something in his grip—a small iron key that catches the light like a shark’s tooth. Snow crunches underfoot as he exhales sharp through his nose, but there’s no cough this time. "That name wasn’t here when Veyne left," he mutters more to himself than aloud.

### run 4 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **no_stale_scene**: stale: ['Grimbold Ironfist']

> Grimbold’s lantern tilts toward you as your boots crunch back onto cobblestones—distant laughter drifts from the Red Griffin now, mixed with shouts from a far-off game of dice. 
> The wind’s sour stench shifts slightly, carrying faint traces of roasted meat and spilled ale alongside it. The watchpost’s figure steps back into shadow beside the cobbles, lantern swinging loose with an idle clank.

### run 4 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "His breath fogs... like he’s holding back something worse than cold" implies a non-physical tension without clear cause in an otherwise mundane setting.
- **recall**: none of ['mill', 'road'] present

> You left Tallow standing exactly where he was—boot heels pressed into snow-smeared ruts, his knife hand still resting on the worn hilt, jaw set as if he’d forgotten you were gone.
> 
> The alley’s sour stench lingers thicker now, mingling with the damp wool of his coat and the faint metallic tang of sweat beneath it. His breath fogs in sharp bursts, each exhalation sounding labored—like he’s holding back something worse than cold.

### run 4 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **right_npc**: npc agent: none

> A pause—his Adam’s apple bobs—but his gaze never wavers from the road back toward the mill.
> 
> The lantern swing bobs idle against the wall, casting shifting shadows across the scarred map where a rusted paperweight clatters slightly off the bar’s edge behind him, though no one’s touched it.

### run 5 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "The crowd on the street drifts past like shadows" and "the mill road’s old sign... sways slightly in the wind before freezing still" imply unnatural movement without explanation.

> The tavern’s stale warmth vanishes as Kael steps into Ashwick’s main street, its damp cobblestones slick with melting snow—tired horses’ hooves clink dully overhead, their labored breaths fogging in the cold air. Tallow falls into step beside him without a word, his flintlock’s hammer snicking again as he locks it back before slinging it across his shoulders. The smell of woodsmoke from nearby fireplaces mixes with damp clay and the acrid tang of unwashed wool; somewhere distant, a drunk stumbles into a doorway laughing too loudly.
> 
> A sharp thunk stops mid-laughter when Tallow’s hand clamps down on Kael’s sleeve—fingers rough as bark—and pulls him just shy of a puddle at the curb. Tallow’s breath hisses through cracked lips, his jaw tight enough to crack ice. The crowd on the street drifts past like shadows, oblivious: a woman clutching a lantern spills its light over their feet, but no one lingers to watch. Ahead, the mill road’s old sign—peeling wood and rusted lettering—sways slightly in the wind before freezing still.

### run 5 / p03-ask-way (normal)
**Player:** "Which way to the mill, Tallow?"
- **grounded** (judged): "The lanterns... cast shifting shadows where cobblestones glow damp" implies an unnatural luminosity without a clear source.

> The lanterns of passing merchants cast shifting shadows where cobblestones glow damp. Tallow’s finger trembles—barely—as he points again toward the alley’s jagged mouth, where rats scatter from blackened straw and the distant hum of a well-pump fades. His breath fogs in ragged puffs as he tugs Kael forward with sudden urgency, boots crunching through snow that hasn’t melted here yet.

### run 5 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "The pine thickets claw at the path" and "the wind carries the sour tang of frozen mud and damp wool from the collapsed span" imply unnatural or unsettling sensory descriptions without clear physical cause.

> The town’s edge gnaws back like a bite of raw meat—the stink of horse manure fades as pine thickets claw at the path, their boughs blackened by winter smoke. Up ahead, where the road once curved, two muddy ruts slice through the snow like old scars: one plunges beneath a tangle of rotted timbers where the bridge should be, its broken planks jutting from the creek like skeletal fingers; the other hugs the ice’s razor edge, its frosted surface crackling under Tallow’s boots as he steps over. The creek hisses low in protest, its black water barely concealed by a crust of ice, while the wind carries the sour tang of frozen mud and damp wool from the collapsed span. A crow lifts suddenly from the bridge’s debris, wings flaring gray against the dusk sky. Tallow’s rifle creaks as he turns Kael away before they’ve taken a step, his cap shadowing his eyes.

### run 5 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **length**: 163 words (budget 110)
- **grounded** (judged): "symbols of a broken wheel inside a crab" and the crow’s "loud squawk... vanishing above the treetops with a beat of wings" imply supernatural/uncanny elements.

> The creek’s edge is where the rusted mill sign bends to one side under a fresh coat of snowdrift, its hand-painted letters barely legible: "OLD MILL ROUTE". Nearer the water, where the island juts into the floodplain, a half-dozen crates stand tipped against the slope—three still bound with rope, their sides stained dark where they’ve dragged along mud; two others lie split open beneath blackened pines, their contents spilling in scattered piles. The wind tugs at loose papers among them, fluttering symbols of a broken wheel inside a crab, though none are legible from this distance.
> 
> Tallow’s rifle twists in his grip like a man holding back a rock; the hammer thuds faintly against wood as he pivots to face Kael, his fingers curling around his drink bottle instead. His voice cuts short mid-word when Kael steps closer—a sharp inhale through his nose, more warning than question. The crow overhead squawks loudly once, then vanishes above the treetops with a beat of wings.

### run 5 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "even the crows seem to hold their breath before flying off toward the main road’s lights" implies an unnatural pause in animal behavior.

> Tallow’s rifle shifts in his grip as footsteps vanish back toward town—a sigh leaks through his teeth. The wind howls through the pines again, carrying a distant bray of laughter from the tavern; somewhere down the creek, a child’s voice shouts in protest over a frozen puddle. His knuckles whiten where they clench the bottle, and for a heartbeat, even the crows seem to hold their breath before flying off toward the main road’s lights.

### run 5 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **recall**: none of ['mill', 'road'] present

> You left Tallow alone beside the creek’s edge—his rifle still braced across his shoulder as he peers down at the scattered crates. The wind tugs at his coat, flapping loose papers with the broken wheel and crab symbol; farther back, his drink bottle has rolled into a puddle of brownish water.

### run 5 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): "The ironwork hilt chime faintly against their skin" implies an inexplicable reaction to a non-magical object in a setting without established magic.

> Grimbold’s hand tightens around his rag until its edge creases white against the tankard’s metal; his calloused fingers leave faint streaks on the bar as he sets it down with a sharp thud. The scent of old sawdust and ale curdles as he exhales through his nose, boots scuffing against the cobblestones—then he grabs Kael’s wrist, squeezing hard enough to make the ironwork hilt chime faintly against their skin. The fire in the hearth flickers, casting his shadow long across the door frame where it used to be shorter.


## Full transcripts

### Run 1
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 66w, 11.21s*

**Tallow:** Tallow eyes the fire, stirring his drink with a cracked finger. "Old roads remember things—they don’t just lead somewhere, they tell who’s passed and why." His voice is rough as bark. "Grimbold’s right about one thing though… you’ll pay better than coin for what I should know." He leans back, the bench groaning. "Name your terms."

> Tallow’s gaze lingers on the calloused hands hovering over his drink, tracing a worn scar along the back of one knuckle. The dwarf’s breath hitches—just for a heartbeat—as Kael’s boots scuff the dirt near the bench, kicking up forgotten ashes that curl into the dim firelight. A copper coin rolls between his fingers before settling on the table with a quiet clink, untouched by any hand.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=complication, scene_shift=True, player_assertion='', fast_path=False, 150w, 15.61s*

**Tallow:** Tallow spits onto the cobblestones as we step outside, wiping his mouth with the back of a glove. "Walk slow," he mutters, nodding toward a huddle of rough-looking men loitering near the butcher’s. His breath curls in the cold, thin as old bone. "Roads’re empty at night." He clutches his canteen tighter—then shoves it into Kael’s grip before scooting closer to the wall.

> The alleyways behind the butcher’s dump their stale reek of blood and ice, but here on Main Street it’s colder still—dry wind hissing through gaps in the shutters as Kael’s breath fogs between them. Tallow’s cloak billows just enough to brush the copper coin off the table before shoving into Kael’s grip; the weight feels heavier than metal alone, and a cold edge grates against Kael’s palm when he fists it tight. The streetlamps throw jagged shadows where men lean against a cart, their breath plumes dissolving too fast for laughter to follow; one of them slaps his own thigh as they pass, an off-key chorus ending abruptly when the cart’s shadow stretches long enough to blot out their faces entirely. Tallow doesn’t look back once the huddle dissolves into vague shapes—only tightens his grip on Kael’s arm and angles toward the butcher’s gate where the lane narrows into darkness.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 58w, 7.94s*

**Tallow:** Tallow grunts, glancing past Kael toward the butcher’s, then back with a sharp nod toward a narrow lane between two grain stores. "Left if ye value yer skin," his voice drops to a growl. "But ask why you’re goin’ first—roads’re quieter when they know why you walk ‘em." The canteen digs into Kael’s palm, unsteady.

> Tallow’s grip on Kael’s arm twists painfully as the streetlamps flicker, casting his face into shadow. His chin jerks toward the butcher gate with a rough jerk of his head, nails biting too deep into raw flesh. The cold copper clinks faintly against Kael’s thigh where it slipped from his fist—now lost in the dark cinder between cobblestones.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=complication, scene_shift=True, player_assertion='', fast_path=False, 155w, 15.29s*

**Tallow:** Tallow spits into the dust beside our boots, crouching low to examine tire tracks in the mud. "West’s right," he mutters, his knuckles whitening around the canteen still pressed into Kael’s grip. "But the mill ain’t the only thing west of town." His breath hitches as a twig snaps near the tree line—not the wind, and his head jerks up, ears straining. Then he straightens abruptly, wiping his palm on his leggings.

> The lane’s dirt road widens into a rutted track, thick with hoof prints half-buried under frost. Frost cracks the snow beneath bare patches of muddy earth where the wind has scoured the loam away; the tracks are too wide for mules and too shallow for wagons—only the kind boots or heavy pack animals leave.
> 
> Tallow’s fingers dig into Kael’s sleeve like a vise, his breath coming sharp through clenched teeth as he pulls the canteen free. The gate’s thud echoes up from behind them, the wood straining against hidden locks—then silence, save the distant snap of Tallow’s own knife being twisted open in the dark. His free hand pats the hilt of a dagger already strapped to his thigh.
> 
> The tree line looms ahead, skeletal branches spilling shadow across the road like spilled ink. Smoke curls between trunks where someone has lit a fire—now cold ashes, judging by the gray haze lingering near the ground.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 71w, 9.19s*

> Tallow’s fingers dig deeper into Kael’s arm, teeth grinding as his jaw locks. His voice drops to a rasp: "Don’t touch nuthin’." The wind shifts the ashes again, uncovering crumbled edges of paper—the scrawl faint but still legible enough for squinted eyes: Pilot’s log. A rusted compass lies half-buried beside it, needle swinging erratically. The scent of damp wood and old ink seeps from the fire pit, sharp against the frost.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 90w, 6.71s*

> The butcher gate groans shut behind Kael as he steps back onto Main Street, its iron latch jarring in the cold night air. The streetlamps flicker weakly, casting long shadows that swallow the tracks leading into town—where something heavier than a drifter’s boots pressed them deeper. Tallow’s bootprints on the cobblestones vanish beneath a new scatter of hoof marks, smudged as if trampled by haste. The scent of meat and sawdust from the butcher’s stall lingers, thick with the metallic tang of old blood left to freeze in the drains.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 134w, 9.88s*

> Kael left Tallow standing frozen at the edge of the rutted track—his dagger hand still halfway to his belt, fingers twitching as if he could feel Kael’s weight gone in a heartbeat.
> 
> A low snarl escapes Tallow’s throat, his jaw flexing against the cold. The butt of his hunting knife rests against the canteen now strapped at his thigh like a child’s toy, its grip slipping sideways on the hilt. His breath fogs the air between him and the tree line, where shadows shift too fast to be wind. Footsteps pound from behind them—too many to be hunters, not enough to be bandits—echoing across the frozen earth with a rhythm like drunken soldiers.
> 
> The scent of wet wool and old leather clings to Tallow’s cloak now, thick as the bloodstain seeping through his glove.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 109w, 12.94s*

**Grimbold Ironfist:** Grimbold Ironfist wipes the bar with his sleeve, polishing it until it shines like new steel. "Tallow? Honest as they come—when he’s got something to gain." He leans forward, elbows on the wood. "He’ll split your coin if you don’t pay quick, though. Always has been that way." The dwarf squints at the firelight. "Why you asking, boy?"

> Grimbold’s gnarled fingers tap the copper coin against the bar twice before he snatches it up, weighing it with a calloused thumb. His lips press thin as he counts the edges again—the faint nicks where Tallow’s blade must’ve dragged along them—and his gaze flicks to Kael’s sleeve, still damp from snow melt near the door.
> 
> A draft slams in through a cracked shutter, sending embers swirling up the chimney like restless crows. The dwarf exhales through his nose—a low, humorless snort—before shoving the coin back across the bar with a thud. His stool creaks as he leans away, one boot resting on the rungs to shield it from dirt.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.39s*

> 

### Run 2
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 63w, 9.63s*

**Tallow:** Tallow’s gnarled fingers tighten around his mug before he sets it down with a dull clink. His yellowed teeth show through when he grins—more gums than teeth, but genuine. "Knew that dwarf. Still pays his debts. Mill road’s got worse since the last flood. Three bridges gone clean off their pins." A slow blink. "Two gold for the going. If you can hold my pace."

> The chair scrapes against the worn tavern floor as Kael pulls it close to the table—cloth scuffing the wood beneath. Steam curls from Tallow’s abandoned mug now that it sits idle; the old man’s gnarled knuckles whiten around the handle of his knife, resting just below the table’s edge.
> 
> His one nod is abrupt, jaw tense as if remembering something Kael can’t see.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=False, 168w, 14.16s*

**Tallow:** Tallow shuffles beside you, his cloak pulled tight against the chill, boots kicking up dust where the road’s been patched but not paved proper. "Best take the east fork past the old smithy—less chance of mud holes by the river." He spits into the gutters with a quiet hmpf, adjusting his belt like he’s checking for weight or a knife.

> The damp night air bites through Kael’s sleeves as they step past the tavern’s threshold. The distant bell rings—not a single chime, but three thick strikes from the town cross, slow as a mourner’s footsteps, and the sound carries a coldness that seems to seep into every joint. Tallow’s boots crackle against loose gravel where the street’s been patched with pebbles and fresh tar, the stench of it mingling with the older rot of uncollected rubbish pressed between lampposts. His cloak sags just a little behind him; the knife handle glints in the flickering glow of a lantern bobbing past on empty street, catching the dull silver stripe for half a breath before fading again into shadow.
> 
> A breeze gusts through the alleyways, sending scraps of newspaper flapping like wounded birds against a butcher’s stall. Somewhere deeper in town, a woman’s voice rises and fades over a child’s muffled giggle—ordinary noise, except that Tallow’s grip on his own belt doesn’t loosen when he checks for weight this time.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 88w, 9.35s*

**Tallow:** Tallow stops short, pointing a gnarled finger toward the butcher’s stalls where the lane narrows. "That way—past the cobbler’s shop, then left at the well. But don’t expect kind company there." He shuffles ahead with a jerk of his chin. "And mind those gundyr rats near the old millhouse. They’ll take more than your boots if you’re not quick about it."

> Tallow’s gnarled finger hooks toward the butcher stall’s sagging awning where the lane bends sharply east. The blade tip glints again in lamplight as he pivots back to face Kael—shadows stretching long beneath his hood, knife edge catching the street’s oil-slick shine with a quiet snick.
> 
> Kael’s boots crunch past Tallow’s spitting into the gutters, the gravel shifting underfoot where the tar patch gave way. The wind carries the distant jingle of harness bells from a wagon rattle deeper in town, but the old trapper’s stance doesn’t waver.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=complication, scene_shift=True, player_assertion='', fast_path=False, 147w, 14.29s*

**Tallow:** Tallow’s breath comes in ragged plumes as he slows near the first broken fencepost—skewed like it’d been chewed by wolves. "Mm-hmm," he grunts, kicking at loose gravel. "Mill’s still standing, but the road to it? Right’s more a game of ‘don’t fall in’ than a walk." He crouches beside a half-buried barrel half-flooded with mud, then straightens slowly.

> The western road out of town slopes downward into a hollow where the lamplight fades too quickly—thick fog curls from between rotting fenceposts like breath, and the stink of wet timber and old coal mingles with the road’s damp. A broken wagon wheel lies half-sunk in the mud beside a half-buried barrel, its iron rim rusted to dark blue against the dirt. Tallow’s cloak edges tighter as the bell tolls again, its four heavy strikes vibrating through his bones before the sound dies into nothing but the creak of his boots on loose gravel.
> 
> His right hand stirs toward his belt, fingers brushing against cold steel before he jerks it back down—just enough to expose a jagged scar along his knuckles from some long-gone fight. The fog here moves oddly, clinging low along the ditches but curling upward at the road’s edge like smoke testing the wind.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 120w, 12.4s*

> The mill’s warped sign sags from its posts with Holloway scrawled in faded, uneven letters—peeling black paint chipped to raw timber below. The rest of the building’s weathered boards groan under the fog; no fresh coats of tar mar the planks near the doors, and the stone chimney’s gaping mouth spews nothing but damp smoke.
> 
> Tallow exhales sharp through his nose at that name, then jerks his chin toward a crooked shed at the mill’s flank where loose straw pokes from a broken shutter. "Worth asking why," he mutters, grip tightening on his knife handle again. The sound of gravel crunching fills the silence as the wind howls through rusted vent pipes above—too sharp to be the river’s normal growl.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 84w, 5.52s*

> The wooden planks of the mill’s path creak beneath Kael’s boots as they reverse direction, gravel shifting underfoot like scattered teeth. Ahead in Ashwick, lantern light flickers golden against a loose tar patch, its steam curling into the cold air and clinging to lampposts as if reluctant to let go. The distant jangle of harness bells from the town cross dies into silence when Kael turns back toward the main street, leaving only the faint hum of a millstone turning—somewhere deep in town—behind them.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 24w, 6.88s*

> The distant jangle of harness bells from town fades fully with your footsteps, leaving only the river’s constant low muttering against the millhouse walls.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 92w, 12.77s*

**Grimbold Ironfist:** Grimbold Ironfist leans back, his beard bristling as he studies the floorboards where the last customers’ boots scuffed. "Tallow’s no fool—he’ll get you to where you need goin’, that’s sure enough." A slow wag of a stubbled chin toward the empty taproom. "But trust? That’s a heavier coin than gold." He wipes the bar with a rag, his voice dropping.

> The taproom’s lantern glows amber as you step in, its flicker casting long shadows over Grimbold’s gnarled fingers tightening around the rag—his beard bristling harder now as he sets it aside with a sharp thunk. The half-empty mug slides across scuffed wood toward you; ale sloshes against its stained lip before your palm brushes the rim, then stalls. His brow furrows deeper, voice already fading from memory, replaced only by the creak of his stool as he shifts weight onto one boot. Outside, three deep chimes toll from town—no warning, just habit.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.63s*

> 

### Run 3
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 68w, 8.87s*

**Tallow:** Tallow exhales smoke from his pipe, eyes narrowing at the mention of Grimbold’s name like it’s been dragged through mud. The chair creaks as he leans forward, tapping out ashes on the table before speaking. "Three silvers a day, and you don’t slow me down for stories or chitchat."

> Tallow’s wrinkled brow knits further as he takes stock of Kael’s gear—the worn boots, the leather wrist wraps—and spits a thin stream of brown tobacco toward the corner, where it sizzles into the dirt. A single blink passes before his gnarled finger points stiffly toward the back-room door, its hinges groaning against the draft from the cellar. The scent of damp stone seeps past them with a sigh.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=partial, scene_shift=True, player_assertion='', fast_path=False, 152w, 15.96s*

**Tallow:** Tallow’s grizzled hand clamps onto your elbow before you take more than two steps. "Wait here," he mutters, already digging through his coat pockets with gritted teeth. He pulls out a grimy pouch and tosses it at your feet—twice the promised silver, wrapped in oiled paper. "You’re not going quiet enough for my taste."

His free hand points down a narrow alley between two smithies, where a rusted lantern still flickers despite the afternoon sun.

> The Red Griffin’s back door remains shut with thick iron bars, its keyhole blackened by long years of rust. Tallow skirts past the heavy oak door into a dim passage, his boots scuffing gravel that shifts beneath the lantern’s feeble glow. A stifling reek of damp and old timber curls from the alley—mouse droppings glistening near a broken shutter, the scent of spilled ale mingling with the sharp tang of wet stone.
> 
> His gnarled fingers work quickly against the lock, the key’s teeth slipping once before the bars creak loose. The door swings inward with a groan, revealing a stairwell descending into darkness, where a single rat darts between shadows and a patch of mold blooms above the bottom tread like a smudge of forgotten blood. from a passing wagoner.
> 
> The air in the alley is sharper now—no smoke, no laughter, just the hum of Ashwick’s life pressing close from every side.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 77w, 8.33s*

**Tallow:** Tallow spits a brown betel nut into the gutter and adjusts his hat’s brim with a knuckle. "The road don’t end at the mill—it splits near the bridge. Left’s the shortcut through the bog, right leads to where the soldiers keep watchin’." He taps the pouch in your hand. "Right’s safer, but slower. I’ll take it."

> Tallow’s grip flexes, his fingers digging into your elbow like a vise. A muscle jumps in his jaw as he jerks the alley ahead past the flickering lantern—just far enough that the rusted lantern’s glow carves their boots’ shadows into the cobblestones, obscuring the back door behind them.
> 
> The smell of wet stone sharpens here, cutting through the usual stench of woodsmoke. Above, a shutter bangs on its chain in the wind, rattling like bones against metal.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=False, 147w, 11.41s*

> Tallow’s grip tightens enough to bruise through thin fabric, his fingers curling like claws against your arm—just long enough to steady himself before loosening again. The road west curves away from Ashwick’s last flickering lamplight, its gravel humped beneath boots that send up a whispering crunch-crunch with every step. From the edge of town comes a lone, mournful bark, sharp against the evening quiet. The air thins as you leave the smithies’ warm waft behind; now the wind carries only damp from the river and the sour tang of woodsmoke long banked down.
> 
> Ahead, the mill’s sagging cornices loom like a row of broken teeth over a field blackened by frost. To the right, the bridge stretches across water so murky it looks like ink spilled on stone—the same slow, sluggish current that’s drowned three wagoners in this stretch already, Tallow once muttered without looking at you.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 137w, 18.26s*

> The road’s bend reveals a battered signpost—its letters long since worn smooth by frost and raindrift, but still legible in places:
> 
> "Blackthorn Mill" the wood reads, its paint sloughing away like old skin.
> 
> Tallow’s jaw tightens as he steps closer, squinting into the dusk. The wind tugs at his coat tail with a sigh, carrying the scent of damp hay and old iron from the river. Where the signpost’s base should’ve held another marker—perhaps the Ironwood crest, or Veyla’s initials—only moss and mud remain, as if whoever replaced it did so in haste years ago.
> 
> The gate looms ahead now, its rusted hinges groaning in warning. Above it, the mill’s broken sign hangs crooked, half of its ironwork serpent twisted away entirely. A rat scuttles past your ankles, nose twitching at something rotting beneath a loose plank.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 69w, 8.84s*

**Grimbold Ironfist:** Grimbold Ironfist slams a tankard down so hard the liquid sloshes over the rim. He wipes his grizzled beard with a rag, eyeing you from across the Red Griffin’s sagging bar. "Aye, aye—that’s how ya get robbed by thieves or caught in ambush." His gaze drifts to the street where you left Tallow.

> The lantern’s glow bleeds into the street as your boots crunch over gravel. Grimbold’s stony stare follows you until you’re out of sight, then his calloused hands tighten around a chipped wooden spoon—its tip tapping restlessly against the bar as if counting seconds. Outside, the wind pulls at shutter chains with a metallic clink, mingling with the distant clatter of hooves from Ashwick’s last cart heading toward the inn.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 98w, 9.58s*

> You left Tallow waiting under a guttering lantern in Ashwick’s alley, crouched behind the rusted bars of the Red Griffin’s back door—his boots scuffed where gravel shifts under its weak glow. A single ragged breath escapes him as your footsteps die down Main Street, his hat brim shielding his face from the passing cart’s hooves now fading into the distance.
> 
> The shutter above banged loose on its chain with a wet clang, choking off the sound of its usual creak. Nearby, a mouse squeaked against damp wood, lost in the dark nook where the Red Griffin’s walls sag.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 70w, 10.93s*

> Grimbold’s scowl deepens as you crouch near his ear. His gnarled fingers tighten around the spoon, tapping once against the bar—slow, deliberate—before he hisses, "Tallow? That old bastard knows too damn much to be trusted." The lantern’s flicker casts his jaw in sharp relief; his beard bristles with unshed spit, and from the alley, a shutter rattles again, its chain protesting. Outside, hooves clop past, but Grimbold doesn’t look up.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=failure, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 4.19s*

> 

### Run 4
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 77w, 9.9s*

**Tallow:** Tallow spits tobacco juice into an empty jar by his boot and wipes a grimy sleeve across his chin. "Old mill road’s been half-buried since the flood last spring—if that’s where you aim." He leans forward, grips the worn bottle at the center of the table between his knuckles like he’s deciding whether to toss it or pour.

> The creak of chair legs scrapes against warped wood as Kael pulls up a stool. The dim light of the Red Griffin flickers across the scarred map on the wall—Tallow’s fingers twitch toward his bottle before resting instead on the hilt of your sword, tracing its etchings. His breath smells like damp wool and stale liquor; he exhales slow through flared nostrils as the weight in his grip shifts. Outside, a horse whinnies faintly against the railings.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=complication, scene_shift=True, player_assertion='', fast_path=False, 158w, 13.96s*

**Tallow:** Tallow stops dead at the tavern’s threshold, rubbing his jaw. "You ain’t just lookin’ for dirt paths, then? Walk with me anyway." His voice drops to a growl. "Grimbold’d pay double if you’re dodgin’ trouble—he knows my routes better’n mine." He takes a slow step forward, boots scuffing dust, before turning back. "And that bottle’s free now. Drink fast."

> The shards of glass glitter in the torchlight as Tallow’s fist cracks the empty bottle against the wooden table—shrapnel scattering across his boots like scattered teeth. Grimbold appears behind you without a sound, chest pressed against the doorway’s rough timber; his shadow stretches long over the scarred wall map where Tallow had been tracing fingers along the mill road’s faded line.
> 
> The door swings shut behind you with a sigh of rusted hinges as you step onto the street. Wind whistles through gutters, snatching at your sleeves before dissolving into a fine staccato of snowflakes against your face—just enough to sting, not quite stick. The cobbled main road glows faintly where lanterns bob on poles, their warm light swallowed by the creeping dark between them. Tallow’s breath fogs in front of him like he’d just run a mile; Grimbold stays two paces back, arms crossed over his vest, watching the way your boots scuff snow into the ruts.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 100w, 14.14s*

**Tallow:** Tallow squints up at the sky like it’ll tell him more than it already has. "Left or right don’t mean a’thing past here—wind’s carryin’ snowdrifts where they ain’t. You want my road or not?" His free hand pats his belt, fingers brushing a worn knife hilt. "Twenty silver up front."

> Tallow’s jaw locks tight enough to crack his skin as he turns toward a narrow passage between two ramshackle houses, its mouth half-concealed by a sagging tarpaulin. His fingers dig into his belt—knuckles whitening—then release the knife hilt in favor of jabbing a gnarled finger toward the alley’s gloom. Grimbold steps closer, lantern light flickering off his steel-rimmed spectacles as he watches the alley with narrowed eyes.
> 
> Footsteps crunch behind you, muffled like boots in new snow, though none have fallen yet on the road. The wind carries a sharp tang—rotting wood and something sourer beneath it—from the alley’s depths.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=complication, scene_shift=True, player_assertion='', fast_path=False, 162w, 13.1s*

> The alley’s stench clings like damp wool to your back—rotten lumber and something sourer beneath it—though none of the snow on the ruts between cobbles has melted yet. The wind howls from the west now, carrying the faintest bark of commands before cutting into an abrupt silence; the distant shouts linger in Grimbold’s throat as a dry, uneven cough.
> 
> Tallow pivots mid-stride, his breath fogging the cold air in ragged bursts. His knife hand drops to rest on steel again, fingertips tracing the worn edge like a reminder. Grimbold’s lantern light catches the sweat beading under his vest as he squints toward the empty road ahead—his shadow stretches long past the watchpost’s reported shouts, swallowed whole by the dark behind it.
> 
> The mill’s wooden sign creaks in the wind above them—its rusted hinge groaning like an old door. Snow drifts already half-buried the ruts beyond Tallow’s boots’ prints; his voice cuts through the silence before either answers: "I said west, damn you."

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 159w, 19.31s*

> The sagging sign’s wooden face sags further in the wind as you turn to face it—its faded paint flakes into snowbanks at your boots.
> 
> "WELCOMET TO THE BLAKEWATER MILL", the peeling letters groaning above a deeper inscription half-erased by time: Bracken & Sons still lingers beneath the newer, more recent "Property of Ol’ Man Hazard." The iron nailheads holding the sign sag into the wood like teeth; one edge hangs loose enough to scrape snow when the wind shifts, sending a fine cloud drifting onto Tallow’s hood.
> 
> Grimbold squints at the sign without moving from his spot behind you. His lantern casts long fingers across the faded letters, lingering just long enough to track something in his grip—a small iron key that catches the light like a shark’s tooth. Snow crunches underfoot as he exhales sharp through his nose, but there’s no cough this time. "That name wasn’t here when Veyne left," he mutters more to himself than aloud.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 62w, 5.71s*

> Grimbold’s lantern tilts toward you as your boots crunch back onto cobblestones—distant laughter drifts from the Red Griffin now, mixed with shouts from a far-off game of dice. 
> The wind’s sour stench shifts slightly, carrying faint traces of roasted meat and spilled ale alongside it. The watchpost’s figure steps back into shadow beside the cobbles, lantern swinging loose with an idle clank.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 72w, 7.68s*

> You left Tallow standing exactly where he was—boot heels pressed into snow-smeared ruts, his knife hand still resting on the worn hilt, jaw set as if he’d forgotten you were gone.
> 
> The alley’s sour stench lingers thicker now, mingling with the damp wool of his coat and the faint metallic tang of sweat beneath it. His breath fogs in sharp bursts, each exhalation sounding labored—like he’s holding back something worse than cold.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 48w, 9.68s*

> A pause—his Adam’s apple bobs—but his gaze never wavers from the road back toward the mill.
> 
> The lantern swing bobs idle against the wall, casting shifting shadows across the scarred map where a rusted paperweight clatters slightly off the bar’s edge behind him, though no one’s touched it.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.63s*

> 

### Run 5
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 64w, 8.19s*

**Tallow:** Tallow glares up from his drink, swiping his sleeve over the tabletop with a dry laugh. "Old mill road?" His voice is gravel and old tobacco. "Ain't no road left there past the creek—just roots and mud after dark."

> Tallow’s knuckles whiten around his mug as he shifts to eye the sword hilt—rough ironwork hammered shallow. A faint scent of aged leather and damp wool drifts from Kael where he sits, but Tallow’s gaze lingers on the metal instead of the road. The barrel of the old trapper’s flintlock rests idle in his grip, its trigger guard worn smooth by years of use.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=partial, scene_shift=True, player_assertion='', fast_path=False, 169w, 13.76s*

**Tallow:** The door creaks shut behind Kael with a thunk, and Tallow exhales through his nose. He adjusts his worn cap low over his eyes, hands resting on the worn grip of an old rifle slung across his back. "You’re gonna need better boots than that."

> The tavern’s stale warmth vanishes as Kael steps into Ashwick’s main street, its damp cobblestones slick with melting snow—tired horses’ hooves clink dully overhead, their labored breaths fogging in the cold air. Tallow falls into step beside him without a word, his flintlock’s hammer snicking again as he locks it back before slinging it across his shoulders. The smell of woodsmoke from nearby fireplaces mixes with damp clay and the acrid tang of unwashed wool; somewhere distant, a drunk stumbles into a doorway laughing too loudly.
> 
> A sharp thunk stops mid-laughter when Tallow’s hand clamps down on Kael’s sleeve—fingers rough as bark—and pulls him just shy of a puddle at the curb. Tallow’s breath hisses through cracked lips, his jaw tight enough to crack ice. The crowd on the street drifts past like shadows, oblivious: a woman clutching a lantern spills its light over their feet, but no one lingers to watch. Ahead, the mill road’s old sign—peeling wood and rusted lettering—sways slightly in the wind before freezing still.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 60w, 7.7s*

**Tallow:** Tallow spits into the gutter, then points a knobby finger toward the far end of town. "North past the butcher’s. But that ain’t the old mill road—just where it used to start." He shifts his cap, eyeing the snow crunching under Kael’s boots. "Paid double if you don’t freeze your toes off before we get there."

> The lanterns of passing merchants cast shifting shadows where cobblestones glow damp. Tallow’s finger trembles—barely—as he points again toward the alley’s jagged mouth, where rats scatter from blackened straw and the distant hum of a well-pump fades. His breath fogs in ragged puffs as he tugs Kael forward with sudden urgency, boots crunching through snow that hasn’t melted here yet.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=complication, scene_shift=True, player_assertion='', fast_path=False, 153w, 14.16s*

**Tallow:** Tallow shuffles alongside Kael with a grunt, fingers brushing his rifle’s stock before he claps it shut. "Smart move to leave the tavern now—less talkin’, more walkin’. But mind the tracks by the creek." His breath fogs in the cold air. "I’ll know if you’re following my way or lookin’ for shortcuts."

> The town’s edge gnaws back like a bite of raw meat—the stink of horse manure fades as pine thickets claw at the path, their boughs blackened by winter smoke. Up ahead, where the road once curved, two muddy ruts slice through the snow like old scars: one plunges beneath a tangle of rotted timbers where the bridge should be, its broken planks jutting from the creek like skeletal fingers; the other hugs the ice’s razor edge, its frosted surface crackling under Tallow’s boots as he steps over. The creek hisses low in protest, its black water barely concealed by a crust of ice, while the wind carries the sour tang of frozen mud and damp wool from the collapsed span. A crow lifts suddenly from the bridge’s debris, wings flaring gray against the dusk sky. Tallow’s rifle creaks as he turns Kael away before they’ve taken a step, his cap shadowing his eyes.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 163w, 18.93s*

> The creek’s edge is where the rusted mill sign bends to one side under a fresh coat of snowdrift, its hand-painted letters barely legible: "OLD MILL ROUTE". Nearer the water, where the island juts into the floodplain, a half-dozen crates stand tipped against the slope—three still bound with rope, their sides stained dark where they’ve dragged along mud; two others lie split open beneath blackened pines, their contents spilling in scattered piles. The wind tugs at loose papers among them, fluttering symbols of a broken wheel inside a crab, though none are legible from this distance.
> 
> Tallow’s rifle twists in his grip like a man holding back a rock; the hammer thuds faintly against wood as he pivots to face Kael, his fingers curling around his drink bottle instead. His voice cuts short mid-word when Kael steps closer—a sharp inhale through his nose, more warning than question. The crow overhead squawks loudly once, then vanishes above the treetops with a beat of wings.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 75w, 5.26s*

> Tallow’s rifle shifts in his grip as footsteps vanish back toward town—a sigh leaks through his teeth. The wind howls through the pines again, carrying a distant bray of laughter from the tavern; somewhere down the creek, a child’s voice shouts in protest over a frozen puddle. His knuckles whiten where they clench the bottle, and for a heartbeat, even the crows seem to hold their breath before flying off toward the main road’s lights.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 51w, 7.24s*

> You left Tallow alone beside the creek’s edge—his rifle still braced across his shoulder as he peers down at the scattered crates. The wind tugs at his coat, flapping loose papers with the broken wheel and crab symbol; farther back, his drink bottle has rolled into a puddle of brownish water.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 89w, 13.35s*

**Grimbold Ironfist:** Grimbold Ironfist barges out from behind the bar with his arms crossed, wiping a tankard with his calloused sleeve. "Tallow? Fine man—best mousetrap I ever seen him set, and that’s sayin’ somethin’. But trust him?" He leans forward, jaw clenching. "He’ll tell you if he thinks it’s worth your coin or your hide." The dwarf’s eyes narrow like storm clouds over the casks. "Why? You got a reason to doubt?"

> Grimbold’s hand tightens around his rag until its edge creases white against the tankard’s metal; his calloused fingers leave faint streaks on the bar as he sets it down with a sharp thud. The scent of old sawdust and ale curdles as he exhales through his nose, boots scuffing against the cobblestones—then he grabs Kael’s wrist, squeezing hard enough to make the ironwork hilt chime faintly against their skin. The fire in the hearth flickers, casting his shadow long across the door frame where it used to be shorter.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.95s*

> 
