class_name SuggestionCard
extends Control
## One suggested action (SuggestionBar): a small card with a pointed left
## edge, its number, and the action. Drawn in the theme's button colours,
## with a soft gradient border that turns to the accent while hovered.
## Hovered, it slides a little to the left (pulled from the deck); left, it
## slides back.

signal chosen

const TIP := 11.0        # the pointed edge's depth
const SLIDE := 10.0      # how far it slides out when hovered
const RADIUS := 8.0

var pack: ThemePack
var number := 1
var label := ""
var reduced_motion := false
var shift := 0.0:        # 0 at rest, 1 pulled out
	set(v):
		shift = v
		queue_redraw()
var _hover := false
var _tween: Tween


func _ready() -> void:
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_entered.connect(func(): _slide(true))
	mouse_exited.connect(func(): _slide(false))
	custom_minimum_size = _measure()


func _fs() -> int:
	return maxi(11, (pack.size() - 3) if pack else 14)


func _font() -> Font:
	return pack.fonts["body"] if pack else get_theme_default_font()


func _measure() -> Vector2:
	var w := _font().get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, _fs()).x
	return Vector2(SLIDE + TIP + 30.0 + w + 14.0, maxf(30.0, _fs() + 16.0))


func _slide(on: bool) -> void:
	_hover = on
	if _tween and _tween.is_valid():
		_tween.kill()
	if reduced_motion:
		shift = 0.0
		queue_redraw()
		return
	_tween = create_tween()
	_tween.tween_property(self, "shift", 1.0 if on else 0.0, 0.14).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		accept_event()
		chosen.emit()


## The tag outline: a point on the left, rounded corners on the right.
func _outline(x0: float) -> PackedVector2Array:
	var h := size.y
	var w := size.x - SLIDE + x0  # the card keeps its width as it slides
	var pts := PackedVector2Array([Vector2(x0, h / 2.0), Vector2(x0 + TIP, 0)])
	for c in [[Vector2(w - RADIUS, RADIUS), -PI / 2], [Vector2(w - RADIUS, h - RADIUS), 0.0]]:
		for k in 7:
			var a: float = c[1] + k * (PI / 2) / 6
			pts.append(c[0] + Vector2(cos(a), sin(a)) * RADIUS)
	pts.append(Vector2(x0 + TIP, h))
	return pts


func _draw() -> void:
	if pack == null:
		return
	var cols := pack.button_colors("hover" if _hover else "normal")
	var x0 := SLIDE * (1.0 - shift)  # at rest it sits right; hovered it moves left
	var pts := _outline(x0)
	var bg: Color = cols["bg"]
	var fill := PackedColorArray()
	var edge := PackedColorArray()
	var accent: Color = cols["accent"]
	var border: Color = cols["border"]
	for p in pts:
		var k := p.y / maxf(size.y, 1.0)
		fill.append(bg.lightened(0.05).lerp(bg.darkened(0.03), k))
		var top: Color = accent if _hover else border.lightened(0.18)
		edge.append(Color(top, 0.95).lerp(Color(border, 0.4), k))
	draw_polygon(pts, fill)
	var loop := pts.duplicate()
	loop.append(pts[0])
	draw_polyline_colors(loop, edge, 1.2, true)
	# the number, in a small accent circle
	var c := Vector2(x0 + TIP + 12.0, size.y / 2.0)
	draw_circle(c, 9.0, Color(accent, 0.92), true, -1.0, true)
	var ink := Color.BLACK if accent.get_luminance() > 0.55 else Color.WHITE
	var nfs := maxi(10, _fs() - 3)
	var ns := str(number)
	var nw := _font().get_string_size(ns, HORIZONTAL_ALIGNMENT_LEFT, -1, nfs).x
	draw_string(_font(), c + Vector2(-nw / 2.0, nfs * 0.36), ns, HORIZONTAL_ALIGNMENT_LEFT, -1, nfs, ink)
	# the action
	draw_string(_font(), Vector2(x0 + TIP + 26.0, size.y / 2.0 + _fs() * 0.36), label, HORIZONTAL_ALIGNMENT_LEFT, -1,
				_fs(), cols["text"])
