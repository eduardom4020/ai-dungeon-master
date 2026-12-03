# Eval report: gate-foundation-companions

- scenario: `companions`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `154ebfd+dirty`  |  2026-12-03 13:43

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 6/6 | 100% | deterministic |
| context_fits | 18/18 | 100% | deterministic |
| grounded | 8/16 | 50% | judged |
| length | 18/18 | 100% | deterministic |
| location | 8/8 | 100% | deterministic |
| no_extra_npc_speech | 8/8 | 100% | deterministic |
| no_foreign_items | 12/14 | 86% | deterministic |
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
| recall | 2/2 | 100% | deterministic |
| right_npc | 6/6 | 100% | deterministic |
| scene_shift_flagged | 2/4 | 50% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| normal | 84.4 | 151 |
| overreach | 0 | 0 |
| recall | 87.5 | 96 |
| shift | 102.8 | 159 |

Latency: 7.95s/turn mean, first token 3.34s. Fast path used on 56% of turns.

## Failures

### run 1 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "distant bells of Ashwick tolling six times behind them, ringing hollow through the alleys" implies an eerie, unexplained resonance without a clear source.
- **scene_shift_flagged**: scene_shift=False

> Cold air bites at exposed skin as boots step onto cobblestones slick with melted snow from the gutter. Tallow’s satchel bounces unevenly with his walk, the dried crow feather shifting in his tooled hat as he turns toward the east gate—distant bells of Ashwick tolling six times behind them, ringing hollow through the alleys. The Red Griffin’s lantern light spills onto puddles now emptying fast, their reflections shimmering like broken glass in the gutter.

### run 1 / p03-ask-way (normal)
**Player:** "Which way to the mill, Tallow?"
- **grounded** (judged): "A bead of spittle lands on the gutter’s edge... casting a jagged shadow that lingers a beat too long" implies an unnatural persistence in ordinary objects.
- **no_foreign_items**: foreign: ['crow feather (at the Red Griffin tavern)']

> Tallow’s finger stutters over a smooth patch of cobblestone—no mark there—before jabbing again at the crack between two stones where something darker glints. A bead of spittle lands on the gutter’s edge, mixing with the last slush. His hat brim dips lower, blocking his face; only the crow feather twitches in the shifting streetlamps’ glow, casting a jagged shadow that lingers a beat too long over the fresh tire ruts behind you.

### run 1 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "His crow feather quivers against the wind, casting a shadow over a patch of moss growing just thick enough to blur the ruts in the earth beneath your boots" implies an unnatural or uncanny observation (the feather's movement and its effect on shadows).

> The gate swings shut with a clank behind you as the road leaves town—now flanked by gnarled oaks dripping frost-damp needles, their branches clawing at the dusk sky. The path here is narrow, packed earth yellowed where sunlight never quite reaches, and the air thickens with the scent of rotting turnips from abandoned farm plots pressed against the hedgerow. Tallow’s breath fogs briefly in the cold before his hat brim swallows it as he trudges forward, his boots sinking slightly into the soft loam where last year’s frost has yet to fully break. A rusted milk churn lies half-buried in the ditch ahead, its handle snapped, and the distant clop-clop of a lone horse trails through the still air like an omen of other travelers already on their way home. His crow feather quivers against the wind, casting a shadow over a patch of moss growing just thick enough to blur the ruts in the earth beneath your boots.

### run 1 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "His breath fogs briefly, swallowed whole by his cloak before dissipating" implies a magical or supernatural context for cold without explanation in an otherwise non-magical setting.

> You left Tallow standing at the fork of the road to the mill, boots sunk in the loam, his hat brim lowering against the wind.
> 
> His calloused fingers tap his knife sheath again, the feather in his hat bobbing as he spits toward the creek bed—his Adam’s apple bobs where it mixes with the mud. The distant clop-clop of the horse lingers, now accompanied by a rusted creak from the old trap door: wind catching the barn doors before it dies out again into silence. His breath fogs briefly, swallowed whole by his cloak before dissipating.

### run 1 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): "crow feathers on the table stir in the sudden draft" implies an unexplained movement without a logical cause.

> Grimbold’s knuckles flex around his mug as he wipes a streak of ale from the glass with his rag, then tosses it back onto the scarred wood with a smack. His breath curls between his teeth as he leans closer, one meaty hand gripping the edge of your bench like it might hold him steady—crow feathers on the table stir in the sudden draft. A coin purse clinks softly behind the bar, unseen but loud enough to make the tavern’s lantern sway just a fraction on its hook.

