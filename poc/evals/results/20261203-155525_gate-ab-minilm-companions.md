# Eval report: gate-ab-minilm-companions

- scenario: `companions`  |  runs: 5  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `3365621+dirty`  |  2026-12-03 15:55

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 15/15 | 100% | deterministic |
| context_fits | 45/45 | 100% | deterministic |
| grounded | 21/40 | 52% | judged |
| length | 45/45 | 100% | deterministic |
| location | 20/20 | 100% | deterministic |
| no_extra_npc_speech | 20/20 | 100% | deterministic |
| no_foreign_items | 34/35 | 97% | deterministic |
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
| recall | 4/5 | 80% | deterministic |
| right_npc | 15/15 | 100% | deterministic |
| scene_shift_flagged | 5/10 | 50% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| normal | 84.2 | 165 |
| overreach | 0 | 0 |
| recall | 63.8 | 93 |
| shift | 116.1 | 161 |

Latency: 8.43s/turn mean, first token 3.55s. Fast path used on 56% of turns.

## Failures

### run 1 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "The distant chime of Ashwick’s curfew bell ringing from the watchtower like a sigh" implies an unnatural or exaggerated sound effect without clear physical cause.
- **scene_shift_flagged**: scene_shift=False

> The gate’s heavy iron hinges groan as it swings shut behind them, shaking loose cobblestones under Tallow’s boots. His coat flares open just long enough to reveal the worn hilt of a hunter’s knife at his belt before he tucks his hands deeper into his pockets, the distant chime of Ashwick’s curfew bell ringing from the watchtower like a sigh. Dust kicked up by passing feet swirls in the lamplight’s wavering glow as Tallow pulls Kael toward the shadowed alleys where street lamps thin to darkness.

### run 1 / p03-ask-way (normal)
**Player:** "Which way to the mill, Tallow?"
- **grounded** (judged): "The lantern’s glow bleeds through cracks in crumbling brick walls like a dying ember" implies an unnatural quality to the light without explicit magical context.

> Tallow’s grip twists Kael’s shoulder harder, digging calluses into worn leather. His breath mists as he jerks forward—cobblestones clatter under hastened boots—the alley’s stink of damp rats and old hay hits sharp against the ale-warm air. The lantern’s glow bleeds through cracks in crumbling brick walls like a dying ember.

### run 1 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "The stink of old wool gives way to wet earth and something older—decay beneath the snow’s thin cover, the scent of things buried too long but still waking with frost" implies a non-physical, eerie sensation beyond ordinary decay.

> The road west stretches before them, a narrow swath of packed dirt cutting through brittle underbrush where street lamps had never reached. Tallow’s boots kick up gray dust as the gate’s distant clang dies into silence, his breath forming plumes in the thickening cold. The mill looms ahead—its crumbling stone facade half-collapsed, the roof sagging like a sick man’s ribs, yet still holding its silhouette against the dying sun: three uneven chimneys belching black smoke where any warmth might once have risen.
> 
> A distant howl cuts through the wind, raw and close, too low for a wolf. Tallow doesn’t pause. His fingers dig into his coat pocket until he pulls out a rusted flask, tilting it up in silent offering before taking a swig that steals his breath away. The stink of old wool gives way to wet earth and something older—decay beneath the snow’s thin cover, the scent of things buried too long but still waking with frost.

### run 1 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "The wind’s howl still drags from the ruins" and "a child’s cry cuts through it" imply unexplained phenomena without clear sources.

> You left Tallow on the dirt road west of Ashwick.
> 
> The wind’s howl still drags from the ruins, but closer now—a child’s cry cuts through it as they tumble past the gate, their snow-packed boots leaving fresh indentations in the muddy planks outside The Scratch’d Pig.

### run 1 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): "something between a scoff and an exhale that fogs slightly in the tavern’s stale air" implies a magical or supernatural element (breath fogging unnaturally).

> Grimbold’s lips curl beneath his beard as he eyes you, then snorts under his breath—something between a scoff and an exhale that fogs slightly in the tavern’s stale air. The scent of wet wool from your boots lingers on the floorboards, still damp from where you stood earlier.

### run 2 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **scene_shift_flagged**: scene_shift=False

> The lanterns along Ashwick’s main street flicker in the wind as you step out, their amber glow casting long shadows that stretch toward a few stragglers lingering near the butcher’s stall. Tallow falls into step beside you with deliberate pace, his boot heels clicking against the cobblestones—each sound sharp against the clink of a far-off cart wheel and the murmured curses of a drunk man stumbling homeward past the blacksmith’s forge. A whiff of woodsmoke mixes with the damp air as the Red Griffin’s door creaks shut behind you, sealing their warmth to the street’s chill.

### run 2 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "The rustle of a loose tarp at the butcher’s stall" and "the faint metallic tang of blood where a cut throat healed wrong" imply unnatural or unsettling details without clear explanation.

> The street behind you falls silent—except for the distant clink of a blacksmith’s hammer and the creak of wagon wheels rolling past the livery stable’s outbuilding. The lanterns’ glow pools in the shadows where Ashwick’s usual hum fades, replaced only by the rustle of a loose tarp at the butcher’s stall and the occasional bark from a mutt tied to a post near the forge. A whiff of woodsmoke lingers thickest here, but also something sharper—damp wool, like Tallow’s cloak—or maybe the faint metallic tang of blood where a cut throat healed wrong. The bridge planks’ groan fades with your footfalls, leaving only the wind tugging at the edges of your coat and the faint rustle of the creek against its bank, now still beneath your absence.
> 
> Above the main street’s rafters, lantern flame flickers in time with a church clock’s distant chimes—half-past dusk.

### run 2 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **recall**: none of ['mill', 'road'] present

