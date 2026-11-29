"""Generates world-graph.png: a parchment-and-ink picture of the Day 4 world
graph, using the real state from playthrough 2 (Kael and Borin on Blackpine
Ridge, Grimbold back at the tavern, Lurik only mentioned). Nodes carry ids
and values; edges point at ids only. Same hand-drawn style as
make_architecture_diagram.py."""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

random.seed(4)
np.random.seed(4)

W, H = 1920, 1700
INK = (43, 30, 20)
INK_SOFT = (78, 58, 40)
SEAL_RED = (110, 28, 22)
WASH = (208, 184, 136)
WASH_DARK = (203, 178, 128)
PAPER = (214, 190, 143)

FONT_DIR = "C:/Windows/Fonts/"
f_title = ImageFont.truetype(FONT_DIR + "OLDENGL.TTF", 72)
f_subtitle = ImageFont.truetype(FONT_DIR + "BOOKOSI.TTF", 25)
f_id = ImageFont.truetype(FONT_DIR + "BOOKOSB.TTF", 26)
f_name = ImageFont.truetype(FONT_DIR + "BOOKOSB.TTF", 20)
f_val = ImageFont.truetype(FONT_DIR + "BOOKOSI.TTF", 16)
f_edge = ImageFont.truetype(FONT_DIR + "BOOKOSB.TTF", 17)
f_panel_title = ImageFont.truetype(FONT_DIR + "BOOKOSB.TTF", 23)
f_panel = ImageFont.truetype(FONT_DIR + "BOOKOSI.TTF", 18)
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


def ink_rect(box, width=3, wash=None):
    if wash:
        d.rectangle(box, fill=wash)
    d.line(jitter_points(box, 16, 2.2), fill=INK, width=width, joint="curve")
    d.line(jitter_points((box[0] + 5, box[1] + 5, box[2] - 5, box[3] - 5), 20, 1.6), fill=INK, width=1)


def ink_circle(cx, cy, r, wash=WASH, color=INK, width=3):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=wash)
    pts = []
    for i in range(49):
        a = 2 * math.pi * i / 48
        rr = r + random.uniform(-1.6, 1.6)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.line(pts, fill=color, width=width, joint="curve")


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
            d.line([(x1, y1), (x1 + 13 * math.cos(a2), y1 + 13 * math.sin(a2))], fill=fill, width=width)


def edge(p0, p1, label, fill=INK, label_off=(0, -24), **kw):
    wobble(p0, p1, fill=fill, **kw)
    mx, my = (p0[0] + p1[0]) / 2 + label_off[0], (p0[1] + p1[1]) / 2 + label_off[1]
    tw = d.textlength(label, font=f_edge)
    d.rectangle([mx - tw / 2 - 6, my - 1, mx + tw / 2 + 6, my + 21], fill=WASH_DARK)
    center_text(label, f_edge, mx, my, fill)


def toward(a, b, r):
    """Point on the circle of radius r around a, in the direction of b."""
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    return a[0] + r * math.cos(ang), a[1] + r * math.sin(ang)


# ---------- title ----------
ink_rect((260, 30, W - 260, 150), wash=WASH_DARK)
d.line([(280, 40), (240, 55)], fill=INK, width=3)
d.line([(W - 280, 40), (W - 240, 55)], fill=INK, width=3)
center_text("The World as a Graph", f_title, W / 2, 35)
center_text("Nodes carry an id and their values. Edges only point at ids.", f_subtitle, W / 2, 172, INK_SOFT)

# ---------- place nodes (ink boxes) ----------
PLACES = {
    "P1": ((90, 260, 470, 380), "Ashwick -- the Red Griffin tavern", "a warm, crowded inn"),
    "P4": ((90, 1090, 470, 1210), "Ashwick -- Borin's farm", "split-rail fence by the river"),
    "P6": ((770, 1260, 1210, 1380), "Blackpine Ridge -- the ridge's edge", "cold ridge top, wolf tracks"),
}
for pid, (box, name, val) in PLACES.items():
    ink_rect(box, wash=WASH)
    cx = (box[0] + box[2]) / 2
    center_text(pid, f_id, cx, box[1] + 12, SEAL_RED)
    center_text(name, f_name, cx, box[1] + 48)
    center_text(val, f_val, cx, box[1] + 80, INK_SOFT)

# ---------- character nodes (circles) ----------
R = 74
CHARS = {
    "C1": ((280, 600), "Grimbold", "dwarf innkeeper"),
    "C0": ((850, 940), "Kael", "the player"),
    "C2": ((1170, 940), "Borin", "old trapper"),
    "C3": ((1080, 380), "Lurik", "only mentioned"),
}
for cid, ((cx, cy), name, val) in CHARS.items():
    ink_circle(cx, cy, R, wash=(222, 200, 152) if cid != "C3" else WASH_DARK)
    center_text(cid, f_id, cx, cy - 50, SEAL_RED)
    center_text(name, f_name, cx, cy - 14)
    center_text(val, f_val, cx, cy + 16, INK_SOFT)

# ---------- event node (scroll) ----------
ex0, ey0, ex1, ey1 = 520, 560, 900, 720
ink_rect((ex0, ey0, ex1, ey1), wash=(222, 200, 152))
for x in (ex0, ex1):
    d.ellipse([x - 12, ey0 - 6, x + 12, ey1 + 6], outline=INK, width=3)
center_text("E14  event", f_id, (ex0 + ex1) / 2, ey0 + 10, SEAL_RED)
center_text("[Year 200, 14th of Frostmonth,", f_val, (ex0 + ex1) / 2, ey0 + 50, INK_SOFT)
center_text("evening | Blackpine Ridge]", f_val, (ex0 + ex1) / 2, ey0 + 72, INK_SOFT)
center_text("Kael and Borin arrived.", f_name, (ex0 + ex1) / 2, ey0 + 102)

