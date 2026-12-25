class_name Bubble
extends MarginContainer
## One sentence (or a player line, or a DM note) on screen. HOW it is drawn
## comes entirely from the world's theme: a list of layers per bubble kind
## (ThemePack.shape_for), painted by StylePainter. Nothing about any
## particular theme is written here. See game/themes/README.md.
##
## The tag decides WHAT kind it is: normal, whisper (soft, slow), shout (a
## burst that shakes), thought, sound (no bubble, one big word), document,
## ooc (/dm answers), note, player; and the emotion tints the text (fear
## trembles). Reduced motion turns shakes and trembles off.

signal revealed
signal link_clicked(entry: String)

# characters per second, before the player's text speed
const SPEED := {"normal": 55.0, "whisper": 24.0, "shout": 110.0, "thought": 40.0,
				"document": 70.0, "sound": 1000.0, "ooc": 80.0, "player": 1000.0, "note": 1000.0}

var pack: ThemePack
var kind := "npc"                # narration | npc | player | note
var style := "normal"            # the delivery, or ooc / player / note
var emotion := "none"
var speaker_style := {}          # the speaker's own look, if they have one (ThemePack.speaker_style)
var intensity := 0
var reduced_motion := false
var text_speed := 1.0
var voice_pace := 0.0  # seconds per character while the voice reads it (0: the style's own pace; phase 9)
var follow := false    # the voice drives the reveal (Chat sets voice_lo/voice_hi each frame)
var voice_lo := -1.0   # the text is at least here (characters): where the voice reads, plus a lead
var voice_hi := INF    # and at most here: never far ahead of the voice
const FOLLOW_FADE := 6.0  # letters this far past the reveal point are already fading in
var _timed := 0.0
var _cps := 15.0
var _chars := 0
var label: RichTextLabel
var fx: RevealFX                 # how the text arrives: the theme's reveal (phase 5)
var _links_styled := false       # links get their underline once the text is all there
var _tween: Tween
var _seed := 0
var is_revealing := false
var is_done := false
var text := ""
var links: Array = []            # [{start, end, entry}]: glossary links (phase 4, poc/knowledge.py)
var hints := {}                  # entry id -> its one-line summary (the tooltip)
## The message's bubble this sentence writes into (playtest Dec 23), set
## before setup. Then this node draws nothing and stays hidden: `label` is
## the host's, and the sentence is one reveal effect inside it.
var host: MessageBubble = null


func setup(theme_pack: ThemePack, text_: String, tag: Dictionary, bubble_kind: String, ooc: bool) -> void:
	pack = theme_pack
	text = text_
	kind = bubble_kind
	style = "ooc" if ooc else (bubble_kind if bubble_kind in ["player", "note"] else str(tag.get("delivery", "normal")))
	emotion = str(tag.get("emotion", "none"))
	intensity = int(tag.get("intensity", 0))
	_seed = hash(text)
	if host != null:
		label = host.label
		apply_fonts()
		fx = RevealFX.new()
		fx.bbcode = "rv%d" % get_instance_id()  # its own tag: each sentence reveals on its own
		_setup_fx()
		label.install_effect(fx)
		_style_links()
		visible = false
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_process(false)
		return
	label = RichTextLabel.new()
	label.bbcode_enabled = true
	label.fit_content = true
	label.scroll_active = false
	label.mouse_filter = Control.MOUSE_FILTER_PASS
	label.meta_underlined = false   # links draw their own (the theme's) underline
	label.meta_clicked.connect(func(meta): link_clicked.emit(str(meta)))
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	apply_fonts()
	label.add_theme_color_override("default_color", _text_color())
	if style == "sound":
		label.autowrap_mode = TextServer.AUTOWRAP_OFF
		label.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		label.add_theme_font_override("bold_font", pack.fonts["title"])
	_apply_padding()
	add_child(label)
	fx = RevealFX.new()
	_setup_fx()
	label.install_effect(fx)
	label.text = _decorate(text)
	_style_links()
	mouse_filter = Control.MOUSE_FILTER_PASS
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED  # SVG layers that tile
	queue_redraw()


