class_name GraphPanel
extends VBoxContainer
## What I know: the people, places, things and lore the character knows, and
## how they're tied together IN PLAY (seen at, travelling with, carries,
## mentioned together; never the wiki's own links). A toggle adds what only
## the player knows, dashed and dimmed. Click a node: its Glossary entry.
## Drag a node to move it, the background to pan; the wheel zooms.

signal open_entry(id: String)

var pack: ThemePack
var graph: KnowledgeGraph
var player_box: CheckBox
var tools: VBoxContainer
var data := {}


func _init() -> void:
	add_theme_constant_override("separation", 6)
	var bar := HBoxContainer.new()
	add_child(bar)
	player_box = CheckBox.new()
	player_box.text = "Also what only I know"
	player_box.focus_mode = Control.FOCUS_NONE
	player_box.toggled.connect(func(_on): _update())
	bar.add_child(player_box)
	graph = KnowledgeGraph.new()
	graph.size_flags_vertical = Control.SIZE_EXPAND_FILL
	graph.custom_minimum_size = Vector2(200, 160)
	graph.node_clicked.connect(func(id): open_entry.emit(id))
	add_child(graph)
	# the view's controls: small icon buttons in the graph's bottom-right corner
	tools = VBoxContainer.new()
	tools.add_theme_constant_override("separation", 4)
	tools.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	tools.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	tools.grow_vertical = Control.GROW_DIRECTION_BEGIN
	tools.offset_right = -10
	tools.offset_bottom = -10
	for b in [["fit", "Fit: frame everything", func(): graph.fit()], ["rearrange", "Rearrange: lay it out again", func(): graph.relayout()],
			  ["plus", "Zoom in", func(): graph.zoom_by(1.25)], ["minus", "Zoom out", func(): graph.zoom_by(1 / 1.25)]]:
		var btn := Button.new()
		btn.name = b[0]
		btn.tooltip_text = b[1]
		btn.focus_mode = Control.FOCUS_NONE
		btn.custom_minimum_size = Vector2(30, 30)
		btn.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		btn.pressed.connect(b[2])
		tools.add_child(btn)
	graph.add_child(tools)


func set_pack(p: ThemePack) -> void:
	pack = p
	graph.pack = p
	var c := Color(str(p.data.get("controls", {}).get("text", "#eeeeee")))
	for btn in tools.get_children():
		(btn as Button).icon = Icons.get_icon(btn.name, c, 16)
		for st in ["normal", "hover", "pressed", "hover_pressed", "focus"]:  # compact: little padding
			var sb := p.button_box(st)
			if sb is LayerBox:
				sb.content_margin_left = 6
				sb.content_margin_right = 6
				sb.content_margin_top = 6
				sb.content_margin_bottom = 6
			btn.add_theme_stylebox_override(st, sb)
	graph.queue_redraw()


## The Glossary's open entry, ringed in the graph.
func select(id: String) -> void:
	graph.selected = id
	graph.queue_redraw()


func set_knowledge(k: Dictionary) -> void:
	data = k.get("graph", {})
	_update()


func _update() -> void:
	graph.set_data(data, player_box.button_pressed)
