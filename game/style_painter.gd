class_name StylePainter
extends RefCounted
## Draws a bubble from a list of LAYERS described in a theme's JSON: no
## theme is hard-coded here, only general primitives. game/themes/README.md
## documents every layer type and parameter for people writing their own.
##
## A layer is a dictionary with a "type":
##   fill         an outline filled with a colour
##   edge         an outline's line: solid, double, sketch, dotted or glow
##   shadow       a drop shadow
##   texture      scanlines, stains, speckles, scratches, veins, age_spots
##   band         meander, panes, hazard: a patterned strip along the sides
##   waves        wavy lines along the top and bottom
##   rope         a twisted-rope frame
##   brush        dry-brush strokes along the top and bottom
##   scallop      a scalloped (cloud) shape, filled and edged
##   decor        rivets, nails, seal, sparkles, stain, flames, swirls,
##                ripples, scroll_ends, rule, header_bar, crack, frame,
##                notch, tail
##   svg          artwork from an SVG file: 9-sliced to the bubble, or placed
##                at a corner or side (ThemePack.svg_texture recolours it)
## Outlines ("outline": {...}): rect, rounded, chamfer, burst, torn, facets.
## Colours: "@bg", "@border", "@text" (the bubble kind's), "@accent", "@muted",
## "$name" (the theme's palette), or "#rrggbb"; "alpha" and "lighten" adjust.
## Gradients: a fill or a solid/glow edge with "color2" (and "alpha2",
## "lighten2") goes from "color" at the top to "color2" at the bottom.
## The same layers draw buttons (LayerBox), where canvas is a RidCanvas.

var canvas  # a CanvasItem, or a RidCanvas (a StyleBox's RID)
var rect: Rect2
var colors: Dictionary       # bg, border, text of this bubble kind
var pack: ThemePack
var rng: RandomNumberGenerator
var whisper := false
var tail_right := false      # the player's bubbles point right


func paint(layers: Array) -> void:
	for layer in layers:
		if layer is Dictionary:
			_layer(layer)


func _layer(l: Dictionary) -> void:
	match str(l.get("type", "")):
		"fill":
			_fill(l)
		"edge":
			_edge(l)
		"shadow":
			var o := _vec(l.get("offset", [4, 4]))
			canvas.draw_rect(Rect2(rect.position + o, rect.size - Vector2(2, 2)), _col(l.get("color", "#00000059"), l))
		"texture":
			_texture(l)
		"band":
			_band(l)
		"waves":
			_waves(l)
		"rope":
			_rope(l)
		"brush":
			_brush(l)
		"scallop":
			_scallop(l)
		"decor":
			_decor(l)
		"svg":
			_svg(l)


# ---- colours ------------------------------------------------------------------
func _col(v, l: Dictionary = {}, whisper_fades := false) -> Color:
	var c := Color.WHITE
	var s := str(v)
	if s.begins_with("@"):
		var key := s.substr(1)
		c = colors.get(key, pack.col(key, "#ffffff")) if colors.has(key) else pack.col(key, "#ffffff")
	elif s.begins_with("$"):
		c = Color(str(pack.data.get("palette", {}).get(s.substr(1), "#ff00ff")))
	else:
		c = Color(s)
	if l.has("lighten"):
		var k := float(l["lighten"])
		c = c.lightened(k) if k >= 0 else c.darkened(-k)
	if l.has("alpha"):
		c.a = float(l["alpha"])
	if whisper and whisper_fades:
		c.a *= float(pack.data.get("whisper_alpha", 0.75))
	return c


func _vec(v) -> Vector2:
	return Vector2(float(v[0]), float(v[1])) if v is Array and v.size() >= 2 else Vector2.ZERO


## inset: a number, or [left, top, right, bottom]
func _inset(v) -> Rect2:
	if v is Array and v.size() == 4:
		return Rect2(rect.position + Vector2(float(v[0]), float(v[1])),
					 rect.size - Vector2(float(v[0]) + float(v[2]), float(v[1]) + float(v[3])))
	return rect.grow(-float(v if v != null else 0))


