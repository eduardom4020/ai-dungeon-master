"""Generates wiki-creator.png: the Day 5 picture. A Creator's wiki goes
through session development (Creator mode) and comes out as a playable
world. Real content from the "Ledger of Fog" test (a MediaWiki export of a
present-day Valparaíso where foggy stairways lead elsewhere) and the
Lanternfall contradiction. Same hand-drawn style as make_world_graph_image.py."""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

random.seed(5)
np.random.seed(5)

W, H = 1920, 1500
INK = (43, 30, 20)
INK_SOFT = (78, 58, 40)
SEAL_RED = (110, 28, 22)
SEAL_BLUE = (38, 58, 92)
SEAL_GREEN = (52, 78, 44)
WASH = (208, 184, 136)
WASH_DARK = (203, 178, 128)
WASH_LIGHT = (222, 200, 152)
PAPER = (214, 190, 143)

FONT_DIR = "C:/Windows/Fonts/"
f_title = ImageFont.truetype(FONT_DIR + "OLDENGL.TTF", 70)
f_subtitle = ImageFont.truetype(FONT_DIR + "BOOKOSI.TTF", 24)
f_col = ImageFont.truetype(FONT_DIR + "BOOKOSB.TTF", 24)
f_step = ImageFont.truetype(FONT_DIR + "OLDENGL.TTF", 44)
f_name = ImageFont.truetype(FONT_DIR + "BOOKOSB.TTF", 19)
f_val = ImageFont.truetype(FONT_DIR + "BOOKOSI.TTF", 16)
f_small = ImageFont.truetype(FONT_DIR + "BOOKOSI.TTF", 15)
f_seal = ImageFont.truetype(FONT_DIR + "BOOKOSB.TTF", 11)
f_mono = ImageFont.truetype(FONT_DIR + "BOOKOS.TTF", 15)
f_footer = ImageFont.truetype(FONT_DIR + "BOOKOSB.TTF", 22)


