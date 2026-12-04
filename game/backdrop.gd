class_name Backdrop
extends Control
## The window's background, from the theme's "background": a colour, then a
## list of layers drawn in order. No theme is written here; see
## game/themes/README.md for every layer type and its parameters:
##   scanlines, grid, grain, vignette, glow_spots, corner_glows,
##   perspective_grid, planks, scratches, spots, mountains, stars,
##   constellations, compass, embers, svg

var pack: ThemePack


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)  # anchors alone left it 0x0
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED  # tiled SVG layers


func set_pack(p: ThemePack) -> void:
	pack = p
	queue_redraw()


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED:
		queue_redraw()


func _c(v, alpha := -1.0) -> Color:
	var s := str(v)
	var c := Color(str(pack.data.get("palette", {}).get(s.substr(1), "#ff00ff"))) if s.begins_with("$") else Color(s)
	if alpha >= 0:
		c.a = alpha
	return c


## A list of colours, or "$name" for a list kept in the palette.
func _list(v) -> Array:
	if v is Array:
		return v if not v.is_empty() else ["#ffffff"]
	var s := str(v)
	if s.begins_with("$"):
		var p = pack.data.get("palette", {}).get(s.substr(1), null)
		if p is Array and not p.is_empty():
			return p
	return [s]


func _draw() -> void:
	if pack == null:
		return
	var bg: Dictionary = pack.data.get("background", {})
	var base := Color(str(bg.get("color", "#111111")))
	draw_rect(Rect2(Vector2.ZERO, size), base)
	var g := RandomNumberGenerator.new()
	g.seed = int(bg.get("seed", 7))
	for layer in bg.get("layers", []):
		if layer is Dictionary:
			_layer(layer, base, g)


func _layer(l: Dictionary, base: Color, g: RandomNumberGenerator) -> void:
	var col := _c(l.get("color", "#ffffff"), float(l.get("alpha", 0.3)))
	var count := int(l.get("count", 50))
	match str(l.get("type", "")):
		"scanlines":
			var y := 0.0
			while y < size.y:
				draw_line(Vector2(0, y), Vector2(size.x, y), col)
				y += float(l.get("spacing", 3))
		"grid":
			var step := float(l.get("spacing", 80))
			if bool(l.get("vertical", true)):
				var x := 0.0
				while x < size.x:
					draw_line(Vector2(x, 0), Vector2(x, size.y), col)
					x += step
			if bool(l.get("horizontal", true)):
				var y := 0.0
				while y < size.y:
					draw_line(Vector2(0, y), Vector2(size.x, y), col)
					y += step
		"grain":
			var a: Array = l.get("alpha_range", [0.3, 0.9])
			for i in count:
				draw_rect(Rect2(Vector2(g.randf() * size.x, g.randf() * size.y), Vector2(1.5, 1.5)),
						  Color(col, g.randf_range(float(a[0]), float(a[1]))))
		"vignette":
			for k in 12:
				draw_rect(Rect2(Vector2.ZERO, size).grow(-k * 6), Color(0, 0, 0, float(l.get("strength", 0.035))), false, 12.0 + k * 10)
		"glow_spots":
			var colors: Array = _list(l.get("colors", [l.get("color", "#ffffff")]))
			for i in count:
				var c := _c(colors[i % colors.size()])
				var p := Vector2(g.randf() * size.x, g.randf() * size.y)
				var rad := float(l.get("radius", 260))
				for k in 6:
					draw_circle(p, rad - k * rad / 6.5, Color(c, float(l.get("alpha", 0.03)) + k * float(l.get("step", 0.012))))
		"corner_glows":
			var corners := {"top_left": Vector2.ZERO, "top_right": Vector2(size.x, 0), "bottom_left": Vector2(0, size.y),
							"bottom_right": size}
			var cg: Dictionary = l.get("colors", {})
			var rad := float(l.get("radius", 420))
			for key in cg:
				if corners.has(key):
					var c := _c(cg[key])
					for k in 8:
						draw_circle(corners[key], rad - k * rad / 9.3, Color(c, 0.018 + k * 0.006))
		"perspective_grid":
			var horizon := size.y * float(l.get("horizon", 0.55))
			for k in 12:
				var y := horizon + pow(k / 11.0, 1.8) * (size.y - horizon)
				draw_line(Vector2(0, y), Vector2(size.x, y), Color(col, col.a * (0.8 + k * 0.1)), 1.0)
			for k in range(-12, 13):
				var x := size.x / 2 + k * 70.0
				draw_line(Vector2(size.x / 2 + k * 8.0, horizon), Vector2(x + (x - size.x / 2) * 1.5, size.y), col, 1.0)
			draw_rect(Rect2(0, 0, size.x, horizon), _c(l.get("sky", "#0d001f"), float(l.get("sky_alpha", 0.4))))
		"planks":
			var y := 0.0
			var lo := float(l.get("min", 60))
			var hi := float(l.get("max", 90))
			while y < size.y:
				var h := g.randf_range(lo, hi)
				draw_rect(Rect2(0, y, size.x, h), base.lightened(g.randf_range(-0.06, 0.06)))
				for k in 7:
					var gy := y + g.randf() * h
					draw_line(Vector2(0, gy), Vector2(size.x, gy + g.randf_range(-6, 6)), col, 1.0)
				draw_line(Vector2(0, y), Vector2(size.x, y), Color(0, 0, 0, 0.5), 2.0)
				y += h
		"scratches":
			for i in count:
				var p := Vector2(g.randf() * size.x, g.randf() * size.y)
				draw_line(p, p + Vector2(g.randf_range(-60, 60), g.randf_range(-4, 4)), col, 1.0)
		"spots":
			var sz: Array = l.get("size", [10, 40])
			for i in count:
				draw_circle(Vector2(g.randf() * size.x, g.randf() * size.y), g.randf_range(float(sz[0]), float(sz[1])), col)
		"mountains":
			for layer_i in int(l.get("layers", 3)):
				var pts := PackedVector2Array([Vector2(0, size.y)])
				var y0 := size.y * (0.45 + layer_i * 0.15)
				var x := 0.0
				while x <= size.x + 40:
					pts.append(Vector2(x, y0 - absf(sin(x / (140 + layer_i * 60) + layer_i)) * (120 - layer_i * 30) + g.randf_range(-6, 6)))
					x += 40
				pts.append(Vector2(size.x, size.y))
				draw_colored_polygon(pts, Color(col.lightened(0.05 * layer_i), 0.35 + layer_i * 0.15))
		"stars":
			var sz: Array = l.get("size", [0.6, 2.2])
			for i in count:
				draw_circle(Vector2(g.randf() * size.x, g.randf() * size.y), g.randf_range(float(sz[0]), float(sz[1])),
							Color(col, g.randf_range(0.3, 0.9)))
		"constellations":
			for i in count:
				var prev := Vector2(g.randf() * size.x, g.randf() * size.y)
				for k in 5:
					var q := prev + Vector2(g.randf_range(-70, 70), g.randf_range(-50, 50))
					draw_line(prev, q, Color(col, 0.18), 1.0)
					draw_circle(q, 2.0, Color(col, 0.7))
					prev = q
		"compass":
			var c := Vector2(size.x * float(l.get("x", 0.9)), size.y * float(l.get("y", 0.82)))
			for k in 8:
				var a := TAU * k / 8
				draw_line(c, c + Vector2(cos(a), sin(a)) * (70 if k % 2 == 0 else 40), col, 2.0)
			draw_arc(c, 50, 0, TAU, 48, col, 1.5)
		"svg":
			_svg(l)
		"embers":
			var area: Array = l.get("area", [0.6, 0.7])  # the share of the window they float in, from the top-left
			for i in count:
				draw_circle(Vector2(g.randf() * size.x * float(area[0]), g.randf() * size.y * float(area[1])),
							g.randf_range(0.8, 2.0), Color(col, g.randf_range(0.2, 0.7)))


