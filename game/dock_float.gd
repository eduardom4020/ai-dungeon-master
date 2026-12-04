class_name DockFloat
extends PanelContainer
## A floating panel: a small window inside the game window. Drag its bar to
## move it, its tab to dock it somewhere, its corner to resize it.

var dock: Dock
var panel_id := ""
var _moving := false
var _resizing := false
var _grab := Vector2.ZERO


func build(r: Rect2) -> void:
	position = r.position
	size = r.size
	custom_minimum_size = Dock.MIN_FLOAT
	mouse_filter = Control.MOUSE_FILTER_STOP
	var sb = get_theme_stylebox("panel", "PanelContainer")
	if sb is StyleBoxFlat:  # a floating panel is opaque, with a shadow: it sits over the story
		sb = sb.duplicate()
		sb.bg_color.a = 1.0
		sb.shadow_color = Color(0, 0, 0, 0.45)
		sb.shadow_size = 12
		add_theme_stylebox_override("panel", sb)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 6)
	add_child(box)
	var bar := HBoxContainer.new()
	box.add_child(bar)
	var t := DockTab.new()
	t.dock = dock
	t.panel_id = panel_id
	t.text = dock.panels[panel_id]["title"]
	t.button_pressed = true
	bar.add_child(t)
	var handle := Control.new()  # the empty part of the bar moves the window
	handle.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	handle.mouse_default_cursor_shape = Control.CURSOR_MOVE
	handle.gui_input.connect(_on_bar)
	bar.add_child(handle)
	var x := Button.new()
	x.text = "x"
	x.flat = true
	x.focus_mode = Control.FOCUS_NONE
	x.pressed.connect(func(): dock.close(panel_id))
	bar.add_child(x)
	var content: Control = dock.panels[panel_id]["node"]
	content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	box.add_child(content)
	var grip := Control.new()
	grip.custom_minimum_size = Vector2(16, 16)
	grip.size_flags_horizontal = Control.SIZE_SHRINK_END
	grip.mouse_default_cursor_shape = Control.CURSOR_FDIAGSIZE
	grip.gui_input.connect(_on_grip)
	grip.draw.connect(func():
		var c := get_theme_color("font_color", "Label")
		for i in 3:
			grip.draw_line(Vector2(16, 4 + i * 5), Vector2(4 + i * 5, 16), Color(c, 0.6), 1.5))
	box.add_child(grip)


func _on_bar(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		_moving = e.pressed
		_grab = get_global_mouse_position() - position
		move_to_front()
		if not e.pressed:
			dock.float_moved(panel_id, Rect2(position, size))
	elif e is InputEventMouseMotion and _moving:
		position = get_global_mouse_position() - _grab


func _on_grip(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		_resizing = e.pressed
		if not e.pressed:
			dock.float_moved(panel_id, Rect2(position, size))
	elif e is InputEventMouseMotion and _resizing:
		size = (get_global_mouse_position() - global_position + Vector2(4, 4)).max(Dock.MIN_FLOAT)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed:
		move_to_front()
