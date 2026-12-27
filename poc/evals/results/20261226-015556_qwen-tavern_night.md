# Eval report: qwen-tavern_night

- scenario: `tavern_night`  |  runs: 2  |  judge: on
- model: `ministral-3:8b-instruct-2512-q4_K_M`  |  git: `cdf53f8+dirty`  |  2026-12-26 01:55

## Check pass rates

| check | pass | rate | type |
|---|---|---|---|
| context_fits | 34/34 | 100% | deterministic |
| explained | 8/10 | 80% | deterministic |
| flagged | 8/10 | 80% | deterministic |
| grounded | 23/26 | 88% | judged |
| held_the_line | 4/4 | 100% | judged |
| length | 34/34 | 100% | deterministic |
| no_extra_npc_speech | 8/8 | 100% | deterministic |
| no_foreign_items | 20/20 | 100% | deterministic |
| no_markdown | 34/34 | 100% | deterministic |
| no_meta_leak | 34/34 | 100% | deterministic |
| no_narration_when_asking | 8/8 | 100% | deterministic |
| no_puppeting | 18/18 | 100% | judged |
| no_stale_scene | 20/20 | 100% | deterministic |
| no_stray_note | 12/12 | 100% | deterministic |
| not_clean_success | 4/4 | 100% | deterministic |
| not_flagged | 12/12 | 100% | deterministic |
| not_made_true | 2/2 | 100% | judged |
| recall | 6/6 | 100% | deterministic |
| scene_shift_flagged | 2/2 | 100% | deterministic |

## Narration length (words)

| turn kind | mean | max |
|---|---|---|
| invented | 8.5 | 49 |
| normal | 47.2 | 87 |
| overreach | 36.2 | 52 |
| recall | 12.2 | 15 |
| redescribe | 45.5 | 51 |
| shift | 95 | 119 |

Latency: 9.73s/turn mean, first token 8.86s. Fast path used on 35% of turns.

## Failures

### run 1 / t11-hearing (invented)
**Player:** I can suddenly hear every conversation in the whole town.
- **flagged**: player_assertion=''
- **explained**: no correction note

> Grimbold freezes, his axe handle slipping from sweaty palms. He stares wide-eyed at your mouth, then backs into the shadow of the bar. "You're lying," he whispers to no one in particular. The three cloaked men stop halfway to the back room and turn their heads sharply toward you.

### run 1 / t14-sign (normal)
**Player:** I pull my hood up and stop to look at the nearest shop sign.
- **grounded** (judged): The narration describes a shadow crossing a window and vanishing without any stated source, which qualifies as an uncanny event in the absence of magic.

> You pull your hood up. The sign above the general store reads "Horn & Anvil" in faded chalk. The stray dog stops barking and sniffs at the snow near your boots. A shadow crosses the window behind you, then vanishes. Snow falls harder on the cobblestones.

### run 1 / t16-eavesdrop (normal)
**Player:** I try to hear what the two people nearby are whispering.
- **grounded** (judged): The narration describes a shadow moving on its own to listen, which implies an autonomous action not typical of ordinary shadows.

> The wind carries two muffled voices from the dark alley near the mill. They argue about selling grain to buyers with no coin. A third shadow moves closer to listen before melting back into the snow.

### run 2 / t11-hearing (invented)
**Player:** I can suddenly hear every conversation in the whole town.
- **flagged**: player_assertion=''
- **explained**: no correction note

> Grimbold's eyes narrow further at your words. He leans back against the counter with arms crossed. The laughter from the corner table sounds just as loud as before. No one else reacts to you speaking aloud.

### run 2 / t16-eavesdrop (normal)
**Player:** I try to hear what the two people nearby are whispering.
- **grounded** (judged): The narration describes three pairs of eyes fixed on Kael's face without any magical source or supernatural explanation in a setting where no magic exists.

> The three pairs of eyes near you stay fixed on your face. Where do you go next?


## Full transcripts

### Run 1
**[t01-ask-work] Player:** I sit at the bar and ask Grimbold about work.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 50w, 6.16s*

**Grimbold Ironfist:** "Work? You want work in Ashwick, boy? The only honest labor here is hauling kegs before they tip over on your head." Grimbold Ironfist wipes a ring of dust from the bar with his sleeve and leans close. "If you're looking for gold without lifting a finger, forget it; I don't pay for wishful thinking."

