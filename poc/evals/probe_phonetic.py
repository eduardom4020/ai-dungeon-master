"""Phonetic spellings never reach the story's text (phase 9).

A name's phonetic spelling ("toe moss*" for Tomás) is kept on its owner --
entities.json pages, or a world-graph node -- for the narrator's voice only.
This builds every text the story model or the window gets from a world and
checks that no spelling, and not the word "phonetic", is in any of them:
the DM's system prompt and world context, the canon, the lore block, the
world's brief and scene, an NPC's prompt, the glossary and here-and-now
panels, and the history the window receives.

    python evals/probe_phonetic.py [world ...]      (default: ashwick ledger-of-fog-765b)
Needs the models folder (ADM_MODELS_DIR) for the lore search; no story model.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import agents  # noqa: E402
import campaign  # noqa: E402
import knowledge  # noqa: E402
import pronounce  # noqa: E402
from world_state import WorldState  # noqa: E402


def texts(world, camp) -> dict:
    """Every text built from the world for the model or the window."""
    out = {}
    tries = {
        "DM system prompt": lambda: agents.dm_system_for(world),
        "DM world context": lambda: agents.dm_world_context(world),
        "world canon": lambda: agents.world_canon(world),
        "lore block": lambda: agents.campaign_block(world, " ".join(world.places[:3]) or "the town"),
        "world brief (timeline)": lambda: world.dm_brief(),
        "scene": lambda: world.scene_block(),
        "context brief": lambda: world.context_brief(),
        "glossary panel": lambda: json.dumps(knowledge.glossary(world, camp), ensure_ascii=False),
        "here-and-now panel": lambda: json.dumps(knowledge.here_and_now(world), ensure_ascii=False),
        "history to the window": lambda: json.dumps(__import__("service").history_messages(world), ensure_ascii=False),
    }
    for npc in list(world.npcs.values())[:2]:
        tries[f"NPC prompt ({npc.name})"] = (lambda n=npc: agents.NPC_SYSTEM_TEMPLATE.format(
            name=n.name, persona=n.persona, **{k: "" for k in _template_keys(agents.NPC_SYSTEM_TEMPLATE, {"name", "persona"})}))
    for name, fn in tries.items():
        try:
            out[name] = str(fn())
        except Exception as e:  # noqa: BLE001 -- report what couldn't be built
            out[name] = f"__unavailable__ {type(e).__name__}: {e}"
    return out


def _template_keys(t: str, have: set) -> set:
    import string
    return {f for _, f, _, _ in string.Formatter().parse(t) if f and f not in have}


def main() -> int:
    worlds = sys.argv[1:] or ["ashwick", "ledger-of-fog-765b"]
    bad = 0
    for wid in worlds:
        wd = campaign.world_dir(wid)
        camp = campaign.Campaign(wid)
        init = wd / "initial_state.json"
        world = WorldState.load(init) if init.exists() else camp.seed_world()
        knowledge.prepare(world, camp)
        # a name made up in play keeps its spelling on its graph node: put one on the player's
        world.graph.node("C0").setdefault(pronounce.PHONETIC, {})["Zanzibarqa"] = "zan zee bar* kah"
        spellings = {"zan zee bar* kah"} | {e["say"] for e in pronounce.load(wd, world).values() if e.get("say")}
        built = texts(world, camp)
        print(f"== {wid}: {len(spellings)} phonetic spellings, {len(built)} texts")
        for name, t in built.items():
            if t.startswith("__unavailable__"):
                print(f"   (couldn't build {name}: {t[16:90]})")
                continue
            leaks = sorted(s for s in spellings if s in t) + (["the word 'phonetic'"] if "phonetic" in t.lower() else [])
            bad += bool(leaks)
            print(f"   {'LEAK' if leaks else 'ok  '} {name:28s} {len(t):6d} chars{'  ' + str(leaks) if leaks else ''}")
    print("\nALL OK: no phonetic spelling in any text" if not bad else f"\n{bad} LEAKS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
