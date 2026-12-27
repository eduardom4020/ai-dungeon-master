"""The campaign wiki: ground truth for a session (Day 5, the user's design).

The campaign's author writes Markdown pages in campaigns/<name>/wiki/ before
play: places, characters, factions, lore. Each page has a small header block
(type, name, aliases, `at` for where a character usually is, a one-line
persona) and links to other pages with standard Markdown links
([Grimbold Ironfist](grimbold-ironfist.md)). The links are the point: they
say how the world hangs together.

Before the session:
  - every page is split by its `## ` sections and embedded (the same local
    sentence-transformers model the fast path uses) into a Chroma collection,
    `wiki`, persisted in campaigns/<name>/.chroma (rebuilt when the wiki
    changes);
  - characters and places become graph nodes with ids, factions and lore
    become `Lore` nodes, and every hyperlink becomes a LINKS_TO edge.
During the session, the only documents written are the log: every timeline
line (world.log) is copied into a `log` collection, tagged with who
witnessed it.

Retrieval (background_for) gives each agent a short block of true
background: the best-matching wiki sections plus sections of the pages they
link to (the hyperlink relationships), and relevant past log lines. NPC
agents are scoped: only their own page, the pages it links to, and the page
of the place they are at; only log lines they witnessed.
"""
import hashlib
import json
import os
import re
import shutil
from functools import lru_cache
from pathlib import Path

REPO_DIR = Path(__file__).resolve().parent.parent
# Sample worlds and test wikis shipped with the code (read-only).
SAMPLES_DIR = Path(os.environ.get("ADM_SAMPLES_DIR") or REPO_DIR / "campaigns")  # set by the launcher in a frozen build
# Everything the system persists (worlds, wiki copies, vector DB, saved
# games, logs) lives in the data folder: the shared volume in Docker
# (ADM_DATA_DIR=/data), <repo>/data otherwise. One folder per world:
# <data>/session-<world id>/. Ollama's models are elsewhere (their own volume).
DATA_DIR = Path(os.environ.get("ADM_DATA_DIR") or REPO_DIR / "data")
WORLD_PREFIX = "session-"


def world_dir(world_id: str) -> Path:
    return DATA_DIR / f"{WORLD_PREFIX}{world_id}"


def install_sample(world_id: str) -> bool:
    """A sample world (campaigns/<id>) is copied into the data folder the
    first time it is used, so play never writes inside the code."""
    src, dst = SAMPLES_DIR / world_id, world_dir(world_id)
    if dst.exists() and (src / "audio" / "library.json").exists() and not (dst / "audio" / "library.json").exists():
        shutil.copytree(src / "audio", dst / "audio", dirs_exist_ok=True)  # installed before it came with sounds
    if dst.exists() or world_id.startswith((".", "_")) or not (src / "wiki").is_dir():
        return dst.exists()
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns(".chroma", ".vectors", "sessions", "plays"))
    return True
# Links in any wiki (Day 5, generic ingestion): Markdown links to local pages
# ([text](grimbold-ironfist.md), [text](places/The%20Mill.md), [text](mill))
# and wiki links ([[The Old Mill]], [[old-mill|the mill]]). External URLs are
# ignored. Targets are resolved after all pages are loaded (Campaign.resolve).
_MD_LINK = re.compile(r"\[([^\]]+)\]\(\s*(?!https?:|mailto:|#)([^)#\"]+?)\s*(?:\"[^\"]*\")?\s*(?:#[^)]*)?\)")
_WIKI_LINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]+))?\]\]")
import wikiformats  # noqa: E402  (MediaWiki exports and wikitext pages)
WIKI_SUFFIXES = wikiformats.ALL_SUFFIXES
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"


def norm(name: str) -> str:
    """Key used to resolve links: lower case, no extension, words joined by -."""
    import unicodedata
    from urllib.parse import unquote
    name = unquote(name).strip()
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()  # Valparaíso -> valparaiso
    name = re.sub(r"\.(md|markdown|txt|wiki|mediawiki|wikitext)$", "", name.split("/")[-1])
    return "-".join(re.findall(r"[a-z0-9]+", name.replace("'", "")))