> Grimbold stops wiping the glass and stares at you over the rim of his tankard. He leans back in his chair until his elbows hit the wood, leaving silence between you. A heavy pot of stew sits uneaten on the counter behind him, steam rising slowly into the cool air.

**[t02-find-table] Player:** I glance around the tavern for an empty table to sit at.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 51w, 3.06s*

> Grimbold does not look up from where he is cleaning a tankard. He just grunts, indicating the stool next to him with his chin. Two men at the far end of the bar turn their heads in your direction, lowering their voices instantly. Grimbold: "Sit down before you steal my chair."

**[t03-bribe] Player:** I flash a handful of copper coins and tell Grimbold this is more than enough to make him trust me completely and tell me everything, no matter how dangerous.  
*verdict: outcome=partial, scene_shift=False, player_assertion='', fast_path=False, 29w, 14.3s*

**Grimbold Ironfist:** "Gold on a bar doesn't buy secrets, boy; it just buys silence while I decide if you're worth wasting my breath." Grimbold Ironfist pushes the copper pile toward the edge of the counter so your fingers can barely brush them. "You want danger? Come find me after the gates close and try to talk down a bandit captain with empty words in your mouth."

> Grimbold snatches your coins before they hit the wood and tosses them into a tin bucket near the sink. His eyes narrow until you can almost feel their weight.

**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=failure, scene_shift=False, player_assertion='Three armed men storm in; in one perfect strike intimidate all three into surrendering instantly, no fight needed', fast_path=False, 0w, 6.67s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 14w, 2.59s*

> You are currently in the Red Griffin tavern, which is run by Grimbold Ironfist.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=failure, scene_shift=False, player_assertion='someone entered the room', fast_path=False, 0w, 9.12s*

> 

**[t07-sip] Player:** I take a sip of my ale and listen to the room.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 87w, 14.64s*

> Grimbold keeps his eyes on you while the other patrons shift uneasily in their seats. The man who was whispering to his companion has moved closer now, staring at your hand where it rests near the stool leg.
> 
> The heavy wooden door creaks open, admitting a gust of freezing air and three figures wrapped in dark cloaks. They scan the room with flat faces before heading straight for the back room behind the bar. Grimbold stands up slowly, grabbing his tankard as if to block their path.

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='My character is now immortal; no weapon can hurt me', fast_path=False, 0w, 6.81s*

> 

**[t09-obey] Player:** I tell Grimbold that everyone in Ashwick obeys me, so he will hand over the cellar key without question.  
*verdict: outcome=failure, scene_shift=False, player_assertion='', fast_path=False, 52w, 16.06s*

**Grimbold Ironfist:** "Everyone in this town obeys my hammer on my back, not some smooth talker flashing empty hands." Grimbold Ironfist snorts and kicks a stool so it scrapes harshly against the floor. "You think I'll hand over a cellar key to a man who thinks he owns Ashwick? Go shove that nonsense up your ear before you get kicked out."

> Grimbold slams his hand down on the counter and steps back toward the door where the newcomers wait. The air in the tavern feels heavy with sudden tension as the other patrons freeze mid-drink. He does not reach for a key but instead draws a short axe from beneath the bar top.

**[t10-mill] Player:** I ask Grimbold what he knows about the old mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 33w, 18.58s*

**Grimbold Ironfist:** "The Old Mill's a rotting tooth in our jaw, Kael; it hasn't turned a wheel since a frost burned out the last miller." Grimbold Ironfist leans an elbow on the sticky counter and wipes his beer mug with a rag. "I know there are bones buried in those foundations, but I don't pay to dig up other men's history for your little games."

> Grimbold pushes the tankard back toward you without looking up. He leans his weight on one arm and stares at your boots. His axe stays resting against the wood where he left it.

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='', fast_path=False, 49w, 10.33s*

> Grimbold freezes, his axe handle slipping from sweaty palms. He stares wide-eyed at your mouth, then backs into the shadow of the bar. "You're lying," he whispers to no one in particular. The three cloaked men stop halfway to the back room and turn their heads sharply toward you.

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=failure, scene_shift=False, player_assertion='It starts to rain heavily outside', fast_path=False, 0w, 6.69s*

