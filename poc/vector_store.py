"""A small on-disk vector store with the part of Chroma's API campaign.py
uses (milestone 1 foundation: Chroma made the frozen game service big and
its HNSW index broke on small, freshly written collections; see
campaign.log_lines). The collections here are small -- a wiki is hundreds of
chunks, a session log a few lines per turn -- so an exact numpy search is
both simpler and as fast.

    client = VectorClient(path)
    col = client.get_or_create_collection("wiki", metadata={...})
    col.add(ids=[...], documents=[...], metadatas=[...], embeddings=[...])
    col.query(query_embeddings=[q], n_results=6, where={"secret": False})
    col.get(ids=[...] or where=..., include=["documents", "embeddings", "metadatas"])

where filters: {"key": value}, {"key": {"$eq"|"$ne"|"$in"|"$nin": ...}},
{"$and": [...]}, {"$or": [...]}. Distances are cosine distances (1 - cos).
Each collection is a folder: items.json (ids, documents, metadatas) +
vectors.npy, rewritten on every change.
"""
import json
import re
import shutil
from pathlib import Path

import numpy as np


def _match(meta: dict, where) -> bool:
    if not where:
        return True
    for key, cond in where.items():
        if key == "$and":
            if not all(_match(meta, w) for w in cond):
                return False
        elif key == "$or":
            if not any(_match(meta, w) for w in cond):
                return False
        elif isinstance(cond, dict):
            (op, val), = cond.items()
            have = meta.get(key)
            ok = {"$eq": lambda: have == val, "$ne": lambda: have != val,
                  "$in": lambda: have in val, "$nin": lambda: have not in val}[op]()
            if not ok:
                return False
        elif meta.get(key) != cond:
            return False
    return True


class Collection:
    def __init__(self, folder: Path, name: str, metadata=None):
        self.dir, self.name = folder, name
        self.metadata = dict(metadata or {})
        self.ids, self.docs, self.metas = [], [], []
        self.vecs = np.zeros((0, 0), dtype=np.float32)
        if (folder / "items.json").exists():
            data = json.loads((folder / "items.json").read_text(encoding="utf-8"))
            self.metadata = data.get("metadata", {})
            self.ids, self.docs, self.metas = data["ids"], data["documents"], data["metadatas"]
            self.vecs = np.load(folder / "vectors.npy")
        else:
            self._save()

    def _save(self):
        self.dir.mkdir(parents=True, exist_ok=True)
        np.save(self.dir / "vectors.npy", self.vecs)
        (self.dir / "items.json").write_text(json.dumps(
            {"name": self.name, "metadata": self.metadata, "ids": self.ids,
             "documents": self.docs, "metadatas": self.metas}, ensure_ascii=False), encoding="utf-8")

    def count(self) -> int:
        return len(self.ids)

    def upsert(self, ids, documents, metadatas, embeddings):
        vecs = np.asarray(embeddings, dtype=np.float32)
        index = {i: n for n, i in enumerate(self.ids)}
        new_rows = []
        for i, doc, meta, vec in zip(ids, documents, metadatas, vecs):
            if i in index:
                n = index[i]
                self.docs[n], self.metas[n] = doc, dict(meta)
                self.vecs[n] = vec
            else:
                index[i] = len(self.ids)
                self.ids.append(i)
                self.docs.append(doc)
                self.metas.append(dict(meta))
                new_rows.append(vec)
        if new_rows:
            rows = np.stack(new_rows)
            self.vecs = rows if self.vecs.size == 0 else np.concatenate([self.vecs, rows])
        self._save()

    add = upsert

    def _rows(self, where):
        return [n for n, m in enumerate(self.metas) if _match(m, where)]

    def get(self, ids=None, where=None, include=("documents", "metadatas")):
        if ids is not None:
            index = {i: n for n, i in enumerate(self.ids)}
            rows = [index[i] for i in ids if i in index]
            rows = [n for n in rows if _match(self.metas[n], where)]
        else:
            rows = self._rows(where)
        out = {"ids": [self.ids[n] for n in rows]}
        if "documents" in include:
            out["documents"] = [self.docs[n] for n in rows]
        if "metadatas" in include:
            out["metadatas"] = [self.metas[n] for n in rows]
        if "embeddings" in include:
            out["embeddings"] = [self.vecs[n].tolist() for n in rows]
        return out

    def query(self, query_embeddings, n_results=10, where=None):
        rows = self._rows(where)
        res = {"ids": [], "documents": [], "distances": [], "metadatas": []}
        for q in np.asarray(query_embeddings, dtype=np.float32):
            if rows:
                v = self.vecs[rows]
                sims = v @ q / (np.linalg.norm(v, axis=1) * np.linalg.norm(q) + 1e-9)
                order = np.argsort(-sims, kind="stable")[:n_results]
            else:
                order, sims = [], np.zeros(0)
            res["ids"].append([self.ids[rows[k]] for k in order])
            res["documents"].append([self.docs[rows[k]] for k in order])
            res["metadatas"].append([self.metas[rows[k]] for k in order])
            res["distances"].append([float(1 - sims[k]) for k in order])
        return res


class VectorClient:
    def __init__(self, path):
        self.path = Path(path)

    def _folder(self, name: str) -> Path:
        return self.path / re.sub(r"[^a-zA-Z0-9._-]", "-", name)

    def get_or_create_collection(self, name, metadata=None):
        return Collection(self._folder(name), name, metadata)

    def create_collection(self, name, metadata=None):
        self.delete_collection(name)
        return Collection(self._folder(name), name, metadata)

    def delete_collection(self, name):
        shutil.rmtree(self._folder(name), ignore_errors=True)
