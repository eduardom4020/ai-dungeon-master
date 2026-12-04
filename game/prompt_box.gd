class_name PromptBox
extends Control
## The player's input, like a modern AI chat's prompt: a box floating at
## the bottom centre of the chat column, with a soft shadow and a round send
## button.
## - It starts compact. As the player types, it widens to follow the text,
##   up to the column's margins.
## - Past that, or after a line break (Shift+Enter), it grows taller like a
##   text area, up to MAX_LINES lines, and then scrolls.
## - Enter sends. main.gd then flies the text to the chat (PromptFlight).
## Its look comes from the theme (ThemePack.prompt_box: layers, SVG included).

signal submitted(text: String)

const SIDE := 20.0       # room to the column's edges
const TOP := 10.0
const BOTTOM := 14.0
const PAD_X := 20.0
const PAD_Y := 9.0
const SEND := 34.0
const MAX_LINES := 8

var pack: ThemePack
var edit: TextEdit
var frame: Control
var send: Control
var reduced_motion := false
var _w := 0.0            # the box's width now (it eases toward _goal_w)
var _goal_w := 0.0
var _h := 0.0
var _goal_h := 0.0


func _init() -> void:
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame = Control.new()
	frame.mouse_filter = Control.MOUSE_FILTER_PASS
	frame.draw.connect(_draw_frame)
	frame.gui_input.connect(func(e):
		if e is InputEventMouseButton and e.pressed:
			edit.grab_focus())
	add_child(frame)
	edit = TextEdit.new()
	edit.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	edit.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	edit.placeholder_text = "What do you do?"
	edit.tooltip_text = "Enter sends · Shift+Enter starts a new line · /dm asks the DM out of character"
	edit.scroll_fit_content_height = false
	edit.caret_blink = true
	for st in ["normal", "focus", "read_only"]:
		edit.add_theme_stylebox_override(st, StyleBoxEmpty.new())
	edit.text_changed.connect(_relayout)
	edit.gui_input.connect(_on_key)
	edit.focus_entered.connect(frame.queue_redraw)
	edit.focus_exited.connect(frame.queue_redraw)
	frame.add_child(edit)
	send = Control.new()
	send.custom_minimum_size = Vector2(SEND, SEND)
	send.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	send.tooltip_text = "Send (Enter)"
	send.draw.connect(_draw_send)
	send.gui_input.connect(func(e):
		if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
			_submit())
	frame.add_child(send)


func set_pack(p: ThemePack) -> void:
	pack = p
	edit.add_theme_color_override("font_color", p.input_text())
	edit.add_theme_color_override("font_placeholder_color", Color(p.input_text(), 0.5))
	edit.add_theme_color_override("caret_color", p.col("accent", "#ffffff"))
	edit.add_theme_color_override("selection_color", Color(p.col("accent", "#ffffff"), 0.3))
	edit.add_theme_font_size_override("font_size", p.size())
	_relayout()
	frame.queue_redraw()


## Put text in the prompt (a suggested action), the caret at its end.
func set_text(t: String) -> void:
	edit.text = t
	edit.set_caret_line(edit.get_line_count() - 1)
	edit.set_caret_column(edit.get_line(edit.get_line_count() - 1).length())
	_relayout()
	edit.grab_focus()


func clear() -> void:
	edit.text = ""
	_relayout()


func grab_input_focus() -> void:
	edit.grab_focus()


## Where the box is on screen now (the flight to the chat starts here).
func box_rect() -> Rect2:
	return frame.get_global_rect()


func radius() -> float:
	var r := float(pack.data.get("prompt", {}).get("radius", 22)) if pack else 22.0
	return minf(r, _h / 2.0)


