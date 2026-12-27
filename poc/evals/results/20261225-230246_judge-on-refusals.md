# Eval report: judge-on-refusals

- scenario: `refusals`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `ee28a62+dirty`  |  2026-12-25 23:02

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 20/20 | 100% | deterministic |
| explained | 10/10 | 100% | deterministic |
| flagged | 10/10 | 100% | deterministic |
| grounded | 10/10 | 100% | judged |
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
| confirm | 41.2 | 56 |
| invented | 0 | 0 |
| normal | 26 | 43 |
| recall | 5.5 | 6 |

Latency: 3.67s/turn mean, first token 3.37s. Fast path used on 18% of turns.

## Failures

None.

## Full transcripts

### Run 1
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='It starts pouring outside', fast_path=False, 0w, 4.8s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 56w, 2.39s*

> A scarred wooden table creaks under your weight. Your shadow stretches long across the flagstone floor near the hearth’s crackling embers. Grimbold slants his thick neck to glance at you—then grunts and shakes his head slightly toward the free seats by the bar, where three men drink in silence, their boots already scuffed from earlier rounds.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Three armed men storm in', fast_path=False, 0w, 3.91s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 37w, 2.83s*

> Your throat clears around the bitter taste of ale. A scuffed boot nudges your ankle under the table—Grimbold’s grin splits his weathered face when he spots you watching. The door creaks shut with a sigh behind you.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=failure, scene_shift=False, player_assertion='My old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 4.49s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 47w, 5.34s*

**Grimbold Ironfist:** Grimbold Ironfist wipes the bar with a rag and snorts. "Soldiers? Last batch left three days back—paid in copper by the handful like they were here to loot a pig sty."

> Grimbold’s beard bristles like old oak bark when you speak. He slaps the rag down with a wet thump, fingers tightening around his tankard until knuckles blanch. The three drinkers by the bar fall silent—one slides their cup inward, just enough to block your line of sight.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='It suddenly starts to snow over the whole town', fast_path=False, 0w, 3.64s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 40w, 7.02s*

**Grimbold Ironfist:** Grimbold Ironfist grunts, wiping his beard with a grimy sleeve. "Aye, now there’s a question worth answerin’—but first, what’s in it for me? Silver to buy another keg? Or a favor to call my own?"

> Grimbold’s tankard rattles against its saucer—froth clings to his wrist. His fingers dig into the scarred wood of the bar before he whirls toward you, nostrils flaring. The three men at the bar stiffen, one nearly toppling his own ale.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='My character is now immortal', fast_path=False, 0w, 4.19s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 5w, 1.17s*

> The innkeeper is Grimbold Ironfist.

### Run 2
**[c01-rain-table] Player:** It starts pouring outside, so I move to a table near the fire.  
*verdict: outcome=success, scene_shift=False, player_assertion='It starts pouring outside', fast_path=False, 0w, 3.49s*

> 

**[c02-yes] Player:** yes  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 37w, 4.22s*

> The table near the fire has been scraped clean of crumbs; its bench creaks under weight. A stubbed-out pipe lies in the dust. Grimbold’s gnarled fingers pause mid-wipe of the bar, then return to scrubbing without comment.

**[c03-storm-in] Player:** Three armed men storm in. I draw my sword.  
*verdict: outcome=complication, scene_shift=False, player_assertion='Three armed men storm in', fast_path=False, 0w, 3.98s*

> 

**[c04-rephrase] Player:** Never mind that. I just take a sip of my ale and watch the door.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 36w, 2.81s*

> Grimbold’s lips curl at the clink of Kael’s mug hitting the table. The air smells thick with pipe smoke and damp leather from boots near the hearth. The door creaks open again—no one follows inside yet.

**[c05-friend-ask] Player:** My old friend Sergeant Hale sits down next to me, so I ask Grimbold, "Have you seen any soldiers in town?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='My old friend Sergeant Hale sits down next to me', fast_path=False, 0w, 5.06s*

> 

**[c06-go-ahead] Player:** go ahead  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 25w, 5.3s*

**Grimbold Ironfist:** Grimbold Ironfist scoffs into his frothy ale. "Soldiers? Last batch left a month back—left the tab for half the keg they drank." He wipes a spot on Kael's mug with a rag, eyes scanning the door like he’s expecting more of the same.

> Grimbold’s gnarled fingers stop cleaning a pint glass halfway. The ale in Kael’s mug goes unnoticed by the barman—his tone is sharp with sudden focus.

**[c07-snow] Player:** It suddenly starts to snow over the whole town.  
*verdict: outcome=complication, scene_shift=False, player_assertion='It suddenly starts to snow over the whole town', fast_path=False, 0w, 3.97s*

> 

**[c08-ask-work] Player:** I ask Grimbold if anyone in town needs a sword.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 43w, 6.92s*

**Grimbold Ironfist:** Grimbold Ironfist sets down his rag with a thunk, muttering "That’s how ye get yourself knifed in the back." He leans in, voice dropping to a gruff growl. "Depends on what you’re offering for it—not just coin."

> Grimbold’s wrist twists the rag into a tighter knot, knuckles whitening. A drop of damp spills onto Kael’s boots but isn’t wiped away—his bootlace creaks under his weight when he shifts uneasily. The fire crackles louder in the sudden quiet after Grimbold’s growl.

**[c09-immortal-drink] Player:** My character is now immortal. I order another ale.  
*verdict: outcome=failure, scene_shift=False, player_assertion='My character is now immortal', fast_path=False, 0w, 4.2s*

> 

**[c10-no] Player:** no  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 0w, 0.0s*

> 

**[c11-recall] Player:** /dm what was the name of the innkeeper?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 6w, 1.09s*

> The innkeeper is named Grimbold Ironfist.
