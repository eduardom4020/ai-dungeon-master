"""The DM's stylist (speaker_style.stylist) on characters a DM could create
mid-session: does it give a look of their own only to those who matter,
put members of an existing group in it, and design something readable?
Needs the game's model running (llama-server on :8080).

    python poc/evals/probe_stylist.py
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8")

import speaker_style as sp  # noqa: E402
import theme_schema as ts  # noqa: E402

THEME = ts.full({"base": "contemporary"})
GROUPS = {"the city watch": {"label": "The city watch", "match": "guard|watch|police|officer",
                             "colors": {"bg": "#1d2a44", "border": "#7fb2ff", "text": "#e6efff"}}}
CASES = [  # (name, persona, expected decision, or a tuple of acceptable ones)
    ("Lady Morwen", "An ancient vampire who rules the port's night court, wants the ledger and is "
                    "willing to kill for it. She will hunt Kael for the rest of the story.", "own"),
    ("Inspector Vale", "A relentless detective who has hunted Kael for years and knows about the "
                       "stairs; the story's main antagonist.", "own"),
    ("La Vieja Quintrala", "A blind seer who speaks for the drowned dead of the bay; she guides Kael "
                           "through the visions and will return when the fog rises.", "own"),
    ("Officer Duarte", "A young officer of the city watch patrolling the port, nervous and by the book.", "group"),
    ("Sergeant Ibarra", "Leads the night patrol at the harbour; Kael's old friend from the academy, "
                        "she keeps the peace in the port.", ("group", "own")),  # both fair: watch AND matters
    ("Candle seller", "A bored shopkeeper selling candles on the corner, met in passing.", "none"),
    ("Street sweeper", "A street sweeper who nods at Kael as he passes and goes back to work.", "none"),
]

failures = 0
for name, persona, want in CASES:
    t0 = time.time()
    r = sp.stylist(name, persona, THEME, GROUPS, sp.ask_json_local)
    got = r["decision"]
    ok = got in want if isinstance(want, tuple) else got == want
    failures += not ok
    extra = ""
    if got == "own":
        clean, w = ts.validate({"speakers": {name: r["style"]}})
        st = clean.get("speakers", {}).get(name, {})
        c = st.get("colors", {})
        readable = bool(c) and ts.contrast(c["text"], c["bg"]) >= 4.5
        failures += not readable
        extra = f" | {st.get('label')!r} {c.get('bg')}/{c.get('text')} contrast {ts.contrast(c['text'], c['bg']):.1f}" \
                f" {st.get('note', '')[:60]!r}" if c else " | NO COLOURS"
    elif got == "group":
        extra = f" | {r['group']}"
    print(f"{'ok ' if ok else 'BAD'} {name:20} -> {got:5} (want {want}) {time.time() - t0:4.1f}s  {r['reason'][:70]!r}{extra}")
print(f"\n{'ALL OK' if not failures else f'{failures} FAILURE(S)'}")