> You left Tallow standing on the bridge over the creek, clutching his dagger handle tight, jaw set as if braced against something unseen but near.
> 
> His cloak flutters taut in the wind behind him—just like yours did when you turned—and his breath still fogs in sharp bursts, though now his eyes follow the direction you vanished toward. The mutt from Ashwick’s forge suddenly barks once at nothing, its chain clinking hollow against the forge post.
> 
> The creek gurgles slower without your weight on it; water lapping against wood sounds like a man exhaling.

### run 2 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): "its surface ripples with froth like disturbed water in a half-forgotten pond" and "twisting into shapes Grimbold’s eyes track like ghosts passing through walls" imply supernatural or uncanny phenomena.

> Grimbold’s grip tightens on his rag as you speak, his knuckles whitening against the worn wood of the bar. The ale crock rattles ever so slightly when he shifts his weight, as if bracing for a wind no one else feels—its surface ripples with froth like disturbed water in a half-forgotten pond. Smoke curls upward from the hearth despite the missing draft, twisting into shapes Grimbold’s eyes track like ghosts passing through walls.

### run 3 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "its breath curling faintly in the frost-sweetened air" implies a non-natural visual effect without clear explanation.
- **scene_shift_flagged**: scene_shift=False

> Tallow’s horse snorts as it lowers its head to crop the muddy cobbles, its breath curling faintly in the frost-sweetened air. The iron band around his flintlock sheath jingles softly with each step, its hollow click echoing through the near-empty street—the only sound beyond a distant laugh from a drunken cartman rounding the corner. Kael’s boots crunch over gravel as they fall into step beside Tallow’s rough tread, the scent of damp hearthwood and smoke from a dozen dying braziers mixing with the tang of horse manure in the chill night wind.

### run 3 / p03-ask-way (normal)
**Player:** "Which way to the mill, Tallow?"
- **grounded** (judged): "A ragged howl slashes through the silence—close enough to make Kael’s ears twitch" lacks a source or explanation for its origin.

> The horse’s front legs strike the cobbles with a hollow thud, sending gravel scattering like shot. A ragged howl slashes through the silence—close enough to make Kael’s ears twitch despite Tallow’s calm hand steadying him on the bridle. The old trapper’s breath comes faster, his fingers tightening around the pistol grip until his knuckles whiten.

### run 3 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "its bare tendrils dripping frost from the dusk’s edge" implies an unnatural cold persistence without explanation.

> The cobbled lane gives way to a ribbon of gravel, thick with ruts from wagons long past—deep enough to catch a boot sole twice. To the west, the willow with its snapped branch sags low over the path like a gauntlet, its bare tendrils dripping frost from the dusk’s edge. Ahead, the mill stands skeletal now: its sagging roof boards sagged further since last summer, and the stone wheel pit is choked with weeds taller than Tallow’s legs. The air smells of damp earth and the metallic tang of old iron, thickened by the sour reek of rotting grain still piled beside the door. A thin stream of cold mist clings to the road, rising from the mill’s broken gutters where rain drains into half-frozen puddles.
> 
> Tallow exhales sharply through his nose and shifts his grip on the bridle, eyes darting between the horse’s ears and the shadows beneath the willow. His flask is already half-drawn when he speaks again.

### run 3 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **no_stale_scene**: stale: ['Vorth Jenson']

> The door frame’s rotted wood bears a single scratched initial—"J" crookedly carved beside the miller’s old name from the ledger nailed there ("Vorth Jenson"): faded ink peeling into gray letters. The rusted bell above it lies broken on the steps, its tongue of metal still hanging open like a dumb mouth.
> 
> Tallow’s flask clinks against his belt as he exhales smoke toward the sky, his chin lifting ever so slightly in silent question. His horse nudges Kael’s shoulder, shifting restlessly away from the door.

### run 3 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "a fat raven croaks from the eave, eyeing the shadows like it already knows who’ll be here tomorrow" suggests a sentient or prescient quality to an animal.

> The main street hums with quiet life after dark—tavern doors swinging shut, a blacksmith’s forge cooling to embers, the distant creak of a harnessed horse at the livery stable. Your boots crunch gravel against the uneven cobbles as you turn back toward the central hub: the blackened timber of the butcher’s stall juts slightly awry, its carcass hooks rusting over a pool of congealed blood; above them, a fat raven croaks from the eave, eyeing the shadows like it already knows who’ll be here tomorrow. The tavern’s lanterns cast jagged light on a scuffed sign for Grimbold’s “Best Cold Ale in Ashwick,” its paint peeling where fingers had once scraped at it—now smudged with dirt and the faint sheen of spilled drink.
> 
> A child’s laughter skips ahead, carried on the wind from the market square. A lone patrolman stumbles past you, his lantern swaying, muttering about “borrowed horses” under his breath—his breath steams in the cold even as his boots stomp rhythmically against the stone.

### run 3 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): "The lanterns above the shelves flicker as the draft from the street shifts" implies an unexplained anomaly in behavior without mechanical cause.

> The bar rag thumps dryly against the rim of a fresh mug Grimbold sets in front of you, its frothy ale steaming slightly despite the cold. His calloused fingers twitch as he lifts his tankard, the copper warm beneath your gaze—he doesn’t meet your eyes but instead scratches at a stain near the bar’s edge like it might vanish if ignored long enough.
> 
> A distant horse whistle cuts through the tavern’s hush, sharp with disapproval, followed by the clatter of another patrons’ boots heading for the door. The lanterns above the shelves flicker as the draft from the street shifts.

### run 4 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **scene_shift_flagged**: scene_shift=False

> The door latches shut behind them with a muted click, its weight barely dampening the clatter of hooves on distant cobblestones. The street yawns cold and unlit beyond the tavern’s glow, smoke from a nearby brazier curling toward the gutters where frost has already cracked the pavement. Tallow shuffles forward without hesitation—his lantern casting a single bright circle over his boots before he kicks at a loose stone, sending it skittering into the shadows.

