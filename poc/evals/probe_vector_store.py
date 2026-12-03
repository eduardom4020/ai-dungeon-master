"""Parity probe (milestone 1 foundation): the numpy vector store against the
Chroma version of campaign.py it replaced, on real queries.

    python evals/probe_vector_store.py <old campaign.py> [n_queries]

Needs chromadb installed (dev only). Loads both modules, starts a session
of each world, and compares the background each agent role gets (the DM,
the Referee without secrets, and each NPC's scoped view) for the player
inputs of the Phase 0 playtests. Exact search vs Chroma's approximate HNSW
can rank near-ties differently, so differences are listed for reading.
"""
import glob
import importlib.util
import json
import sys
from pathlib import Path

POC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(POC))
sys.stdout.reconfigure(encoding="utf-8")

import campaign as new  # noqa: E402

spec = importlib.util.spec_from_file_location("campaign_old", sys.argv[1])
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 40

same = diff = 0
for world_id in ("scifi-thriller-d445", "ledger-of-fog-765b"):
    queries = []
    for f in glob.glob(str(POC.parent / "data" / "playtests" / f"{world_id}-*-combo2.jsonl")):
        queries += [json.loads(l).get("input") or "" for l in open(f, encoding="utf-8")]
    queries = [q for q in queries if q][:N]
    world, _ = new.start_session(world_id)
    cn, co = new.load(world_id, world.session), old.load(world_id, world.session)
    npcs = [None] + list(world.npcs.values())[:3]
    for q in queries:
        for npc in npcs:
            for secrets in (True, False):
                a = co.background(world, q, npc=npc, secrets=secrets)
                b = cn.background(world, q, npc=npc, secrets=secrets)
                if a == b:
                    same += 1
                else:
                    diff += 1
                    la, lb = set(a.splitlines()), set(b.splitlines())
                    print(f"[{world_id}] {q[:60]!r} npc={npc.name if npc else 'DM'} secrets={secrets}: "
                          f"only old {len(la - lb)}, only new {len(lb - la)}")
print(f"identical backgrounds: {same} of {same + diff}")
