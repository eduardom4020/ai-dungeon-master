class_name KnowledgeGraph
extends Control
## "What I know" as a modern network view, after d3-force:
## - A force simulation (link, many-body charge, collision and a gentle pull
##   to the centre) that cools off and stops. Dragging a node reheats it.
## - Nodes sized by how connected they are. Each kind has a colour and a
##   shape, so colour is never the only cue: people are circles, places
##   rounded squares, things triangles, lore diamonds, groups hexagons, and
##   you are a ringed circle in the theme's accent.
## - Colours: people, places and things take the first three slots of a
##   colour-blind-checked categorical palette, a light or dark step to suit
##   the panel. Lore and groups take the panel's ink, as does everything
##   else (edges, labels, the dot grid). A theme can set its own three
##   colours under "panels": {"graph": ["#..", "#..", "#.."]}.
## - Each node has a 2px ring in the panel's own colour. Edges are hairlines;
##   what only the player knows is hollow and dashed.
## - Hover a node: it and its neighbours come forward, the rest fades, and a
##   card lists how they're tied. Click: its Glossary entry. Drag a node to
##   move it, the background to pan; the wheel zooms. It frames itself until
##   the player pans or zooms.

signal node_clicked(id: String)

const LIGHT := [Color("#2a78d6"), Color("#eb6834"), Color("#1baf7a")]   # validated, light surfaces
const DARK := [Color("#3987e5"), Color("#d95926"), Color("#199e70")]    # validated, dark surfaces
const SLOT := {"person": 0, "place": 1, "thing": 2}
const SHAPE := {"you": "ring", "person": "circle", "place": "square", "thing": "triangle", "lore": "diamond", "group": "hexagon"}
const KIND_NAME := {"you": "you", "person": "people", "place": "places", "thing": "things", "lore": "lore", "group": "groups"}
const KIND_ONE := {"you": "you", "person": "person", "place": "place", "thing": "thing", "lore": "lore", "group": "group"}

var pack: ThemePack
var nodes := {}        # id -> {name, kind, level, pos, vel, deg, born, fixed}
var edges: Array = []  # {from, to, rel, level}
var selected := ""     # the Glossary's open entry: ringed in the accent
var zoom := 1.0
var pan := Vector2.ZERO
var hover := ""
var auto_fit := true
var alpha := 0.0       # the simulation's heat (d3: 1 -> 0.001)
var _neighbours := {}  # id -> {other id: rel}
var _drag := ""
var _drag_moved := false
var _panning := false
var _press := Vector2.ZERO
var _rng := RandomNumberGenerator.new()
var _goal_zoom := 1.0
var _goal_pan := Vector2.ZERO
var _t := 0.0


func _init() -> void:
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_NONE
	_rng.seed = 7


# ---- data ------------------------------------------------------------------------
func set_data(g: Dictionary, show_player: bool) -> void:
	var keep := {}
	for n in g.get("nodes", []):
		if n.get("level") == "player" and not show_player:
			continue
		keep[str(n["id"])] = n
	edges = g.get("edges", []).filter(func(e): return keep.has(str(e["from"])) and keep.has(str(e["to"])))
	_neighbours = {}
	for id in keep:
		_neighbours[id] = {}
	for e in edges:
		_neighbours[str(e["from"])][str(e["to"])] = str(e.get("rel", ""))
		_neighbours[str(e["to"])][str(e["from"])] = str(e.get("rel", ""))
	var old := nodes
	nodes = {}
	for id in keep:
		var n: Dictionary = keep[id]
		var o: Dictionary = old.get(id, {})
		nodes[id] = {"name": str(n.get("name", "")), "kind": str(n.get("kind", "")), "level": str(n.get("level", "")),
					 "pos": o.get("pos", _spawn(id, old)), "vel": o.get("vel", Vector2.ZERO),
					 "deg": _neighbours[id].size(), "born": o.get("born", _t), "fixed": false,
					 "lw": _font().get_string_size(str(n.get("name", "")), HORIZONTAL_ALIGNMENT_LEFT, -1, _fs()).x}
	var changed := old.size() != nodes.size() or old.is_empty()
	reheat(1.0 if old.is_empty() else (0.6 if changed else 0.15))
	queue_redraw()


