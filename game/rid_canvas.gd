class_name RidCanvas
extends RefCounted
## The few drawing calls StylePainter makes, on a canvas item RID instead of
## a CanvasItem: a StyleBox (LayerBox) is drawn with an RID only.

var rid: RID


func _init(r: RID) -> void:
	rid = r


func draw_line(a: Vector2, b: Vector2, c: Color, width := -1.0, aa := false) -> void:
	RenderingServer.canvas_item_add_line(rid, a, b, c, width, aa)


func draw_polyline(pts: PackedVector2Array, c: Color, width := -1.0, aa := false) -> void:
	if pts.size() >= 2:
		RenderingServer.canvas_item_add_polyline(rid, pts, PackedColorArray([c]), width, aa)


func draw_polyline_colors(pts: PackedVector2Array, cols: PackedColorArray, width := -1.0, aa := false) -> void:
	if pts.size() >= 2:
		RenderingServer.canvas_item_add_polyline(rid, pts, cols, width, aa)


func draw_colored_polygon(pts: PackedVector2Array, c: Color) -> void:
	if pts.size() >= 3:
		RenderingServer.canvas_item_add_polygon(rid, pts, PackedColorArray([c]))


func draw_polygon(pts: PackedVector2Array, cols: PackedColorArray) -> void:
	if pts.size() >= 3:
		RenderingServer.canvas_item_add_polygon(rid, pts, cols)


func draw_rect(r: Rect2, c: Color, filled := true, width := -1.0) -> void:
	if filled:
		RenderingServer.canvas_item_add_rect(rid, r, c)
	else:
		var p := PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y), r.position])
		draw_polyline(p, c, width)


func draw_circle(pos: Vector2, radius: float, c: Color, filled := true, width := -1.0, aa := false) -> void:
	if filled:
		RenderingServer.canvas_item_add_circle(rid, pos, radius, c, aa)
	else:
		draw_arc(pos, radius, 0, TAU, 32, c, width, aa)


func draw_arc(center: Vector2, radius: float, a0: float, a1: float, n: int, c: Color, width := -1.0, aa := false) -> void:
	var pts := PackedVector2Array()
	for i in n + 1:
		var a := lerpf(a0, a1, float(i) / n)
		pts.append(center + Vector2(cos(a), sin(a)) * radius)
	draw_polyline(pts, c, width, aa)


func draw_texture_rect(tex: Texture2D, r: Rect2, tile: bool, modulate := Color.WHITE, _transpose := false) -> void:
	RenderingServer.canvas_item_add_texture_rect(rid, r, tex.get_rid(), tile, modulate)


func draw_style_box(sb: StyleBox, r: Rect2) -> void:
	sb.draw(rid, r)


func draw_set_transform(pos: Vector2, rot := 0.0, scale := Vector2.ONE) -> void:
	RenderingServer.canvas_item_add_set_transform(rid, Transform2D(rot, scale, 0.0, pos))
