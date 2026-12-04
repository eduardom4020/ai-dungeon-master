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
	for id in ids:
		var t := DockTab.new()
		t.dock = dock
		t.panel_id = id
		t.text = dock.panels[id]["title"]
		t.button_pressed = id == shown
		if id != shown:
			t.modulate.a = 0.75
		bar.add_child(t)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.add_child(gap)
	var x := Button.new()
	x.text = "x"
	x.flat = true
	x.focus_mode = Control.FOCUS_NONE
	x.tooltip_text = "Close this panel (reopen it from the top bar)"
	x.pressed.connect(func(): dock.close(shown))
	bar.add_child(x)
	var content: Control = dock.panels[shown]["node"]
	content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	box.add_child(content)