# ---- outlines -------------------------------------------------------------------
func outline(o: Dictionary) -> PackedVector2Array:
	var r := _inset(o.get("inset", 0))
	var shape := str(o.get("shape", "rect"))
	var g := rng
	var pts := PackedVector2Array()
	match shape:
		"rounded":
			var rad := minf(float(o.get("radius", 12)), minf(r.size.x, r.size.y) / 2)
			var centers := [r.position + Vector2(rad, rad), Vector2(r.end.x - rad, r.position.y + rad),
							r.end - Vector2(rad, rad), Vector2(r.position.x + rad, r.end.y - rad)]
			var steps := clampi(int(rad / 1.5), 4, 16)  # smooth corners, small or large
			for i in 4:
				for k in steps + 1:
					var a := PI + i * PI / 2 + k * (PI / 2) / steps
					pts.append(centers[i] + Vector2(cos(a), sin(a)) * rad)
		"chamfer":
			var cut := float(o.get("cut", 10))
			var m: Array = o.get("corners", [1, 1, 1, 1])  # top-left, top-right, bottom-right, bottom-left
			var tl := r.position
			var tr := Vector2(r.end.x, r.position.y)
			var br := r.end
			var bl := Vector2(r.position.x, r.end.y)
			if int(m[0]): pts.append_array([tl + Vector2(0, cut), tl + Vector2(cut, 0)])
			else: pts.append(tl)
			if int(m[1]): pts.append_array([tr - Vector2(cut, 0), tr + Vector2(0, cut)])
			else: pts.append(tr)
			if int(m[2]): pts.append_array([br - Vector2(0, cut), br - Vector2(cut, 0)])
			else: pts.append(br)
			if int(m[3]): pts.append_array([bl + Vector2(cut, 0), bl - Vector2(0, cut)])
			else: pts.append(bl)
		"burst":
			var step := float(o.get("step", 26))
			var spike: Array = o.get("spike", [7, 4])
			var jit := float(o.get("jitter", 0))
			var corners := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
			var normals := [Vector2.UP, Vector2.RIGHT, Vector2.DOWN, Vector2.LEFT]
			for side in 4:
				var a: Vector2 = corners[side]
				var b: Vector2 = corners[(side + 1) % 4]
				var n := maxi(2, int(a.distance_to(b) / step))
				for i in n:
					var j := Vector2(g.randf_range(-jit, jit), g.randf_range(-jit, jit))
					pts.append(a.lerp(b, float(i) / n) + j)
					pts.append(a.lerp(b, (i + 0.5) / n) + normals[side] * float(spike[i % 2]) + j)
		"torn":
			# jagged top and bottom, straight sides: always a simple polygon
			var depth := float(o.get("depth", 6))
			var x := r.position.x
			while x < r.end.x:
				pts.append(Vector2(x, r.position.y + g.randf_range(0, depth)))
				x += g.randf_range(6, 16)
			pts.append(Vector2(r.end.x, r.position.y + depth * 0.5))
			pts.append(Vector2(r.end.x, r.end.y - depth * 0.5))
			x = r.end.x - 4
			while x > r.position.x:
				pts.append(Vector2(x, r.end.y - g.randf_range(0, depth)))
				x -= g.randf_range(6, 16)
			pts.append(Vector2(r.position.x, r.end.y - depth * 0.5))
		"facets":
			var lo := float(o.get("min", 5))
			var hi := float(o.get("max", 11))
			var k := [g.randf_range(lo, hi), g.randf_range(lo, hi), g.randf_range(lo, hi), g.randf_range(lo, hi)]
			pts = PackedVector2Array([r.position + Vector2(k[0], 0), Vector2(r.end.x - k[1], r.position.y),
				Vector2(r.end.x, r.position.y + k[1]), Vector2(r.end.x, r.end.y - k[2]), Vector2(r.end.x - k[2], r.end.y),
				Vector2(r.position.x + k[3], r.end.y), Vector2(r.position.x, r.end.y - k[3]), r.position + Vector2(0, k[0])])
		_:  # rect, with an optional hand-held jitter
			var jit := float(o.get("jitter", 0))
			var corners := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
			if jit <= 0:
				pts = PackedVector2Array(corners)
			else:
				for side in 4:
					var a: Vector2 = corners[side]
					var b: Vector2 = corners[(side + 1) % 4]
					var n := maxi(2, int(a.distance_to(b) / 18))
					for i in n:
						pts.append(a.lerp(b, float(i) / n) + Vector2(g.randf_range(-jit, jit), g.randf_range(-jit, jit)))
	return pts