func _spawn(id: String, old: Dictionary) -> Vector2:
	if id == "C0":
		return Vector2.ZERO
	for o in _neighbours.get(id, {}):
		if old.has(o):  # next to what it's tied to
			return old[o]["pos"] + Vector2(_rng.randf_range(-30, 30), _rng.randf_range(-30, 30))
	var a := _rng.randf() * TAU
	return Vector2(cos(a), sin(a)) * _rng.randf_range(60, 140)


func reheat(a := 1.0) -> void:
	alpha = maxf(alpha, a)
	set_process(true)


func relayout() -> void:
	for id in nodes:
		nodes[id]["pos"] = _spawn(id, {})
		nodes[id]["vel"] = Vector2.ZERO
	auto_fit = true
	reheat(1.0)


func zoom_by(f: float) -> void:
	auto_fit = false
	_set_zoom(zoom * f, size / 2.0)


func fit() -> void:
	auto_fit = true
	set_process(true)


# ---- the simulation (d3-force) --------------------------------------------------------
func radius(id: String) -> float:
	var n: Dictionary = nodes[id]
	if n["kind"] == "you":
		return 12.0
	return 7.0 + 2.8 * sqrt(float(n["deg"]))


func _process(dt: float) -> void:
	_t += dt
	if alpha > 0.001:
		for i in 2:
			_tick()
	if auto_fit:
		_fit_goal()
		zoom = lerpf(zoom, _goal_zoom, 0.18)
		pan = pan.lerp(_goal_pan, 0.18)
	var animating := alpha > 0.001 or (auto_fit and (absf(zoom - _goal_zoom) > 0.002 or pan.distance_to(_goal_pan) > 0.5))
	for id in nodes:
		if _t - float(nodes[id]["born"]) < 0.5:
			animating = true
	queue_redraw()
	if not animating:
		set_process(false)


func _tick() -> void:
	alpha += (0.0 - alpha) * 0.0228
	var ids := nodes.keys()
	# links: pull to their length, the weaker for well-connected nodes (d3's default strength)
	for e in edges:
		var a: Dictionary = nodes[str(e["from"])]
		var b: Dictionary = nodes[str(e["to"])]
		var d: Vector2 = (b["pos"] + b["vel"]) - (a["pos"] + a["vel"])
		var l := maxf(d.length(), 0.01)
		var want := 105.0 if e.get("rel") != "mentioned together" else 135.0
		var s := 1.0 / maxf(1.0, minf(float(a["deg"]), float(b["deg"])))
		var f: Vector2 = d * ((l - want) / l) * alpha * s
		var bias := float(a["deg"]) / maxf(1.0, float(a["deg"] + b["deg"]))
		b["vel"] -= f * bias
		a["vel"] += f * (1.0 - bias)
	# many-body charge: everyone pushes everyone (a few dozen nodes: no Barnes-Hut needed)
	for i in ids.size():
		var a: Dictionary = nodes[ids[i]]
		for j in range(i + 1, ids.size()):
			var b: Dictionary = nodes[ids[j]]
			var d: Vector2 = b["pos"] - a["pos"]
			var l2 := maxf(d.length_squared(), 25.0)
			if l2 > 90000.0:  # d3's distanceMax: far nodes stop pushing
				continue
			var f: Vector2 = d * (-700.0 * alpha / l2)
			a["vel"] += f
			b["vel"] -= f
	# collision: labels need room too
	for i in ids.size():
		for j in range(i + 1, ids.size()):
			var a: Dictionary = nodes[ids[i]]
			var b: Dictionary = nodes[ids[j]]
			# a node with its label is wider than tall: an ellipse-ish room
			var d: Vector2 = b["pos"] - a["pos"]
			var room_x := maxf(radius(ids[i]) + 10.0, float(a["lw"]) / 2.0 + 8.0) + maxf(radius(ids[j]) + 10.0, float(b["lw"]) / 2.0 + 8.0)
			var room_y := radius(ids[i]) + radius(ids[j]) + 30.0
			var l := d.length()
			if l < 0.01:
				continue
			var need := 1.0 / sqrt(pow(d.x / l / room_x, 2) + pow(d.y / l / room_y, 2))
			if l < need:
				var push: Vector2 = d / l * (need - l) * 0.4
				a["vel"] -= push
				b["vel"] += push
	# a gentle pull to the centre (d3.forceX/forceY): what is tied to nothing stays near
	for id in ids:
		var n: Dictionary = nodes[id]
		n["vel"] -= n["pos"] * 0.09 * alpha * (2.0 if n["deg"] == 0 else 1.0)
		if n["fixed"]:
			n["vel"] = Vector2.ZERO
			continue
		n["vel"] *= 0.6  # velocity decay
		n["pos"] += n["vel"]