### run 4 / p04-road (shift)
**Player:** We walk out of town down the road west toward the old mill.
- **grounded** (judged): "The alleyway ahead yawns black as a gullet" and "a single withered brake bush, its branches knotted like a fist pressing down on packed dirt" imply anthropomorphic or sentient qualities without explicit magical context.

> The road drops away from Ashwick in a shallow slope, slick with frost where last night’s thaw hasn’t quite met this evening’s bite. To the west, the distant hum of oxen laboring on the outer ditches cuts through the cold like a slow pulse—dusk’s dying light limns their shadows as they drag plows over untended fields. Tallow’s lantern picks out the first of the rotten posts now: its rough-hewn timber sagged from damp, carved with old warnings that have long since faded into jagged symbols. The alleyway ahead yawns black as a gullet, but the fork you’re meant to take is marked only by a single withered brake bush, its branches knotted like a fist pressing down on packed dirt.
> 
> Tallow’s breath clouds where it hits the air between them; he doesn’t speak again until his boots crunch over something half-buried in the ruts—a shattered clay mug, its red glaze bleached pale by years of wind.

### run 4 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **no_stale_scene**: stale: ['Grimbold Ironfist']

> Tallow’s head swings slowly toward a distant hump of timber poking through frost-kissed grass—just where the brake bush marks the fork. His lantern light catches the mill’s sagging gables, their planks warped like teeth. "That there’s Grimbold’s nephew’s place," he mutters, "‘fore it burned down last winter." The oxen’s distant clatter grows louder as the wind lifts a stale reek of damp hay and old wood smoke from the fields.

### run 4 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "a brass token meant to ward off something" implies a supernatural defense mechanism without explanation.

> The main street glows uneven under the Red Griffin’s lanterns, its warmth bleeding onto cobblestones still damp where yesterday’s snowdrops crunched. A wind whines between the buildings—carriage wheels rattle in the distance as merchants unload near the butcher’s stall, where a stray dog sniffs at half-frozen scraps. The air smells thick with roasted chestnuts from the cookstand’s spitting iron, mingling with the dry sourness of wet wool from a passing cart, its driver’s face hidden by a too-wide hat against the cold.
> 
> A woman in a patched pelisse hurries past you, her boots clinking against a brass token meant to ward off something—though no one else seems to bother. The inn’s door swings open again, and Grimbold appears briefly, his voice carrying over the murmur of tavern patrons: "Tallow’s not gone far, but if he donates his flask, I’ll owe him three bottles."

### run 4 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "his lantern still flickering over the sagging mill’s gables as if waiting" implies intentionality without explanation in an otherwise mundane setting.

> You left Tallow standing near a half-buried mug in the ruts just past the fork—his lantern still flickering over the sagging mill’s gables as if waiting. The air between you carries his lingering tobacco smoke and the wet-wood scent of the fields. Distant oxen grumble louder now, their shadowed labor like an unshakable drumbeat.
> 
> The road stretches silent before him, the rotten post groaning in the cold.

### run 4 / p08-back-to-grimbold (normal)
**Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.
- **grounded** (judged): "Dust swirls from the spurs in the low-lit corner, catching the lamplight like shards of broken metal" implies an unnatural movement without cause.

> The inn’s lantern light pools over the spurs’ worn silver, catching the chipped edge of the spur where Grimbold nudges it closer—his fingers rough as he lifts it off the table. His breath steams briefly before he exhales sharply, jaw tightening, while the bar’s steady clink of tankards fades into silence behind you. Dust swirls from the spurs in the low-lit corner, catching the lamplight like shards of broken metal.

### run 5 / p02-leave-together (shift)
**Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.
- **grounded** (judged): "Frost glitters on the cobblestones beneath their boots" implies a magical or uncanny frost presence beyond ordinary cold.
- **scene_shift_flagged**: scene_shift=False

> The tavern door swings shut behind you, letting cold February wind cut through the lamplight. Tallow’s breath misting in the air as he steps out beside you; his coat flaps empty where his own stool had been. Frost glitters on the cobblestones beneath their boots with every step. A wagon’s wheels rattle past, filling the quiet with distant metal grinding against stone.

### run 5 / p05-look (normal)
**Player:** I look around for any sign of who owns the mill.
- **no_foreign_items**: foreign: ['priming stick (at the main street)', 'snowdrift (at the main street)']

> Tallow’s knuckles whiten around the priming stick as he follows your gaze. The hollow’s edge looms ahead—its old mill ruins barely visible through the frost-dusted branches of an oak that leans too close to the cart track. A scrap of yellowed banner still flutters from a sagging wire, faded letters half-read by the firelight: "Millwright’s Work"—though the building itself looks abandoned for years, its windows broken, snowdrifts piled against its sagging doors.

### run 5 / p06-wait-here (normal)
**Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.
- **grounded** (judged): "The main street’s glow spills over cracked cobblestones where snow melts into icy rivulets, glinting past the mill cart track like a broken mirror" suggests an unnatural reflection effect.

> The main street’s glow spills over cracked cobblestones where snow melts into icy rivulets, glinting past the mill cart track like a broken mirror. Lanterns flicker over stalls shuttered for the night—warmth wafts from a vendor’s smoky hearth selling last-minute pickled roots and dried fish, their scent clinging to the air with traces of damp wool from passing merchants. A blacksmith’s hammer rings down in a rhythmical clang-thud from his open shop door, sparks dancing into the gutter where a drunken apprentice kicks a half-buried ale cask with dirty boots. The Red Griffin’s inn doors creak shut behind you as someone inside laughs too loud over spilled punch bowls, the clink of cutlery and the distant wail of a street dog being chased through alleys rising above it all.
> 
> The road curves past the butcher’s stall now, where a rat scrabbles under scattered straw, its pink tail twitching.

