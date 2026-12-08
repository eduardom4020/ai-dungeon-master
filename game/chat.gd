class_name Chat
extends ScrollContainer
## The conversation (milestone 1 plan, 2a): the player's lines on the
## right, each message (one speaker's block) as a group of sentence bubbles
## with the speaker's name and a slot for its voice buttons. Sentences are
## revealed one at a time, in arrival order: the next waits for the current
## one, so how fast the model writes never shows. A click shows everything.
## Everything is drawn in the world's theme (`pack`).

var pack: ThemePack
var reduced_motion := false
var text_speed := 1.0
var list: VBoxContainer
var groups := {}          # msg id -> {box, body, buttons, bubbles: [Bubble], speaker}
var queue: Array = []     # bubbles waiting to be revealed, in order
var current: Bubble = null
var revealed_order: Array = []   # for tests: the order bubbles started revealing
var held := false                ## the setup screen is up (phase 10): bubbles wait to reveal
var max_concurrent := 0          # for tests: never more than 1
var hints := {}                  # glossary entry id -> one line, the links' tooltips

## A glossary link or a speaker's name was clicked (phase 4).
signal entry_clicked(entry: String)
signal bubble_started(b: Bubble)
var voice_pace := 0.0  ## seconds per character of the narrator's speech (0: voice off); main.gd measures it  ## a bubble starts revealing (its sounds play now: phase 9)


func _ready() -> void:
	horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	list = VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 12)
	add_child(list)
	gui_input.connect(_on_click)


func _on_click(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		reveal_all()


func clear() -> void:
	reveal_all()
	for c in list.get_children():
		c.queue_free()
	groups.clear()


func _bubble(text: String, tag: Dictionary, kind: String, ooc: bool, own := {}) -> Bubble:
	var b := Bubble.new()
	b.reduced_motion = reduced_motion
	b.text_speed = text_speed
	b.speaker_style = own
	b.hints = hints
	b.setup(pack, text, tag, kind, ooc)
	b.link_clicked.connect(func(e): entry_clicked.emit(e))
	return b


func _name_label(text: String, color: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_color_override("font_color", _readable(color))
	l.add_theme_font_override("font", pack.fonts["title"])
	l.add_theme_font_size_override("font_size", pack.size() - 2)
	return l


## A speaker's name that opens their Glossary entry when clicked.
func _name_link(text: String, color: Color, entry: String) -> LinkButton:
	var l := LinkButton.new()
	l.text = text
	l.underline = LinkButton.UNDERLINE_MODE_ON_HOVER
	var c := _readable(color)
	for k in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]:
		l.add_theme_color_override(k, c)
	l.add_theme_font_override("font", pack.fonts["title"])
	l.add_theme_font_size_override("font_size", pack.size() - 2)
	l.tooltip_text = str(hints.get(entry, ""))
	l.focus_mode = Control.FOCUS_NONE
	l.pressed.connect(func(): entry_clicked.emit(l.get_meta("entry", entry)))
	l.set_meta("entry", entry)
	return l


## A label colour that stands out from the window's background: too close in
## brightness (dark red on a dark window), it moves toward the name colour.
func _readable(c: Color) -> Color:
	var bg := Color(str(pack.data.get("background", {}).get("color", "#000000")))
	if absf(c.get_luminance() - bg.get_luminance()) < 0.35:
		return c.lerp(pack.name_color(), 0.6)
	return c


func add_player(text: String) -> Bubble:
	var ooc := text.strip_edges().to_lower().begins_with("/dm")
	var row := HBoxContainer.new()
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	spacer.size_flags_stretch_ratio = 0.35
	row.add_child(spacer)
	var b := _bubble(text, {}, "player", false)
	if ooc:
		b = _bubble(text, {}, "player", true)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(b)
	list.add_child(row)
	b.show_all()
	_scroll_down()
	return b


func add_note(text: String) -> void:
	list.add_child(_name_label("DM, out of character", pack.bubble("note")["border"]))
	var b := _bubble(text, {}, "note", false)
	list.add_child(b)
	b.show_all()
	_scroll_down()


## A message group: the speaker's name, a slot for buttons, then bubbles.
## Returns the buttons slot (the caller puts the voice buttons in it).
## style_key: the speaker's own look ("speaker:<name>", "group:<name>", "").
## label/entry (phase 4): the name the character knows the speaker by, and
## their Glossary entry (the name is then a link to it).
func start_message(id: int, speaker: String, ooc: bool, style_key := "", label := "", entry := "") -> HBoxContainer:
	var own: Dictionary = {} if ooc else pack.speaker_style(style_key)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 4)
	var header := HBoxContainer.new()
	header.add_theme_constant_override("separation", 8)
	var shown := "DM (out of character)" if ooc else ("" if speaker == "DM" else (label if label != "" else speaker))
	var ncol := Color(str(own["name"])) if own.has("name") else pack.name_color()
	var name_label: Control = _name_link(shown, ncol, entry) if entry != "" and not ooc else _name_label(shown, ncol)
	header.add_child(name_label)
	var buttons := HBoxContainer.new()
	header.add_child(buttons)
	box.add_child(header)
	if speaker != "DM":
		var row := HBoxContainer.new()  # characters' lines stop short of the right edge
		var inner := VBoxContainer.new()
		inner.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		inner.add_theme_constant_override("separation", 4)
		row.add_child(inner)
		var spacer := Control.new()
		spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		spacer.size_flags_stretch_ratio = 0.25
		row.add_child(spacer)
		box.add_child(row)
		groups[id] = {"box": box, "body": inner, "buttons": buttons, "bubbles": [], "speaker": speaker,
					  "own": own, "name_label": name_label, "ooc": ooc, "entry": entry}
	else:
		groups[id] = {"box": box, "body": box, "buttons": buttons, "bubbles": [], "speaker": speaker,
					  "own": own, "name_label": name_label, "ooc": ooc, "entry": entry}
	list.add_child(box)
	_scroll_down()
	return buttons