func _fill(l: Dictionary) -> void:
	var o: Dictionary = l.get("outline", {})
	var pts := outline(o)
	var c := _col(l.get("color", "@bg"), l, true)
	if str(o.get("shape", "rect")) in ["torn", "burst", "facets"]:
		# a safety: the body first, so a polygon that can't be triangulated still has paper behind the text
		canvas.draw_rect(_inset(o.get("inset", 0)).grow(-float(o.get("depth", 7))), c)
	if pts.size() >= 3:
		if l.has("color2"):
			canvas.draw_polygon(pts, _gradient(pts, c, l))
		else:
			canvas.draw_colored_polygon(pts, c)


## Per-point colours from "color" (top) to "color2" (bottom).
func _gradient(pts: PackedVector2Array, c: Color, l: Dictionary) -> PackedColorArray:
	var l2 := {}
	if l.has("alpha2"):
		l2["alpha"] = l["alpha2"]
	elif l.has("alpha"):
		l2["alpha"] = l["alpha"]
	if l.has("lighten2"):
		l2["lighten"] = l["lighten2"]
	var c2 := _col(l["color2"], l2, true)
	var cols := PackedColorArray()
	for p in pts:
		cols.append(c.lerp(c2, clampf((p.y - rect.position.y) / maxf(rect.size.y, 1.0), 0.0, 1.0)))
	return cols


func _edge(l: Dictionary) -> void:
	var o: Dictionary = l.get("outline", {})
	var pts := outline(o)
	if pts.size() < 2:
		return
	var off := _vec(l.get("offset", [0, 0]))
	if off != Vector2.ZERO:
		for i in pts.size():
			pts[i] += off
	var c := _col(l.get("color", "@border"), l, true)
	var w := float(l.get("width", 1.5))
	var loop := pts.duplicate()
	loop.append(pts[0])
	match str(l.get("line", "solid")):
		"double":
			canvas.draw_polyline(loop, c, w, true)
			var o2 := o.duplicate()
			var gap := float(l.get("gap", 3))
			var ins = o.get("inset", 0)
			if ins is Array:  # [left, top, right, bottom]: the inner line moves in on every side
				o2["inset"] = ins.map(func(v): return float(v) + gap)
			else:
				o2["inset"] = float(ins) + gap
			var inner := outline(o2)
			inner.append(inner[0])
			canvas.draw_polyline(inner, c, maxf(1.0, w * 0.6), true)
		"sketch":
			_sketch(pts, c, w, l)
		"dotted":
			var step := float(l.get("step", 7))
			var rad := float(l.get("radius", 1.4))
			for i in pts.size():
				var a: Vector2 = pts[i]
				var b: Vector2 = pts[(i + 1) % pts.size()]
				var d := 0.0
				while d < a.distance_to(b):
					canvas.draw_circle(a.lerp(b, d / maxf(a.distance_to(b), 0.01)), rad, c)
					d += step
		"glow":
			for k in int(l.get("layers", 3)):
				canvas.draw_polyline(loop, Color(c, 0.16 - k * 0.04), w + 3.0 + k * 3.0, true)
			_line(loop, c, w, l)
		_:
			_line(loop, c, w, l)