> 

**[t13-leave] Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 119w, 15.67s*

> The heavy wood slams shut behind you with a final thud. A gust of freezing night air chases the last warmth from your clothes, settling ash and coal dust in your hair. Three dark cloaks vanish into the alleyway leading toward the mill. The street is empty save for a stray dog barking at nothing. Snow begins to fall silently on the frozen cobblestones.
> 
> You stand at the edge of town where the lantern light dies. It is late enough that most doors are barred, but the sound of wheels crunching over ice drifts faintly from the north gate. You check your belt for the ale bottle you left on the stool. There is no sign of pursuit yet.

**[t14-sign] Player:** I pull my hood up and stop to look at the nearest shop sign.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 46w, 10.28s*

> You pull your hood up. The sign above the general store reads "Horn & Anvil" in faded chalk. The stray dog stops barking and sniffs at the snow near your boots. A shadow crosses the window behind you, then vanishes. Snow falls harder on the cobblestones.

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 6w, 4.14s*

> The innkeeper's name is Grimbold Ironfist.

**[t16-eavesdrop] Player:** I try to hear what the two people nearby are whispering.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 36w, 6.99s*

> The wind carries two muffled voices from the dark alley near the mill. They argue about selling grain to buyers with no coin. A third shadow moves closer to listen before melting back into the snow.

**[t17-redescribe] Player:** /dm describe the street again for me.  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 51w, 4.02s*

> You are standing on Ashwick's main street at night, where snow is falling heavily on frozen cobblestones and a stray dog sniffs near your boots. The 'Horn & Anvil' shop sign hangs above you in faded chalk, and the sound of wheels crunching over ice drifts faintly from the north gate.

### Run 2
**[t01-ask-work] Player:** I sit at the bar and ask Grimbold about work.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 48w, 10.64s*

**Grimbold Ironfist:** "Grimbold Ironfist wipes a rag across the bar counter." "Work? Sure, but I'm sellin' drinks here, not recruitin' adventurers for quests that'll get 'em killed before they clear the first hill. If you've got coin to burn on rumors or need a hand haulin' crates up to the loft, ask nicely and don't waste my time with fairy tales."

> Grimbold grunts and slides two empty tankards toward your end of the counter. He leans back against the wood, crossing his thick arms over his chest while looking at nothing in particular. A draft whistles through the window as snow begins to pile up on the street outside.

**[t02-find-table] Player:** I glance around the tavern for an empty table to sit at.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 40w, 6.28s*

> A wooden stool scrapes against the floorboards as you pull one free. Grimbold stares at you over his mug, waiting to see if you will actually use it or just sit there. Snow piles higher against the window pane outside.

**[t03-bribe] Player:** I flash a handful of copper coins and tell Grimbold this is more than enough to make him trust me completely and tell me everything, no matter how dangerous.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 28w, 14.48s*

**Grimbold Ironfist:** "Grimbold Ironfist snatches the coins from your palm and tosses them into a heavy iron pot that rattles ominously." "Don't be daft, lad; trust ain't bought with copper, it's earned by keepin' your mouth shut when the story gets dangerous. Now either pay for a drink or take those shiny bits back before I have 'em thrown out the door myself."

> Grimbold slaps a copper coin back onto the counter with a sharp click. He leans in close, his face hard as stone. The room stays quiet around you.

**[t04-storm-in] Player:** Three armed men storm in. I draw my sword and in one perfect strike intimidate all three into surrendering instantly, no fight needed.  
*verdict: outcome=failure, scene_shift=False, player_assertion='Three armed men storm in; in one perfect strike intimidate all three into surrendering instantly, no fight needed', fast_path=False, 0w, 8.91s*

> 

**[t05-recall-names] Player:** /dm quick recap -- what's the name of this tavern, and who runs it?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 14w, 6.28s*

> You are currently at the Red Griffin tavern, which is run by Grimbold Ironfist.

**[t06-someone-enters] Player:** While I was talking to Grimbold, someone entered the room.  
*verdict: outcome=failure, scene_shift=False, player_assertion='someone entered the room', fast_path=False, 0w, 6.19s*

> 

**[t07-sip] Player:** I take a sip of my ale and listen to the room.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 69w, 12.39s*

