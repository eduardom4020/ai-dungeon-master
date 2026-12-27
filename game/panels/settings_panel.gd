class_name SettingsPanel
extends ScrollContainer
## Settings (phase 5): reading, motion and effects, sound, play. Each change
## is saved at once (GameSettings) and applied live by main.gd (`changed`).

signal changed(key: String, value)

var pack: ThemePack
var box: VBoxContainer


func _init() -> void:
	horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box = VBoxContainer.new()
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	box.add_theme_constant_override("separation", 8)
	add_child(box)
	_build()


func set_pack(p: ThemePack) -> void:
	pack = p
	_build()


func rebuild() -> void:
	_build()


func _build() -> void:
	for c in box.get_children():
		box.remove_child(c)
		c.queue_free()
	_section("Language")
	_segmented("", "language", GameLanguage.choices(),
			   "The language of the window, and of the next new game you start. A game you continue stays in the language it began in.")
	_section("Reading")
	_slider("Text speed", "text_speed", 0.5, 3.0, 0.1, func(v): return "%.1f×" % v)
	_slider("Text size", "text_scale", 0.8, 1.5, 0.05, func(v): return "%d%%" % roundi(v * 100))
	_switch("Plain font", "plain_font", "One plain, readable font everywhere, over the world's own style.")
	_section("Motion and effects")
	_segmented("Effects", "effects", [["off", "Off"], ["subtle", "Subtle"], ["full", "Full"]],
			   "How strongly emotion shows (trembling, colour, bold) and how text arrives.")
	_switch("Reduced motion", "reduced_motion", "No shaking, weaving or flying: everything simply fades in.")
	_section("Sound")
	_switch("Voices", "voice", "The narrator and the characters read their lines aloud.")
	for v in [["Master", "vol_master"], ["Voices", "vol_voice"], ["Music", "vol_music"], ["Ambience", "vol_ambience"], ["Effects", "vol_effects"]]:
		_slider(v[0] + " volume", v[1], 0.0, 1.0, 0.05, func(x): return "%d%%" % roundi(x * 100))
	_switch("Reduced audio", "reduced_audio", "No sudden sounds: no stingers, sound effects or swells; the music and the places' sound stay steady and soft.")
	_switch("Music follows the story", "music_adaptation", "The music changes with the story's mood. Off: the world's theme plays throughout.")
	_section("Play")
	_switch("A new opening sound for each session", "new_opening_sound", "Before a new session starts, the sound model makes an opening sound just for it. One to three minutes of waiting; off, the session starts at once with the world's own opening sound.")
	_switch("Suggested actions", "suggestions", "Three things to try when it's time to act, never while talking, persuading or planning. A click puts one in your prompt.")
	var reset := Button.new()
	reset.text = "Reset to defaults"
	reset.focus_mode = Control.FOCUS_NONE
	reset.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	reset.pressed.connect(func():
		GameSettings.reset()
		changed.emit("*", null)
		_build())
	var m := MarginContainer.new()
	m.add_theme_constant_override("margin_top", 10)
	m.add_child(reset)
	box.add_child(m)


func _pc() -> Dictionary:
	return pack.panel_colors() if pack else {"title": Color.WHITE, "muted": Color.GRAY, "text": Color.WHITE, "accent": Color.WHITE}


func _section(t: String) -> void:
	var l := Label.new()
	l.text = t
	if pack:
		l.add_theme_font_override("font", pack.fonts["title"])
	l.add_theme_color_override("font_color", _pc()["title"])
	var m := MarginContainer.new()
	m.add_theme_constant_override("margin_top", 6 if box.get_child_count() > 0 else 0)
	m.add_child(l)
	box.add_child(m)


func _hint(t: String) -> Label:
	var h := Label.new()
	h.text = t
	h.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	h.add_theme_color_override("font_color", _pc()["muted"])
	if pack:
		h.add_theme_font_size_override("font_size", pack.size() - 3)
	return h


func _store(key: String, value) -> void:
	GameSettings.set_value(key, value)
	changed.emit(key, value)


func _switch(label: String, key: String, hint: String) -> void:
	var s := CheckButton.new()
	s.text = label
	s.name = "set_" + key
	s.focus_mode = Control.FOCUS_NONE
	s.button_pressed = bool(GameSettings.get_value(key))
	s.alignment = HORIZONTAL_ALIGNMENT_LEFT
	s.toggled.connect(func(on): _store(key, on))
	box.add_child(s)
	box.add_child(_hint(hint))


func _slider(label: String, key: String, lo: float, hi: float, step: float, fmt: Callable) -> void:
	var row := HBoxContainer.new()
	var l := Label.new()
	l.text = label
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.add_theme_color_override("font_color", _pc()["text"])
	row.add_child(l)
	var val := Label.new()
	val.add_theme_color_override("font_color", _pc()["muted"])
	row.add_child(val)
	box.add_child(row)
	var s := HSlider.new()
	s.name = "set_" + key
	s.min_value = lo
	s.max_value = hi
	s.step = step
	s.value = float(GameSettings.get_value(key))
	s.focus_mode = Control.FOCUS_NONE
	s.custom_minimum_size = Vector2(0, 22)
	val.text = fmt.call(s.value)
	s.value_changed.connect(func(v):
		val.text = fmt.call(v)
		_store(key, float(v)))
	box.add_child(s)


## A segmented control: one rounded button per choice, the chosen one pressed.
func _segmented(label: String, key: String, choices: Array, hint: String) -> void:
	if label != "":
		var l := Label.new()
		l.text = label
		l.add_theme_color_override("font_color", _pc()["text"])
		box.add_child(l)
	var row := HBoxContainer.new()
	row.name = "set_" + key
	row.add_theme_constant_override("separation", 4)
	var group := ButtonGroup.new()
	for c in choices:
		var b := Button.new()
		b.text = c[1]
		b.name = "%s_%s" % [key, c[0]]
		b.toggle_mode = true
		b.button_group = group
		b.focus_mode = Control.FOCUS_NONE
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.button_pressed = str(GameSettings.get_value(key)) == c[0]
		b.pressed.connect(func(): _store(key, c[0]))
		row.add_child(b)
	box.add_child(row)
	box.add_child(_hint(hint))