func _fit_goal() -> void:
	if nodes.is_empty() or size.x < 10:
		return
	var box := Rect2(nodes.values()[0]["pos"], Vector2.ZERO)
	for n in nodes.values():
		box = box.expand(n["pos"])
	box = box.grow_individual(70, 30, 70, 46)  # room for labels
	_goal_zoom = clampf(minf((size.x - 24) / maxf(box.size.x, 1), (size.y - 64) / maxf(box.size.y, 1)), 0.25, 1.6)
	_goal_pan = -box.get_center() * _goal_zoom + Vector2(0, -14)


func _set_zoom(z: float, at: Vector2) -> void:
	var before := (at - size / 2.0 - pan) / zoom
	zoom = clampf(z, 0.25, 3.0)
	pan = at - size / 2.0 - before * zoom
	queue_redraw()


# ---- colours ------------------------------------------------------------------------
func _pc() -> Dictionary:
	if pack:
		return pack.panel_colors()
	return {"bg": Color("#1a1a19"), "text": Color("#f0efec"), "muted": Color("#898781"), "accent": Color("#3987e5"), "title": Color.WHITE}


func _surface() -> Color:
	var bg: Color = _pc()["bg"]
	return Color(bg, 1.0)


func _dark() -> bool:
	return _surface().get_luminance() < 0.45


func color_of(kind: String) -> Color:
	var pc := _pc()
	if kind == "you":
		return pc["accent"]
	if SLOT.has(kind):
		var own: Array = pack.data.get("panels", {}).get("graph", []) if pack else []
		if own.size() == 3:
			return Color(str(own[SLOT[kind]]))
		return (DARK if _dark() else LIGHT)[SLOT[kind]]
	return Color(pc["text"], 0.62)  # lore and groups: the panel's ink


# ---- drawing ------------------------------------------------------------------------
func _to_screen(p: Vector2) -> Vector2:
	return size / 2.0 + pan + p * zoom


func _fs() -> int:
	return maxi(11, (pack.size() - 4) if pack else 13)


func _font() -> Font:
	return pack.fonts["body"] if pack else get_theme_default_font()


func _draw() -> void:
	var pc := _pc()
	var surface := _surface()
	var ink: Color = pc["text"]
	var font := _font()
	var fs := _fs()
	# a faint dot grid, like a modern canvas
	var step := 22.0 * zoom
	if step >= 9.0:
		var gx := fposmod(size.x / 2.0 + pan.x, step)
		while gx < size.x:
			var gy := fposmod(size.y / 2.0 + pan.y, step)
			while gy < size.y:
				draw_circle(Vector2(gx, gy), 1.0, Color(ink, 0.07))
				gy += step
			gx += step
	if nodes.is_empty():
		draw_string(font, Vector2(16, 28), tr("Nothing known yet."), HORIZONTAL_ALIGNMENT_LEFT, -1, fs, pc["muted"])
		return
	var focus := hover
	var lit := {}
	if focus != "":
		lit[focus] = true
		for o in _neighbours.get(focus, {}):
			lit[o] = true
	# edges
	for e in edges:
		var a := str(e["from"])
		var b := str(e["to"])
		var pa := _to_screen(nodes[a]["pos"])
		var pb := _to_screen(nodes[b]["pos"])
		var on := focus != "" and (a == focus or b == focus)
		var dim := focus != "" and not on
		var c := Color(ink, 0.55 if on else (0.07 if dim else 0.22))
		var w := (1.6 if on else 1.1) * clampf(zoom, 0.8, 1.3)
		if e.get("rel") == "mentioned together":
			c.a *= 0.75
		if e.get("level") == "player":
			draw_dashed_line(pa, pb, c, w, 5.0, true, true)
		else:
			draw_line(pa, pb, c, w, true)
	# nodes
	for id in nodes:
		var n: Dictionary = nodes[id]
		var p := _to_screen(n["pos"])
		var grow := clampf((_t - float(n["born"])) / 0.35, 0.0, 1.0)
		grow = 1.0 - pow(1.0 - grow, 3)  # ease out
		var r := radius(id) * clampf(zoom, 0.75, 1.5) * grow
		var c := color_of(n["kind"])
		var shape: String = SHAPE.get(n["kind"], "circle")
		var fade := 0.22 if focus != "" and not lit.has(id) else 1.0
		if id == selected:
			draw_arc(p, r + 6, 0, TAU, 40, Color(pc["accent"], 0.9 * fade), 2.0, true)
		_shape(shape, p, r + 2.0, Color(surface, fade))  # the 2px surface ring
		if n["level"] == "player":
			_shape_outline(shape, p, r - 0.8, Color(c, 0.85 * fade), 1.6)
		else:
			_shape(shape, p, r, Color(c, fade))
		if n["kind"] == "you":
			draw_circle(p, r * 0.42, Color(surface, fade), true, -1.0, true)
	# labels, with a halo in the surface colour; all of them while the graph is small
	var many := nodes.size() > 28
	for id in nodes:
		var n: Dictionary = nodes[id]
		var show: bool = not many or n["deg"] >= 2 or n["kind"] == "you" or lit.has(id) or zoom > 1.3
		if not show:
			continue
		var p := _to_screen(n["pos"])
		var r := radius(id) * clampf(zoom, 0.75, 1.5)
		var name: String = n["name"]
		var lfs := fs + (1 if id == focus or n["kind"] == "you" else 0)
		var w := font.get_string_size(name, HORIZONTAL_ALIGNMENT_LEFT, -1, lfs).x
		var pos := p + Vector2(-w / 2.0, r + lfs + 4)
		var fade := 0.25 if focus != "" and not lit.has(id) else 1.0
		var tc: Color = ink if n["level"] != "player" else pc["muted"]
		draw_string_outline(font, pos, name, HORIZONTAL_ALIGNMENT_LEFT, -1, lfs, 5, Color(surface, 0.92 * fade))
		draw_string(font, pos, name, HORIZONTAL_ALIGNMENT_LEFT, -1, lfs, Color(tc, fade))
	_legend(font, fs - 1)
	if focus != "":
		_card(focus, font, fs)


