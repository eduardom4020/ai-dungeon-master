"""Deterministic probe for the campaign wiki (Day 5), no Ollama, no Chroma.

    python evals/probe_campaign.py

Parsing (header block, links, sections, Secrets), seeding the world graph
from the wiki, and who may read what (NPC scope and secrets).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")

import campaign  # noqa: E402

failures = 0


def check(label, got, want):
    global failures
    ok = got == want
    failures += not ok
    print(f"{'ok ' if ok else 'BAD'} {label}" + ("" if ok else f"\n      got  {got!r}\n      want {want!r}"))


c = campaign.Campaign("ashwick")
g = c.pages["grimbold-ironfist"]
check("header: type, name, at", (g.type, g.name, g.at), ("character", "Grimbold Ironfist", "red-griffin-tavern"))
check("header: aliases", g.aliases[:2], ["the dwarf", "the innkeeper"])
check("links are page slugs, in order, no duplicates", g.links[:3],
      ["red-griffin-tavern", "the-border-war", "ashwick"])
check("sections: lead + headed", [h for h, _ in g.sections], ["", "What he knows", "How he deals with people"])
check("plain() turns links into their text",
      campaign.plain("Run by [Grimbold Ironfist](grimbold-ironfist.md)."), "Run by Grimbold Ironfist.")
mill_chunks = [m for _, _, m in c.chunks() if m["page"] == "old-mill"]
check("Secrets section is marked secret", [m["secret"] for m in mill_chunks], [False, True])
broken = sorted({(p.slug, t) for p in c.pages.values() for t in p.links if t not in c.pages})
check("every link points at an existing page", broken, [])

w = c.seed_world()
check("seed: start place and clock", (w.location, w.clock_text()),
      ("Ashwick -- the Red Griffin tavern", "Year 200, 14th of Frostmonth, evening"))
check("seed: who is here at the start", sorted(n.name for n in w.present_npcs()), ["Grimbold Ironfist", "Vexin"])
check("seed: characters AT their wiki place", w.npcs["Borla"].location, "Ashwick -- the Black Anvil smithy")
check("seed: no `at` = whereabouts unknown", w.npcs["Captain Mira Hale"].location, "")
check("seed: active NPC", w.active_npc, "Grimbold Ironfist")
check("seed: factions and lore are Lore nodes",
      sorted(w.graph.node(n)["name"] for n in w.graph.nodes("Lore")), ["The Border War", "The Duskborn", "The Watch"])
gid = w.npcs["Grimbold Ironfist"].id
links = {w.graph.node(t).get("name") for t in w.graph.targets(gid, "LINKS_TO")}
check("seed: hyperlinks are LINKS_TO edges", {"Borla", "Borin", "The Duskborn"} <= links, True)
check("seed: wiki slug kept on the node", w.graph.node(gid)["wiki"], "grimbold-ironfist")
check("seed: session id for the log", w.session.startswith("ashwick-"), True)

scope = c.scope_for(w, w.npcs["Grimbold Ironfist"])
check("scope: own page, linked pages, own place", {"grimbold-ironfist", "old-mill", "red-griffin-tavern"} <= scope, True)
check("scope: not unlinked pages", "lurik" in scope, False)
check("secrets: Grimbold doesn't know the mill's secrets", "old-mill" in c.secrets_for(w, w.npcs["Grimbold Ironfist"]), False)
check("secrets: Vexin does (secret_known_by)", "old-mill" in c.secrets_for(w, w.npcs["Vexin"]), True)
check("secrets: everyone knows their own page", "borla" in c.secrets_for(w, w.npcs["Borla"]), True)

check("wiki places are known before Kael visits them",
      "Ashwick -- the market square" in w.known_places(), True)
import agents  # noqa: E402
check("destination: a wiki place named after 'to the'",
      agents.arrival_place("I leave the Red Griffin and walk down the main street to the market square.", w),
      "Ashwick -- the market square")

print("\nALL OK" if not failures else f"\n{failures} FAILED")
sys.exit(1 if failures else 0)
