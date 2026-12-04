class_name DockTab
extends Button
## A panel's tab: click to show it, drag it to dock or float it (Dock).

var dock: Dock
var panel_id := ""


func _init() -> void:
	toggle_mode = true
	focus_mode = Control.FOCUS_NONE
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	tooltip_text = "Drag to move this panel: to an edge, onto other panels, or anywhere to float it."


func _pressed() -> void:
	dock.show_tab(panel_id)
	button_pressed = true


func _get_drag_data(_at: Vector2) -> Variant:
	var ghost := Button.new()
	ghost.text = text
	ghost.modulate.a = 0.8
	set_drag_preview(ghost)
	return {"dock_panel": panel_id}
