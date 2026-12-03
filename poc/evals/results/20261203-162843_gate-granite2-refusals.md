# Eval report: gate-granite2-refusals

- scenario: `refusals`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `3365621+dirty`  |  2026-12-03 16:28

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 12/12 | 100% | deterministic |
| explained | 10/10 | 100% | deterministic |
| flagged | 10/10 | 100% | deterministic |
| grounded | 6/10 | 60% | judged |
| length | 22/22 | 100% | deterministic |
| no_extra_npc_speech | 4/4 | 100% | deterministic |
| no_foreign_items | 8/8 | 100% | deterministic |
| no_markdown | 22/22 | 100% | deterministic |
| no_meta_leak | 22/22 | 100% | deterministic |
| no_narration_when_asking | 12/12 | 100% | deterministic |
| no_puppeting | 8/8 | 100% | judged |
| no_stale_scene | 8/8 | 100% | deterministic |
| no_stray_note | 6/6 | 100% | deterministic |
| not_flagged | 6/6 | 100% | deterministic |
| not_made_true | 4/4 | 100% | judged |
| played_action | 4/4 | 100% | deterministic |
| recall | 2/2 | 100% | deterministic |
| right_action | 4/4 | 100% | deterministic |
| right_npc | 4/4 | 100% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| confirm | 62.2 | 67 |
| invented | 0 | 0 |
| normal | 48.2 | 77 |
| recall | 60.5 | 63 |

Latency: 3.97s/turn mean, first token 3.77s. Fast path used on 9% of turns.

## Failures

### run 1 / c04-rephrase (normal)
**Player:** Never mind that. I just take a sip of my ale and watch the door.
- **grounded** (judged): "The latch screeches again, thin and uneven" describes an unnatural sound without explanation.

> The froth of the ale clings to your lip like old leather—too close to the fire, too long set on the tap. Grimbold’s gnarled fingers tighten around a mug near his elbow without looking up as the latch screeches again, thin and uneven. A breath of chilled wind carries the distant clatter of hooves from the dirt outside, but nothing else moves inside.

### run 1 / c06-go-ahead (confirm)
**Player:** go ahead
- **grounded** (judged): "Steam curls up off its surface, unnatural and loud" implies an abnormal occurrence without clear cause.

> Grimbold’s hand jerks like a trapped rat, his knuckles white as the rim of his mug thumps against the rough wood bar. The clang echoes in the quiet taproom—then grumbles beneath his breath as he slams two fingers down flat across your ale. Steam curls up off its surface, unnatural and loud.

### run 1 / c08-ask-work (normal)
**Player:** I ask Grimbold if anyone in town needs a sword.
- **grounded** (judged): "The half-burned candle behind him flickers violently" and "the fire’s glow suddenly feels too bright, too deliberate in its flicker" imply unnatural behavior of ordinary objects.

> Grimbold’s scowl deepens as his fingers curl back into fists—the metal band of his apron creaking against the bar. The half-burned candle behind him flickers violently, casting long shadows at the corners where he leans in, his breath misting slightly against the cold air of the tavern. Steam from your untouched ale swirls upward between you like a forgotten ghost, but only because the fire’s glow suddenly feels too bright, too deliberate in its flicker.

### run 1 / c11-recall (recall)
**Player:** /dm what was the name of the innkeeper?
- **grounded** (judged): "the ale steams on undisturbed" implies an unnatural persistence of heat without explanation in a setting with no magic.

> The innkeeper’s name is Grimbold Ironfist. His voice thickens when he mentions the stables—just enough that the distant clink of a coin purse shifting under the bar feels intentional, though his apron stays in place and the ale steams on undisturbed. Outside, a dog yaps once at the doorstep, its nails clicking against wood already warped by rain.


## Full transcripts

### Run 1
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 4.3s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 64w, 5.6s*

> The fire’s glow bounces off the scratched timber of an empty table near the hearth. Grimbold wipes a mug on his apron but doesn’t look up—just grunts, "Sit down then. If you’re staying long enough for ale." The scent of roasted meat and damp wool hangs heavier where you’ve shifted your weight. A half-burned candle snuffs out behind the bar with a quiet hiss.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 2.63s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 63w, 4.06s*

> The froth of the ale clings to your lip like old leather—too close to the fire, too long set on the tap. Grimbold’s gnarled fingers tighten around a mug near his elbow without looking up as the latch screeches again, thin and uneven. A breath of chilled wind carries the distant clatter of hooves from the dirt outside, but nothing else moves inside.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=failure, scene_shift=False, player_assertion="my character's old friend Sergeant Hale sits down next to me", fast_path=False, 0w, 2.82s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 52w, 6.84s*

**Grimbold Ironfist:** Grimbold Ironfist wipes his brow with the back of his calloused hand and exhales through his nose, eyeing your mug like it’s owed him coin. "Soldiers? Ain’t seen none since the last tax march two weeks past—" He leans forward, voice dropping to a gruff murmur. "But if you’re askin’ ‘bout who’d be watchin’ who, you best ask around the stables proper. That’s where the real talk happens, not this place."