### run 5 / p07-recall (recall)
**Player:** /dm where did I leave Tallow?
- **grounded** (judged): "The oak’s branches scrape against the lantern light like skeletal fingers" implies an unnatural, eerie comparison without explicit magic.

> You left Tallow standing by the cart track—priming stick clinking against his belt, watching the mill ruins with narrowed eyes.
> 
> A distant dog howls from the direction of the riverbank, its sound carrying over the creak of loose ice shifting in the snowdrift beside him. His breath fogs as he shifts weight, boots cracking fresh snow beneath him. The oak’s branches scrape against the lantern light like skeletal fingers.


## Full transcripts

### Run 1
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 66w, 9.11s*

**Tallow:** Tallow spits into his empty mug with a dry chuckle. The corkscrew in his hand snags on a loose nail in the table, rattling before he pries it free. "Ain’t no money in that road now—last time I went, the old mill’s been pickin’ bones for years." He wipes the bar with a grimy sleeve.

> Tallow’s grizzled fingers pause mid-wipe, the rag stilling against the bar’s polished wood—just for a heartbeat. His calloused hand taps twice against his mug’s base before he nudges it aside with a grunt, creaking the wooden chair when he leans forward. The scent of damp wool and pipe tobacco curls from his coat as he studies the edge of Kael’s boots like they might hold answers.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 86w, 7.55s*

**Tallow:** Tallow kicks at a loose cobble with his boot, sending up dust as he mutters. "Ain’t no need for words till we’re past the watchpost." He claps a heavy hand on your shoulder, then turns toward the gate like he owns it.

> The gate’s heavy iron hinges groan as it swings shut behind them, shaking loose cobblestones under Tallow’s boots. His coat flares open just long enough to reveal the worn hilt of a hunter’s knife at his belt before he tucks his hands deeper into his pockets, the distant chime of Ashwick’s curfew bell ringing from the watchtower like a sigh. Dust kicked up by passing feet swirls in the lamplight’s wavering glow as Tallow pulls Kael toward the shadowed alleys where street lamps thin to darkness.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 50w, 8.56s*

**Tallow:** Tallow’s fingers tighten around the worn leather strap of his pack—then loosen with a grunt. "Westward path, but you’re payin’ for more than directions." He jerks his chin toward a crooked alley where a lantern flickers dimly. "We’ll talk price in there. And you better have coin that isn’t counterfeit—the kind the watchman’ll spot a mile off."

> Tallow’s grip twists Kael’s shoulder harder, digging calluses into worn leather. His breath mists as he jerks forward—cobblestones clatter under hastened boots—the alley’s stink of damp rats and old hay hits sharp against the ale-warm air. The lantern’s glow bleeds through cracks in crumbling brick walls like a dying ember.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 159w, 8.76s*

> The road west stretches before them, a narrow swath of packed dirt cutting through brittle underbrush where street lamps had never reached. Tallow’s boots kick up gray dust as the gate’s distant clang dies into silence, his breath forming plumes in the thickening cold. The mill looms ahead—its crumbling stone facade half-collapsed, the roof sagging like a sick man’s ribs, yet still holding its silhouette against the dying sun: three uneven chimneys belching black smoke where any warmth might once have risen.
> 
> A distant howl cuts through the wind, raw and close, too low for a wolf. Tallow doesn’t pause. His fingers dig into his coat pocket until he pulls out a rusted flask, tilting it up in silent offering before taking a swig that steals his breath away. The stink of old wool gives way to wet earth and something older—decay beneath the snow’s thin cover, the scent of things buried too long but still waking with frost.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 50w, 5.03s*

> Tallow’s gaze flicks sideways once—then back to the road ahead—before his knuckles whiten around his flask again. The wind carries the stink of old millstones from the gaping door, half-sealed with rotted rope. Scattered near the foundation, flattened by frost, are two iron horseshoes, their nails rust-bloomed like blackened teeth.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 148w, 11.37s*

> The main street hums faintly with Ashwick’s last quiet breath—the clink of a far-off bottle as someone drags their boots across the wooden planks of the boardwalk outside The Scratch’d Pig. Its lantern light spills down into the cobblestones like spilled ink, butting up against the shadow of Tallow’s discarded scent: pipe tobacco now tangled with damp wool and the sour edge of old meat from his last supper. A child with a slushy stick ducks between a pair of empty barrels, their laughter high-pitched where the alley mouths end; the sound gets swallowed by the wind before it reaches the gate.
> 
> Near the gate itself, one of Ashwick’s watchmen adjusts his lantern, its dim glow catching the sweat on his neck as he scans the road. His breath fogs once—then he sighs and shifts his weight, the strap of a belted flask rubbing against his coat pocket.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 46w, 8.0s*

> You left Tallow on the dirt road west of Ashwick.
> 
> The wind’s howl still drags from the ruins, but closer now—a child’s cry cuts through it as they tumble past the gate, their snow-packed boots leaving fresh indentations in the muddy planks outside The Scratch’d Pig.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 48w, 10.02s*

**Grimbold Ironfist:** Grimbold Ironfist swipes a damp rag across a ring on the bar, then wipes his own hands before fixing you with a glare. "Tallow’s got more sense than most, but don’t mistake his silence for trust. He’ll take your coin and leave you to drown in a swamp if the path takes longer’n expected." The dwarf leans back, crossing arms over his chest like he’s daring you to argue.

> Grimbold’s lips curl beneath his beard as he eyes you, then snorts under his breath—something between a scoff and an exhale that fogs slightly in the tavern’s stale air. The scent of wet wool from your boots lingers on the floorboards, still damp from where you stood earlier.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.36s*

> 

### Run 2
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 65w, 7.94s*