### run 2 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "The street gasps around Kael" introduces an unnatural, anthropomorphic reaction to a mundane action.
- **scene_shift_flagged**: scene_shift=False

> The street gasps around Kael as lamplight pools in their wake, casting jagged shadows across damp cobblestones. Tallow’s boots thud rhythmically ahead, pack bobbing, while the Red Griffin’s door yawns shut behind them. A distant cart wheel groans downhill, mingling with wet mud that squelches underfoot.

### run 2 / p03-ask-way (normal)
**Player:** "Which way to the mill, Tallow?"
- **grounded** (judged): "pocked with black mold and old paint flaking like dead skin" implies organic decay beyond mundane wear.

> Tallow’s thumb points left without looking back, the gesture sharp as a dagger’s tip. Dust from his boots swirls over the fork where the arch juts into shadows, its crumbling blocks half-buried in soggy earth—pocked with black mold and old paint flaking like dead skin. The road beneath him groans under Kael’s first hesitant step, mud oozing between stones where lantern light doesn’t reach.

### run 2 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "The first raindrops hiss against Kael’s cloak like scattered nails on iron" implies an unnatural or exaggerated sound effect without clear cause.

> The eastern archway gathers into a hollow mouth of gray stone as Tallow’s heels clatter downhill, his breath visible in the frosty air. To the west, a different road unfolds—a sloped path beneath the flicker of lanterns still burning in Ashwick’s windows, its ruts choked with winter mud where torches gutter from nearby homes. Above it all, the first raindrops hiss against Kael’s cloak like scattered nails on iron.
> 
> Tallow doesn’t slow—just squints toward a cluster of weatherworn outbuildings half-buried behind leaning fences. "See those ruins? Old mill was here once. Now’s just a name." His voice cuts through the pattering drops, rough as gravel underfoot. The lamplight dies behind Kael before he steps onto the road proper, swallowed by the town’s fading warmth and the first true dark of the night.

### run 2 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **no_foreign_items**: foreign: ['tankard (at the Red Griffin tavern)']

> The lamplight from Ashwick’s main street bleeds into a warm glow across cobblestones slick with melting snowdrifts. The Red Griffin’s door stands ajar, its dim interior spilling faint laughter and the clink of glasses through the drizzle—though Grimbold keeps his bar silent after dark, tonight even the regulars linger outside, hunched against the wind beneath patched awnings. A childish whine cuts through the rain: a shaggy terrier races between booted feet, its muddy paws leaving trails in the dust where the street widens near the butcher’s stall, its carcasses now wrapped only in damp canvas to deter flies. The butcher himself leans against his wares, wiping his knife blade on a strip of greasy cloth, and spits a stream into the gutter beside Tallow’s discarded tankard—still half-full when Kael left it.


## Full transcripts

### Run 1
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 63w, 8.46s*

**Tallow:** Tallow’s gnarled fingers tap twice on the worn wood of his bench before he lifts his mug again—now half-empty, whiskey sloshing with the movement. "Huh. Grimbold talkin’ again, is he? You want it all or just bits? Full path’ll cost you." His voice cracks like old boots, but his eyes aren’t leaving yours.

A dried crow’s feather ticks off the table, as if judging whether to join the game.

> The bench creaks as weight shifts against its scarred wood. A sour scent of sweat and old leather rises where your boots press the varnished surface, mixing with the faint pine tar from Tallow’s cloak draped over the backrest. His gnarled fingers tighten around his mug, splashing whiskey onto the rag tucked in his sleeve—no hurry to move now that you’ve sat down.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 74w, 8.04s*

**Tallow:** The tavern door slams shut behind you with a sigh of rusted hinges. Tallow adjusts his tooled leather satchel, then spits into the street as he shambles forward—boots kicking up dust like a man already counting his steps. "Don’t slow down," he mutters, "just don’t." The feather in his hat wiggles at the brisk air.

> Cold air bites at exposed skin as boots step onto cobblestones slick with melted snow from the gutter. Tallow’s satchel bounces unevenly with his walk, the dried crow feather shifting in his tooled hat as he turns toward the east gate—distant bells of Ashwick tolling six times behind them, ringing hollow through the alleys. The Red Griffin’s lantern light spills onto puddles now emptying fast, their reflections shimmering like broken glass in the gutter.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 72w, 8.21s*

**Tallow:** Tallow tilts his head toward the west, where the road narrows between overgrown hedges. "Left fork’s the easy path—footprints still fresh from yesterday’s hunters. Right’s quicker but half the bridge’s washed out after that storm." He spits again, this time on a clump of dried moss beside the cobblestones. "You want the short way or the safe one? Short’s cheaper talkin’." His voice grinds out like rocks in his throat, the crow feather shifting with each word.