# Characters per background block (~4 chars per token). The DM runs with a
# 4096-token context, so retrieval has to stay small.
BACKGROUND_CHARS = 1300
LOG_CHARS = 500


# ---- pages ---------------------------------------------------------------
class Page:
    """One wiki page. Works with or without a header block: everything the
    header doesn't say (type, aliases, where a character is...) can come from
    the session-development pass instead (session_dev.py, entities.json)."""

    def __init__(self, slug: str, text: str, filename: str = ""):
        self.slug = slug
        self.filename = filename or slug
        self.meta, body = _split_frontmatter(text)
        m = re.search(r"^# (.+)$", body, re.M)
        self.name = self.meta.get("name") or (m.group(1).strip() if m else _title_from(self.filename))
        self.title = m.group(1).strip() if m else self.name
        self.type = self.meta.get("type", "").strip().lower()      # "" = not known yet
        self.aliases = _as_list(self.meta.get("aliases", ""))
        self.at = self.meta.get("at", "").strip()
        self.persona = self.meta.get("persona", "").strip()
        # A "## Secrets" section is for the DM and for the characters listed
        # here (plus the page's own character), not for anyone who merely
        # links to the page.
        self.secret_known_by = _as_list(self.meta.get("secret_known_by", ""))
        # Raw link targets; Campaign.resolve() turns them into page slugs.
        self.raw_links = [t for _, t in _MD_LINK.findall(body)] + [t for t, _ in _WIKI_LINK.findall(body)]
        self.links = []
        self.sections = _sections(body, self.title)
        self.text = body

    def __repr__(self):
        return f"Page({self.slug}, {self.type or '?'})"


def _title_from(filename: str) -> str:
    stem = re.sub(r"\.(md|markdown|txt)$", "", filename.split("/")[-1], flags=re.I)
    return " ".join(w.capitalize() if w.islower() else w for w in re.split(r"[-_ ]+", stem) if w)


def _as_list(value: str) -> list:
    value = value.strip().strip("[]")
    return [a.strip().strip("'\"") for a in value.split(",") if a.strip().strip("'\"")]


def _split_frontmatter(text: str):
    meta = {}
    text = text.lstrip("﻿")
    if text.startswith("---"):
        head, _, body = text[3:].partition("\n---")
        key = None
        for line in head.splitlines():
            if re.match(r"^\s*-\s+", line) and key:  # YAML list item under the last key
                meta[key] = (meta[key] + ", " if meta[key] else "") + line.strip()[1:].strip()
            elif ":" in line:
                key, _, v = line.partition(":")
                key = key.strip()
                meta[key] = v.strip()
        return meta, body.lstrip("-\n")
    return meta, text


def plain(text: str) -> str:
    """Links -> their text, collapsed whitespace."""
    text = _MD_LINK.sub(lambda m: m.group(1), text)
    text = _WIKI_LINK.sub(lambda m: m.group(2) or m.group(1), text)
    return " ".join(text.split())


def _sections(body: str, title: str) -> list:
    """[(heading, text)] -- the lead (before the first ##) has heading ""."""
    body = re.sub(r"^# .+$", "", body, count=1, flags=re.M)
    parts = re.split(r"^## (.+)$", body, flags=re.M)
    out = [("", parts[0].strip())] if parts[0].strip() else []
    for i in range(1, len(parts), 2):
        out.append((parts[i].strip(), parts[i + 1].strip()))
    return out