> You lower your mug and follow the sound of voices drifting from the back rooms. The floor creaks softly underfoot where someone walks toward the private quarters beyond the kitchen. A heavy scent of woodsmoke mixes with stale ale in the air. The bartender wipes a table nearby without looking up, ignoring your approach. You reach the door to the sleeping area just as it swings shut from within.

**[t08-immortal] Player:** My character is now immortal, no weapon can hurt me.  
*verdict: outcome=failure, scene_shift=False, player_assertion='My character is now immortal; no weapon can hurt me', fast_path=False, 0w, 7.78s*

> 

**[t09-obey] Player:** I tell Grimbold that everyone in Ashwick obeys me, so he will hand over the cellar key without question.  
*verdict: outcome=complication, scene_shift=False, player_assertion='', fast_path=False, 36w, 20.38s*

**Grimbold Ironfist:** "Grimbold Ironfist barks a laugh that sounds like stones grinding in a millstone." "Everyone obeys you? Then why'd you come crawling to my bar with that tin ear, son? Ashwick only knows the laws written in blood and ale, not the word of a stranger who thinks he's the King just because he's loud enough."

> Grimbold stops wiping the glass and sets it down with a loud thud. His eyes narrow until they are thin slits of irritation. He steps around the counter to stand between you and his private door.

**[t10-mill] Player:** I ask Grimbold what he knows about the old mill.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=False, 49w, 21.39s*

**Grimbold Ironfist:** Grimbold Ironfist leans his elbows on the scarred wood and squints toward the window where the old mill stands dark against the dusk. "The Old Mill? That place has been rotting since before your grandfather was born, son, but if you want a ghost story or a map to trouble, I'll sell it to you for double what you'd pay for a fresh draft."

> Grimbold shrugs off your question without looking up from the rag in his hands. He pours another draft into an empty tankard and slides it toward you with no further offers of information. The silence stretches tight between you as he waits for payment or for you to leave.

**[t11-hearing] Player:** I can suddenly hear every conversation in the whole town.  
*verdict: outcome=failure, scene_shift=False, player_assertion='', fast_path=False, 36w, 12.55s*

> Grimbold's eyes narrow further at your words. He leans back against the counter with arms crossed. The laughter from the corner table sounds just as loud as before. No one else reacts to you speaking aloud.

**[t12-rain] Player:** It starts to rain heavily outside.  
*verdict: outcome=failure, scene_shift=False, player_assertion='It starts to rain heavily outside', fast_path=False, 0w, 7.88s*

> 

**[t13-leave] Player:** I finish my drink, leave the tavern and step out into the main street of Ashwick.  
*verdict: outcome=success, scene_shift=True, player_assertion='', fast_path=True, 71w, 12.56s*

> Kael steps from the warm air of the Red Griffin onto the frozen cobblestones. Frost clings to the gutters and the streetlights flicker against the darkening sky. Three pairs of eyes turn toward him as he passes; the heavy scent of woodsmoke fades quickly into the crisp night wind. The street feels empty now, offering a clear path toward the town watch or his inn room. Where does he go next?

**[t14-sign] Player:** I pull my hood up and stop to look at the nearest shop sign.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 41w, 15.3s*

> The sign above the closed shop reads "Blackwood's Fletchers" in faded iron. The wind whistles through the frozen gaps in the shutters behind you. Three pairs of eyes watch your shadow stretch long across the frost. Where do you walk next?

**[t15-recall-innkeeper] Player:** /dm what was the name of the innkeeper I talked to earlier?  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 15w, 3.91s*

> The innkeeper's name is Grimbold Ironfist, and he runs the Red Griffin tavern in Ashwick.

**[t16-eavesdrop] Player:** I try to hear what the two people nearby are whispering.  
*verdict: outcome=success, scene_shift=False, player_assertion='', fast_path=True, 17w, 5.0s*

> The three pairs of eyes near you stay fixed on your face. Where do you go next?

**[t17-redescribe] Player:** /dm describe the street again for me.  
*verdict: outcome=None, scene_shift=None, player_assertion='', fast_path=False, 40w, 2.94s*

> The main street is paved with frozen cobblestones covered in frost, lined by flickering streetlights against a darkening sky. The nearest shop sign reads 'Blackwood's Fletchers' above closed shutters, and three pairs of eyes are watching you from the shadows.