def make_parchment(w, h):
    img = np.ones((h, w, 3), dtype=np.float32) * np.array(PAPER, dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(16):
        cx, cy = random.uniform(0, w), random.uniform(0, h)
        rx, ry = random.uniform(w * 0.15, w * 0.4), random.uniform(h * 0.15, h * 0.4)
        d2 = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
        img -= (np.clip(1 - d2, 0, 1) ** 2 * random.uniform(8, 22))[:, :, None]
    img += np.random.normal(0, 6, (h, w, 1))
    dist = np.sqrt((xx / w - 0.5) ** 2 + (yy / h - 0.5) ** 2)
    img -= np.clip((dist - 0.32) * 90, 0, 65)[:, :, None]
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")
    return out.filter(ImageFilter.GaussianBlur(0.6))


img = make_parchment(W, H)
ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
od = ImageDraw.Draw(ov)
for _ in range(300):
    x, y, r = random.uniform(0, W), random.uniform(0, H), random.uniform(0.5, 2.2)
    od.ellipse([x - r, y - r, x + r, y + r], fill=(90, 65, 40, random.randint(10, 35)))
img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
d = ImageDraw.Draw(img)


def jitter_points(box, step=14, amp=2.4):
    x0, y0, x1, y1 = box
    pts = []
    nt, ns = max(2, int((x1 - x0) / step)), max(2, int((y1 - y0) / step))
    for i in range(nt + 1):
        pts.append((x0 + (x1 - x0) * i / nt + random.uniform(-amp, amp), y0 + random.uniform(-amp, amp)))
    for i in range(ns + 1):
        pts.append((x1 + random.uniform(-amp, amp), y0 + (y1 - y0) * i / ns + random.uniform(-amp, amp)))
    for i in range(nt + 1):
        pts.append((x1 - (x1 - x0) * i / nt + random.uniform(-amp, amp), y1 + random.uniform(-amp, amp)))
    for i in range(ns + 1):
        pts.append((x0 + random.uniform(-amp, amp), y1 - (y1 - y0) * i / ns + random.uniform(-amp, amp)))
    pts.append(pts[0])
    return pts


def ink_rect(box, width=3, wash=None, inner=True):
    if wash:
        d.rectangle(box, fill=wash)
    d.line(jitter_points(box, 16, 2.2), fill=INK, width=width, joint="curve")
    if inner:
        d.line(jitter_points((box[0] + 5, box[1] + 5, box[2] - 5, box[3] - 5), 20, 1.6), fill=INK, width=1)


def center_text(text, font, cx, y, fill=INK):
    d.text((cx - d.textlength(text, font=font) / 2, y), text, font=font, fill=fill)


def wobble(p0, p1, segs=10, amp=2.5, width=3, fill=INK, arrow=True, dash=False):
    (x0, y0), (x1, y1) = p0, p1
    pts = [(x0 + (x1 - x0) * i / segs + (random.uniform(-amp, amp) if 0 < i < segs else 0),
            y0 + (y1 - y0) * i / segs + (random.uniform(-amp, amp) if 0 < i < segs else 0))
           for i in range(segs + 1)]
    if dash:
        for i in range(0, len(pts) - 1, 2):
            d.line([pts[i], pts[i + 1]], fill=fill, width=width)
    else:
        d.line(pts, fill=fill, width=width, joint="curve")
    if arrow:
        ang = math.atan2(y1 - pts[-2][1], x1 - pts[-2][0])
        for side in (0.5, -0.5):
            a2 = ang + math.pi + side
            d.line([(x1, y1), (x1 + 14 * math.cos(a2), y1 + 14 * math.sin(a2))], fill=fill, width=width)


def page(box, title, lines, wash=WASH_LIGHT):
    """A wiki page: a sheet with a folded corner."""
    x0, y0, x1, y1 = box
    fold = 22
    d.polygon([(x0, y0), (x1 - fold, y0), (x1, y0 + fold), (x1, y1), (x0, y1)], fill=wash)
    pts = jitter_points(box, 16, 1.8)
    d.line(pts, fill=INK, width=2, joint="curve")
    d.polygon([(x1 - fold, y0), (x1, y0 + fold), (x1 - fold, y0 + fold)], fill=WASH_DARK, outline=INK)
    d.text((x0 + 14, y0 + 10), title, font=f_name, fill=SEAL_RED)
    for i, line in enumerate(lines):
        d.text((x0 + 14, y0 + 38 + i * 21), line, font=f_small, fill=INK_SOFT)


def seal(cx, cy, label, color, r=38):
    """A wax seal stamped with where an answer came from."""
    pts = []
    for i in range(25):
        a = 2 * math.pi * i / 24
        rr = r + (5 if i % 2 else 0) + random.uniform(-1.5, 1.5)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=color)
    d.ellipse([cx - r + 7, cy - r + 7, cx + r - 7, cy + r - 7], outline=(225, 205, 170), width=2)
    words = label.split("\n")
    for i, w in enumerate(words):
        center_text(w, f_seal, cx, cy - 8 * len(words) + 16 * i + 1, (240, 226, 196))


def column_head(cx, y, num, text):
    center_text(num, f_step, cx, y - 8, SEAL_RED)
    center_text(text, f_col, cx, y + 44)


def lock(cx, cy, s=1.0, color=SEAL_RED):
    d.arc([cx - 11 * s, cy - 22 * s, cx + 11 * s, cy + 2 * s], 180, 360, fill=color, width=int(4 * s))
    d.rectangle([cx - 16 * s, cy - 6 * s, cx + 16 * s, cy + 18 * s], fill=color)
    d.ellipse([cx - 3 * s, cy + 1 * s, cx + 3 * s, cy + 7 * s], fill=WASH_LIGHT)


# ---------- title ----------
ink_rect((250, 28, W - 250, 146), wash=WASH_DARK)
d.line([(270, 38), (230, 53)], fill=INK, width=3)
d.line([(W - 270, 38), (W - 230, 53)], fill=INK, width=3)
center_text("A World from a Wiki", f_title, W / 2, 34)
center_text("A Creator brings a wiki. The DM works out what every story needs, says where each answer "
            "came from, and asks before saving.", f_subtitle, W / 2, 166, INK_SOFT)

# ============ 1. THE CREATOR'S WIKI ============
A0, A1 = 50, 560
acx = (A0 + A1) / 2
column_head(acx, 222, "1", "THE CREATOR'S WIKI")
ink_rect((A0, 310, A1, 1310), wash=WASH_DARK)

