class_name DockTab
extends Button
## A panel's title in its window: the icon and the name as styled text, not
## a button. With several panels stacked, each title is a tab: click to show
## it (the shown one in the heading colour, with a short accent line under
## it, the others faint); drag it to dock or float the panel (Dock).

var dock: Dock
var panel_id := ""
var active := false
var stacked := false     # more than one panel in this window: draw the tab line


func _init() -> void:
	flat = true
	focus_mode = Control.FOCUS_NONE
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	tooltip_text = "Drag to move this panel: to an edge, onto other panels, or anywhere to float it."
	add_theme_constant_override("h_separation", 7)
	for st in ["normal", "hover", "pressed", "hover_pressed", "focus", "disabled"]:
		var sb := StyleBoxEmpty.new()
		sb.content_margin_left = 2
		sb.content_margin_right = 4
		sb.content_margin_top = 2
		sb.content_margin_bottom = 6
		add_theme_stylebox_override(st, sb)


## Style it from the theme: the heading's font and colour when shown, faint when not.
func style(pack: ThemePack, title: String, is_active: bool, is_stacked: bool) -> void:
	active = is_active
	stacked = is_stacked
	text = title
	var pc := pack.panel_colors()
	var c: Color = pc["title"] if active else Color(pc["muted"], 0.9)
	var hover: Color = pc["title"] if active else pc["text"]
	add_theme_font_override("font", pack.fonts["title"])
	add_theme_font_size_override("font_size", pack.size() + (1 if active else 0))
	for k in ["font_color", "font_pressed_color", "font_focus_color"]:
		add_theme_color_override(k, c)
	for k in ["font_hover_color", "font_hover_pressed_color"]:
		add_theme_color_override(k, hover)
	icon = Icons.get_icon(panel_id, c, 18)
	for k in ["icon_normal_color", "icon_pressed_color", "icon_focus_color"]:
		add_theme_color_override(k, Color.WHITE)
	queue_redraw()


func _pressed() -> void:
	dock.show_tab(panel_id)


func _draw() -> void:
	if active and stacked and dock and dock.pack:
		draw_line(Vector2(2, size.y - 2), Vector2(size.x - 4, size.y - 2), dock.pack.panel_colors()["accent"], 2.0, true)


func _get_drag_data(_at: Vector2) -> Variant:
	var ghost := Label.new()
	ghost.text = text
	ghost.modulate.a = 0.8
	set_drag_preview(ghost)
	return {"dock_panel": panel_id}
