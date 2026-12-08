"""Print, as JSON, every installed package of the Python that runs this:
name, version, licence (expression, field or classifiers) and the text of its
licence files. Run by make_notices.py with each part's own Python."""
import json
import sys
from importlib import metadata

out = []
for d in metadata.distributions():
    m = d.metadata
    name = m.get("Name") or ""
    if not name:
        continue
    lic = m.get("License-Expression") or ""
    field = (m.get("License") or "").strip()
    if not lic and field and len(field) < 120 and "\n" not in field:
        lic = field
    classifiers = [c.split(" :: ")[-1] for c in (m.get_all("Classifier") or []) if c.startswith("License ::")]
    texts = {}
    for f in d.files or []:
        base = f.name.upper()
        if base.startswith(("LICENSE", "LICENCE", "COPYING", "NOTICE", "COPYRIGHT", "AUTHORS")) or \
                "/LICENSES/" in str(f).upper().replace("\\", "/"):
            try:
                t = f.read_text(encoding="utf-8")
            except Exception:  # noqa: BLE001 -- binary or missing
                continue
            if t and len(t) < 200_000:
                texts[f.name if f.name not in texts else str(f).replace("\\", "/").split("/")[-2] + "/" + f.name] = t
    if not texts and field and (len(field) >= 120 or "\n" in field):
        texts["License (from the package metadata)"] = field
    out.append({"name": name, "version": d.version, "licence": lic, "classifiers": classifiers,
                "home": m.get("Home-page") or next((u.split(",", 1)[-1].strip() for u in (m.get_all("Project-URL") or [])
                                                    if u.lower().startswith(("source", "homepage", "repository"))), ""),
                "texts": texts})
json.dump(out, sys.stdout)