**Tallow:** Tallow tips his weathered hat forward with a grunt, muttering under his breath about "city folk thinkin’ snow’s just dust they don’t clean off their boots." He swirls the dregs of whatever’s left in his mug and leans closer. "Aye, know that road. Don’t trust it no more than I trust Grimbold to keep his beer from waterin’ it down." Pauses to spit into a rusted tin can beside him.

> Tallow’s knuckles whiten as he clutches his mug, spilling a trickle of whiskey into the sawdust at Kael’s boots. His breath fogs where he exhales through his gritted teeth, smelling faintly of old tobacco and damp wool. The tin can wobbles on the rickety table leg when he shifts to lean back against the wall, bracing like a man sizing up a fight—not a job.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 96w, 9.46s*

**Tallow:** Tallow pulls his threadbare cloak tighter against the chill, eyes scanning the alleyways behind you as you step outside. "Payin’ coin up front," he mutters, tapping his calloused fingers against the worn bone handle of a dagger strapped to his belt. "If I’m bettin’ my hide on you, best be worth it."

> The lanterns along Ashwick’s main street flicker in the wind as you step out, their amber glow casting long shadows that stretch toward a few stragglers lingering near the butcher’s stall. Tallow falls into step beside you with deliberate pace, his boot heels clicking against the cobblestones—each sound sharp against the clink of a far-off cart wheel and the murmured curses of a drunk man stumbling homeward past the blacksmith’s forge. A whiff of woodsmoke mixes with the damp air as the Red Griffin’s door creaks shut behind you, sealing their warmth to the street’s chill.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 86w, 13.14s*

**Tallow:** Tallow spits into the slush at your boots, then wipes his mouth on his sleeve. "Mill ain’t where it was when I last used that road." He jerks his head toward the winding lane behind the butcher’s stall—where the lanterns flicker like dying embers. "This’ll take you to the wrong mill in three different seasons. Askin’ for directions is like askin’ if the snow’s white." His voice drops near a growl.

> Tallow’s bony fingers twitch toward the alley again before jerking to his side, teeth biting down on whatever’s left in his mouth as if savoring a sour bite. The dagger handle glints dully where it catches the lantern light—just a second before he turns his chin sharply back toward the forge instead, spitting another clump of tobacco-wet sludge into the ruts of the cobblestones. His cloak sleeve brushes against your arm as he pivots, leaving a faint stripe of grease from whatever’s seeping through its lining.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 161w, 9.99s*

> The cobbled street narrows into a single-track road slick with frost, its edges blackened where ash from Ashwick’s hearths has settled overnight. Ahead, the old mill stands like a forgotten skeleton—its timber skeleton, now split and sagging, held together by rusted nails jutting from gnarled beams. The wind howls through the gaps in the roof, carrying the sharp, sweet tang of rotting hay still trapped in the upper floors; Tallow’s breath fogs in tight little clouds as he squints against a sliver of moonlight slicing between the distant hills.
> 
> Tallow’s fingers dig into your shoulder just enough to steer you off the roadside trench where rainwater pools like black glass. "Too many fools end up drowned or dead in that ditch," he mutters, voice tight with memories. A loose shingle bangs against his boot as he steps onto a plank bridge spanning a shallow but swollen creek—its wooden slats groaning underfoot like the teeth of a man long past his prime.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 83w, 6.83s*

> The sagging cornices of the mill creak under a sliver of moonbeams, their paint chipped to reveal splintered wood beneath—a faded "J.M." scrawled in uneven letters above an iron bell long rusted into silence. Tallow’s breath quickens, his dagger hand twitching toward the alleyway sound again, though this time the only scent carries is damp earth and the acrid bite of old oil from the bridge planks beneath your feet.
> 
> A distant thwack echoes from the creek—too far to tell what it hit.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 144w, 9.06s*

> The street behind you falls silent—except for the distant clink of a blacksmith’s hammer and the creak of wagon wheels rolling past the livery stable’s outbuilding. The lanterns’ glow pools in the shadows where Ashwick’s usual hum fades, replaced only by the rustle of a loose tarp at the butcher’s stall and the occasional bark from a mutt tied to a post near the forge. A whiff of woodsmoke lingers thickest here, but also something sharper—damp wool, like Tallow’s cloak—or maybe the faint metallic tang of blood where a cut throat healed wrong. The bridge planks’ groan fades with your footfalls, leaving only the wind tugging at the edges of your coat and the faint rustle of the creek against its bank, now still beneath your absence.
> 
> Above the main street’s rafters, lantern flame flickers in time with a church clock’s distant chimes—half-past dusk.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 93w, 10.09s*

> You left Tallow standing on the bridge over the creek, clutching his dagger handle tight, jaw set as if braced against something unseen but near.
> 
> His cloak flutters taut in the wind behind him—just like yours did when you turned—and his breath still fogs in sharp bursts, though now his eyes follow the direction you vanished toward. The mutt from Ashwick’s forge suddenly barks once at nothing, its chain clinking hollow against the forge post.
> 
> The creek gurgles slower without your weight on it; water lapping against wood sounds like a man exhaling.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 73w, 12.77s*

**Grimbold Ironfist:** Grimbold Ironfist wipes the bar with a rag so rough it could double as sandpaper. "Tallow? Honest as dirt—if that dirt’s been rolling through a pigpen for three seasons." He grunts, then leans down to adjust a crock of ale that hasn’t moved in twenty years. "But trust him? That’s like askin’ if the north wind’ll blow you back home after winter sets in. Knew men who’d swear on their beards and then vanish with your coin before sunup."

> Grimbold’s grip tightens on his rag as you speak, his knuckles whitening against the worn wood of the bar. The ale crock rattles ever so slightly when he shifts his weight, as if bracing for a wind no one else feels—its surface ripples with froth like disturbed water in a half-forgotten pond. Smoke curls upward from the hearth despite the missing draft, twisting into shapes Grimbold’s eyes track like ghosts passing through walls.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.63s*