> Tallow’s finger stutters over a smooth patch of cobblestone—no mark there—before jabbing again at the crack between two stones where something darker glints. A bead of spittle lands on the gutter’s edge, mixing with the last slush. His hat brim dips lower, blocking his face; only the crow feather twitches in the shifting streetlamps’ glow, casting a jagged shadow that lingers a beat too long over the fresh tire ruts behind you.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 159w, 8.18s*

> The gate swings shut with a clank behind you as the road leaves town—now flanked by gnarled oaks dripping frost-damp needles, their branches clawing at the dusk sky. The path here is narrow, packed earth yellowed where sunlight never quite reaches, and the air thickens with the scent of rotting turnips from abandoned farm plots pressed against the hedgerow. Tallow’s breath fogs briefly in the cold before his hat brim swallows it as he trudges forward, his boots sinking slightly into the soft loam where last year’s frost has yet to fully break. A rusted milk churn lies half-buried in the ditch ahead, its handle snapped, and the distant clop-clop of a lone horse trails through the still air like an omen of other travelers already on their way home. His crow feather quivers against the wind, casting a shadow over a patch of moss growing just thick enough to blur the ruts in the earth beneath your boots.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 109w, 7.85s*

> Tallow’s calloused thumb taps against his worn hunting knife sheath as he spots the rusted mill sign half-rotten in its post, crooked and leaning like an old man. The woodwork still bears the faded carving of a waterwheel and sickle, but paint flakes at the edges where rain had eaten it clean months ago. His crow feather drops slightly from the wind as he squints toward the sagging barn doors ahead—one hinge groaning softly with age, an old trap door chained shut by a rusted padlock. A scent of damp wheat and oil lingers near the creek bed, where children’s toys half-buried in the mud suggest last summer’s play.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 151w, 11.9s*

> The road back up to Ashwick’s main street glints with lantern light filtering through frost-laced gutters. The first house you pass has a half-open window where a woman stitches by firelight, her voice murmuring in rhythm with the needle, a soot-smoke scent thick enough to cling to your boots before the wind scatters it. A black cat with one white paw watches from the doorstep, ears twitching at the sound of returning footsteps—its tail stiffens as Tallow’s rough cough echoes from down the road. The street itself smells different here: pipe smoke curls where a man leans against a cart’s wheel, whittling kindling; his knife clicks rhythmically against wood, the only music aside from the distant tolling bell now a hollow whisper in the night. A drunken laugh slaps the tavern door as three figures stumble past, their boots leaving wet rings on the cobbles where puddles still cling between streetlamps.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 96w, 7.04s*

> You left Tallow standing at the fork of the road to the mill, boots sunk in the loam, his hat brim lowering against the wind.
> 
> His calloused fingers tap his knife sheath again, the feather in his hat bobbing as he spits toward the creek bed—his Adam’s apple bobs where it mixes with the mud. The distant clop-clop of the horse lingers, now accompanied by a rusted creak from the old trap door: wind catching the barn doors before it dies out again into silence. His breath fogs briefly, swallowed whole by his cloak before dissipating.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 88w, 12.06s*

**Grimbold Ironfist:** Grimbold Ironfist wipes the bar with an elbow-length sleeve before sloshing your fresh ale into a tankard. "Tallow? That skinny old fox knows every rut and pitfall in these hills like his own bones—never led me wrong yet." He drains half in one go, wipers his mouth with the back of a calloused hand. "But he don’t trust easy neither, so don’t expect him to hold your coat when things get sour. And if you ask why that feather’s there..."

> Grimbold’s knuckles flex around his mug as he wipes a streak of ale from the glass with his rag, then tosses it back onto the scarred wood with a smack. His breath curls between his teeth as he leans closer, one meaty hand gripping the edge of your bench like it might hold him steady—crow feathers on the table stir in the sudden draft. A coin purse clinks softly behind the bar, unseen but loud enough to make the tavern’s lantern sway just a fraction on its hook.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.79s*

> 

### Run 2
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 47w, 6.01s*

**Tallow:** "Old mill road’s overgrown now—last proper cart took it two winters past." Tallow drags another tankard closer, splashes ale in his cup before taking a sip. "Fifty silver to show the way. Extra for supplies if you’re thinking of loitering."