func _line(loop: PackedVector2Array, c: Color, w: float, l: Dictionary) -> void:
	if l.has("color2"):
		canvas.draw_polyline_colors(loop, _gradient(loop, c, l), w, true)
	else:
		canvas.draw_polyline(loop, c, w, true)


func _sketch(pts: PackedVector2Array, c: Color, w: float, l: Dictionary) -> void:
	# hand-drawn: each side in short jittered pieces, overshooting the corners, in two passes
	var jit := float(l.get("jitter", 1.3))
	var over := float(l.get("overshoot", 4))
	for p in int(l.get("passes", 2)):
		var col := Color(c, c.a * (1.0 if p == 0 else 0.45))
		for i in pts.size():
			var a: Vector2 = pts[i]
			var b: Vector2 = pts[(i + 1) % pts.size()]
			if a.distance_to(b) < 1.0:
				continue
			var dir := (b - a).normalized()
			if a.distance_to(b) > 20:
				a -= dir * rng.randf_range(1, over)
				b += dir * rng.randf_range(1, over)
			var nrm := Vector2(-dir.y, dir.x)
			var n := maxi(2, int(a.distance_to(b) / 14))
			var line := PackedVector2Array()
			for k in n + 1:
				line.append(a.lerp(b, float(k) / n) + nrm * rng.randf_range(-jit, jit) + Vector2(p, p) * 0.8)
			canvas.draw_polyline(line, col, w if p == 0 else w * 0.5, true)


# ---- textures and bands -------------------------------------------------------------
func _texture(l: Dictionary) -> void:
	var r := _inset(l.get("inset", 2))
	var c := _col(l.get("color", "#00000014"), l)
	var count := int(l.get("count", 10))
	var sz: Array = l.get("size", [2, 9])
	match str(l.get("kind", "")):
		"scanlines":
			var y := r.position.y + 2
			while y < r.end.y:
				canvas.draw_line(Vector2(r.position.x, y), Vector2(r.end.x, y), c)
				y += float(l.get("spacing", 4))
		"stains", "age_spots", "speckles":
			for i in count:
				var p := Vector2(rng.randf_range(r.position.x, r.end.x), rng.randf_range(r.position.y, r.end.y))
				canvas.draw_circle(p, rng.randf_range(float(sz[0]), float(sz[1])), c)
		"scratches":
			for i in count:
				var p := Vector2(rng.randf_range(r.position.x, r.end.x), rng.randf_range(r.position.y, r.end.y))
				canvas.draw_line(p, p + Vector2(rng.randf_range(10, 40), rng.randf_range(-3, 3)), c, 1.0)
		"veins":
			for i in count:
				var p := Vector2(rng.randf_range(r.position.x, r.end.x), r.position.y)
				var line := PackedVector2Array()
				for k in 8:
					p += Vector2(rng.randf_range(-18, 18), r.size.y / 7.0)
					line.append(p)
				canvas.draw_polyline(line, c, rng.randf_range(0.6, 1.6))