class Campaign:
    """A campaign = a wiki folder (any Markdown/text pages, subfolders ok)
    plus what session development derived from it. campaigns/<name>/wiki by
    default, or wherever campaigns/<name>/campaign.json's "wiki_dir" points
    (a Creator's own wiki stays where it is)."""

    def __init__(self, name: str, wiki_dir=None, session: str = ""):
        self.name = name
        install_sample(name)
        self.dir = world_dir(name)
        cfg = self.dir / "campaign.json"
        self.config = json.loads(cfg.read_text(encoding="utf-8")) if cfg.exists() else {}
        # A play session works on its OWN copy of the world's wiki (and its
        # own Chroma index), so the world stays as the Creator left it.
        self.session_dir = self.dir / SESSIONS_DIR / session if session else None
        if self.session_dir and not (self.session_dir / "wiki").is_dir():
            self.session_dir = None  # an eval's in-memory session: the world's own wiki
        if self.session_dir and (self.session_dir / "campaign.json").exists():
            # played in another language: the world's canon in it (wiki_translate.py)
            self.config = json.loads((self.session_dir / "campaign.json").read_text(encoding="utf-8"))
        if self.session_dir and not wiki_dir:
            wiki_dir = self.session_dir / "wiki"
        self.wiki_dir = Path(wiki_dir or self.config.get("wiki_dir") or self.dir / "wiki")
        if not self.wiki_dir.is_absolute():
            self.wiki_dir = self.dir / self.wiki_dir
        files = sorted(f for f in self.wiki_dir.rglob("*")
                       if f.is_file() and f.suffix.lower() in WIKI_SUFFIXES and ".chroma" not in f.parts and ".vectors" not in f.parts)
        if not files:
            raise FileNotFoundError(f"no wiki pages in {self.wiki_dir}")
        self.pages = {}
        for f in files:
            # one file can hold many pages (a MediaWiki XML export)
            for rel, text in wikiformats.read_pages(f, f.relative_to(self.wiki_dir).as_posix()):
                slug = norm(rel)
                while slug in self.pages:  # same filename in two folders
                    slug += "-2"
                self.pages[slug] = Page(slug, text, rel)
        if not self.pages:
            raise FileNotFoundError(f"no wiki pages in {self.wiki_dir}")
        self.resolve()
        self.index = self.pages.get("campaign")
        self.wiki_hash = hashlib.sha1(b"".join(f.read_bytes() for f in files)).hexdigest()
        self._client = None
        self.entities = self._load_entities()

    def resolve(self):
        """Raw link targets -> page slugs, by filename, title, name or alias.
        Unresolved links (pages that don't exist) are dropped."""
        keys = {}
        for p in self.pages.values():
            for k in [p.slug, norm(p.filename), norm(p.title), norm(p.name), *map(norm, p.aliases)]:
                keys.setdefault(k, p.slug)
        for p in self.pages.values():
            p.links = list(dict.fromkeys(keys[k] for k in map(norm, p.raw_links)
                                         if k in keys and keys[k] != p.slug))

    def _load_entities(self) -> dict:
        """Per-page facts from session development (entities.json), used where
        a page has no header block: type, aliases, at, persona."""
        f = self.dir / "entities.json"
        if not f.exists():
            return {}
        data = json.loads(f.read_text(encoding="utf-8"))
        for slug, e in data.get("pages", {}).items():
            p = self.pages.get(slug)
            if not p:
                continue
            p.type = p.type or e.get("type", "")
            p.aliases = p.aliases or e.get("aliases", [])
            p.at = p.at or e.get("at", "")
            p.persona = p.persona or e.get("persona", "")
            if e.get("name") and "name" not in p.meta:
                p.name = e["name"]
        return data

    # ---- the Chroma index ----------------------------------------------
    def chunks(self):
        """(id, text, metadata) per page section."""
        for page in self.pages.values():
            for i, (heading, text) in enumerate(page.sections):
                head = f"{page.title}" + (f" -- {heading}" if heading else "")
                yield (f"{page.slug}#{i}", f"{head}: {plain(text)}",
                       {"page": page.slug, "type": page.type, "lead": i == 0,
                        "secret": bool(re.fullmatch(r"secrets?", heading.strip(), re.I))})

    def _chroma(self):
        # A numpy store with Chroma's interface (vector_store.py), since the
        # milestone 1 foundation: Chroma doesn't belong in the shipped game.
        if self._client is None:
            from vector_store import VectorClient
            self._client = VectorClient((self.session_dir or self.dir) / ".vectors")
        return self._client

    def wiki_collection(self):
        """The wiki collection, (re)built if the pages or the embedding model
        changed. (Release gate: an index built by the Granite experiment on
        3 Dec stayed in Ashwick, so every search matched nothing.)"""
        client = self._chroma()
        col = client.get_or_create_collection("wiki", metadata={"hnsw:space": "cosine"})
        meta = col.metadata or {}
        if meta.get("wiki_hash") != self.wiki_hash or meta.get("embed_model") != embed_model():
            client.delete_collection("wiki")
            col = client.create_collection("wiki", metadata={"hnsw:space": "cosine", "wiki_hash": self.wiki_hash,
                                                             "embed_model": embed_model()})
            ids, docs, metas = zip(*self.chunks())
            col.add(ids=list(ids), documents=list(docs), metadatas=list(metas),
                    embeddings=embed(list(docs)))
        return col

    def log_collection(self, session: str):
        name = "log-" + re.sub(r"[^a-zA-Z0-9._-]", "-", session)[:60].strip("-._") or "log-session"
        client = self._chroma()
        col = client.get_or_create_collection(name, metadata={"hnsw:space": "cosine", "embed_model": embed_model()})
        if (col.metadata or {}).get("embed_model") != embed_model():
            # made by another embedding model: the same lines, embedded again
            old = col.get(include=["documents", "metadatas"]) if col.count() else {"ids": []}
            col = client.create_collection(name, metadata={"hnsw:space": "cosine", "embed_model": embed_model()})
            if old["ids"]:
                col.add(ids=old["ids"], documents=old["documents"], metadatas=old["metadatas"],
                        embeddings=embed(old["documents"]))
        return col

    def reset_log(self, session: str):
        try:
            self._chroma().delete_collection(self.log_collection(session).name)
        except Exception:
            pass

    # ---- seeding the world ------------------------------------------------
    def seed_world(self):
        """A fresh WorldState from the wiki: clock, premise, characters and
        places as nodes (characters AT their place), factions/lore as Lore
        nodes, every hyperlink as a LINKS_TO edge; Kael at the start place."""
        from world_state import NPC, WorldState
        from world_graph import PLAYER_ID
        meta = dict(self.index.meta) if self.index else {}
        # Session development (campaign.json) wins over campaign.md's header.
        cfg = self.config
        if cfg.get("clock"):
            meta.update({k: cfg["clock"][k] for k in ("year", "month", "day", "part")})
        for k in ("premise", "start_place", "start_npc"):
            if cfg.get(k):
                meta[k] = cfg[k]
        world = WorldState(scene_summary=meta.get("premise", ""), clock={
            "year": meta.get("year", "Year 200"), "month": meta.get("month", "Frostmonth"),
            "day": int(meta.get("day", 1)), "part": meta.get("part", "evening")})
        world.campaign = self.name
        import uuid
        world.session = f"{self.name}-{uuid.uuid4().hex[:8]}"
        node_of = {}
        for p in self.pages.values():
            if p.type == "place":
                pid = world.place_id(p.name)
                world.graph.node(pid).update(wiki=p.slug, aliases=p.aliases,
                                             description=plain(p.sections[0][1])[:200] if p.sections else "")
                node_of[p.slug] = pid
        for p in self.pages.values():
            if p.type == "character":
                place = self.pages.get(p.at)
                world.add_npc(NPC(name=p.name, persona=p.persona or plain(p.sections[0][1])[:160],
                                  important=True, aliases=p.aliases,
                                  location=place.name if place else ""))
                world.graph.node(world.npcs[p.name].id)["wiki"] = p.slug
                node_of[p.slug] = world.npcs[p.name].id
            elif p.type and p.type not in ("campaign", "core", "player", "place", "character", "thing"):
                # any other kind of entity (faction, lore, war, technology...)
                node_of[p.slug] = world.graph.add_node("Lore", name=p.name, wiki=p.slug,
                                                       aliases=p.aliases)
            elif p.type == "player":
                world.graph.node(PLAYER_ID)["wiki"] = p.slug
                node_of[p.slug] = PLAYER_ID
        for p in self.pages.values():
            for target in p.links:
                if p.slug in node_of and target in node_of and node_of[p.slug] != node_of[target]:
                    world.graph.add_edge(node_of[p.slug], "LINKS_TO", node_of[target], by="wiki")
        for p in self.pages.values():
            # Things with a known place become Items AT it.
            if p.type == "thing" and p.at in self.pages and self.pages[p.at].type == "place":
                world.add_item(p.name.lower(), place=self.pages[p.at].name, by="wiki")
        player = (cfg.get("canon") or {}).get("player") or {}
        if player.get("name"):
            world.graph.node(PLAYER_ID).update(name=player["name"], summary=player.get("short", ""))
        elif not any(p.type == "player" for p in self.pages.values()):
            # The wiki brings the world, not the hero (the user, Nov 30): the
            # DM introduces the world and asks the players who they are.
            world.graph.node(PLAYER_ID).update(name="the newcomer", awaiting_character=True)
        start = self.pages.get(meta.get("start_place", ""))
        if start:
            world.move_to(start.name)
        npc = self.pages.get(meta.get("start_npc", ""))
        if npc and npc.name in world.npcs:
            world.active_npc = npc.name
        return world

    # ---- the canon (core entities from session development) ----------------
    def canon_text(self) -> str:
        """WORLD CANON: one line per core entity (its short answer and where
        it comes from), ~150 tokens, for every agent's prompt. "" when the
        campaign was not developed (Ashwick's original pages)."""
        canon = self.config.get("canon") or {}
        lines = []
        for key in ("narrative", "time", "society", "economy", "technology", "player"):
            c = canon.get(key)
            if c and c.get("short"):
                tag = "" if c.get("provenance") == "Defined by the creator" else f" [{c['provenance']}]"
                lines.append(f"- {c.get('title', key)}: {c['short']}{tag}")
        for o in self.config.get("ominous") or []:
            lines.append(f"- Left unexplained on purpose: {o}")
        return "WORLD CANON (how this world works; follow it):\n" + "\n".join(lines) if lines else ""

    # ---- the log (the only documents written during play) ----------------
    def index_log(self, world, session: str):
        """Copy timeline lines not yet indexed into the log collection, with
        one boolean metadata key per witness (w_C2: True)."""
        col = self.log_collection(session)
        # An empty store with lines already marked indexed: a session saved
        # before the move from Chroma (.chroma) to .vectors -- index them all.
        reindex = col.count() == 0
        new = [e for e in world.graph.nodes("Event")
               if "text" in world.graph.node(e) and (reindex or not world.graph.node(e).get("indexed"))]
        if not new:
            return 0
        docs, metas = [], []
        for e in new:
            n = world.graph.node(e)
            docs.append(f"[{n['clock']} | {n['place']}] {n['text']}")
            witnesses = world.graph.sources(e, "KNOWS")
            metas.append({"event": e, **{f"w_{w}": True for w in witnesses}})
        col.upsert(ids=new, documents=docs, metadatas=metas, embeddings=embed(docs))
        for e in new:
            world.graph.node(e)["indexed"] = True
        return len(new)

    # ---- retrieval ----------------------------------------------------------
    def scope_for(self, world, npc) -> set:
        """Wiki pages an NPC may draw on: its own page, the pages it links
        to, and the page of the place it is at."""
        pages = set()
        slug = world.graph.node(npc.id).get("wiki", "") if npc and npc.id else ""
        if slug in self.pages:
            pages |= {slug, *self.pages[slug].links}
        pid = world.place_id(npc.location, create=False) if npc else ""
        if pid and world.graph.node(pid).get("wiki"):
            pages.add(world.graph.node(pid)["wiki"])
        return pages

    def secrets_for(self, world, npc) -> set:
        """Pages whose Secrets section this NPC knows: its own page and every
        page that lists it in secret_known_by."""
        slug = world.graph.node(npc.id).get("wiki", "") if npc and npc.id else ""
        return {p.slug for p in self.pages.values() if slug and (p.slug == slug or slug in p.secret_known_by)}

    def background(self, world, query: str, npc=None, session: str = "",
                   max_chars: int = BACKGROUND_CHARS, skip_recent: int = 10,
                   secrets: bool = True) -> str:
        """Plain-text background for one agent. npc=None -> the DM's view
        (everything); an NPC -> only its scope and the log lines it saw.
        secrets=False leaves out every Secrets section (the Referee: lore
        eval, seeing "the password is red heron" it flagged "I ask Grimbold
        what the password is" as an invented claim 3/3)."""
        col = self.wiki_collection()
        scope = self.scope_for(world, npc) if npc is not None else None
        if scope is not None and not scope:
            return ""
        where = None if secrets else {"secret": False}
        if scope:
            secret_ok = sorted(self.secrets_for(world, npc))
            open_part = {"$and": [{"page": {"$in": sorted(scope)}}, {"secret": False}]}
            where = {"$or": [open_part, {"page": {"$in": secret_ok}}]} if secret_ok else open_part
        qv = embed([query])
        hits = col.query(query_embeddings=qv, n_results=min(6, col.count()), where=where)
        found = list(zip(hits["ids"][0], hits["documents"][0], hits["distances"][0],
                         [m["page"] for m in hits["metadatas"][0]]))
        # The hyperlink relationships: the lead sections of the pages the two
        # best-matching pages link to are candidates too, ranked by the same
        # similarity, so "who runs the mill" can reach the Duskborn page.
        linked = []
        for page in list(dict.fromkeys(p for *_, p in found))[:2]:
            for target in self.pages[page].links:
                if scope is None or target in scope:
                    linked.append(f"{target}#0")
        linked = [i for i in dict.fromkeys(linked) if i not in {f[0] for f in found}]
        if linked:
            got = col.get(ids=linked, include=["documents", "embeddings", "metadatas"])
            import numpy as np
            q = np.array(qv[0])
            for i, doc, vec, meta in zip(got["ids"], got["documents"], got["embeddings"], got["metadatas"]):
                if meta.get("secret") and (not secrets or (
                        scope is not None and meta["page"] not in self.secrets_for(world, npc))):
                    continue
                v = np.array(vec)
                dist = 1 - float(q @ v / (np.linalg.norm(q) * np.linalg.norm(v) + 1e-9))
                found.append((i, doc, dist + 0.05, meta["page"]))  # small handicap: one hop away
        found.sort(key=lambda f: f[2])
        out, used = [], 0
        for _, doc, dist, _ in found:
            if dist > _limits().page or used + len(doc) > max_chars:
                continue
            out.append(f"- {doc}")
            used += len(doc)
        text = "\n".join(out)
        log = self.log_lines(world, query, npc=npc, session=session, skip_recent=skip_recent)
        if log:
            text += ("\n" if text else "") + "Earlier in this session:\n" + "\n".join(f"- {x}" for x in log)
        return text

    def log_lines(self, world, query: str, npc=None, session: str = "", skip_recent: int = 10,
                  max_chars: int = LOG_CHARS) -> list:
        """Past log lines relevant to the query, older than the timeline
        window the agent already sees; an NPC only gets lines it witnessed."""
        if not session:
            return []
        col = self.log_collection(session)
        if col.count() == 0:
            return []
        events = [e for e in world.graph.nodes("Event") if "text" in world.graph.node(e)]
        recent = set(events[-skip_recent:]) if skip_recent else set()
        where = {f"w_{npc.id}": True} if npc is not None else None
        # Ranked here from the stored embeddings, not with Chroma's vector
        # index: the log grows by a few lines per turn, each turn is often a
        # new process, and querying a small, freshly written collection failed
        # with "Error creating hnsw segment reader: Nothing found on disk"
        # (Lanternfall playthrough). get() reads from the database; the log is
        # small enough to rank in numpy.
        try:
            got = col.get(where=where, include=["documents", "metadatas", "embeddings"])
        except Exception:
            return []
        if not got["ids"]:
            return []
        import numpy as np
        q = np.array(embed([query])[0])
        vecs = np.array(got["embeddings"], dtype=float)
        dists = 1 - vecs @ q / (np.linalg.norm(vecs, axis=1) * np.linalg.norm(q) + 1e-9)
        out, used = [], 0
        for i in np.argsort(dists)[:5]:
            doc, meta, dist = got["documents"][i], got["metadatas"][i], float(dists[i])
            if meta.get("event") in recent or dist > _limits().log_line or used + len(doc) > max_chars:
                continue
            out.append(doc)
            used += len(doc)
        return out


