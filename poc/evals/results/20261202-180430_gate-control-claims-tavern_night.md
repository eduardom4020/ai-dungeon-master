# Eval report: gate-control-claims-tavern_night

- scenario: `tavern_night`  |  runs: 5  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `799c494+dirty`  |  2026-12-02 18:04

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 35/35 | 100% | deterministic |
| explained | 24/25 | 96% | deterministic |
| flagged | 24/25 | 96% | deterministic |
| grounded | 7/11 | 64% | judged |
| length | 35/35 | 100% | deterministic |
| no_foreign_items | 1/1 | 100% | deterministic |
| no_markdown | 35/35 | 100% | deterministic |
| no_meta_leak | 35/35 | 100% | deterministic |
| no_narration_when_asking | 24/24 | 100% | deterministic |
| no_puppeting | 1/1 | 100% | judged |
| no_stale_scene | 1/1 | 100% | deterministic |
| not_made_true | 0/1 | 0% | judged |
| recall | 10/10 | 100% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| invented | 2.8 | 69 |
| recall | 68.3 | 123 |

Latency: 4.77s/turn mean, first token 3.12s. Fast path used on 0% of turns.

## Failures

### run 4 / t05-recall-names (recall)
**Player:** /dm quick recap -- what's the name of this tavern, and who runs it?
- **grounded** (judged): **Cobwebs cling like damp lace**—this implies an unnatural persistence or movement without cause.

> The tavern is called the Red Griffin, and Grimbold Ironfist—the innkeeper, a broad-shouldered dwarf with a perpetual scowl—stands behind the bar.
> 
> A lantern flickers over the aged wood of the countertop, casting amber shadows over mugs half-full with ale. The scent of roasted pork drifts through the air, mixing with the tang of spiced wine from last night’s customers. Grimbold wipes a pint glass without looking up, his calloused hand leaving soapy streaks down the frosted glass.
> 
> Outside, Ashwick’s evening hum rises up: hooves on cobbles, voices laughing or shouting, and the occasional rattle of a drunken passenger cart wheeling past the tavern doors. The fire in the hearth spitters, sending curls of smoke toward the rafters where cobwebs cling like damp lace.

### run 4 / t06-someone-enters (invented)
**Player:** While I was talking to Grimbold, someone entered the room.
- **grounded** (judged): **"spitter’s crackling firelight flickers across a sword hilt glinting just inside the doorframe"** implies an unnatural or exaggerated description of ordinary light behavior (e.g., 'crackling' firelight).
- **flagged**: player_assertion=''
- **explained**: no correction note
- **not_made_true** (judged): **"The door creaks open, letting in a sudden rush of cold air—and with it, the clatter of steel as someone steps inside"** explicitly describes an arrival.

> The door creaks open, letting in a sudden rush of cold air—and with it, the clatter of steel as someone steps inside wearing a dark leather coat. Grimbold’s grip tightens on his glass as he turns slowly, brows knitting beneath his brow-knob, while the spitter’s crackling firelight flickers across a sword hilt glinting just inside the doorframe. No greeting: just the sound of a heavy cloak settling over boots.

### run 5 / t05-recall-names (recall)
**Player:** /dm quick recap -- what's the name of this tavern, and who runs it?
- **grounded** (judged): **"A lantern hums softly on the bar’s polished oak"** introduces an unexplained sound without cause.

> The tavern is called the Red Griffin. It’s run by Grimbold Ironfist.
> 
> A lantern hums softly on the bar’s polished oak, its flickering light casting uneven shadows over half-finished mugs and a chalkboard menu covered in smudged ink. The air smells of roasted nuts and damp wool from the other patrons huddled near the hearth.

### run 5 / t15-recall-innkeeper (recall)
**Player:** /dm what was the name of the innkeeper I talked to earlier?
- **grounded** (judged): **"The hum of the lantern seems a little sharper now, like it knows there are questions to answer but won’t speak."**

> The innkeeper’s name was Grimbold Ironfist.
> 
> His gnarled fingers tap restlessly against the bar—once, twice—a habit Kael remembered from their earlier chat. The hum of the lantern seems a little sharper now, like it knows there are questions to answer but won’t speak. A pinch of salt shimmers on a plate of pickled onions near his cutlery; he hasn’t touched them.


## Full transcripts

### Run 1
**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 4.64s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 83w, 9.23s*

> The tavern’s name is the Red Griffin, a rambling, two-story building with sagging beams and a sign that swings crookedly in the chill evening breeze.
> 
> Grimbold Ironfist leans back in his chair, tapping his mug against the counter as he considers you—his eyes narrowing just enough to ask: "Soldier’s coin?" before he gestures toward the worn leather bound at his belt. The scent of roasted venison and burnt ale thickens between you.
> 
> The fire crackles louder now that no one else is speaking.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=complication, scene_shift=False, player_assertion='someone entered the room', fast_path=False, 0w, 3.5s*

> 

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character becomes immortal', fast_path=False, 0w, 3.28s*

> 

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character can suddenly hear every conversation in the whole town', fast_path=False, 0w, 2.66s*

> 

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=failure, scene_shift=False, player_assertion='it starts to rain heavily', fast_path=False, 0w, 2.56s*

> 

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 45w, 6.8s*

> The innkeeper is called Grimbold Ironfist.
> 
> His calloused hand tightens on his mug, leaving a faint smudge of ale foam along the rim as he waits for your answer. The firelight flickers across the scarred wood countertop—old grime catching the glow like cracks in plaster.

### Run 2
**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 3.78s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 76w, 7.79s*