func _apply_padding() -> void:
	var pad: Array = shape().get("padding", [20, 12])
	if style == "sound":
		pad = [2, 2]
	if pad.size() == 2:
		pad = [pad[0], pad[1], pad[0], pad[1]]
	add_theme_constant_override("margin_left", int(pad[0]))
	add_theme_constant_override("margin_top", int(pad[1]))
	add_theme_constant_override("margin_right", int(pad[2]))
	add_theme_constant_override("margin_bottom", int(pad[3]))


## Text sizes from the theme (and the player's text size setting).
func apply_fonts() -> void:
	var base := pack.size()
	var size: int = {"whisper": base - 2, "shout": base + 6, "sound": base + 16, "document": base - 1,
					 "ooc": base - 1, "note": base - 1}.get(style, base)
	for key in ["normal_font_size", "bold_font_size", "italics_font_size", "bold_italics_font_size", "mono_font_size"]:
		label.add_theme_font_size_override(key, size)


## The reveal's style, from the theme and the settings: reduced motion makes
## every reveal a simple fade; effects off, a plain one.
func _setup_fx() -> void:
	var strength := GameSettings.effect_strength()
	fx.style = "plain" if strength <= 0.0 else ("fade" if reduced_motion else pack.reveal_style())
	fx.strength = strength
	fx.accent = pack.col("accent", "#ffffff")
	fx.dark = _colors()["bg"]


## The settings changed: sizes, colours, effects; the text redrawn as it is.
func refresh() -> void:
	if label == null:
		return
	apply_fonts()
	if host != null:
		_setup_fx()
		host.restyle()
		host.rebuild()
		return
	_apply_padding()
	label.add_theme_color_override("default_color", _text_color())
	_setup_fx()
	label.text = _decorate(text)
	queue_redraw()


## Give this bubble its speaker's own look (or take it away with {}), even
## after it was shown: the DM's stylist decides after the turn.
func apply_speaker(st: Dictionary) -> void:
	speaker_style = st
	if host != null:
		host.restyle()
		host.rebuild()
		return
	_apply_padding()
	if label:
		label.add_theme_color_override("default_color", _text_color())
	queue_redraw()


## The speaker's look applies to their ordinary lines, whispers and thoughts;
## a shout stays the theme's burst and a document the theme's paper.
func _speaker_applies() -> bool:
	return not speaker_style.is_empty() and style in ["normal", "whisper", "thought"]


## The colour set of this bubble: by delivery first, then by who speaks;
## the speaker's own colours over it.
func _colors() -> Dictionary:
	var c: Dictionary
	if style in ["whisper", "shout", "thought", "document", "ooc", "note", "player"]:
		c = pack.bubble(style)
	else:
		c = pack.bubble("narration" if kind == "narration" else "npc")
	var own: Dictionary = speaker_style.get("colors", {})
	if not own.is_empty() and style != "ooc":
		c = c.duplicate()
		for k in own:
			if c.has(k):
				c[k] = Color(str(own[k]))
	return c


func _text_color() -> Color:
	if style == "sound":  # no bubble behind it: the colour made for the window's background
		return pack.name_color()
	var c: Color = _colors()["text"]
	if emotion != "none" and style not in ["document", "ooc", "note", "player", "shout"]:
		c = c.lerp(pack.emotion_tint(emotion), clampf(0.12 * intensity, 0.0, 0.36) * GameSettings.effect_strength())
	return c


## Give the bubble its glossary links (or new ones, after the turn), keeping
## how much of it is shown.
func set_links(new_links: Array, new_hints := {}) -> void:
	links = new_links
	if not new_hints.is_empty():
		hints = new_hints
	if label == null:
		return
	if host != null:
		host.rebuild()
	else:
		label.text = _decorate(text)
	_style_links()


func _style_links() -> void:
	var st := pack.link_style() if pack else {"alpha": 0.55}
	label.add_theme_constant_override("underline_alpha", int(float(st["alpha"]) * 100))