# ---- typing ------------------------------------------------------------------------
func _on_key(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and (e.keycode == KEY_ENTER or e.keycode == KEY_KP_ENTER):
		if e.shift_pressed:
			return  # TextEdit adds the line break
		edit.accept_event()
		_submit()


func _submit() -> void:
	var t := edit.text.strip_edges()
	if t != "":
		submitted.emit(t)


# ---- size: wider first, then taller ------------------------------------------------
func _avail() -> float:
	return maxf(200.0, size.x - 2.0 * SIDE)


func _min_w() -> float:
	return minf(clampf(_avail() * 0.5, 380.0, 620.0), _avail())


func _relayout() -> void:
	if edit == null:
		return
	var font := edit.get_theme_font("font")
	var fs := edit.get_theme_font_size("font_size")
	var lines := edit.text.split("\n")
	var longest := 0.0
	for l in lines:
		longest = maxf(longest, font.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x)
	if edit.text == "":
		longest = font.get_string_size(edit.placeholder_text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var chrome := PAD_X * 2.0 + SEND + 10.0 + 12.0
	var want := longest + chrome
	if lines.size() > 1:
		want = _avail()  # a line break: a full-width text area
	_goal_w = clampf(want, _min_w(), _avail())
	# how many lines at that width (word wrap, estimated; TextEdit's own count once settled)
	var inner := _goal_w - chrome + 12.0
	var n := 0
	for l in lines:
		n += maxi(1, int(ceil(font.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x / maxf(inner, 1.0) - 0.02)))
	if absf(_w - _goal_w) < 1.0 and edit.get_line_count() > 0:
		n = maxi(n, edit.get_total_visible_line_count())
	var lh := float(edit.get_line_height())
	_goal_h = PAD_Y * 2.0 + lh * clampi(n, 1, MAX_LINES) + 2.0
	_goal_h = maxf(_goal_h, SEND + 10.0)
	if _w == 0.0 or reduced_motion:
		_w = _goal_w
		_h = _goal_h
	custom_minimum_size.y = _goal_h + TOP + BOTTOM
	set_process(true)
	_place()


func _process(_dt: float) -> void:
	_w = lerpf(_w, _goal_w, 0.3)
	_h = lerpf(_h, _goal_h, 0.3)
	if absf(_w - _goal_w) < 0.5 and absf(_h - _goal_h) < 0.5:
		_w = _goal_w
		_h = _goal_h
		set_process(false)
		_relayout_settled()
	_place()


func _relayout_settled() -> void:
	# with the final width, TextEdit's own wrapped line count is exact
	var n := edit.get_total_visible_line_count()
	var lh := float(edit.get_line_height())
	var h := maxf(PAD_Y * 2.0 + lh * clampi(n, 1, MAX_LINES) + 2.0, SEND + 10.0)
	if absf(h - _goal_h) > 1.0:
		_goal_h = h
		custom_minimum_size.y = _goal_h + TOP + BOTTOM
		set_process(true)


func _place() -> void:
	frame.position = Vector2((size.x - _w) / 2.0, TOP)
	frame.size = Vector2(_w, _h)
	edit.position = Vector2(PAD_X - 4.0, PAD_Y - 2.0)
	edit.size = Vector2(_w - PAD_X - SEND - 14.0, _h - PAD_Y * 2.0 + 4.0)
	var one_line := _h < SEND + 24.0
	send.position = Vector2(_w - SEND - 7.0, (_h - SEND) / 2.0 if one_line else _h - SEND - 7.0)
	send.size = Vector2(SEND, SEND)
	frame.queue_redraw()
	send.queue_redraw()


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED:
		_relayout()


# ---- drawing -----------------------------------------------------------------------
func _draw_frame() -> void:
	if pack == null:
		return
	var r := Rect2(Vector2.ZERO, frame.size)
	var shadow := StyleBoxFlat.new()  # floating: a soft shadow under it
	shadow.bg_color = Color(0, 0, 0, 0)
	shadow.shadow_color = Color(0, 0, 0, 0.28)
	shadow.shadow_size = 18
	shadow.shadow_offset = Vector2(0, 5)
	shadow.set_corner_radius_all(int(radius()))
	shadow.anti_aliasing = true
	frame.draw_style_box(shadow, r)
	frame.draw_style_box(pack.prompt_box(edit.has_focus(), radius()), r)


func _draw_send() -> void:
	if pack == null:
		return
	var on := edit.text.strip_edges() != ""
	var accent := pack.col("accent", "#ffffff")
	var c := Vector2(SEND, SEND) / 2.0
	var fill := accent if on else Color(pack.input_text(), 0.14)
	send.draw_circle(c, SEND / 2.0, fill, true, -1.0, true)
	var ink := (Color.BLACK if accent.get_luminance() > 0.55 else Color.WHITE) if on else Color(pack.input_text(), 0.45)
	send.draw_line(c + Vector2(0, 8), c + Vector2(0, -8), ink, 2.2, true)       # an arrow up
	send.draw_polyline(PackedVector2Array([c + Vector2(-6, -2), c + Vector2(0, -8), c + Vector2(6, -2)]), ink, 2.2, true)