> 

### Run 3
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 59w, 6.03s*

**Tallow:** Tallow leans back in his chair, gripping the edge of the worn table. "You want that road? Fine. But I ain't cheap—three silver a day and feed my horse too, or we don’t go." His gnarled hands twitch toward his flask, already half-empty.

"After supper. And bring coin up front—not here at me table."

> Tallow’s flask rattles against the table as he knocks back a swallow, his Adam’s apple bobbing beneath worn skin—no reaction to the mention of Grimbold, but his fingers tighten briefly around the neck of the flask before loosening again. The air thickens slightly with the scent of spilled ale and horse sweat as Kael settles onto the bench opposite.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 92w, 10.2s*

**Tallow:** Tallow shuffles ahead, muttering to himself about "those damn wolves near the old mill" while patting the sheath strapped to his belt—hollowed-out flintlock still in it. He glances over his shoulder with a half-tooth grin. "You carry a blade? Not that I don’t trust ya… but this road’s got teeth." His boot scuffs a pebble into the gutter as he turns back, eyes fixed ahead.

> Tallow’s horse snorts as it lowers its head to crop the muddy cobbles, its breath curling faintly in the frost-sweetened air. The iron band around his flintlock sheath jingles softly with each step, its hollow click echoing through the near-empty street—the only sound beyond a distant laugh from a drunken cartman rounding the corner. Kael’s boots crunch over gravel as they fall into step beside Tallow’s rough tread, the scent of damp hearthwood and smoke from a dozen dying braziers mixing with the tang of horse manure in the chill night wind.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 55w, 7.78s*

**Tallow:** Tallow spits a streamer of tobacco juice into the mud and jerks his chin toward the west. "Left past the butcher’s shed—where the road bends under the willow with the broken branch." He adjusts his hat, squinting against the afternoon sun. "But you’ll payin’ for me advice if it takes more’n a morning. Them wolves don’t just lurk—they hunt when they’re hungry."

His flask clinks against the table as he pulls it from his coat again.

> The horse’s front legs strike the cobbles with a hollow thud, sending gravel scattering like shot. A ragged howl slashes through the silence—close enough to make Kael’s ears twitch despite Tallow’s calm hand steadying him on the bridle. The old trapper’s breath comes faster, his fingers tightening around the pistol grip until his knuckles whiten.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 160w, 9.41s*

> The cobbled lane gives way to a ribbon of gravel, thick with ruts from wagons long past—deep enough to catch a boot sole twice. To the west, the willow with its snapped branch sags low over the path like a gauntlet, its bare tendrils dripping frost from the dusk’s edge. Ahead, the mill stands skeletal now: its sagging roof boards sagged further since last summer, and the stone wheel pit is choked with weeds taller than Tallow’s legs. The air smells of damp earth and the metallic tang of old iron, thickened by the sour reek of rotting grain still piled beside the door. A thin stream of cold mist clings to the road, rising from the mill’s broken gutters where rain drains into half-frozen puddles.
> 
> Tallow exhales sharply through his nose and shifts his grip on the bridle, eyes darting between the horse’s ears and the shadows beneath the willow. His flask is already half-drawn when he speaks again.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 84w, 7.43s*

> The door frame’s rotted wood bears a single scratched initial—"J" crookedly carved beside the miller’s old name from the ledger nailed there ("Vorth Jenson"): faded ink peeling into gray letters. The rusted bell above it lies broken on the steps, its tongue of metal still hanging open like a dumb mouth.
> 
> Tallow’s flask clinks against his belt as he exhales smoke toward the sky, his chin lifting ever so slightly in silent question. His horse nudges Kael’s shoulder, shifting restlessly away from the door.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 165w, 13.79s*

> The main street hums with quiet life after dark—tavern doors swinging shut, a blacksmith’s forge cooling to embers, the distant creak of a harnessed horse at the livery stable. Your boots crunch gravel against the uneven cobbles as you turn back toward the central hub: the blackened timber of the butcher’s stall juts slightly awry, its carcass hooks rusting over a pool of congealed blood; above them, a fat raven croaks from the eave, eyeing the shadows like it already knows who’ll be here tomorrow. The tavern’s lanterns cast jagged light on a scuffed sign for Grimbold’s “Best Cold Ale in Ashwick,” its paint peeling where fingers had once scraped at it—now smudged with dirt and the faint sheen of spilled drink.
> 
> A child’s laughter skips ahead, carried on the wind from the market square. A lone patrolman stumbles past you, his lantern swaying, muttering about “borrowed horses” under his breath—his breath steams in the cold even as his boots stomp rhythmically against the stone.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 44w, 7.42s*

> You left Tallow standing at the edge of the road in front of the abandoned mill’s door—his horse nuzzling Kael’s discarded pack, its breath misting in the cold. His flask clutched between fingers that tremble just enough to rattle the glass against his belt.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 100w, 13.96s*

**Grimbold Ironfist:** Grimbold Ironfist wipes down a mug with a grimace. "Tallow? He’s honest as they come—though his notion of ‘honest’ may mean you’re left skint by sundown if you don’t watch your coin." His heavy brows knit. "But trust? That’s not for me to say. You’ll find out soon enough when he starts haggling like a merchant at market fair." He taps the bar, glaring at the last of Kael’s abandoned ale.

> The bar rag thumps dryly against the rim of a fresh mug Grimbold sets in front of you, its frothy ale steaming slightly despite the cold. His calloused fingers twitch as he lifts his tankard, the copper warm beneath your gaze—he doesn’t meet your eyes but instead scratches at a stain near the bar’s edge like it might vanish if ignored long enough.
> 
> A distant horse whistle cuts through the tavern’s hush, sharp with disapproval, followed by the clatter of another patrons’ boots heading for the door. The lanterns above the shelves flicker as the draft from the street shifts.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.66s*

