class_name SuggestionBar
extends VBoxContainer
## Suggested actions (phase 6): a small stack of numbered cards beside the
## prompt, under a tiny "suggestions" label, on a soft see-through backdrop
## so they stand apart from the story behind them. Only after a turn in an
## action moment (poc/suggestions.py).
## - A click puts the action in the prompt, in the first person, to send or
##   edit: it is never sent directly.
## - They fade away while the player is typing, and come back when the
##   prompt is empty again (a picked one too). A sent turn removes them.
## Each card has a pointed left edge, and slides a little to the left while
## hovered, then back, like a card pulled from a deck (SuggestionCard).

signal picked(text: String)

const PAD := 10.0          # the backdrop's margin around the stack

var pack: ThemePack
var reduced_motion := false
var shown: Array = []      # the actions offered this turn [{label, text}] (kept while hidden by typing)
var anchor: Callable       # -> Rect2: the prompt box (main.gd); the stack sits beside it, or above it
var room_right: Callable   # -> float: how far right the stack may go (the chat's right edge)
var typing := false        # the prompt has text: the cards step aside
var _title: Label
var _fade: Tween


func _init() -> void:
	top_level = true
	z_index = 20
	alignment = BoxContainer.ALIGNMENT_END
	add_theme_constant_override("separation", 6)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false


func set_pack(p: ThemePack) -> void:
	pack = p
	queue_redraw()


func cards() -> Array:
	return get_children().filter(func(c): return c is SuggestionCard)


func show_actions(actions: Array) -> void:
	clear()
	if actions.is_empty():
		return
	shown = actions.duplicate()
	_title = Label.new()
	_title.text = "suggestions"
	_title.size_flags_horizontal = Control.SIZE_SHRINK_END
	_title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if pack:
		# small, but clear in every theme: the most readable of the theme's
		# colours on its window, with a halo of the window around the letters
		var win := Color(str(pack.data.get("background", {}).get("color", "#111111")))
		var best := pack.name_color()
		for c in [pack.col("accent", "#ffffff"), pack.col("text", "#eeeeee"), pack.name_color()]:
			if ThemePack._contrast(c, win) > ThemePack._contrast(best, win):
				best = c
		if ThemePack._contrast(best, win) < 4.5:
			best = Color.WHITE if win.get_luminance() < 0.5 else Color.BLACK
		_title.add_theme_font_size_override("font_size", maxi(12, pack.size() - 3))
		_title.add_theme_font_override("font", pack.fonts["bold"])  # not the title font: some are scripts
		_title.add_theme_color_override("font_color", best)
		_title.add_theme_color_override("font_outline_color", Color(win, 0.85))
		_title.add_theme_constant_override("outline_size", 6)
	add_child(_title)
	var i := 0
	for a in actions:
		i += 1
		var c := SuggestionCard.new()
		c.pack = pack
		c.number = i
		c.label = str(a.get("label", ""))
		c.reduced_motion = reduced_motion
		c.tooltip_text = tr("Put \"%s\" in your prompt, to send or change") % str(a.get("text", ""))
		c.size_flags_horizontal = Control.SIZE_SHRINK_END
		var text := str(a.get("text", ""))
		c.chosen.connect(func(): picked.emit(text))
		add_child(c)
	_update(true)


## Sent a turn: the cards go for good.
func clear() -> void:
	for c in get_children():
		remove_child(c)
		c.queue_free()
	shown = []
	visible = false


## The prompt has text (true) or is empty again (false).
func set_typing(on: bool) -> void:
	if on == typing:
		return
	typing = on
	_update(false)


func _update(entering: bool) -> void:
	var want := not shown.is_empty() and not typing
	if _fade and _fade.is_valid():
		_fade.kill()
	if want:
		visible = true
		_follow()
		if reduced_motion:
			modulate.a = 1.0
		elif entering:  # the cards arrive one after the other
			modulate.a = 1.0
			var k := 0
			for c in get_children():
				c.modulate.a = 0.0
				var t := c.create_tween()
				t.tween_interval(0.07 * k)
				t.tween_property(c, "modulate:a", 1.0, 0.22)
				k += 1
		else:
			_fade = create_tween()
			_fade.tween_property(self, "modulate:a", 1.0, 0.15)
	elif visible:
		if reduced_motion:
			visible = false
		else:
			_fade = create_tween()
			_fade.tween_property(self, "modulate:a", 0.0, 0.12)
			_fade.tween_callback(func(): visible = false)


func _process(_dt: float) -> void:
	if visible:
		_follow()


## Beside the prompt, centred on it; above it when there's no room beside it.
func _follow() -> void:
	if not anchor.is_valid():
		return
	reset_size()
	var box: Rect2 = anchor.call()
	var sz := get_combined_minimum_size()
	var right: float = room_right.call() if room_right.is_valid() else box.end.x + sz.x + 40.0
	var pos := Vector2(box.end.x + 18.0 + PAD, box.get_center().y - sz.y / 2.0)
	if pos.x + sz.x + PAD > right:  # no room beside it: above it, at its right end
		pos = Vector2(minf(box.end.x, right - PAD) - sz.x, box.position.y - 12.0 - PAD - sz.y)
	# taller than the prompt: centred on it as far as the window allows
	pos.y = minf(pos.y, get_viewport_rect().size.y - sz.y - PAD - 6.0)
	global_position = pos
	queue_redraw()


## The backdrop: a foggy cloud of the window's own colour, no box and no
## edge. Soft round puffs of different sizes, scattered around the stack
## (the same shape each time for the same cards), denser in the middle,
## so the cards never sit straight on a bubble.
static var _puff: Texture2D


func _puff_tex() -> Texture2D:
	if _puff == null:
		var g := Gradient.new()
		g.set_color(0, Color(1, 1, 1, 1))
		g.set_color(1, Color(1, 1, 1, 0))
		g.add_point(0.55, Color(1, 1, 1, 0.55))
		var t := GradientTexture2D.new()
		t.gradient = g
		t.fill = GradientTexture2D.FILL_RADIAL
		t.fill_from = Vector2(0.5, 0.5)
		t.fill_to = Vector2(1.0, 0.5)
		t.width = 128
		t.height = 128
		_puff = t
	return _puff


func _draw() -> void:
	if pack == null:
		return
	var win := Color(str(pack.data.get("background", {}).get("color", "#111111")))
	var r := Rect2(Vector2(SuggestionCard.SLIDE, 0), size - Vector2(SuggestionCard.SLIDE, 0))
	var tex := _puff_tex()
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(str(shown))  # a random shape, but steady for these cards
	# one wide soft core under everything, then puffs that break its outline
	var core := r.grow_individual(r.size.x * 0.22, r.size.y * 0.35, r.size.x * 0.22, r.size.y * 0.35)
	draw_texture_rect(tex, core, false, Color(win, 0.85))
	for i in 9:
		var c := r.position + Vector2(rng.randf_range(0.05, 0.95) * r.size.x, rng.randf_range(0.0, 1.0) * r.size.y)
		var rad := Vector2(rng.randf_range(0.35, 0.6) * r.size.x, rng.randf_range(0.45, 0.8) * r.size.y)
		draw_texture_rect(tex, Rect2(c - rad, rad * 2.0), false, Color(win.darkened(0.15), rng.randf_range(0.25, 0.45)))