page((80, 340, 400, 470), "Interstitial", ["On foggy nights a stairway has", "one flight too many. It leads", "to [[Cerro Alegre]], or another year."])
page((210, 500, 530, 630), "Ofelia Baeza", ["Cartographer, keeper of the", "[[Libro de Niebla]]. Missing", "since the Long Fog."])
page((80, 660, 400, 790), "Tomás Ilabaca", ["Retired operator of the", "[[Ascensor Polanco]]; spends", "foggy nights in its machine room."])
page((210, 820, 530, 930), "Ascensor Polanco", ["A 1916 lift in a tunnel.", "The Society meets here."])
# links between pages
wobble((300, 470), (330, 500), segs=4, fill=INK_SOFT, width=2)
wobble((330, 630), (300, 660), segs=4, fill=INK_SOFT, width=2)
wobble((300, 790), (330, 820), segs=4, fill=INK_SOFT, width=2)
d.text((420, 478), "links", font=f_small, fill=INK_SOFT)

center_text("ANY FORMAT", f_name, acx, 960, SEAL_RED)
for i, line in enumerate(["Markdown pages · [[wiki links]] · subfolders",
                          "MediaWiki / Fandom XML export",
                          "(infoboxes, categories, redirects)",
                          "no headers needed"]):
    center_text(line, f_val, acx, 992 + i * 24, INK_SOFT)
ink_rect((90, 1120, 520, 1285), width=2, wash=(214, 192, 146))
center_text("No wiki?", f_name, acx, 1134, SEAL_RED)
for i, line in enumerate(["4 questions: tone, period,", "real or fictional, anything else.",
                          "The DM writes a small wiki",
                          "in about 2 minutes."]):
    center_text(line, f_val, acx, 1164 + i * 26, INK_SOFT)

# arrow 1 -> 2
wobble((A1 + 8, 760), (612, 760), segs=4, width=4)

# ============ 2. CREATOR MODE ============
B0, B1 = 620, 1300
bcx = (B0 + B1) / 2
column_head(bcx, 222, "2", "CREATOR MODE: SESSION DEVELOPMENT")
ink_rect((B0, 310, B1, 1310), wash=WASH_DARK)
center_text("What every story needs, and where each answer came from",
            f_val, bcx, 330, INK_SOFT)

ROWS = [
    ("The story", "present-day urban mystery: fog, stairways", "THE\nCREATOR", SEAL_RED),
    ("Premise", "the ledger-keeper vanished in the Long Fog", "THE\nCREATOR", SEAL_RED),
    ("Calendar", "Gregorian: 1st of June 2023, evening", "REAL\nWORLD", SEAL_BLUE),
    ("Money", "Chilean peso: a meal 3,000-6,000 CLP", "REAL\nWORLD", SEAL_BLUE),
    ("The extraordinary", "interstitials; the Smoothing makes people forget", "THE\nCREATOR", SEAL_RED),
    ("A gap", "conflicts between factions: a short page", "BY THE\nDM", SEAL_GREEN),
]
ry = 368
for name, answer, tag, color in ROWS:
    ink_rect((B0 + 24, ry, B1 - 24, ry + 82), width=2, wash=(214, 192, 146), inner=False)
    d.text((B0 + 44, ry + 14), name, font=f_name, fill=INK)
    d.text((B0 + 44, ry + 44), answer, font=f_val, fill=INK_SOFT)
    seal(B1 - 78, ry + 41, tag, color)
    ry += 96

# contradiction check
ink_rect((B0 + 24, ry + 8, B1 - 24, ry + 150), width=2, wash=WASH_LIGHT)
center_text("Contradiction check", f_name, bcx, ry + 20, SEAL_RED)
center_text("\"years counted from King Aldric's reign\"", f_val, bcx - 135, ry + 54, INK_SOFT)
center_text("vs", f_name, bcx + 45, ry + 52)
center_text("\"an elected republic\"", f_val, bcx + 170, ry + 54, INK_SOFT)
center_text("both statements quoted and checked in code; 2 of 3 votes; the DM proposes a fix",
            f_small, bcx, ry + 86, INK_SOFT)
center_text("(Lanternfall test wiki)", f_small, bcx, ry + 110, INK_SOFT)
ry += 168

