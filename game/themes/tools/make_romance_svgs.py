"""Draws the romance theme's artwork (game/themes/romance/*.svg).

The SVGs are ordinary drawings: open them in Inkscape or a browser. They're
generated here only because the deckled paper edge must repeat exactly for
"edges": "tile" (see ../README.md, "SVG artwork"): its waves have a period
that divides the middle of the 9-slice, so tiles meet without a seam.
A hand-drawn SVG works just as well; it needs no script.

    python game/themes/tools/make_romance_svgs.py
"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "romance"

# The drawing's own colours. The theme maps them to its colours with "recolor",
# so the same paper serves every bubble kind (narration, npc, player...).
PAPER, RIM, GOLD = "#f6ecdf", "#d9c4a3", "#b08d57"
WAX, WAX_DARK, WAX_LIGHT = "#9b1b30", "#6e1022", "#c9455c"


def paper() -> str:
    """96x96, 9-slice 24: corners 0-24 and 72-96 keep their size, the middle
    48 px repeats. The deckle's period (16) divides 48 and starts at 24."""
    size, slice_, period, amp, edge = 96, 24, 16, 1.4, 5.0

    def wave(t):  # 0..1 around the period, starting at the slice line
        return amp * math.sin(2 * math.pi * t)

    pts = []
    for x in range(int(edge), size - int(edge) + 1, 2):                 # top, left to right
        pts.append((x, edge + wave((x - slice_) / period)))
    for y in range(int(edge), size - int(edge) + 1, 2):                 # right, top to bottom
        pts.append((size - edge - wave((y - slice_) / period), y))
    for x in range(size - int(edge), int(edge) - 1, -2):                # bottom, right to left
        pts.append((x, size - edge - wave((x - slice_) / period)))
    for y in range(size - int(edge), int(edge) - 1, -2):                # left, bottom to top
        pts.append((edge + wave((y - slice_) / period), y))
    d = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + " Z"

    def curl(cx, cy, sx, sy):  # a small flourish in one corner, mirrored by sx, sy
        p = lambda x, y: f"{cx + sx * x:.1f},{cy + sy * y:.1f}"
        return (f'<path d="M{p(0, 8)} C{p(0, 2)} {p(2, 0)} {p(8, 0)} M{p(3, 3)} C{p(5, 1)} {p(8, 2)} {p(7, 5)} '
                f'C{p(6, 7)} {p(3, 6)} {p(4, 4)}" fill="none" stroke="{GOLD}" stroke-width="1" '
                f'stroke-linecap="round"/>')

    corners = "".join([curl(16, 16, 1, 1), curl(80, 16, -1, 1), curl(80, 80, -1, -1), curl(16, 80, 1, -1)])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">
  <!-- letter paper with a deckled edge and a gold double rule; 9-slice 24, edges "tile" -->
  <path d="{d}" fill="{PAPER}" stroke="{RIM}" stroke-width="1"/>
  <rect x="11" y="11" width="74" height="74" fill="none" stroke="{GOLD}" stroke-width="1.3"/>
  <rect x="14" y="14" width="68" height="68" fill="none" stroke="{GOLD}" stroke-width="0.6"/>
  {corners}
</svg>
"""


def seal() -> str:
    """48x48 wax seal with a heart, placed on letters."""
    c, r = 24, 19
    pts = []
    for i in range(36):  # a blob: the wax spread unevenly
        a = 2 * math.pi * i / 36
        rr = r + 1.6 * math.sin(5 * a) + 0.9 * math.sin(11 * a + 1)
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    blob = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + " Z"
    heart = "M24,31 C17,26 15,22 17.5,19 C19.5,16.8 22.5,17.5 24,20 C25.5,17.5 28.5,16.8 30.5,19 C33,22 31,26 24,31 Z"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">
  <!-- a wax seal; placed with "place": "bottom_right" -->
  <path d="{blob}" fill="{WAX}"/>
  <circle cx="24" cy="24" r="13" fill="none" stroke="{WAX_DARK}" stroke-width="2"/>
  <path d="{heart}" fill="{WAX_DARK}" transform="translate(0.8,0.8)"/>
  <path d="{heart}" fill="{WAX}" stroke="{WAX_LIGHT}" stroke-width="0.8"/>
  <path d="M12,16 A14,14 0 0 1 22,9.5" fill="none" stroke="{WAX_LIGHT}" stroke-width="1.6" stroke-linecap="round" opacity="0.8"/>
</svg>
"""


def damask() -> str:
    """120x120 wallpaper tile: a lily motif in the middle and quarters of it
    in the corners, so tiles join into a lattice."""
    def lily(cx, cy):
        return (f'<g transform="translate({cx},{cy})">'
                '<path d="M0,-26 C8,-14 8,-6 0,0 C-8,-6 -8,-14 0,-26 Z"/>'
                '<path d="M0,0 C10,-4 18,-2 22,6 C14,4 8,6 0,0 Z"/>'
                '<path d="M0,0 C-10,-4 -18,-2 -22,6 C-14,4 -8,6 0,0 Z"/>'
                '<path d="M0,2 C4,10 4,18 0,26 C-4,18 -4,10 0,2 Z"/>'
                '<circle cx="0" cy="-32" r="2.4"/><circle cx="27" cy="9" r="1.8"/><circle cx="-27" cy="9" r="1.8"/>'
                '</g>')
    motifs = "".join(lily(x, y) for x, y in [(60, 60), (0, 0), (120, 0), (0, 120), (120, 120)])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" viewBox="0 0 120 120">
  <!-- damask wallpaper tile; tiled behind the chat, faint ("alpha") -->
  <g fill="{GOLD}">{motifs}</g>
  <path d="M60,0 L120,60 L60,120 L0,60 Z" fill="none" stroke="{GOLD}" stroke-width="0.8"/>
</svg>
"""


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, svg in {"paper": paper(), "seal": seal(), "damask": damask()}.items():
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
        # Godot keeps the SVG as a plain file (the painter reads its text to
        # recolour it), and exports it as is.
        (OUT / f"{name}.svg.import").write_text('[remap]\n\nimporter="keep"\n', encoding="utf-8")
        print("wrote", OUT / f"{name}.svg")