func _band(l: Dictionary) -> void:
	var r := _inset(l.get("inset", 1))
	var h := float(l.get("height", 8))
	var c := _col(l.get("color", "@border"), l, true)
	match str(l.get("kind", "")):
		"meander":  # a Greek key, top and bottom
			for y in [r.position.y + 1, r.end.y - h - 1]:
				canvas.draw_line(Vector2(r.position.x, y), Vector2(r.end.x, y), c, 1.2)
				canvas.draw_line(Vector2(r.position.x, y + h - 1), Vector2(r.end.x, y + h - 1), c, 1.2)
				var x := r.position.x + 3
				while x + 10 < r.end.x:
					canvas.draw_polyline(PackedVector2Array([Vector2(x, y + h - 2), Vector2(x, y + 1.5), Vector2(x + 7, y + 1.5),
						Vector2(x + 7, y + h - 3), Vector2(x + 3.5, y + h - 3), Vector2(x + 3.5, y + 3.5)]), c, 1.1)
					x += 10
		"hazard":  # diagonal stripes along the top
			var x := r.position.x
			var i := 0
			var other := _col(l.get("color2", "#1a1610"), l)
			while x < r.end.x:
				canvas.draw_colored_polygon(PackedVector2Array([Vector2(x, r.position.y), Vector2(x + 12, r.position.y),
					Vector2(x + 6, r.position.y + h * 0.75), Vector2(x - 6, r.position.y + h * 0.75)]), c if i % 2 == 0 else other)
				x += 12
				i += 1
		"panes":  # coloured glass in lead, all round
			var lead := _col(l.get("lead", "#1a1210"), l)
			var palette: Array = pack.data.get("palette", {}).get(str(l.get("colors", "glass")).trim_prefix("$"), ["#7a1f2b", "#1f4a7a"])
			var inner := r.grow(-h)
			var segs: Array = []
			var step := float(l.get("step", 30))
			var x := r.position.x
			while x < r.end.x:
				var x2 := minf(x + step * rng.randf_range(0.7, 1.3), r.end.x)
				segs.append([Vector2(x, r.position.y), Vector2(x2, r.position.y), Vector2(x2, inner.position.y), Vector2(x, inner.position.y)])
				segs.append([Vector2(x, inner.end.y), Vector2(x2, inner.end.y), Vector2(x2, r.end.y), Vector2(x, r.end.y)])
				x = x2
			var y := inner.position.y
			while y < inner.end.y:
				var y2 := minf(y + step * rng.randf_range(0.7, 1.3), inner.end.y)
				segs.append([Vector2(r.position.x, y), Vector2(inner.position.x, y), Vector2(inner.position.x, y2), Vector2(r.position.x, y2)])
				segs.append([Vector2(inner.end.x, y), Vector2(r.end.x, y), Vector2(r.end.x, y2), Vector2(inner.end.x, y2)])
				y = y2
			for q in segs:
				var col := Color(str(palette[rng.randi() % palette.size()])).lightened(rng.randf_range(-0.1, 0.25))
				col.a = 0.92 * (float(pack.data.get("whisper_alpha", 0.75)) if whisper else 1.0)
				canvas.draw_colored_polygon(PackedVector2Array(q), col)
				var loop := PackedVector2Array(q)
				loop.append(q[0])
				canvas.draw_polyline(loop, lead, 1.6)
			canvas.draw_rect(inner, lead, false, 2.0)
			canvas.draw_rect(r, lead, false, 2.5)


func _waves(l: Dictionary) -> void:
	var r := _inset(l.get("inset", 3))
	var amp := float(l.get("amplitude", 2.6))
	var wl := float(l.get("wavelength", 14))
	var c := _col(l.get("color", "@border"), l, true)
	var phase := rng.randf() * TAU
	for y in [r.position.y + 2, r.end.y - 2]:
		for k in int(l.get("layers", 2)):
			var wave := PackedVector2Array()
			var x := r.position.x + 6
			while x <= r.end.x - 6:
				wave.append(Vector2(x, y + sin(x / wl + phase + k * 1.6) * (amp - k)))
				x += 3
			canvas.draw_polyline(wave, c if k == 0 else Color(c, 0.45).lightened(0.3), float(l.get("width", 1.8)) - k * 0.6, true)


func _rope(l: Dictionary) -> void:
	var r := _inset(l.get("inset", 4))
	var c := _col(l.get("color", "@border"), l, true)
	var corners := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
	for side in 4:
		var a: Vector2 = corners[side]
		var b: Vector2 = corners[(side + 1) % 4]
		canvas.draw_line(a, b, c.darkened(0.3), float(l.get("width", 4)))
		var dir := (b - a).normalized()
		var nrm := Vector2(-dir.y, dir.x)
		var d := 0.0
		while d < a.distance_to(b):
			var p := a + dir * d
			canvas.draw_line(p - nrm * 2.2 - dir * 2.0, p + nrm * 2.2 + dir * 2.0, c.lightened(0.25), 1.6)
			d += float(l.get("twist", 5))