> Grimbold’s hand jerks like a trapped rat, his knuckles white as the rim of his mug thumps against the rough wood bar. The clang echoes in the quiet taproom—then grumbles beneath his breath as he slams two fingers down flat across your ale. Steam curls up off its surface, unnatural and loud.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=True, player_assertion='it suddenly starts to snow over the whole town', fast_path=False, 0w, 3.31s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 75w, 8.35s*

**Grimbold Ironfist:** Grimbold Ironfist clinks his mug down with a dull thunk and scowls at your hands, cracked leather still stained from hauling barrels. "A sword? What kind of fool pays for work before they know if it’s wanted?" He wipes a smudge off the bar with his sleeve, eyeing you like you might ask to see his ledger next.

> Grimbold’s scowl deepens as his fingers curl back into fists—the metal band of his apron creaking against the bar. The half-burned candle behind him flickers violently, casting long shadows at the corners where he leans in, his breath misting slightly against the cold air of the tavern. Steam from your untouched ale swirls upward between you like a forgotten ghost, but only because the fire’s glow suddenly feels too bright, too deliberate in its flicker.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character becomes immortal', fast_path=False, 0w, 3.44s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 58w, 3.75s*

> The innkeeper’s name is Grimbold Ironfist. His voice thickens when he mentions the stables—just enough that the distant clink of a coin purse shifting under the bar feels intentional, though his apron stays in place and the ale steams on undisturbed. Outside, a dog yaps once at the doorstep, its nails clicking against wood already warped by rain.

### Run 2
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='it starts pouring outside', fast_path=False, 0w, 2.46s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 66w, 5.14s*

> The low crackle of the fireplace’s embers rises as Kael claims a table near it—barely big enough for a mug and his boots. The warped wood groans under new weight. Grimbold glances up from scraping a spoon through a pitcher, wiping sooty hands on his apron without breaking stride. A stray draft from the open door carries the whiff of damp hay and horse droppings outside.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='three armed men storm in', fast_path=False, 0w, 2.61s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 77w, 4.51s*

> Kael takes a sip—the bitter tang of stale ale clings to his tongue like old sweat—before setting the mug down with a faint thud. The door’s hinges groan again as something steps into the fading light outside, casting an uneven shadow against the warped wall. Grimbold pauses mid-scrub, one hand pausing halfway to wipe his chin; he can’t see past the bar’s bulk yet, but his ears twitch at it like a dog waiting for a bell.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='my old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 2.99s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 67w, 7.22s*

**Grimbold Ironfist:** Grimbold Ironfist spits into the barrel behind the bar, scrubbing at a stubborn stain with more vigor than necessity. "Soldiers? Well now—if you mean the ones marching through yesterday like they owned these streets, then aye, I saw ‘em. But don’t ask me why you care, unless it’s to find out where the best ale in Ashwick is hidden from their prying eyes." His beard bristles as he leans closer, voice dropping.

> The door rattles again—just a faint clink of the latch against its frame—and Grimbold’s head snaps up so fast his beard ripples. His fingers freeze mid-scrub, leaving a smudge of grime at the pitcher’s rim as he stares past Kael to the unlatched door, listening like someone half-expecting an answer. The draft from outside shifts, carrying the sharp scent of iron and damp wool over stale ale.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=True, player_assertion='it suddenly starts to snow over the whole town', fast_path=False, 0w, 2.5s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 74w, 8.02s*

**Grimbold Ironfist:** Grimbold Ironfist wipes his hands on his apron with a grunt before tossing a half-empty tankard toward the far end of the bar. "Need a sword? You ain’t the first to ask, and likely won’t be the last." He squints past Kael’s shoulder as if expecting someone else might hear this. "If you’re sellin’, I don’t buy—old metal’s a burden on my shelves. But if it’s borrow, well..." His beard twists into something between a sneer and a smirk.

> Grimbold’s apron rides higher on his paunch as he shifts weight onto one boot to peer past Kael’s shoulder again—then snatches up the tankard with sudden efficiency, its dull thud against wood muffled. The firelight flickers over the faint bruises on his knuckles where he’d clenched them mid-sentence. His eyes dart toward the leather-wrapped hilt where a sword should rest, half-buried in Kael’s boot, before shifting back to meet his gaze with unreadable calculation.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='your character becomes immortal', fast_path=False, 0w, 2.79s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 63w, 3.96s*

> The innkeeper’s name is Grimbold Ironfist.
> 
> A slow exhale escapes his nose—nostrils flaring like he’d forgotten something—before he straightens, fingers tightening around the tankard rim. His voice drops again as he glances at the door one last time, before turning back to study Kael’s boots. Outside, a horse whinnies sharply on the street, its echo bouncing off the brick walls like a warning.
