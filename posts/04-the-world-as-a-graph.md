Building an AI Dungeon Master, the world as a graph

Last time the DM learned to hold the line. Playing it for real showed a different problem: the story didn't really know where anyone was. A companion forgot to follow me after one move, the innkeeper answered questions I had asked someone else, and in one test a password I whispered at the smithy came out of the innkeeper's mouth across town.

All of that had the same root. The world state was mostly a list of strings, and the code kept guessing relationships back out of text. So this time I turned the world into a graph. Characters, places and events are nodes, each with a short id like C2 or P6 and its values, the name and a description. Edges only point at ids: Borin is AT the ridge, Borin TRAVELS_WITH Kael, Kael KNOWS this event. The models never see the graph or the ids. They keep suggesting things in plain text, and plain code decides what actually goes into the graph.

That changed the narration more than any prompt tweak so far, because the DM and the characters now work from the same facts. I hired a guide called Borin, and on the next move I didn't mention him at all. He was still there, and the DM wrote him into the scene. When I told him to rest and went ahead alone, he stayed behind, and when I came back he answered me himself. Walking back into the tavern and asking the innkeeper something now gets his own reply on that same turn.

Characters also only know what they saw. Every turn is an event, linked to whoever was there, and each character's agent only hears its own events. Before that change, the innkeeper repeated the whispered password in 1 of 6 test runs. After it, 0 out of 12.

I also built a timeline for the DM, like an MMO combat log, where every line carries the full in-game date and place, "Year 200, 14th of Frostmonth, evening". In my test it made no measurable difference, and reading the outputs showed why. The DM still invents details, like a barrel from the farm turning up on a mountain ridge, because a place is still little more than a name in my world state. Those details only live in old narration.

So that's next: giving places and the things in them a real spot in the world, so there is something true to narrate from. Excited to keep building on this, more soon.

The code is on GitHub: https://github.com/eduardom4020/ai-dungeon-master

#ai #llm #ollama #genai #buildinpublic

---
Not part of the post -- attachments:
- assets/world-graph.png (attach as the post image; the real graph state from the second Day 4 playthrough, drawn by assets/make_world_graph_image.py)
- For reference if anyone asks: poc/evals/results/20261127-092835_d4s3-witnesses-BEFORE.md (Grimbold repeats "red heron" in run 1) and 20261127-093358_d4s3-witnesses-after.md / 20261127-094147_d4s3-witnesses-v2.md (0 of 12); poc/evals/results/20261124-220351_d4-companions-v2.md (party 21/21); 20261127-114657_d4-drift-classic.md vs 20261127-115300_d4-drift-timeline.md (the timeline test that showed no difference)
