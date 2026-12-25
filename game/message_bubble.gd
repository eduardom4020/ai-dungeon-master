class_name MessageBubble
extends MarginContainer
## One speaker's block in one bubble (playtest Dec 23). The sentences of a
## message that share a delivery (normal, whisper, thought, /dm answer) are
## one paragraph here. Each sentence is still a Bubble of its own, with its
## own reveal, voice sync, links and sounds, but it writes into this bubble's
## label (Bubble.host), wrapped in its own reveal effect.
##
## The bubble isn't there until its first sentence starts appearing. It then
## grows with the text like a text area: wider along the first line, then a
## line taller each time the text wraps. A sentence's text joins the label
## only when it starts, so no empty bubble or blank line waits ahead of it.

signal grew   ## it got taller: the chat keeps its last line in view

var look_key := ""          ## the delivery its sentences share
var segments: Array = []    ## [Bubble], in order
var label: RichTextLabel
var _w := 0.0               ## the text's drawn width (px), easing toward the target
var _h := 0.0               ## the text's drawn height
var _seed := 0


func _init() -> void:
	label = RichTextLabel.new()
	label.bbcode_enabled = true
	label.fit_content = false     # the height follows the text shown, not all of it
	label.scroll_active = false
	label.clip_contents = false   # letters that rise or weave in may step outside a little
	label.mouse_filter = Control.MOUSE_FILTER_PASS
	label.meta_underlined = false
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	label.size_flags_vertical = Control.SIZE_EXPAND_FILL
	add_child(label)
	visible = false
	mouse_filter = Control.MOUSE_FILTER_PASS
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	set_process(false)


## A sentence joins (already set up with this as its host).
func add(seg: Bubble) -> void:
	if segments.is_empty():
		_seed = seg._seed
		label.meta_clicked.connect(func(meta): seg.link_clicked.emit(str(meta)))
	segments.append(seg)
	add_child(seg)  # hidden: it only runs its reveal; containers skip hidden children
	restyle()


## The look (padding, colours, layers) comes from the first sentence.
func restyle() -> void:
	if segments.is_empty():
		return
	var pad: Array = segments[0].shape().get("padding", [20, 12])
	if pad.size() == 2:
		pad = [pad[0], pad[1], pad[0], pad[1]]
	add_theme_constant_override("margin_left", int(pad[0]))
	add_theme_constant_override("margin_top", int(pad[1]))
	add_theme_constant_override("margin_right", int(pad[2]))
	add_theme_constant_override("margin_bottom", int(pad[3]))
	queue_redraw()


func _started() -> Array:
	return segments.filter(func(s): return is_instance_valid(s) and (s.is_revealing or s.is_done))


## The label holds the sentences that have started, each in its own reveal.
func rebuild() -> void:
	var parts: Array = []
	for s in _started():
		parts.append(s._decorate(s.text))
	label.text = " ".join(parts)
	visible = not parts.is_empty()
	set_process(visible)


func _m(side: String) -> float:
	return float(get_theme_constant("margin_" + side))


## Where the text has got to: the width of the first line so far (all of the
## label's width once it wraps) and the height down to the line being shown.
func _target() -> Vector2:
	var full := label.size.x
	if full <= 1.0 or label.get_total_character_count() == 0:
		return Vector2(_w, _h)
	var plain := ""
	var p := 0.0
	var off := 0
	for s in _started():
		var n: int = s.char_count()
		plain += ("" if plain == "" else " ") + s.text
		p = off + s.shown_chars()
		off += n + 1
	var at := int(ceil(p))
	var line := label.get_character_line(clampi(at - 1, 0, label.get_total_character_count() - 1))
	line = maxi(line, 0)
	var h: float = label.get_line_offset(line + 1) if line + 1 < label.get_line_count() else float(label.get_content_height())
	var w := full
	if line == 0:
		var italic := look_key in ["whisper", "thought", "ooc"]
		var font := label.get_theme_font("italics_font" if italic else "normal_font")
		var fs := label.get_theme_font_size("italics_font_size" if italic else "normal_font_size")
		w = minf(full, font.get_string_size(plain.substr(0, at), HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x + 3.0)
	return Vector2(w, h)


func _process(delta: float) -> void:
	if not visible:
		set_process(false)
		return
	var t := _target()
	var revealing: bool = segments.any(func(s): return is_instance_valid(s) and s.is_revealing)
	if revealing:  # it eases open as the letters arrive
		var k := minf(1.0, delta * 16.0)
		_w = t.x if absf(t.x - _w) < 0.5 else lerpf(_w, t.x, k)
		_h = t.y if absf(t.y - _h) < 0.5 else lerpf(_h, t.y, k)
	else:          # all there (history, or a click): at once
		_w = t.x
		_h = t.y
	var mh := ceilf(_h + _m("top") + _m("bottom"))
	if mh != custom_minimum_size.y:
		var taller := mh > custom_minimum_size.y
		custom_minimum_size.y = mh
		if taller:
			grew.emit()
	queue_redraw()
	if not revealing and _w == t.x and _h == t.y and label.size.x > 1.0:
		set_process(false)


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED:
		queue_redraw()
		if visible:
			set_process(true)  # a new width wraps the text again


func _draw() -> void:
	if segments.is_empty() or not is_instance_valid(segments[0]):
		return
	var s: Bubble = segments[0]
	if s.pack == null:
		return
	var painter := StylePainter.new()
	painter.canvas = self
	painter.rect = Rect2(Vector2.ZERO, Vector2(minf(size.x, _w + _m("left") + _m("right")), size.y))
	painter.colors = s._colors()
	painter.pack = s.pack
	painter.whisper = s.style == "whisper"
	painter.tail_right = false
	painter.rng = RandomNumberGenerator.new()
	painter.rng.seed = _seed  # the same hand-drawn wobble every time it's redrawn
	painter.paint(s.shape().get("layers", []))
