class_name PromptFlight
extends Control
## The sent text's flight (main.gd, on submit): the prompt box shrinks into a
## circle at the bottom centre while its text fades, an accent ring sweeping
## round it, then the circle arcs up into the chat and opens into the
## player's new bubble, which fades in as the flight fades out.

signal landed

const DURATION := 0.8
const SPLIT := 0.4       # the first part: shrinking into the circle

var from: Rect2
var to: Rect2
var text := ""
var from_bg := Color.WHITE
var to_bg := Color.WHITE
var accent := Color.WHITE
var ink := Color.BLACK
var from_radius := 22.0
var font: Font
var font_size := 16
var t := 0.0:
	set(v):
		t = v
		queue_redraw()


func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	z_index = 100


## prompt: the (emptied) prompt box, hidden while its text flies, back after.
func fly(bubble: Control, prompt: Control = null) -> void:
	var tw := create_tween()
	tw.tween_property(self, "t", 1.0, DURATION).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	var fade := bubble.create_tween()  # the real bubble appears as the flight lands (its own tween: this node goes)
	fade.tween_interval(DURATION * 0.75)
	fade.tween_property(bubble, "modulate:a", 1.0, DURATION * 0.3)
	if prompt:
		prompt.modulate.a = 0.0
		var back := prompt.create_tween()
		back.tween_interval(DURATION * 0.72)
		back.tween_property(prompt, "modulate:a", 1.0, DURATION * 0.35)
	await tw.finished
	landed.emit()
	queue_free()


func _circle() -> Rect2:
	var c := Vector2(from.get_center().x, from.end.y - 26.0)
	return Rect2(c - Vector2(22, 22), Vector2(44, 44))


func _draw() -> void:
	var off := -get_global_rect().position
	var mid := _circle()
	var r: Rect2
	var rad: float
	var col: Color
	var a := 1.0
	if t < SPLIT:
		var k := _ease(t / SPLIT)
		r = Rect2(from.position.lerp(mid.position, k), from.size.lerp(mid.size, k))
		rad = lerpf(from_radius, 22.0, k)
		col = from_bg
	else:
		var k := _ease((t - SPLIT) / (1.0 - SPLIT))
		var p0 := mid.get_center()
		var p2 := to.get_center()
		var p1 := Vector2(lerpf(p0.x, p2.x, 0.15), p2.y + (p0.y - p2.y) * 0.25) + Vector2(-60, 0)  # an arc, not a line
		var c := p0.lerp(p1, k).lerp(p1.lerp(p2, k), k)
		var sz := mid.size.lerp(to.size, k)
		r = Rect2(c - sz / 2.0, sz)
		rad = lerpf(22.0, 14.0, k)
		col = from_bg.lerp(to_bg, k)
		a = 1.0 - clampf((k - 0.75) / 0.25, 0.0, 1.0)
	r.position += off
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(col, col.a * a)
	sb.set_corner_radius_all(int(minf(rad, minf(r.size.x, r.size.y) / 2.0)))
	sb.border_color = Color(accent, 0.6 * a)
	sb.set_border_width_all(1)
	sb.anti_aliasing = true
	sb.shadow_color = Color(0, 0, 0, 0.22 * a)
	sb.shadow_size = 10
	draw_style_box(sb, r)
	if t < SPLIT:
		# the text fades out as the box closes
		var ta := 1.0 - clampf(t / (SPLIT * 0.55), 0.0, 1.0)
		if ta > 0.0 and font:
			var line := text.split("\n")[0]
			draw_string(font, r.position + Vector2(20, r.size.y / 2.0 + font_size * 0.35), line, HORIZONTAL_ALIGNMENT_LEFT,
						maxf(r.size.x - 40.0, 0.0), font_size, Color(ink, ta))
		# a ring sweeping round the circle as it forms
		var k2 := clampf(t / SPLIT, 0.0, 1.0)
		if k2 > 0.5:
			var start := t * 14.0
			draw_arc(r.get_center(), r.size.x / 2.0 + 5.0, start, start + PI * 1.4 * (k2 - 0.5) * 2.0, 32,
					 Color(accent, 0.9), 2.0, true)
	elif t < SPLIT + 0.12:
		var start := t * 14.0
		draw_arc(r.get_center(), minf(r.size.x, r.size.y) / 2.0 + 5.0, start, start + PI * 1.4, 32,
				 Color(accent, 0.9 * (1.0 - (t - SPLIT) / 0.12)), 2.0, true)


func _ease(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)
