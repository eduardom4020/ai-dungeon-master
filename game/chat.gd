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
var max_concurrent := 0          # for tests: never more than 1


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
	b.setup(pack, text, tag, kind, ooc)
	return b


func _name_label(text: String, color: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_color_override("font_color", _readable(color))
	l.add_theme_font_override("font", pack.fonts["title"])
	l.add_theme_font_size_override("font_size", pack.size() - 2)
	return l


## A label colour that stands out from the window's background: too close in
## brightness (dark red on a dark window), it moves toward the name colour.
func _readable(c: Color) -> Color:
	var bg := Color(str(pack.data.get("background", {}).get("color", "#000000")))
	if absf(c.get_luminance() - bg.get_luminance()) < 0.35:
		return c.lerp(pack.name_color(), 0.6)
	return c


func add_player(text: String) -> void:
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


func add_note(text: String) -> void:
	list.add_child(_name_label("DM, out of character", pack.bubble("note")["border"]))
	var b := _bubble(text, {}, "note", false)
	list.add_child(b)
	b.show_all()
	_scroll_down()


## A message group: the speaker's name, a slot for buttons, then bubbles.
## Returns the buttons slot (the caller puts the voice buttons in it).
## style_key: the speaker's own look ("speaker:<name>", "group:<name>", "").
func start_message(id: int, speaker: String, ooc: bool, style_key := "") -> HBoxContainer:
	var own: Dictionary = {} if ooc else pack.speaker_style(style_key)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 4)
	var header := HBoxContainer.new()
	header.add_theme_constant_override("separation", 8)
	var name_label := _name_label("DM (out of character)" if ooc else ("" if speaker == "DM" else speaker),
								  Color(str(own["name"])) if own.has("name") else pack.name_color())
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
					  "own": own, "name_label": name_label, "ooc": ooc}
	else:
		groups[id] = {"box": box, "body": box, "buttons": buttons, "bubbles": [], "speaker": speaker,
					  "own": own, "name_label": name_label, "ooc": ooc}
	list.add_child(box)
	_scroll_down()
	return buttons


## A sentence: its bubble is created now and revealed in its turn.
## instant: history (no animation).
func add_sentence(id: int, text: String, tag: Dictionary, ooc: bool, instant := false) -> Bubble:
	var g: Dictionary = groups[id]
	var b := _bubble(text, tag, "narration" if g["speaker"] == "DM" else "npc", ooc, g.get("own", {}))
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
	if current != null and not current.is_done:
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


func is_busy() -> bool:
	return (current != null and not current.is_done) or not queue.is_empty()


func _scroll_down() -> void:
	await get_tree().process_frame
	scroll_vertical = int(get_v_scroll_bar().max_value)