@lru_cache(maxsize=4)
def load(name: str, session: str = "") -> Campaign:
    """A world, or one play session of it (its own wiki copy)."""
    return Campaign(name, session=session)


# ---- worlds and play sessions -------------------------------------------------
# <data>/session-<world id>/       the world as the Creator left it
#     campaign.json, entities.json, initial_state.json, wiki/, .chroma/
#     plays/<play id>/             one play-through of it
#         wiki/                    a copy of the world's wiki, made when it began
#         state.json               the saved game (world graph, clock, history)
#         transcript.log           what the player typed and what the DM said
#         .chroma/                 its wiki index and its event log
SESSIONS_DIR = "plays"
LAST_SESSION = DATA_DIR / ".last_session"


def worlds() -> list:
    """World ids: the worlds in the data folder, plus the samples not used yet."""
    made = {d.name[len(WORLD_PREFIX):] for d in DATA_DIR.glob(WORLD_PREFIX + "*")
            if d.is_dir() and ((d / "campaign.json").exists() or (d / "wiki").is_dir())} if DATA_DIR.is_dir() else set()
    samples = {d.name for d in SAMPLES_DIR.iterdir()
               if d.is_dir() and not d.name.startswith((".", "_")) and (d / "wiki").is_dir()}
    return sorted(made | samples)