func _brush(l: Dictionary) -> void:
	var r := _inset(l.get("inset", 0))
	var c := _col(l.get("color", "@border"), l, true)
	for y in [r.position.y + 3, r.end.y - 3]:
		var start := r.position.x + rng.randf_range(2, 12)
		var stop := r.end.x - rng.randf_range(2, 24)
		for k in int(l.get("passes", 4)):
			var line := PackedVector2Array()
			for i in 25:
				var t := i / 24.0
				line.append(Vector2(lerpf(start, stop, t), y + (k - 1.5) * 0.9 * sin(t * PI) + rng.randf_range(-0.4, 0.4)))
			canvas.draw_polyline(line, Color(c, c.a * (0.85 - k * 0.12)), float(l.get("width", 3.4)) - k * 0.7)


func _scallop(l: Dictionary) -> void:
	var r := _inset(l.get("inset", 6))
	var step := float(l.get("step", 18))
	var rad := float(l.get("radius", 8))
	var bg := _col(l.get("color", "@bg"), l)
	var edge := _col(l.get("edge_color", "@border"), l)
	var ew := float(l.get("edge_width", 1.5))
	for pass_i in 2:
		var col := edge if pass_i == 0 else bg
		var rr := rad if pass_i == 0 else rad - ew
		var x := r.position.x
		while x <= r.end.x:
			canvas.draw_circle(Vector2(x, r.position.y), rr, col)
			canvas.draw_circle(Vector2(x, r.end.y), rr, col)
			x += step
		var y := r.position.y
		while y <= r.end.y:
			canvas.draw_circle(Vector2(r.position.x, y), rr, col)
			canvas.draw_circle(Vector2(r.end.x, y), rr, col)
			y += step
	canvas.draw_rect(r, bg)


