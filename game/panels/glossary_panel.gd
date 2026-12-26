class_name GlossaryPanel
extends VBoxContainer
## The Glossary: the people, places, things and lore the CHARACTER has met,
## plus the world's common knowledge (poc/knowledge.py decides what that is;
## nothing else ever reaches the client). A toggle also shows what only the
## PLAYER knows (answers to /dm questions), marked as such.
## show_entry(id) opens one entry: a link in a bubble, a speaker's name.

signal open_entry(id: String)

const GROUPS := [["you", "You"], ["person", "People"], ["place", "Places"], ["thing", "Things"],
				 ["group", "Groups"], ["lore", "Lore and history"], ["world", "The world"]]

var pack: ThemePack
var entries := {}        # id -> entry
var order: Array = []
var current := ""
var show_player := false
var search: LineEdit
var player_box: CheckBox
var tree: Tree
var detail: RichTextLabel


func _init() -> void:
	add_theme_constant_override("separation", 6)
	search = LineEdit.new()
	search.placeholder_text = "Search"
	search.clear_button_enabled = true
	search.text_changed.connect(func(_t): _refill())
	add_child(search)
	player_box = CheckBox.new()
	player_box.text = "Also what only I know (out of character)"
	player_box.focus_mode = Control.FOCUS_NONE
	player_box.toggled.connect(func(on):
		show_player = on
		_refill())
	add_child(player_box)
	var split := VSplitContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	add_child(split)
	tree = Tree.new()
	tree.hide_root = true
	tree.custom_minimum_size = Vector2(0, 110)
	tree.size_flags_vertical = Control.SIZE_EXPAND_FILL
	tree.item_selected.connect(_on_selected)
	split.add_child(tree)
	detail = LinkText.rich(false)
	detail.custom_minimum_size = Vector2(0, 120)
	detail.size_flags_vertical = Control.SIZE_EXPAND_FILL
	detail.size_flags_stretch_ratio = 1.4
	detail.meta_clicked.connect(func(meta): open_entry.emit(str(meta)))
	split.add_child(detail)


func set_pack(p: ThemePack) -> void:
	pack = p
	if current != "":
		_render(current)


func set_knowledge(k: Dictionary) -> void:
	entries.clear()
	order.clear()
	for e in k.get("glossary", []):
		entries[str(e["id"])] = e
		order.append(str(e["id"]))
	_refill()
	if current != "" and entries.has(current):
		_render(current)


func _shown(e: Dictionary) -> bool:
	if str(e.get("level", "")) == "player" and not show_player:
		return false
	var q := search.text.strip_edges().to_lower()
	if q == "":
		return true
	var hay := (str(e.get("name", "")) + " " + " ".join(e.get("names", [])) + " " + str(e.get("short", ""))).to_lower()
	return q in hay


func _refill() -> void:
	tree.clear()
	var root := tree.create_item()
	var pc := pack.panel_colors() if pack else {"title": Color.WHITE, "muted": Color.GRAY}
	for g in GROUPS:
		var kids := order.filter(func(id): return entries[id].get("kind") == g[0] and _shown(entries[id]))
		if kids.is_empty():
			continue
		var head := tree.create_item(root)
		head.set_text(0, "%s (%d)" % [tr(g[1]), kids.size()])
		head.set_selectable(0, false)
		head.set_custom_color(0, pc["title"])
		kids.sort_custom(func(a, b): return str(entries[a]["name"]).naturalnocasecmp_to(str(entries[b]["name"])) < 0)
		for id in kids:
			var e: Dictionary = entries[id]
			var it := tree.create_item(head)
			it.set_text(0, str(e["name"]))
			it.set_metadata(0, id)
			it.set_tooltip_text(0, str(e.get("short", "")))
			if e.get("level") == "player":
				it.set_custom_color(0, pc["muted"])
				it.set_text(0, str(e["name"]) + "  " + tr("(only you know)"))
			if id == current:
				it.select(0)
	if current != "" and not entries.has(current):
		current = ""
		detail.text = ""


func _on_selected() -> void:
	var it := tree.get_selected()
	if it and it.get_metadata(0) != null:
		current = str(it.get_metadata(0))
		_render(current)


## Open one entry (a link was clicked). False if it isn't in the glossary.
func show_entry(id: String) -> bool:
	if not entries.has(id):
		return false
	if entries[id].get("level") == "player" and not show_player:
		player_box.button_pressed = true   # shows what only the player knows
	search.text = ""
	current = id
	_refill()
	_render(id)
	var it := tree.get_selected()
	if it:
		tree.scroll_to_item(it)
	return true


func _render(id: String) -> void:
	var e: Dictionary = entries.get(id, {})
	if e.is_empty():
		return
	var pc := pack.panel_colors() if pack else {"title": Color.WHITE, "muted": Color.GRAY, "text": Color.WHITE}
	var muted: String = (pc["muted"] as Color).to_html()
	var kind: String = {"you": "You", "person": "Person", "place": "Place", "thing": "Thing", "group": "Group",
				 "lore": "Lore", "world": "The world"}.get(str(e.get("kind", "")), "")
	var level: String = {"common": "common knowledge", "character": "you met this in the story",
				  "player": "only you, the player, know this: your character doesn't"}.get(str(e.get("level", "")), "")
	var t := "[font_size=%d][color=#%s]%s[/color][/font_size]\n" % [(pack.size() + 5) if pack else 22,
		(pc["title"] as Color).to_html(), LinkText.esc(str(e["name"]))]
	t += "[color=#%s]%s · %s[/color]\n" % [muted, tr(kind), tr(level)]
	for s in e.get("status", []):
		t += LinkText.esc(str(s)) + "\n"
	if str(e.get("text", "")) != "":
		t += "\n" + LinkText.esc(str(e["text"])) + "\n"
	var others: Array = e.get("names", []).filter(func(n): return str(n).to_lower() != str(e["name"]).to_lower())
	if not others.is_empty():
		t += "\n[color=#%s]%s[/color] %s\n" % [muted, tr("Also called:"), LinkText.esc(", ".join(others))]
	var seen: Array = e.get("seen", [])
	if not seen.is_empty():
		t += "\n[color=#%s]%s[/color]\n" % [muted, tr("What you saw and heard")]
		for s in seen:
			var where := " · ".join([str(s.get("clock", "")), str(s.get("place", ""))].filter(func(x): return x != ""))
			var ooc := "  " + tr("(out of character)") if s.get("level") == "player" else ""
			t += "[color=#%s][font_size=%d]%s%s[/font_size][/color]\n%s\n" % [muted, (pack.size() - 3) if pack else 13,
				LinkText.esc(where), ooc, LinkText.esc(str(s.get("text", "")))]
	detail.text = t
	detail.scroll_to_line(0)