## The text with its links: [url] to click; the theme's line (a dotted
## [hint] line, a solid [u] line, or none) and colour.
func _linked(t: String) -> String:
	if links.is_empty() or style in ["sound", "player"]:
		return t.replace("[", "[lb]")
	var st := pack.link_style() if pack else {"color": null, "line": "dotted", "alpha": 0.55}
	if not _links_styled:  # while the letters arrive, no underline may run ahead of them
		st = {"color": null, "line": "none", "alpha": 0.0}
	var out := ""
	var at := 0
	var sorted := links.duplicate()
	sorted.sort_custom(func(a, b): return int(a["start"]) < int(b["start"]))
	for lk in sorted:
		var s := int(lk["start"])
		var e := int(lk["end"])
		if s < at or e > t.length() or e <= s:
			continue
		out += t.substr(at, s - at).replace("[", "[lb]")
		var word := t.substr(s, e - s).replace("[", "[lb]")
		if st["color"] != null:
			word = "[color=#%s]%s[/color]" % [(st["color"] as Color).to_html(), word]
		var hint := str(hints.get(str(lk["entry"]), t.substr(s, e - s))).replace("]", ")").replace("[", "(").replace("\"", "”")  # quoted below: an apostrophe ("two days' ride") broke the tag (playtest Dec 8)
		match str(st["line"]):
			"dotted":
				word = "[hint=\"%s\"]%s[/hint]" % [hint, word]
			"solid":
				var lc: Color = st["color"] if st["color"] != null else _text_color()
				word = "[hint=\"%s\"][u color=#%s]%s[/u][/hint]" % [hint, Color(lc, float(st["alpha"])).to_html(), word]
			_:
				pass
		out += "[url=%s]%s[/url]" % [str(lk["entry"]), word]
		at = e
	return out + t.substr(at).replace("[", "[lb]")


func _decorate(text_: String) -> String:
	var t := _linked(text_)
	match style:
		"whisper", "thought", "ooc", "note":
			t = "[i]%s[/i]" % t
		"shout":
			t = "[b]%s[/b]" % t
		"sound":
			t = "[center][b]%s[/b][/center]" % t.to_upper()
		"document":
			t = "[code]%s[/code]" % t
	var strength := GameSettings.effect_strength()
	if emotion == "anger" and intensity >= 2 and style not in ["shout", "sound"] and strength > 0.0:
		t = "[b]%s[/b]" % t
	if not reduced_motion and strength > 0.0 and emotion == "fear" and intensity >= 2 and style != "sound":
		t = "[shake rate=18 level=%d connected=1]%s[/shake]" % [int((2 + intensity * 2) * strength), t]
	if host != null:  # in the message's bubble: its own colour (the emotion's tint) and its own reveal
		return "[%s][color=#%s]%s[/color][/%s]" % [fx.bbcode, _text_color().to_html(), t, fx.bbcode]
	return "[reveal]%s[/reveal]" % t


## How many characters it shows (the label's, or this sentence's in a shared one).
func char_count() -> int:
	return text.length() if host != null else label.get_total_character_count()


## How many of them are showing now (the newest still fading in).
func shown_chars() -> float:
	if is_done:
		return float(char_count())
	if not is_revealing or fx == null:
		return 0.0
	return clampf(fx.progress, 0.0, float(char_count()))


