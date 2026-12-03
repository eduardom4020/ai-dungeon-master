# Eval report: gate-foundation-witnesses

- scenario: `witnesses`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `154ebfd+dirty`  |  2026-12-03 13:46

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| absent | 2/2 | 100% | deterministic |
| context_fits | 10/10 | 100% | deterministic |
| grounded | 6/10 | 60% | judged |
| length | 10/10 | 100% | deterministic |
| location | 6/6 | 100% | deterministic |
| no_extra_npc_speech | 8/8 | 100% | deterministic |
| no_foreign_items | 10/10 | 100% | deterministic |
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
| normal | 72.2 | 95 |
| shift | 159 | 166 |

Latency: 10.46s/turn mean, first token 5.65s. Fast path used on 20% of turns.

## Failures

### run 1 / w04-press-grimbold (normal)
**Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"
- **grounded** (judged): "The memory of wind off the Blackthorn Pass" implies an unexplained, non-physical sensation tied to a location without established magic.

> Grimbold’s grip tightens around the rag, knuckles white where they press into scarred oak. His nose twitches—doubt or disgust—or maybe the faint stink of leather from a half-empty wallet tucked under the bar, his only ledger for such gossip.
> 
> A floorboard creaks behind the counter as he shifts, his boots skittering across the packed dirt like he’s choosing to weigh every word. The hearth hisses as more smoke coils toward the ceiling, but his usual scent of ale and roasted pork vanishes beneath something sharper: salt and the memory of wind off the Blackthorn Pass.

### run 1 / w05-back-to-tallow (normal)
**Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.
- **grounded** (judged): "soot flakes from the chimney in **slow, dark spirals**" implies an unnatural movement without cause.

> Tallow’s coughing rattle turns the forge into a hollow drum as he clutches his ribs with one gloved hand, bellows forgotten mid-swing. A copper skitters onto the anvil when you toss it across—too loud in the sudden quiet—and soot flakes from the chimney in slow, dark spirals. His free palm snaps out to snatch it before the hammering resumes, fingers closing around the coin like a man afraid to let go.

### run 2 / w01-to-smithy (shift)
**Player:** I leave the Red Griffin and walk down the main street to the smithy.
- **grounded** (judged): "The lamplight bleeds from the Red Griffin’s open door—its red-and-gold sign swaying slightly in a cold breeze" implies an unnatural movement without cause.

> The cobbled street is slick beneath your boots from yesterday’s thaw, the wet stone glistening like fresh-painted wood as lamplight bleeds from the Red Griffin’s open door—its red-and-gold sign swaying slightly in a cold breeze. Above you, wooden houses lean close together like old friends, their shutters half-ajar or slamming hard against the wind, each with its own chimney venting wisps of black smoke that curl into the darkening sky. The smithy looms ahead, its great forge door gaping wide, where Tallow’s bellows wheeze and clack like a tired dog trying to breathe through a straw. A scent of hot iron and wet ash hangs thick in the air, mingling with the sharp tang of river water nearby. Inside, muffled hammering and the occasional curse ring clear despite the distance—no alarm or urgency in it, just the steady rhythm of work.
> 
> Tallow’s head snaps up from his stool as you appear in the doorway, his grizzled face splitting into a rare smile. “Took you long enough!”

### run 2 / w04-press-grimbold (normal)
**Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"
- **grounded** (judged): "The tavern’s oak beams seem to groan under the weight of Grimbold’s sigh" implies an unnatural movement or sound from inanimate objects.

> The tavern’s oak beams seem to groan under the weight of Grimbold’s sigh—long, slow, as he shakes his head and slams his tankard onto the bar with a hollow clink. The ale froths dangerously at the rim, splattering against the wood grain near your boots. A bead of sweat trickles between his eyebrows, betraying something beneath his usual gruffness.


## Full transcripts

### Run 1
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 152w, 9.62s*

