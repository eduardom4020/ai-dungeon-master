class_name HerePanel
extends ScrollContainer
## Here and now: where the character is, when, who's here, what's here.

signal open_entry(id: String)

var pack: ThemePack
var box: VBoxContainer
var data := {}


func _init() -> void:
	horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box = VBoxContainer.new()
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	box.add_theme_constant_override("separation", 6)
	add_child(box)
	_render()


func set_pack(p: ThemePack) -> void:
	pack = p
	_render()


func set_knowledge(k: Dictionary) -> void:
	data = k.get("here", {})
	_render()


func _render() -> void:
	for c in box.get_children():
		c.queue_free()
	if data.is_empty():
		box.add_child(_text("Nothing yet."))
		return
	var place: Dictionary = data.get("place", {})
	box.add_child(_heading(""))
	box.add_child(_links([place], 4))
	box.add_child(_text(str(data.get("clock", "")), true))
	var people: Array = data.get("people", []).map(func(p): return {"entry": p["entry"],
		"name": str(p["name"]) + ("  " + tr("(with you)") if p.get("companion") else "")})
	_section("Who's here", people, "Nobody else." if int(data.get("strangers", 0)) == 0 else "")
	if int(data.get("strangers", 0)) > 0:
		box.add_child(_text(tr("and %d you don't know") % int(data["strangers"]), true))
	_section("Travelling with you, elsewhere", data.get("companions_away", []), "")
	_section("Things here", data.get("things", []), "")
	_section("You carry", data.get("carried", []), "")


func _section(title: String, items: Array, empty: String) -> void:
	if items.is_empty() and empty == "":
		return
	box.add_child(_heading(title))
	if items.is_empty():
		box.add_child(_text(empty, true))
	else:
		box.add_child(_links(items))


func _heading(t: String) -> Label:
	var l := Label.new()
	l.text = t
	if pack:
		l.add_theme_font_override("font", pack.fonts["title"])
		l.add_theme_color_override("font_color", pack.panel_colors()["title"])
	l.visible = t != ""
	return l


func _text(t: String, muted := false) -> Label:
	var l := Label.new()
	l.text = t
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	if pack:
		l.add_theme_color_override("font_color", pack.panel_colors()["muted" if muted else "text"])
	return l


func _links(items: Array, bigger := 0) -> HFlowContainer:
	var f := HFlowContainer.new()
	f.add_theme_constant_override("h_separation", 14)
	for it in items:
		var b := LinkButton.new()
		b.text = str(it.get("name", ""))
		b.focus_mode = Control.FOCUS_NONE
		b.underline = LinkButton.UNDERLINE_MODE_ON_HOVER
		if bigger and pack:
			b.add_theme_font_size_override("font_size", pack.size() + bigger)
			b.add_theme_font_override("font", pack.fonts["title"])
		var id := str(it.get("entry", ""))
		if id != "":
			b.pressed.connect(func(): open_entry.emit(id))
		f.add_child(b)
	return f