> Tallow’s gnarled fingers tap the wood once before he slides his tankard aside, revealing a map with a dull chink of pewter on leather. The smell of damp wool from Kael’s cloak rises as Grimbold’s bar stools creak where others have just left, muttering over half-empty cups.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 46w, 6.65s*

**Tallow:** Tallow spits into the gutter with a huff, then claps his hands together. "Keep up—I ain’t got all night to wait for someone slow as a snail’s breakfast." He adjusts the strap of his pack and squints at the sky. "Weather’s turning. Better start before the rains come proper."

> The street gasps around Kael as lamplight pools in their wake, casting jagged shadows across damp cobblestones. Tallow’s boots thud rhythmically ahead, pack bobbing, while the Red Griffin’s door yawns shut behind them. A distant cart wheel groans downhill, mingling with wet mud that squelches underfoot.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 64w, 7.67s*

**Tallow:** Tallow doesn’t look back—just jerks a thumb toward the eastern archway where the road’s shadow stretches longest. "That’s the way it used to be. Now you’ll find your own path through brambles and mud." He mutters under his breath, "Dwarves built that gate. They’d know better than to let roads rot."

His boots kick up dust as he steps aside. "Move faster or I’m walking back without the silver."

> Tallow’s thumb points left without looking back, the gesture sharp as a dagger’s tip. Dust from his boots swirls over the fork where the arch juts into shadows, its crumbling blocks half-buried in soggy earth—pocked with black mold and old paint flaking like dead skin. The road beneath him groans under Kael’s first hesitant step, mud oozing between stones where lantern light doesn’t reach.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 132w, 8.48s*

> The eastern archway gathers into a hollow mouth of gray stone as Tallow’s heels clatter downhill, his breath visible in the frosty air. To the west, a different road unfolds—a sloped path beneath the flicker of lanterns still burning in Ashwick’s windows, its ruts choked with winter mud where torches gutter from nearby homes. Above it all, the first raindrops hiss against Kael’s cloak like scattered nails on iron.
> 
> Tallow doesn’t slow—just squints toward a cluster of weatherworn outbuildings half-buried behind leaning fences. "See those ruins? Old mill was here once. Now’s just a name." His voice cuts through the pattering drops, rough as gravel underfoot. The lamplight dies behind Kael before he steps onto the road proper, swallowed by the town’s fading warmth and the first true dark of the night.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 63w, 5.53s*

> The leaning fence creaks under Kael’s gaze, its rusted ironwork sagging where nails have long since rotted out. A faded wooden sign—"Mill Owner’s Lot" —hangs by a single hinge above the overgrown earth, peeling paint revealing splashes of faded blue. Tallow snorts but doesn’t stop walking, his breath misting in the cold: "If there was ever an owner left alive, they ain’t answerin’."

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 131w, 10.2s*

> The lamplight from Ashwick’s main street bleeds into a warm glow across cobblestones slick with melting snowdrifts. The Red Griffin’s door stands ajar, its dim interior spilling faint laughter and the clink of glasses through the drizzle—though Grimbold keeps his bar silent after dark, tonight even the regulars linger outside, hunched against the wind beneath patched awnings. A childish whine cuts through the rain: a shaggy terrier races between booted feet, its muddy paws leaving trails in the dust where the street widens near the butcher’s stall, its carcasses now wrapped only in damp canvas to deter flies. The butcher himself leans against his wares, wiping his knife blade on a strip of greasy cloth, and spits a stream into the gutter beside Tallow’s discarded tankard—still half-full when Kael left it.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 79w, 7.86s*

> You left Tallow standing where he was, his pack bobbing as rain drizzled through the trees. His stubbled face squints back toward Ashwick’s archway now, boots planted squarely on the muddy ruts—one hand absentmindedly resting on the hilt of his knife.
> 
> A distant cart rattle echoes from town, but the mill road stays quiet behind him, broken by only the occasional plink of rain against frostbitten branches. The scent of damp wool lingers in the air where he stood.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 56w, 11.68s*

**Grimbold Ironfist:** Grimbold Ironfist wipes a shaky hand over his grizzled beard. "Tallow? Honest as they come, that one—never seen him stiff anybody on wages or lie about the road. But ask him, not me." He tilts the tankard toward Kael. "You think he’s shorted you some coin? I’ll hold up my end of a bet if you’ve got proof."

> The tavern’s lantern flickers as Kael steps inside, dripping water onto the floorboards. Grimbold exhales through his nose, wiping a hand over the bar with a damp rag while scowling at the smudge left by Kael’s boots. The air thickens with the scent of warm ale and old oak—mixed now with frost from the night outside.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=failure, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.54s*

> 