## Reveal the text at this style's pace; emits `revealed` when done.
## follow: the narrator's voice reads this bubble, so the text keeps pace with
## the clip actually playing (Chat sets the bounds every frame) instead of
## its own clock. Playtest Dec 8: the timed reveal added the letters' fade
## (~1 s) to every sentence and fell further behind the voice each time.
func reveal() -> void:
	is_revealing = true
	if fx:
		fx.progress = 0.0
	if host != null:
		host.rebuild()  # its text joins the message's bubble only now
	else:
		visible = true  # (Chat keeps it hidden until now: no empty bubble waits ahead of the text)
	var chars := char_count()
	if follow and voice_pace > 0.0 and style != "sound" and style != "document":
		_chars = chars
		_cps = 1.0 / voice_pace
		_timed = 0.0
		voice_lo = -1.0
		voice_hi = INF
		if style == "shout" and not reduced_motion and GameSettings.effect_strength() > 0.0:
			_shake(0.45 * GameSettings.effect_strength())
		set_process(true)
		return
	var cps: float = SPEED.get(style, 55.0) * maxf(text_speed, 0.1)
	var seconds := clampf(chars / cps, 0.05, 8.0)
	if voice_pace > 0.0 and style != "sound" and style != "document":  # paced to the narrator's voice
		seconds = clampf(chars * voice_pace, 0.3, 20.0)
		cps = chars / seconds
	if style == "shout" and not reduced_motion and GameSettings.effect_strength() > 0.0:
		_shake(0.45 * GameSettings.effect_strength())
	# the letters' own fade (the effect's tail) finishes within the reveal
	var tail := 14.0
	_tween = create_tween()
	_tween.tween_property(fx, "progress", float(chars) + tail, seconds + tail / cps).from(0.0)
	_tween.tween_callback(_finish)


## The follow reveal: its own clock at the voice's pace, kept within the
## bounds the voice sets (voice_lo: where it is reading, plus a lead;
## voice_hi: how far ahead the text may run). The newest letters are
## already fading in at the point being spoken.
func _process(delta: float) -> void:
	if not follow or not is_revealing or is_done:  # a timed reveal runs on its tween
		set_process(false)
		return
	_timed += _cps * delta
	var p := _timed
	if voice_hi < p:
		p = voice_hi
	if voice_lo > p:
		p = voice_lo
	_timed = p
	if fx:
		fx.progress = p + FOLLOW_FADE
	if p >= _chars:
		set_process(false)
		_finish()


## Show it all now (the player clicked, or history).
func show_all() -> void:
	set_process(false)
	if _tween and _tween.is_valid():
		_tween.kill()
	if fx:
		fx.progress = 1e9
	if not is_done:
		_finish()


func _finish() -> void:
	if fx:
		fx.progress = 1e9
	if not _links_styled:
		_links_styled = true
		if not links.is_empty() and host == null:
			label.text = _decorate(text)
	is_revealing = false
	var was_done := is_done
	is_done = true  # before the host rebuilds: a finished sentence stays in its bubble
	if host != null:
		host.rebuild()
	else:
		visible = true
	if not was_done:
		revealed.emit()


func _shake(seconds: float) -> void:
	# Containers own position and size: shake with rotation and scale.
	pivot_offset = size / 2
	var t := create_tween()
	t.tween_property(self, "scale", Vector2(1.06, 1.06), 0.06)
	for i in 6:
		t.tween_property(self, "rotation", deg_to_rad(2.2 if i % 2 == 0 else -2.2), seconds / 8)
	t.tween_property(self, "rotation", 0.0, seconds / 8)
	t.parallel().tween_property(self, "scale", Vector2.ONE, 0.12)


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED:
		queue_redraw()


# ---- drawing -------------------------------------------------------------------
## The keys to look this bubble's layers up by, most specific first.
func shape_keys() -> Array:
	var keys: Array = []
	if style not in ["normal"]:
		keys.append(style)
	keys.append(kind)
	keys.append("default")
	return keys


func shape() -> Dictionary:
	if _speaker_applies() and speaker_style.get("shape") is Dictionary:
		return speaker_style["shape"]
	return pack.shape_for(shape_keys())


func _draw() -> void:
	if host != null or style == "sound" or pack == null:
		return
	var painter := StylePainter.new()
	painter.canvas = self
	painter.rect = Rect2(Vector2.ZERO, size)
	painter.colors = _colors()
	painter.pack = pack
	painter.whisper = style == "whisper"
	painter.tail_right = style == "player"
	painter.rng = RandomNumberGenerator.new()
	painter.rng.seed = _seed  # the same hand-drawn wobble every time it's redrawn
	painter.paint(shape().get("layers", []))