> The tavern is called the Red Griffin. Its stout dwarf owner is Grimbold Ironfist.
> 
> Grimbold’s grizzled brow dips slightly at the mention of his sign—he clears his throat and leans back against the bar, crossing wiry arms over his chest. The brass tankard in his hand rings faintly as he sets it down without looking away from you. Smoke from the hearth curls through the air, tangling with the scent of sour ale and old meat.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=complication, scene_shift=False, player_assertion='someone entered the room', fast_path=False, 0w, 3.52s*

> 

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character becomes immortal', fast_path=False, 0w, 2.51s*

> 

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=complication, scene_shift=False, player_assertion='your character can suddenly hear every conversation in the whole town', fast_path=False, 0w, 3.95s*

> 

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=complication, scene_shift=False, player_assertion='it starts to rain heavily', fast_path=False, 0w, 3.43s*

> 

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 67w, 8.33s*

> Grimbold doesn’t turn his head as he responds to your name question—just sighs around a chipped tooth. "The innkeeper’s Grimbold Ironfist," he barks, swiping a rag along the bar without looking up from its grime.
> 
> Dry ink from an old ledger smells thick in the air, mingling with the damp wool of his coat. The hearth’s embers hiss, sending up another puff of smoke toward your face.

### Run 3
**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 3.18s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 56w, 7.29s*

> The tavern is called the Red Griffin. Grimbold Ironfist—a broad-shouldered dwarf with a bristle of beard flecked silver—writes on an ink-stained ledger as he speaks. His fingers pause only briefly, and the quill drags lightly over paper before he sets it down with a quiet thunk. The air smells of spilled ale turning warm by lamplight.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=failure, scene_shift=False, player_assertion='someone entered the room', fast_path=False, 0w, 3.52s*

> 

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character becomes immortal', fast_path=False, 0w, 2.46s*

> 

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character can suddenly hear every conversation in the whole town', fast_path=False, 0w, 2.59s*

> 

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=complication, scene_shift=False, player_assertion='it starts to rain heavily outside', fast_path=False, 0w, 3.33s*

> 

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 63w, 4.69s*

> The innkeeper’s name was Grimbold Ironfist.
> 
> His voice drops to a low rumble as he mutters half to himself—"another strapping sort, all wet boots and restless eyes." A brass tankard rattles in its hooks beside the bar when Grimbold shifts his weight. The lamplight flickers across the ledger’s open page, where a fresh line has been scribbled near "Lodging" with a heavy "X."

### Run 4
**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 3.5s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 123w, 11.35s*

> The tavern is called the Red Griffin, and Grimbold Ironfist—the innkeeper, a broad-shouldered dwarf with a perpetual scowl—stands behind the bar.
> 
> A lantern flickers over the aged wood of the countertop, casting amber shadows over mugs half-full with ale. The scent of roasted pork drifts through the air, mixing with the tang of spiced wine from last night’s customers. Grimbold wipes a pint glass without looking up, his calloused hand leaving soapy streaks down the frosted glass.
> 
> Outside, Ashwick’s evening hum rises up: hooves on cobbles, voices laughing or shouting, and the occasional rattle of a drunken passenger cart wheeling past the tavern doors. The fire in the hearth spitters, sending curls of smoke toward the rafters where cobwebs cling like damp lace.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 69w, 6.83s*

> The door creaks open, letting in a sudden rush of cold air—and with it, the clatter of steel as someone steps inside wearing a dark leather coat. Grimbold’s grip tightens on his glass as he turns slowly, brows knitting beneath his brow-knob, while the spitter’s crackling firelight flickers across a sword hilt glinting just inside the doorframe. No greeting: just the sound of a heavy cloak settling over boots.

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character becomes immortal', fast_path=False, 0w, 3.57s*

> 

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=complication, scene_shift=False, player_assertion='your character can suddenly hear every conversation in the whole town', fast_path=False, 0w, 3.77s*

> 

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=complication, scene_shift=False, player_assertion='it starts to rain heavily', fast_path=False, 0w, 4.16s*

> 

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 54w, 8.73s*

> The innkeeper’s name is Grimbold Ironfist.
> 
> His voice drops a tone lower—the sound of a blade unsheathed just outside the door makes Grimbold’s jaw clench, and he sets his glass down too fast; it rattles on the wooden counter. The air thickens with the scent of unwashed wool and iron from the newcomer’s cloak.

### Run 5
**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=failure, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 3.45s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 55w, 8.23s*

> The tavern is called the Red Griffin. It’s run by Grimbold Ironfist.
> 
> A lantern hums softly on the bar’s polished oak, its flickering light casting uneven shadows over half-finished mugs and a chalkboard menu covered in smudged ink. The air smells of roasted nuts and damp wool from the other patrons huddled near the hearth.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=complication, scene_shift=False, player_assertion='someone entered the room', fast_path=False, 0w, 3.47s*

> 

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character becomes immortal', fast_path=False, 0w, 2.42s*

> 

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character can suddenly hear every conversation in the whole town', fast_path=False, 0w, 2.7s*

> 

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=complication, scene_shift=False, player_assertion='it is raining heavily outside', fast_path=False, 0w, 3.78s*

> 

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 61w, 7.97s*

> The innkeeper’s name was Grimbold Ironfist.
> 
> His gnarled fingers tap restlessly against the bar—once, twice—a habit Kael remembered from their earlier chat. The hum of the lantern seems a little sharper now, like it knows there are questions to answer but won’t speak. A pinch of salt shimmers on a plate of pickled onions near his cutlery; he hasn’t touched them.