## A sentence: its bubble is created now and revealed in its turn.
## instant: history (no animation). meta: set on the bubble before it can
## start revealing (its sounds and delivery for the live mix, phase 9).
func add_sentence(id: int, text: String, tag: Dictionary, ooc: bool, instant := false, links := [],
				  meta := {}) -> Bubble:
	var g: Dictionary = groups[id]
	var b := Bubble.new()
	b.reduced_motion = reduced_motion
	b.text_speed = text_speed
	b.speaker_style = g.get("own", {})
	b.hints = hints
	b.links = links
	b.setup(pack, text, tag, "narration" if g["speaker"] == "DM" else "npc", ooc)
	for k in meta:
		b.set_meta(k, meta[k])
	b.link_clicked.connect(func(e): entry_clicked.emit(e))
	if b.style == "sound":
		b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	g["body"].add_child(b)
	g["bubbles"].append(b)
	if instant:
		b.show_all()
	else:
		queue.append(b)
		_next()
	_scroll_down()
	return b


## The settings changed: every bubble takes them (sizes, effects, motion).
func refresh_all() -> void:
	for g in groups.values():
		for b in g["bubbles"]:
			if is_instance_valid(b):
				b.reduced_motion = reduced_motion
				b.refresh()
		var nl = g["name_label"]
		if is_instance_valid(nl):
			nl.add_theme_font_size_override("font_size", pack.size() - 2)
			nl.add_theme_font_override("font", pack.fonts["title"])
	for row in list.get_children():
		for c in row.get_children():
			if c is Bubble:
				c.reduced_motion = reduced_motion
				c.refresh()


## A sentence gained links after the turn (the DM's tracker made what it names).
func set_links(id: int, index: int, links: Array) -> bool:
	if not groups.has(id) or index >= groups[id]["bubbles"].size():
		return false
	groups[id]["bubbles"][index].set_links(links, hints)
	return true


## New knowledge: the links' tooltips, and the names the character now knows
## the speakers by ({entry id: name}).
func update_knowledge(new_hints: Dictionary, labels: Dictionary) -> void:
	hints = new_hints
	for g in groups.values():
		var e := str(g.get("entry", ""))
		var nl = g["name_label"]
		if e != "" and labels.has(e) and is_instance_valid(nl):
			nl.text = str(labels[e])
		if e != "" and nl is LinkButton:
			nl.tooltip_text = str(hints.get(e, ""))
		for b in g["bubbles"]:
			if is_instance_valid(b) and not b.links.is_empty() and b.is_done:
				b.set_links(b.links, hints)


## A speaker's look arrived (or changed) during play: their messages on
## screen take it at once, names and bubbles.
func restyle(speaker: String, style_key: String) -> int:
	var own := pack.speaker_style(style_key)
	var n := 0
	for id in groups:
		var g: Dictionary = groups[id]
		if g["speaker"] != speaker or g.get("ooc", false):
			continue
		g["own"] = own
		if own.has("name"):
			g["name_label"].add_theme_color_override("font_color", _readable(Color(str(own["name"]))))
		for b in g["bubbles"]:
			b.apply_speaker(own)
			n += 1
	return n


func _next() -> void:
	if held or (current != null and not current.is_done):
		return
	current = null
	while not queue.is_empty():
		var b: Bubble = queue.pop_front()
		if not is_instance_valid(b) or b.is_done:
			continue
		current = b
		revealed_order.append(b)
		max_concurrent = maxi(max_concurrent, _revealing_count())
		b.revealed.connect(_on_revealed, CONNECT_ONE_SHOT)
		bubble_started.emit(b)
		b.voice_pace = voice_pace if b.kind in ["narration", "npc"] else 0.0  # only what the voice reads
		b.reveal()
		return


func _revealing_count() -> int:
	var n := 0
	for g in groups.values():
		for b in g["bubbles"]:
			if is_instance_valid(b) and b.is_revealing:
				n += 1
	return n


func _on_revealed() -> void:
	_scroll_down()
	_next()


## The player clicked: everything waiting is shown at once.
func reveal_all() -> void:
	# Empty the queue first: finishing the current bubble starts the next
	# one in the queue (via its `revealed` signal), which would then be left
	# half revealed.
	var waiting := queue.duplicate()
	queue.clear()
	var cur := current
	current = null
	if cur and is_instance_valid(cur) and not cur.is_done:
		cur.show_all()
	for b in waiting:
		if is_instance_valid(b):
			b.show_all()


## The setup screen is gone: the held bubbles reveal now.
func release() -> void:
	held = false
	_next()


func is_busy() -> bool:
	return (current != null and not current.is_done) or not queue.is_empty()


func _scroll_down() -> void:
	await get_tree().process_frame
	scroll_vertical = int(get_v_scroll_bar().max_value)