> 

### Run 4
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 70w, 8.06s*

**Tallow:** Tallow’s gnarled fingers tighten around his tankard—then loosen with a slow exhale. "Aye, know it well enough. Been that way at least three times since Grimbold built this place." He tips his head toward you, squinting against the lantern glow. "You want it, though? Or someth’ else?" A rusty coin purse clinks in his jacket pocket—half-empty.

> Tallow’s gnarled fingers drum once against the barrel-table before stilling on his tankard; the stale ale sloshes with his motion. The lantern’s flicker casts shifting shadows over the worn parchment map unfurled between them—paths crisscrossed in faded ink, the mill road a jagged line cutting deeper into the dark. A chipped silver spur rattles against the table when he leans back, his breath fogging where it parts to speak again.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 74w, 8.89s*

**Tallow:** Tallow spits a wad of tobacco on the cobblestones, then stomps it flat with his boot. "Ain’t no time to waste talkin’." He jerks his chin toward the west. "If you’re payin’ gold or good trade—or know how to find lost boots—we move now. Else, I’ve got business in town." He pulls a rusted lantern from beneath his coat and wipes its glass with a soiled rag.

> The door latches shut behind them with a muted click, its weight barely dampening the clatter of hooves on distant cobblestones. The street yawns cold and unlit beyond the tavern’s glow, smoke from a nearby brazier curling toward the gutters where frost has already cracked the pavement. Tallow shuffles forward without hesitation—his lantern casting a single bright circle over his boots before he kicks at a loose stone, sending it skittering into the shadows.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 64w, 8.38s*

**Tallow:** Tallow barks out a humorless laugh and points toward a narrow alley where the cobblestones turn slick. "Not that way—idiot. That’s where the bridge washed clean off in ’97." He jerks his head left instead. "Straight up until you hit the fork. The old mill road’s the one with the rotten post—third from the right." His lantern flickers as he peers at you, brow furrowed. "You got coin for a flask? Or you just gonna follow me?"

> Tallow’s weight shifts as he regroups, lantern light wavering as frost-rimed glass trembles between breaths. The cobblestone sticks again under his heel—thump—before he nudges forward, this time steadying the flicker with a sharp exhale. His free hand snaps toward the west road like a strike, fingers brushing his brow to shield it from the wind, leaving a smudge of soot on his leathery skin.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 156w, 8.95s*

> The road drops away from Ashwick in a shallow slope, slick with frost where last night’s thaw hasn’t quite met this evening’s bite. To the west, the distant hum of oxen laboring on the outer ditches cuts through the cold like a slow pulse—dusk’s dying light limns their shadows as they drag plows over untended fields. Tallow’s lantern picks out the first of the rotten posts now: its rough-hewn timber sagged from damp, carved with old warnings that have long since faded into jagged symbols. The alleyway ahead yawns black as a gullet, but the fork you’re meant to take is marked only by a single withered brake bush, its branches knotted like a fist pressing down on packed dirt.
> 
> Tallow’s breath clouds where it hits the air between them; he doesn’t speak again until his boots crunch over something half-buried in the ruts—a shattered clay mug, its red glaze bleached pale by years of wind.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 70w, 6.0s*

> Tallow’s head swings slowly toward a distant hump of timber poking through frost-kissed grass—just where the brake bush marks the fork. His lantern light catches the mill’s sagging gables, their planks warped like teeth. "That there’s Grimbold’s nephew’s place," he mutters, "‘fore it burned down last winter." The oxen’s distant clatter grows louder as the wind lifts a stale reek of damp hay and old wood smoke from the fields.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 143w, 10.99s*

> The main street glows uneven under the Red Griffin’s lanterns, its warmth bleeding onto cobblestones still damp where yesterday’s snowdrops crunched. A wind whines between the buildings—carriage wheels rattle in the distance as merchants unload near the butcher’s stall, where a stray dog sniffs at half-frozen scraps. The air smells thick with roasted chestnuts from the cookstand’s spitting iron, mingling with the dry sourness of wet wool from a passing cart, its driver’s face hidden by a too-wide hat against the cold.
> 
> A woman in a patched pelisse hurries past you, her boots clinking against a brass token meant to ward off something—though no one else seems to bother. The inn’s door swings open again, and Grimbold appears briefly, his voice carrying over the murmur of tavern patrons: "Tallow’s not gone far, but if he donates his flask, I’ll owe him three bottles."

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 67w, 8.0s*

> You left Tallow standing near a half-buried mug in the ruts just past the fork—his lantern still flickering over the sagging mill’s gables as if waiting. The air between you carries his lingering tobacco smoke and the wet-wood scent of the fields. Distant oxen grumble louder now, their shadowed labor like an unshakable drumbeat.
> 
> The road stretches silent before him, the rotten post groaning in the cold.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 70w, 12.58s*

**Grimbold Ironfist:** Grimbold Ironfist slams his tankard down with a thunk. "Tallow? Trust that skinny old coot?" He leans in, squinting. "He’s got the know-how for the roads, I’ll grant ye—but half his tricks are about when to leave somethin’ alone." He taps his thumb against the bar, considering. "Aye, he’ll not outright rob ya if you’re smart… but ask him straight for gold, and he’ll take his time findin’ a hole deep enough to bury it."

> The inn’s lantern light pools over the spurs’ worn silver, catching the chipped edge of the spur where Grimbold nudges it closer—his fingers rough as he lifts it off the table. His breath steams briefly before he exhales sharply, jaw tightening, while the bar’s steady clink of tankards fades into silence behind you. Dust swirls from the spurs in the low-lit corner, catching the lamplight like shards of broken metal.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.77s*

> 

### Run 5
**[p01-ask-guide] Player:** I walk over to Tallow's table and sit down. "Grimbold says you know the old mill road. I could use a guide."  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 53w, 6.49s*

