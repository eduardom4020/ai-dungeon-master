class_name DockDrop
extends Control
## Shown while a panel's tab is dragged: lights up where it would go.

var dock: Dock
var target := {}


func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	visible = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func start() -> void:
	visible = true
	mouse_filter = Control.MOUSE_FILTER_STOP
	move_to_front()
	queue_redraw()


func stop() -> void:
	visible = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	target = {}


func _can_drop_data(at: Vector2, data: Variant) -> bool:
	if not (data is Dictionary and data.has("dock_panel")):
		return false
	target = dock.drop_target(get_global_rect().position + at)
	queue_redraw()
	return true


func _drop_data(at: Vector2, data: Variant) -> void:
	dock.drop(str(data["dock_panel"]), get_global_rect().position + at)
	stop()


func _draw() -> void:
	var accent := dock.accent
	var off := -get_global_rect().position
	var r := get_rect()
	var e := float(Dock.EDGE)
	for z in [Rect2(0, 0, e, r.size.y), Rect2(r.size.x - e, 0, e, r.size.y), Rect2(e, r.size.y - e, r.size.x - 2 * e, e)]:
		draw_rect(z, Color(accent, 0.08))
		draw_rect(z, Color(accent, 0.35), false, 1.0)
	for s in dock._slot_nodes:
		if is_instance_valid(s["node"]):
			draw_rect(Rect2(s["node"].get_global_rect().position + off, s["node"].size), Color(accent, 0.3), false, 1.0)
	if target.is_empty():
		return
	var tr: Rect2 = target["rect"]
	tr.position += off
	draw_rect(tr, Color(accent, 0.22))
	draw_rect(tr, Color(accent, 0.9), false, 2.0)
	var label: String = {"edge": "Dock %s" % target.get("area", ""), "slot": "Add as a tab", "float": "Float here"}.get(target["kind"], "")
	var f := get_theme_default_font()
	draw_string(f, tr.position + Vector2(10, 24), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(accent, 1.0))