## {"type": "svg", "file": ..., "mode": "tile" | "stretch" | "cover" | "place",
##  "place": "bottom_right" (with mode "place"), "size": [w, h], "offset": [x, y],
##  "scale", "alpha", "recolor"}. In the SVG, "@window" is the background colour.
func _svg(l: Dictionary) -> void:
	var tex := pack.svg_texture(str(l.get("file", "")), pack.svg_tokens({"bg": str(pack.data.get("background", {}).get("color", "#111111"))}),
								l.get("recolor", {}), float(l.get("scale", 1.0)))
	if tex == null:
		return
	var mod := Color(1, 1, 1, float(l.get("alpha", 1.0)))
	var tsz := Vector2(tex.get_width(), tex.get_height())
	match str(l.get("mode", "tile")):
		"stretch":
			draw_texture_rect(tex, Rect2(Vector2.ZERO, size), false, mod)
		"cover":  # fill the window, keeping the drawing's proportions (cropped at the edges)
			var k := maxf(size.x / tsz.x, size.y / tsz.y)
			draw_texture_rect(tex, Rect2((size - tsz * k) / 2, tsz * k), false, mod)
		"place":
			var sz := Vector2(float(l.get("size", [tsz.x, tsz.y])[0]), float(l.get("size", [tsz.x, tsz.y])[1]))
			var a: Vector2 = StylePainter.ANCHORS.get(str(l.get("place", "center")), Vector2(0.5, 0.5))
			var off: Array = l.get("offset", [0, 0])
			draw_texture_rect(tex, Rect2((size - sz) * a + Vector2(float(off[0]), float(off[1])), sz), false, mod)
		_:
			draw_texture_rect(tex, Rect2(Vector2.ZERO, size), true, mod)