# ---- decorations -----------------------------------------------------------------
func _decor(l: Dictionary) -> void:
	var r := _inset(l.get("inset", 0))
	var c := _col(l.get("color", "@border"), l, true)
	var size := float(l.get("size", 3))
	match str(l.get("kind", "")):
		"rivets", "nails":
			var pts := [r.position + Vector2(7, 7), Vector2(r.end.x - 7, r.position.y + 7)]
			if str(l.get("kind")) == "rivets":
				pts += [r.end - Vector2(7, 7), Vector2(r.position.x + 7, r.end.y - 7)]
			for p in pts:
				canvas.draw_circle(p, size, c)
				canvas.draw_circle(p - Vector2(0.8, 0.8), size * 0.42, Color(1, 1, 1, 0.38))
		"seal":
			var s := Rect2(Vector2(r.end.x - 8 - size, r.end.y - 10 - size), Vector2(size, size))
			canvas.draw_rect(s, c)
			canvas.draw_rect(s.grow(-3), _col(l.get("color2", "#f2ece0")), false, 1.0)
		"sparkles":
			for i in int(l.get("count", 3)):
				var p := Vector2(rng.randf_range(r.position.x + 20, r.end.x - 10), r.position.y + rng.randf_range(2, 8))
				var s := rng.randf_range(size, size + 2)
				canvas.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -s), p + Vector2(s * 0.3, -s * 0.3), p + Vector2(s, 0),
					p + Vector2(s * 0.3, s * 0.3), p + Vector2(0, s), p + Vector2(-s * 0.3, s * 0.3), p + Vector2(-s, 0),
					p + Vector2(-s * 0.3, -s * 0.3)]), c)
		"stain", "drip":
			var spot := Vector2(r.end.x - rng.randf_range(20, 60), r.position.y + rng.randf_range(10, maxf(11, r.size.y - 10)))
			for k in 5:
				canvas.draw_circle(spot + Vector2(rng.randf_range(-8, 8), rng.randf_range(-5, 5)), rng.randf_range(3, 9), c)
			if str(l.get("kind")) == "drip":
				canvas.draw_line(spot, spot + Vector2(0, rng.randf_range(8, 18)), Color(c, minf(1.0, c.a * 1.5)), 2.0)
		"flames":
			var x := r.position.x + 14
			var c2 := _col(l.get("color2", "#ffd23d"), l)
			while x < r.end.x - 14:
				var h := rng.randf_range(size * 2.3, size * 5)
				var w := rng.randf_range(size * 1.6, size * 3)
				var base_y := r.position.y + 10
				for layer in 2:
					var k := 1.0 - layer * 0.45
					canvas.draw_colored_polygon(PackedVector2Array([Vector2(x - w * k, base_y), Vector2(x - w * 0.3 * k, base_y - h * 0.55 * k),
						Vector2(x + rng.randf_range(-2, 2), base_y - h * k), Vector2(x + w * 0.4 * k, base_y - h * 0.5 * k),
						Vector2(x + w * k, base_y)]), c if layer == 0 else c2)
				x += rng.randf_range(16, 26)
		"swirls":
			for corner in [r.position + Vector2(18, 14), r.end - Vector2(18, 14)]:
				var rad := 9.0
				var a := rng.randf() * TAU
				var prev: Vector2 = corner + Vector2(cos(a), sin(a)) * rad
				for k in 26:
					a += 0.38
					rad *= 0.93
					var q: Vector2 = corner + Vector2(cos(a), sin(a)) * rad
					canvas.draw_line(prev, q, c, 1.4, true)
					prev = q
				canvas.draw_line(corner + Vector2(10, -2), corner + Vector2(34, -4), Color(c, c.a * 0.5), 1.2, true)
		"ripples":
			var center := Vector2(r.position.x + 6, r.get_center().y)
			for k in 3:
				canvas.draw_arc(center, 3.0 + k * 4.0, -PI / 2.5, PI / 2.5, 16, Color(c, c.a * (0.8 - k * 0.22)), 1.2, true)
		"scroll_ends":
			for y in [r.position.y + 3, r.end.y - 3]:
				canvas.draw_line(Vector2(r.position.x - 2, y), Vector2(r.end.x + 2, y), c.darkened(0.2), 5.0)
				canvas.draw_line(Vector2(r.position.x - 2, y - 1), Vector2(r.end.x + 2, y - 1), _col("@bg").lightened(0.2), 1.5)
		"rule":
			canvas.draw_line(Vector2(r.position.x + 18, r.position.y + 2), Vector2(r.position.x + 18, r.end.y - 4), c, 1.0)
		"header_bar":
			canvas.draw_rect(Rect2(r.position + Vector2(float(l.get("from", 10)), 0), Vector2(r.size.x - float(l.get("from", 10)), size)), c)
		"crack":
			var p := Vector2(r.end.x - rng.randf_range(20, 60), r.position.y)
			var line := PackedVector2Array([p])
			for i in 4:
				p += Vector2(rng.randf_range(-6, 6), r.size.y / 6.0)
				line.append(p)
			canvas.draw_polyline(line, c, 1.0)
		"frame":
			canvas.draw_rect(r.grow(-6), c, false, 1.5)
			canvas.draw_rect(r.grow(-8), _col(l.get("color2", "#ffffff2e")), false, 1.0)
		"notch":
			canvas.draw_line(r.position + Vector2(0, r.size.y * 0.35), r.position + Vector2(12, r.size.y * 0.35), c, 3.0)
		"tail":  # a chat-bubble tail at the bottom corner (the player's side on the right)
			var body := r
			var right := tail_right if str(l.get("side", "auto")) == "auto" else str(l.get("side")) == "right"
			var x := body.end.x - 10 if right else body.position.x + 10
			var s := 1.0 if right else -1.0
			var y := body.end.y
			canvas.draw_colored_polygon(PackedVector2Array([Vector2(x - 8 * s, y - 12), Vector2(x + 2 * s, y - 2),
				Vector2(x + 9 * s, y + 5), Vector2(x - 6 * s, y)]), _col(l.get("color", "@bg"), l, true))


