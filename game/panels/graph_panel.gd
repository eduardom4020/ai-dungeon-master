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
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.add_child(gap)
	for b in [["−", "Zoom out", func(): graph.zoom_by(1 / 1.25)], ["+", "Zoom in", func(): graph.zoom_by(1.25)],
			  ["Fit", "Frame everything", func(): graph.fit()], ["Rearrange", "Lay it out again", func(): graph.relayout()]]:
		var btn := Button.new()
		btn.text = b[0]
		btn.tooltip_text = b[1]
		btn.focus_mode = Control.FOCUS_NONE
		if b[0].length() == 1:
			btn.custom_minimum_size = Vector2(34, 0)
		btn.pressed.connect(b[2])
		bar.add_child(btn)
	graph = KnowledgeGraph.new()
	graph.size_flags_vertical = Control.SIZE_EXPAND_FILL
	graph.custom_minimum_size = Vector2(200, 160)
	graph.node_clicked.connect(func(id): open_entry.emit(id))
	add_child(graph)


func set_pack(p: ThemePack) -> void:
	pack = p
	graph.pack = p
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