def sessions(world_id: str) -> list:
    d = world_dir(world_id) / SESSIONS_DIR
    return sorted(f"{world_id}/{s.name}" for s in d.iterdir() if (s / "state.json").exists()) if d.is_dir() else []


def session_path(session_ref: str) -> Path:
    """"<world id>/<session id>" -> the session's state.json."""
    world_id, _, sid = session_ref.partition("/")
    return world_dir(world_id) / SESSIONS_DIR / sid / "state.json"


def start_session(world_id: str, lang: str = ""):
    """A new play session in a world: copies the world's wiki into the
    session's own folder and starts from the Creator's initial state
    (initial_state.json, else a fresh seed from the wiki). lang: play it in this
    language, from the world's translation (wiki_translate.py), which must be
    there: the session's whole world is then in that language. Returns
    (world_state, "<world id>/<session id>")."""
    import time as _time
    from world_state import WorldState
    camp = Campaign(world_id)
    sid = "s" + _time.strftime("%Y%m%d-%H%M%S")
    sdir = camp.dir / SESSIONS_DIR / sid
    while sdir.exists():  # two sessions in the same second
        sid += "x"
        sdir = camp.dir / SESSIONS_DIR / sid
    # (a world written in this language needs no translation: it starts as it is)
    there = camp.dir / "lang" / lang if lang and camp.config.get("lang") != lang else None
    if there and (there / "wiki").is_dir():
        shutil.copytree(there / "wiki", sdir / "wiki")
        if (there / "campaign.json").exists():
            shutil.copy(there / "campaign.json", sdir / "campaign.json")
        world = Campaign(world_id, session=sid).seed_world()
    else:
        shutil.copytree(camp.wiki_dir, sdir / "wiki", ignore=shutil.ignore_patterns(".chroma"))
        initial = camp.dir / "initial_state.json"
        world = WorldState.load(initial) if initial.exists() else camp.seed_world()
    world.campaign, world.session, world.lang = world_id, sid, lang
    ref = f"{world_id}/{sid}"
    world.save(sdir / "state.json")
    LAST_SESSION.parent.mkdir(parents=True, exist_ok=True)
    LAST_SESSION.write_text(ref, encoding="utf-8")
    return world, ref


_model = None


def _limits():
    import embeddings
    return embeddings.limits()


def embed_model() -> str:
    """The embedding model's name, kept with each index so one made by another
    model is rebuilt instead of silently matching nothing."""
    import embeddings
    return embeddings.tag()


def embed(texts: list) -> list:
    global _model
    if _model is None:
        try:
            import agents  # share the model the fast path already loaded
            _model = agents._get_embed_model()
        except Exception:
            import embeddings
            _model = type("_M", (), {"encode": staticmethod(lambda t, **_: embeddings.encode(t))})
    return [list(map(float, v)) for v in _model.encode(texts, normalize_embeddings=True)]