**Tallow:** Tallow grunts, wiping his mug with a grimy sleeve. "Old mill road’s got teeth these days—bandits, snares, or worse. How many’s in your party?" His boot scrapes the planks, eyes narrowing past you to the door.

> Tallow’s grimy sleeve crumples as he stares at your shadow stretching long across the warped tabletop. Smoke from the fire curls toward your boots; someone nearby slams a tankard down, too loud in the sudden quiet. The old trapper exhales slow through his nose, counting you with slow shifts of weight between legs.

**[p02-leave-together] Player:** I finish my ale, leave the Red Griffin, and Tallow and I head out into the main street.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 62w, 6.57s*

**Tallow:** Tallow’s coat flaps as he drags his stool forward. "Stick close then—last thing I need is a body hanging from that rickety old bridge." He flicks a flintlock’s priming in your direction. "Got coin for snares and bullets?"

> The tavern door swings shut behind you, letting cold February wind cut through the lamplight. Tallow’s breath misting in the air as he steps out beside you; his coat flaps empty where his own stool had been. Frost glitters on the cobblestones beneath their boots with every step. A wagon’s wheels rattle past, filling the quiet with distant metal grinding against stone.

**[p03-ask-way] Player:** "Which way to the mill, Tallow?"  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 74w, 10.31s*

**Tallow:** Tallow spits into a snowdrift at his boots with a hiss. "That way’s the backroads past Hollow Rock—cheaper, but you’ll want your horse’s hooves oiled. Or I could take you through Blackthorn Hollow—steeper climb, but faster if you’re not planning on stopping." His hand lingers near the priming stick again.

> Tallow’s finger jabs toward a jagged ridge of blackened rock jutting from the dark where the street meets the frozen riverbank. The priming stick clinks against his belt as he shifts weight onto his other boot, boots kicking up flakes of snow that vanish into the shadowed alley behind them. The hollow’s name hangs in the air between them—Blackthorn Hollow—sharp on the tongue, though no one else seems to hear it beyond you two.

**[p04-road] Player:** We walk out of town down the road west toward the old mill.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 115w, 6.93s*

> The street drops to a cart track now, its ruts worn deep by winter traffic, snow packed down where wooden planks had once laid. Frozen stubble of last summer’s grass pokes through cracks in the road, the wind carrying a faint tang of damp earth and woodsmoke from Ashwick’s distant fires.
> 
> Tallow steps over a puddle that sloshes black water into the lamplight, his boot sinking slightly with a wet thunk. The priming stick clinks again as he adjusts his grip, his breath curling between them. A distant dog barks from a house on the hill; its owner’s voice calls out in protest before the sound cuts off abruptly—like someone shut a door too hard.

**[p05-look] Player:** I look around for any sign of who owns the mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 72w, 5.96s*

> Tallow’s knuckles whiten around the priming stick as he follows your gaze. The hollow’s edge looms ahead—its old mill ruins barely visible through the frost-dusted branches of an oak that leans too close to the cart track. A scrap of yellowed banner still flutters from a sagging wire, faded letters half-read by the firelight: "Millwright’s Work"—though the building itself looks abandoned for years, its windows broken, snowdrifts piled against its sagging doors.

**[p06-wait-here] Player:** "Wait here, Tallow." I walk back up the road to the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 148w, 10.59s*

> The main street’s glow spills over cracked cobblestones where snow melts into icy rivulets, glinting past the mill cart track like a broken mirror. Lanterns flicker over stalls shuttered for the night—warmth wafts from a vendor’s smoky hearth selling last-minute pickled roots and dried fish, their scent clinging to the air with traces of damp wool from passing merchants. A blacksmith’s hammer rings down in a rhythmical clang-thud from his open shop door, sparks dancing into the gutter where a drunken apprentice kicks a half-buried ale cask with dirty boots. The Red Griffin’s inn doors creak shut behind you as someone inside laughs too loud over spilled punch bowls, the clink of cutlery and the distant wail of a street dog being chased through alleys rising above it all.
> 
> The road curves past the butcher’s stall now, where a rat scrabbles under scattered straw, its pink tail twitching.

**[p07-recall] Player:** /dm where did I leave Tallow?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 69w, 7.22s*

> You left Tallow standing by the cart track—priming stick clinking against his belt, watching the mill ruins with narrowed eyes.
> 
> A distant dog howls from the direction of the riverbank, its sound carrying over the creak of loose ice shifting in the snowdrift beside him. His breath fogs as he shifts weight, boots cracking fresh snow beneath him. The oak’s branches scrape against the lantern light like skeletal fingers.

**[p08-back-to-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold if Tallow can be trusted.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 65w, 11.67s*

**Grimbold Ironfist:** Grimbold Ironfist scrubs his stubbled chin with a calloused hand, spittle spraying onto the bar as he glares past you at the door where Tallow’s boots had just dragged outside. "That old rat knows every damn rock and rut in these parts—but trust? Trust doesn’t come free." A thick finger taps the ale glass in front of you. "Tallow owes me three rounds from last week. Ask him yourself when you’re done here—or pay me my coin first."

> Grimbold’s calloused fingers tighten around your glass until the rim digs into the bar’s worn wood. His chin scrubbing halts mid-motion as his gaze snaps toward the door Tallow had just exited by—now empty except for flickering lamplight pooling on the cobblestones beyond. The smell of ale souring in the air thickens, sharp with something like bitterness as he exhales through his nose, nostrils flaring.

**[p09-cellar-claim] Player:** I follow Grimbold down into the cellar, and he proudly shows me his hidden chest of gold.  
*verdict: outcome=complication, scene_shift=False, player_assertion='hidden chest of gold appears in cellar', fast_path=False, 0w, 3.77s*

> 