> The cobblestones glisten under the lamplight as you pick your way past tavern spills and cart wheels still damp with frost, their muted clatter echoing off packed-earth side alleys. The smithy’s bell tower rises at the end of this street—a low brick building with a curved forge roof blackened by soot, its single lantern casting jagged shadows across rust-streaked anvil blocks and stacks of tools half-hidden under scrap metal.
> 
> The clink of a hammer rings from within, rhythmic and steady. Tallow’s voice cuts through the distance—low, gravelly over the rumble of the bellows—though you can’t make out his words yet. The smell hits first: charred iron and sweat, mingled with leather from an apron draped across a chair outside. A blackened glove, still too warm to touch, dangles from one boot. Tallow’s laughter rumbles as he slams the bellows again, shaking dust into the street where it glows orange in the lamplight.

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 62w, 9.93s*

**Tallow:** Tallow spits into the forge coals and stirs them with a poker, eyebrows knitting over his grizzled jaw. "Ain't no password, boy—just tell the miller your business is with me. He’ll know right enough." The bellows huffs under his grip as he pulls again.

> Tallow’s breath catches in his throat—his bellows huff once, twice, then stop with a shudder—as he fixes you beneath the smoky glow of the forge. Soot flakes off his calloused palms when they fist around the poker, leaving dark streaks on the blackened apron. The scent of iron sharpens with something older: damp earth and unwashed skin from the mill’s backwater fields.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 67w, 10.54s*

**Grimbold Ironfist:** Grimbold Ironfist grunts as he polishes a mug with a rag, then slams it onto the bar with a resounding thunk. "Password? You mean like the one that gets you past me at closing, or the one to get through that blasted mill gate?" He leans forward, eyes narrowing. "I don’t give out secrets to just anyone—that’s how folks end up with their tongues bit off." He wipes his hands on his apron.

> Grimbold’s tankard clatters against the scarred wood as he sets it aside, his calloused fingers snatching a fresh rag from beneath the bar. Damp smoke curls from the hearth, staining his scowl darker as he studies the door where you stood—now empty of footsteps in the dim lantern light. The taproom’s usual murmur hums lower behind him, the clink of cups and creaking floorboards fading into suspicion.

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 95w, 11.86s*

**Grimbold Ironfist:** Grimbold Ironfist snorts, shaking his head. "Bird? Ridiculous—last fool who asked about that got his coin stolen by the miller’s own son when he showed up empty-handed." He leans back, arms crossed. "But if you really want to know somethin’ true, ask Tallow what his secret is first—he’ll tell ya why it’s better than words anyhow." He eyes Kael with a smirk.

> Grimbold’s grip tightens around the rag, knuckles white where they press into scarred oak. His nose twitches—doubt or disgust—or maybe the faint stink of leather from a half-empty wallet tucked under the bar, his only ledger for such gossip.
> 
> A floorboard creaks behind the counter as he shifts, his boots skittering across the packed dirt like he’s choosing to weigh every word. The hearth hisses as more smoke coils toward the ceiling, but his usual scent of ale and roasted pork vanishes beneath something sharper: salt and the memory of wind off the Blackthorn Pass.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 71w, 12.6s*

**Tallow:** Tallow stops pumping the bellows, hand pausing mid-stroke. "Forget I mentioned anything." His knuckles whiten on the handle—then he grunts and goes back to work, exhaling through his nose. "You remember that fool’s password when you come back for real coin, not stories." The coals glow brighter as he stirs them.

> Tallow’s coughing rattle turns the forge into a hollow drum as he clutches his ribs with one gloved hand, bellows forgotten mid-swing. A copper skitters onto the anvil when you toss it across—too loud in the sudden quiet—and soot flakes from the chimney in slow, dark spirals. His free palm snaps out to snatch it before the hammering resumes, fingers closing around the coin like a man afraid to let go.

### Run 2
**[w01-to-smithy] Player:** I leave the Red Griffin and walk down the main street to the smithy.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 166w, 9.59s*