# the Creator's review
ink_rect((B0 + 24, ry, B1 - 24, ry + 92), width=2, wash=(214, 192, 146))
center_text("The Creator reviews every answer", f_name, bcx, ry + 14, SEAL_RED)
center_text("keep it  ·  type your own  ·  use the DM's fix  ·  leave it unexplained",
            f_val, bcx, ry + 50, INK_SOFT)

# seal legend under column 2
ly = 1334
for x, tag, color, text in [(420, "C", SEAL_RED, "Defined by the creator"),
                            (780, "R", SEAL_BLUE, "Not defined by the developer, using real world concepts"),
                            (1330, "DM", SEAL_GREEN, "Generated by DM")]:
    seal(x, ly + 18, tag, color, r=15)
    d.text((x + 28, ly + 8), text, font=f_val, fill=INK)

# arrow 2 -> 3
wobble((B1 + 8, 760), (1352, 760), segs=4, width=4)

# ============ 3. THE PLAYABLE WORLD ============
C0, C1 = 1360, 1870
ccx = (C0 + C1) / 2
column_head(ccx, 222, "3", "THE PLAYABLE WORLD")
ink_rect((C0, 310, C1, 1310), wash=WASH_DARK)

# world id tag
ink_rect((C0 + 60, 340, C1 - 60, 410), width=2, wash=WASH_LIGHT)
center_text("WORLD ID: ledger-of-fog-765b", f_name, ccx, 352, SEAL_RED)
center_text("play it: dm play --world ledger-of-fog-765b", f_small, ccx, 380, INK_SOFT)

# the wiki as ground truth
ink_rect((C0 + 24, 440, C1 - 24, 700), width=2, wash=(214, 192, 146))
center_text("The wiki is ground truth", f_name, ccx, 454, SEAL_RED)
for i, line in enumerate(["every section embedded in Chroma;",
                          "each turn retrieves what's relevant,",
                          "and the canon sits in every prompt."]):
    center_text(line, f_val, ccx, 486 + i * 24, INK_SOFT)
# NPC scope
d.text((C0 + 50, 572), "NPCs search only their own pages:", font=f_val, fill=INK)
d.text((C0 + 50, 598), "Tomás knows the lift, the Society, Ofelia.", font=f_small, fill=INK_SOFT)
lock(C0 + 66, 652, 0.8)
d.text((C0 + 96, 636), "## Secrets: only for the DM and", font=f_small, fill=INK)
d.text((C0 + 96, 658), "the characters who know them", font=f_small, fill=INK)

# the opening
ink_rect((C0 + 24, 730, C1 - 24, 960), width=2, wash=WASH_LIGHT)
center_text("The DM opens the session", f_name, ccx, 744, SEAL_RED)
for i, line in enumerate(["\"Valparaíso hums with the slow, wet rhythm",
                          " of coastal fog... The stairways here are",
                          " just stairways, most days...\"",
                          "",
                          "Who are you? What brings you",
                          "to this stairway?"]):
    d.text((C0 + 54, 778 + i * 24), line, font=f_mono if i < 3 else f_val, fill=INK if i < 3 else SEAL_RED)

# sessions
ink_rect((C0 + 24, 990, C1 - 24, 1180), width=2, wash=(214, 192, 146))
center_text("Every session: its own copy", f_name, ccx, 1004, SEAL_RED)
for k in range(3):
    x = C0 + 48 + k * 26
    page((x, 1050 - k * 6, x + 60, 1124 - k * 6), "", [], wash=WASH_LIGHT)
for i, line in enumerate(["of the wiki, its own vector DB,",
                          "save file and transcript. The",
                          "world stays as the Creator",
                          "left it."]):
    d.text((C0 + 170, 1040 + i * 26), line, font=f_val, fill=INK_SOFT)

center_text("Tested end to end: 13 pages read", f_val, ccx, 1210, INK)
center_text("from a MediaWiki export; 50 turns played", f_val, ccx, 1236, INK)
center_text("on each test world", f_val, ccx, 1262, INK)

# ---------- footer ----------
ink_rect((250, 1392, W - 250, 1472), wash=WASH_DARK)
center_text("Chroma + sentence-transformers · local Ollama in Docker · no paid APIs",
            f_footer, W / 2, 1418)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wiki-creator.png")
img.save(out)
print("saved", out)
