class_name TimelinePanel
extends ScrollContainer
## The session on the world clock: a vertical timeline, day by day, each
## moment with its part of the day and place. Names in it are glossary links.

signal open_entry(id: String)

var pack: ThemePack
var box: VBoxContainer
var items: Array = []


func _init() -> void:
	horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box = VBoxContainer.new()
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	box.add_theme_constant_override("separation", 0)
	add_child(box)


func set_pack(p: ThemePack) -> void:
	pack = p
	_render()


func set_knowledge(k: Dictionary) -> void:
	items = k.get("timeline", [])
	_render()


func _render() -> void:
	for c in box.get_children():
		c.queue_free()
	if items.is_empty():
		var l := Label.new()
		l.text = "Nothing has happened yet."
		box.add_child(l)
		return
	var pc := pack.panel_colors() if pack else {"title": Color.WHITE, "muted": Color.GRAY, "accent": Color.WHITE, "text": Color.WHITE}
	var day := ""
	for i in items.size():
		var it: Dictionary = items[i]
		if str(it.get("day", "")) != day:
			day = str(it.get("day", ""))
			var h := Label.new()
			h.text = day
			if pack:
				h.add_theme_font_override("font", pack.fonts["title"])
			h.add_theme_color_override("font_color", pc["title"])
			var m := MarginContainer.new()
			m.add_theme_constant_override("margin_top", 10 if i > 0 else 0)
			m.add_child(h)
			box.add_child(m)
		var row := HBoxContainer.new()
		var rail := TimelineRail.new()
		rail.color = pc["accent"]
		rail.first = i == 0
		rail.last = i == items.size() - 1
		row.add_child(rail)
		var r := LinkText.rich()
		var where := " · ".join([str(it.get("part", "")), str(it.get("place", ""))].filter(func(s): return s != ""))
		r.text = "[color=#%s]%s[/color]\n%s" % [(pc["muted"] as Color).to_html(), LinkText.esc(where),
												LinkText.markup(str(it.get("text", "")), it.get("links", []))]
		r.meta_clicked.connect(func(meta): open_entry.emit(str(meta)))
		var pad := MarginContainer.new()
		pad.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		pad.add_theme_constant_override("margin_bottom", 8)
		pad.add_child(r)
		row.add_child(pad)
		box.add_child(row)
	_scroll_down()


func _scroll_down() -> void:
	if not is_inside_tree():
		return
	await get_tree().process_frame
	if is_inside_tree():
		scroll_vertical = int(get_v_scroll_bar().max_value)