func _poly(shape: String, p: Vector2, r: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	match shape:
		"square":
			var s := r * 0.9
			var k := s * 0.38
			var corners := [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]
			var start := [PI, -PI / 2, 0.0, PI / 2]
			for i in 4:
				var cc: Vector2 = p + corners[i] * (s - k)
				for j in 5:  # rounded corners
					var a: float = start[i] + j * PI / 8
					pts.append(cc + Vector2(cos(a), sin(a)) * k)
		"triangle":
			for i in 3:
				var a := -PI / 2 + i * TAU / 3
				pts.append(p + Vector2(cos(a), sin(a)) * r * 1.2)
		"diamond":
			for i in 4:
				var a := -PI / 2 + i * PI / 2
				pts.append(p + Vector2(cos(a), sin(a)) * r * 1.12)
		"hexagon":
			for i in 6:
				var a := i * TAU / 6
				pts.append(p + Vector2(cos(a), sin(a)) * r * 1.04)
	return pts


func _shape(shape: String, p: Vector2, r: float, c: Color) -> void:
	if r <= 0.1:
		return
	if shape in ["circle", "ring"]:
		draw_circle(p, r, c, true, -1.0, true)
		return
	var pts := _poly(shape, p, r)
	draw_colored_polygon(pts, c)
	var loop := pts.duplicate()
	loop.append(pts[0])
	draw_polyline(loop, c, 1.0, true)  # smooth edges


func _shape_outline(shape: String, p: Vector2, r: float, c: Color, w: float) -> void:
	if shape in ["circle", "ring"]:
		draw_arc(p, r, 0, TAU, 32, c, w, true)
		return
	var pts := _poly(shape, p, r)
	pts.append(pts[0])
	draw_polyline(pts, c, w, true)


func _legend(font: Font, fs: int) -> void:
	var counts := {}
	for n in nodes.values():
		counts[n["kind"]] = int(counts.get(n["kind"], 0)) + 1
	var items := []
	for k in ["person", "place", "thing", "lore", "group"]:
		if counts.has(k):
			items.append(k)
	if items.is_empty():
		return
	var pc := _pc()
	var h := float(fs) + 12.0
	var widths := []
	var total := 8.0
	for k in items:
		var w := 26.0 + font.get_string_size("%s %d" % [KIND_NAME[k], counts[k]], HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		widths.append(w)
		total += w
	var x := 12.0
	var y := size.y - h - 10.0
	draw_style_box(_pill(Color(_surface(), 0.88), Color(pc["text"], 0.12)), Rect2(Vector2(x - 4, y), Vector2(total, h)))
	for i in items.size():
		var k: String = items[i]
		_shape(SHAPE[k], Vector2(x + 9, y + h / 2.0), 4.5, color_of(k))
		draw_string(font, Vector2(x + 19, y + h / 2.0 + fs * 0.36), "%s %d" % [KIND_NAME[k], counts[k]],
					HORIZONTAL_ALIGNMENT_LEFT, -1, fs, pc["muted"])
		x += widths[i]


func _pill(bg: Color, border: Color, rad := 10) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(1)
	sb.set_corner_radius_all(rad)
	sb.anti_aliasing = true
	return sb


## The hover card: the node's name and kind, and how it's tied to the others.
func _card(id: String, font: Font, fs: int) -> void:
	var pc := _pc()
	var n: Dictionary = nodes[id]
	var lines: Array = []
	var ties: Dictionary = _neighbours.get(id, {})
	for o in ties:
		lines.append("%s · %s" % [ties[o], nodes[o]["name"]])
	lines.sort()
	if lines.size() > 6:
		lines = lines.slice(0, 6) + ["and %d more" % (ties.size() - 6)]
	var kind: String = KIND_ONE.get(n["kind"], "")
	if n["level"] == "player":
		kind += " · only you know"
	var tfs := fs + 2
	var w := font.get_string_size(n["name"], HORIZONTAL_ALIGNMENT_LEFT, -1, tfs).x + 12
	for l in lines + [kind]:
		w = maxf(w, font.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, fs - 1).x)
	var h := 16.0 + tfs + (fs + 4) * (1 + lines.size()) + 4
	var anchor := _to_screen(n["pos"])
	var box := Rect2(anchor + Vector2(radius(id) * zoom + 14, -h / 2.0), Vector2(w + 30, h))
	if box.end.x > size.x - 6:
		box.position.x = anchor.x - radius(id) * zoom - 14 - box.size.x
	box.position.y = clampf(box.position.y, 6, maxf(6, size.y - box.size.y - 6))
	draw_style_box(_pill(Color(_surface().lerp(pc["text"], 0.05), 0.97), Color(pc["text"], 0.16)), box)
	var y := box.position.y + 8 + tfs
	_shape(SHAPE.get(n["kind"], "circle"), Vector2(box.position.x + 16, y - tfs * 0.35), 4.5, color_of(n["kind"]))
	draw_string(font, Vector2(box.position.x + 27, y), n["name"], HORIZONTAL_ALIGNMENT_LEFT, -1, tfs, pc["text"])
	y += fs + 5
	draw_string(font, Vector2(box.position.x + 14, y), kind, HORIZONTAL_ALIGNMENT_LEFT, -1, fs - 1, pc["muted"])
	for l in lines:
		y += fs + 4
		draw_string(font, Vector2(box.position.x + 14, y), l, HORIZONTAL_ALIGNMENT_LEFT, -1, fs - 1, Color(pc["text"], 0.85))


# ---- input ------------------------------------------------------------------------
func node_at(p: Vector2) -> String:
	var best := ""
	var bd := INF
	for id in nodes:
		var d := _to_screen(nodes[id]["pos"]).distance_to(p)
		if d < radius(id) * zoom + 8.0 and d < bd:  # hit targets bigger than the mark
			bd = d
			best = id
	return best


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP or e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			auto_fit = false
			_set_zoom(zoom * (1.12 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1 / 1.12), e.position)
			accept_event()
		elif e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				_press = e.position
				_drag = node_at(e.position)
				_drag_moved = false
				_panning = _drag == ""
			else:
				if _drag != "":
					nodes[_drag]["fixed"] = false
					if not _drag_moved:
						node_clicked.emit(_drag)
				_drag = ""
				_panning = false
			accept_event()
	elif e is InputEventMouseMotion:
		if _drag != "":
			if e.position.distance_to(_press) > 4:
				_drag_moved = true
			if _drag_moved:
				nodes[_drag]["pos"] = (e.position - size / 2.0 - pan) / zoom
				nodes[_drag]["fixed"] = true
				reheat(0.3)
		elif _panning:
			pan += e.relative
			auto_fit = false
			queue_redraw()
		else:
			var h := node_at(e.position)
			if h != hover:
				hover = h
				mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if h != "" else Control.CURSOR_ARROW
				queue_redraw()


func _notification(what: int) -> void:
	if what == NOTIFICATION_MOUSE_EXIT and hover != "":
		hover = ""
		queue_redraw()
	elif what == NOTIFICATION_RESIZED and auto_fit:
		set_process(true)