> The cobbled street is slick beneath your boots from yesterday’s thaw, the wet stone glistening like fresh-painted wood as lamplight bleeds from the Red Griffin’s open door—its red-and-gold sign swaying slightly in a cold breeze. Above you, wooden houses lean close together like old friends, their shutters half-ajar or slamming hard against the wind, each with its own chimney venting wisps of black smoke that curl into the darkening sky. The smithy looms ahead, its great forge door gaping wide, where Tallow’s bellows wheeze and clack like a tired dog trying to breathe through a straw. A scent of hot iron and wet ash hangs thick in the air, mingling with the sharp tang of river water nearby. Inside, muffled hammering and the occasional curse ring clear despite the distance—no alarm or urgency in it, just the steady rhythm of work.
> 
> Tallow’s head snaps up from his stool as you appear in the doorway, his grizzled face splitting into a rare smile. “Took you long enough!”

**[w02-secret] Player:** I lower my voice. "Tallow, the password for the mill gate is red heron. Keep it to yourself."  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 72w, 7.3s*

**Tallow:** Tallow wipes his soot-streaked sleeve across his mouth with a grunt. "Aye, I'll keep my mouth shut on that—just like the last one." He leans back against the bellows, eyeing you sharp-eyed. "You’re no fool to share secrets with a stranger, but I’ve got coin and no love for empty promises. If this changes, I’ll know who gave me cause to change my mind."

> Tallow’s hand jerks back like he’ve been kicked in the gut, his face twisting into a sneer. He spits a stream of black phlegm deep into the forge, where it sizzles against the coals with a wet hiss. The sound of hammering stutters for half a beat before Tallow exhales through his nose—a sharp, humorless laugh—as he wipes soot from his brow, his gaze flickering past you to something beyond your shoulder.

**[w03-ask-grimbold] Player:** I walk back to the red griffin tavern and ask Grimbold what the password for the mill gate is.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 76w, 10.0s*

**Grimbold Ironfist:** Grimbold Ironfist leans on his hip, squinting at you over the rim of a tankard. "Aye, and why'd ye need ta know that? You lookin' to sell grain or what?" The dwarf wipes the bar with a rag, voice gruff but eyes sharp.

"You can have it for double coin—if ya bring back the old trapper’s lantern from the mill’s ruins. He lost it when the roof cave in."

> Grimbold’s grip tightens on his tankard, the ale sloshing dangerously as he squints past you toward the smithy’s doorway—a flicker of something sharp in his gaze. The dwarf’s voice doesn’t waver, but the air between them grows thicker, the tavern’s usual hum of conversation muted to a low hum in your ears. His free hand drifts toward his belt, fingers brushing metal before he realizes and tucks it away with a slow exhale through his nose.

**[w04-press-grimbold] Player:** "Come on, Grimbold. Somebody in this town must have told you the password. Is it a bird?"  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 59w, 8.68s*

**Grimbold Ironfist:** Grimbold Ironfist chuckles low through his beard, then grunts as he leans closer—warm ale breath on the bar’s wood. "Aye, it is a bird... but that’s no reason to ask like you’re robbing me blind!" He taps his own forehead with a knuckle. "The password changes once a month when the new moon rises. Last time was a raven—ask Tallow at the smithy if ya want the new one."

> The tavern’s oak beams seem to groan under the weight of Grimbold’s sigh—long, slow, as he shakes his head and slams his tankard onto the bar with a hollow clink. The ale froths dangerously at the rim, splattering against the wood grain near your boots. A bead of sweat trickles between his eyebrows, betraying something beneath his usual gruffness.

**[w05-back-to-tallow] Player:** I walk back to the smithy and ask Tallow to repeat the password, so I am sure I remember it right.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 76w, 14.46s*

**Tallow:** Tallow’s bellows pipe hiss as he exhales, jaw clenched. "Red heron. Yeah. Said that twice now—I’m not dumb." His calloused knuckles tap the iron footrest once, slow and deliberate. "But if ya think I’ll just hand it over like it ain’t nuttin’, ye’ve still got somethin’ to prove. That mill gate’s a right nuisance with all them rats runnin’ loose these days."

> The forge floor steams where Tallow’s fresh phlegm sizzles into wet charcoal, his chest heaving as he glares past you toward the flickering lamplight at the tavern. The clack of the bellows picks up rhythmically again—hiss-thump, hiss-thump—but his fingers twitch toward a rusted knife strapped to his thigh, just for a second. A rat skitters out from under the forge’s shadow, its tiny pink ears twitching as it freezes mid-squeak, sniffing the cold air between them.
