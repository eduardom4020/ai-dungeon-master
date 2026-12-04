class_name DockSlot
extends PanelContainer
## One slot of a dock area: its panels as tabs, the shown one below them.

var dock: Dock
var area := ""
var index := 0
var ids: Array = []


func build(panel_ids: Array) -> void:
	ids = panel_ids
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 6)
	add_child(box)
	var bar := HBoxContainer.new()
	bar.add_theme_constant_override("separation", 4)
	box.add_child(bar)
	var shown := ""
	for id in ids:
		if dock.active.get(id, false):
			shown = id
	if shown == "":
		shown = ids[0]
		dock.active[shown] = true
	bar.add_theme_constant_override("separation", 14)
	for id in ids:
		var t := DockTab.new()
		t.dock = dock
		t.panel_id = id
		if dock.pack:
			t.style(dock.pack, dock.panels[id]["title"], id == shown, ids.size() > 1)
		else:
			t.text = dock.panels[id]["title"]
		bar.add_child(t)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.add_child(gap)
	bar.add_child(dock.close_button(shown))
	var content: Control = dock.panels[shown]["node"]
	content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	box.add_child(content)