# ---------- edges ----------
c = {k: v[0] for k, v in CHARS.items()}
p1c = ((PLACES["P1"][0][0] + PLACES["P1"][0][2]) / 2, PLACES["P1"][0][3])
p6c_top = ((PLACES["P6"][0][0] + PLACES["P6"][0][2]) / 2, PLACES["P6"][0][1])

edge(toward(c["C1"], p1c, R), (p1c[0], p1c[1] + 4), "AT", label_off=(34, 0))
edge(toward(c["C0"], (900, 1260), R), (900, 1256), "AT", label_off=(-30, 0))
edge(toward(c["C2"], (1120, 1260), R), (1120, 1256), "AT", label_off=(30, 0))
edge((c["C2"][0] - R, c["C2"][1]), (c["C0"][0] + R + 2, c["C0"][1]), "TRAVELS_WITH",
     fill=SEAL_RED, label_off=(0, -40), width=4)
# event: who knows it, where it happened
edge(toward(c["C0"], (820, 720), R), (820, 724), "KNOWS", label_off=(-44, 0))
edge(toward(c["C2"], (900, 700), R), (902, 702), "KNOWS", label_off=(40, -10))
edge((ex0 + 40, ey1 + 4), (768, 1300), "AT_PLACE", fill=INK_SOFT,
     width=2, dash=True, arrow=True, label_off=(-56, 0))
# Grimbold was not there: no KNOWS edge
gx, gy = toward(c["C1"], (ex0, 640), R)
wobble((gx, gy), (ex0 - 14, 640), fill=INK_SOFT, width=2, dash=True, arrow=False)
mx, my = (gx + ex0) / 2, (gy + 640) / 2 - 4
d.line([(mx - 14, my - 14), (mx + 14, my + 14)], fill=SEAL_RED, width=4)
d.line([(mx - 14, my + 14), (mx + 14, my - 14)], fill=SEAL_RED, width=4)
center_text("not there:", f_val, mx + 4, my + 22, SEAL_RED)
center_text("doesn't know", f_val, mx + 4, my + 42, SEAL_RED)
# Lurik: whereabouts unknown, no AT edge
center_text("no AT edge: whereabouts unknown", f_val, c["C3"][0], c["C3"][1] + R + 8, INK_SOFT)
# Kael and Borin used to be at the farm
wobble((470, 1150), (770, 1300), fill=INK_SOFT, width=2, dash=True, arrow=True)
center_text("they left the farm", f_val, 650, 1175, INK_SOFT)

# ---------- side panel: how the agents read it ----------
px0, py0, px1, py1 = 1300, 230, 1860, 1130
ink_rect((px0, py0, px1, py1), wash=WASH_DARK)
pcx = (px0 + px1) / 2
center_text("HOW THE AGENTS USE IT", f_panel_title, pcx, py0 + 22)


def panel_block(y, title, lines, mono=False):
    ink_rect((px0 + 30, y, px1 - 30, y + 46 + 26 * len(lines)), width=2, wash=(214, 192, 146))
    center_text(title, f_name, pcx, y + 12, SEAL_RED)
    for i, line in enumerate(lines):
        font = f_mono if mono else f_panel
        if mono:
            d.text((px0 + 50, y + 44 + i * 26), line, font=font, fill=INK)
        else:
            center_text(line, font, pcx, y + 42 + i * 26, INK_SOFT)
    return y + 46 + 26 * len(lines) + 24


y = py0 + 76
y = panel_block(y, "The models propose, code commits", [
    "the scene tracker reads the narration",
    "and suggests moves and new characters;",
    "plain Python checks them and writes",
    "the edges. A fixed schema: no new",
    "edge types, one AT per character."])
y = panel_block(y, "Agents never see ids", [
    "every agent gets plain text, rendered",
    "from the graph for that agent."])
y = panel_block(y, "NPC agents", [
    "hear only events they KNOW, so a",
    "secret whispered at the smithy stays",
    "out of the innkeeper's prompt."])
y = panel_block(y, "Timeline (MMO-style log)", [
    "[Year 200, 14th of Frostmonth, evening",
    " | Borin's farm] Borin joined Kael.",
    "[... | Blackpine Ridge] Kael and Borin",
    " arrived. The place: wolf tracks."], mono=True)
y = panel_block(y, "What it fixed in play", [
    "companions follow until left behind",
    "the right character answers on arrival",
    "secrets stay with whoever heard them",
    "a refused claim can't move anyone"])

# ---------- legend ----------
ly = 1500
ink_circle(420, ly + 26, 22, wash=(222, 200, 152), width=2)
d.text((452, ly + 12), "C  character", font=f_panel, fill=INK)
ink_rect((640, ly + 6, 690, ly + 46), width=2, wash=WASH)
d.text((704, ly + 12), "P  place", font=f_panel, fill=INK)
ink_rect((860, ly + 6, 910, ly + 46), width=2, wash=(222, 200, 152))
for x in (860, 910):
    d.ellipse([x - 6, ly + 2, x + 6, ly + 50], outline=INK, width=2)
d.text((928, ly + 12), "E  event (who KNOWS it)", font=f_panel, fill=INK)
wobble((1210, ly + 26), (1290, ly + 26), segs=4, fill=SEAL_RED, width=4)
d.text((1304, ly + 12), "party: follows every move", font=f_panel, fill=INK)

# ---------- footer ----------
ink_rect((260, 1580, W - 260, 1660), wash=WASH_DARK)
center_text("networkx MultiDiGraph \u00b7 saved as JSON with the game \u00b7 all local, no paid APIs",
            f_footer, W / 2, 1606)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "world-graph.png")
img.save(out)
print("saved", out)