# ---- SVG artwork -------------------------------------------------------------------
const ANCHORS := {"top_left": Vector2(0, 0), "top": Vector2(0.5, 0), "top_right": Vector2(1, 0),
				  "left": Vector2(0, 0.5), "center": Vector2(0.5, 0.5), "right": Vector2(1, 0.5),
				  "bottom_left": Vector2(0, 1), "bottom": Vector2(0.5, 1), "bottom_right": Vector2(1, 1)}
const STRETCH := {"stretch": StyleBoxTexture.AXIS_STRETCH_MODE_STRETCH,
				  "tile": StyleBoxTexture.AXIS_STRETCH_MODE_TILE,
				  "tile_fit": StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT}


## {"type": "svg", "file": "romance/paper.svg", ...}
##   9-slice (the default): "slice": n or [left, top, right, bottom] (the SVG's
##     corners that keep their size), "edges": "stretch" | "tile" | "tile_fit"
##     (how the sides and middle fill the bubble), "inset"
##   placed: "place": "top_left" ... "bottom_right" | "center", "size": [w, h]
##     (default: the SVG's own size), "offset": [x, y]
##   both: "recolor": {"#drawing colour": "@bg" | "$name" | "#hex"},
##     "alpha", "scale" (rasterise bigger or smaller), "fade" (whispers fade it,
##     true by default), "mirror_for_player" (flip it, and swap left and right,
##     on the player's bubbles)
func _svg(l: Dictionary) -> void:
	var tex := pack.svg_texture(str(l.get("file", "")), pack.svg_tokens(colors), l.get("recolor", {}),
								float(l.get("scale", 1.0)))
	if tex == null:
		return
	var mod := Color(1, 1, 1, float(l.get("alpha", 1.0)))
	if whisper and bool(l.get("fade", true)):
		mod.a *= float(pack.data.get("whisper_alpha", 0.75))
	var mirror := tail_right and bool(l.get("mirror_for_player", false))
	var r := _inset(l.get("inset", 0))
	if l.has("place"):
		var sz := _vec(l.get("size", [tex.get_width(), tex.get_height()]))
		var a: Vector2 = ANCHORS.get(str(l["place"]), Vector2.ZERO)
		if mirror:
			a.x = 1.0 - a.x
		var off := _vec(l.get("offset", [0, 0]))
		if mirror:
			off.x = -off.x
		var pos := r.position + (r.size - sz) * a + off
		_draw_tex(Rect2(pos, sz), mirror, func(dst: Rect2): canvas.draw_texture_rect(tex, dst, false, mod))
		return
	var sb := StyleBoxTexture.new()
	sb.texture = tex
	var sl = l.get("slice", 16)
	var m: Array = sl if sl is Array and sl.size() == 4 else [sl, sl, sl, sl]
	sb.texture_margin_left = float(m[0])
	sb.texture_margin_top = float(m[1])
	sb.texture_margin_right = float(m[2])
	sb.texture_margin_bottom = float(m[3])
	var mode: int = STRETCH.get(str(l.get("edges", "stretch")), StyleBoxTexture.AXIS_STRETCH_MODE_STRETCH)
	sb.axis_stretch_horizontal = mode
	sb.axis_stretch_vertical = mode
	sb.modulate_color = mod
	_draw_tex(r, mirror, func(dst: Rect2): canvas.draw_style_box(sb, dst))


## Draw into dst, flipped left-right if asked.
func _draw_tex(dst: Rect2, mirror: bool, draw: Callable) -> void:
	if not mirror:
		draw.call(dst)
		return
	canvas.draw_set_transform(Vector2(dst.position.x * 2 + dst.size.x, 0), 0.0, Vector2(-1, 1))
	draw.call(dst)
	canvas.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

