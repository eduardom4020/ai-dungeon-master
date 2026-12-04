class_name Dock
extends Control
## Dockable panels, VS Code style (milestone 1 plan, 2a). Godot has no
## docking for game UIs (the editor's docks don't exist at runtime), so this
## is a small one:
##
## - Three areas around the chat: left, right and bottom. Each holds one or
##   more slots, side by side with a draggable divider; a slot holds one or
##   more panels as tabs.
## - Drag a panel's tab: the drop zones light up. Drop it on an area's edge
##   (a new slot there), on a slot (a tab in it), or anywhere else (it floats
##   there). A floating panel is a small window inside the game window:
##   drag its tab to move or dock it, its corner to resize it, x to close it.
## - Panels open and close from the top bar's buttons; a closed panel comes
##   back where it was.
## - The layout is saved per player (user://layout.json) and restored.
##
## Floating panels are drawn inside the game window rather than as OS
## windows (Godot's Window nodes): they then work the same on every platform
## and in full screen, and a drag can go from one to the other.

signal layout_changed
signal panel_shown(id: String)

const LAYOUT_FILE := "user://layout.json"
const EDGE := 56          # px: the width of the edge drop zones
const MIN_FLOAT := Vector2(260, 180)

var center: Control                      # the chat column
var panels := {}                         # id -> {"node": Control, "title": String}
var areas := {"left": [], "right": [], "bottom": []}   # area -> [slot: [panel ids]]
var active := {}                         # panel id -> true when it's its slot's shown tab
var floats := {}                         # panel id -> Rect2
var last_place := {}                     # panel id -> where it was before it was closed
var sizes := {"left": 300.0, "right": 360.0, "bottom": 220.0}
var layout_file := LAYOUT_FILE
var save_enabled := true
var accent := Color.WHITE                # the drop zones' colour (the theme's accent)
var pack: ThemePack                      # titles and icons follow the theme


## A small close (x) icon button for a panel's title bar.
func close_button(id: String) -> Button:
	var x := Button.new()
	x.flat = true
	x.focus_mode = Control.FOCUS_NONE
	x.tooltip_text = "Close this panel (reopen it from the top bar)"
	x.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	if pack:
		x.icon = Icons.get_icon("close", Color(pack.panel_colors()["muted"], 0.9), 16)
	else:
		x.text = "x"
	for st in ["normal", "hover", "pressed", "focus"]:
		x.add_theme_stylebox_override(st, StyleBoxEmpty.new())
	x.pressed.connect(func(): close(id))
	return x

var _root: HSplitContainer
var _mid: HSplitContainer
var _col: VSplitContainer
var _holders := {}                      # area -> Container
var _slot_nodes := []                    # [{area, index, node}] for the drop zones
var _float_layer: Control
var _floating := {}                      # panel id -> DockFloat
var _drop: DockDrop


func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## center: the chat column; it stays in the middle, the areas around it.
func setup(center_: Control) -> void:
	center = center_
	_root = HSplitContainer.new()
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_root)
	for a in ["left", "right", "bottom"]:
		var h := MarginContainer.new()
		h.name = "area_" + a
		_holders[a] = h
	_mid = HSplitContainer.new()
	_col = VSplitContainer.new()
	_col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_mid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	center.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_root.add_child(_holders["left"])
	_root.add_child(_mid)
	_mid.add_child(_col)
	_mid.add_child(_holders["right"])
	_col.add_child(center)
	_col.add_child(_holders["bottom"])
	for s in [_root, _mid, _col]:
		s.dragged.connect(func(_o): _remember_sizes())
	_float_layer = Control.new()
	_float_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_float_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_float_layer)
	_drop = DockDrop.new()
	_drop.dock = self
	add_child(_drop)


func add_panel(id: String, title: String, node: Control) -> void:
	panels[id] = {"node": node, "title": title}
	node.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	node.size_flags_vertical = Control.SIZE_EXPAND_FILL


# ---- where each panel is ------------------------------------------------------------
func where(id: String) -> Dictionary:
	for a in areas:
		for i in areas[a].size():
			if id in areas[a][i]:
				return {"area": a, "slot": i}
	if floats.has(id):
		return {"area": "float", "rect": floats[id]}
	return {}


func is_open(id: String) -> bool:
	return not where(id).is_empty()


func _take(id: String) -> void:
	for a in areas:
		for slot in areas[a]:
			slot.erase(id)
		areas[a] = areas[a].filter(func(s): return not s.is_empty())
	floats.erase(id)
	active.erase(id)


## Put a panel somewhere. area: left | right | bottom | float. slot: an
## existing slot's index (as a tab there), or -1 for a new slot at the end
## (new_slot_at: its index instead). rect: a floating panel's place and size.
func place(id: String, area: String, slot := -1, rect := Rect2(), new_slot_at := -1) -> void:
	if not panels.has(id):
		return
	var was := where(id)
	_take(id)
	if area == "float":
		if rect.size == Vector2.ZERO:
			var r: Variant = was.get("rect", last_place.get(id, {}).get("rect", null))
			rect = r if r is Rect2 else Rect2(size / 2 - Vector2(220, 180), Vector2(440, 360))
		floats[id] = _clamp_rect(rect)
	elif areas.has(area):
		if slot >= 0 and slot < areas[area].size():
			areas[area][slot].append(id)
		elif new_slot_at >= 0 and new_slot_at <= areas[area].size():
			areas[area].insert(new_slot_at, [id])
		else:
			areas[area].append([id])
	show_tab(id, false)
	_rebuild()
	panel_shown.emit(id)


func close(id: String) -> void:
	var w := where(id)
	if w.is_empty():
		return
	last_place[id] = w
	_take(id)
	_rebuild()


## Open a panel where it was last (or its default place), and show its tab.
func open(id: String, default_area := "right") -> void:
	if is_open(id):
		show_tab(id)
		panel_shown.emit(id)
		return
	var w: Dictionary = last_place.get(id, {"area": default_area, "slot": 0})
	if w.get("area") == "float":
		place(id, "float", -1, w.get("rect", Rect2()))
	else:
		var a: String = w.get("area", default_area)
		var s := int(w.get("slot", 0))
		place(id, a, s if s < areas[a].size() else -1)


func toggle(id: String, default_area := "right") -> void:
	if is_open(id) and _visible_now(id):
		close(id)
	else:
		open(id, default_area)


## Open, and when it's a tab behind another, bring it to the front; a closed
## panel opens floating when `float_if_closed` (a glossary link's click).
func reveal(id: String, float_if_closed := false) -> void:
	if not is_open(id) and float_if_closed:
		var r := Rect2(get_local_mouse_position() + Vector2(24, -140), Vector2(460, 420))
		place(id, "float", -1, r)
	elif not is_open(id):
		open(id)
	else:
		show_tab(id)
	if _floating.has(id):
		_floating[id].move_to_front()
	panel_shown.emit(id)


func _visible_now(id: String) -> bool:
	return floats.has(id) or active.get(id, false)


func show_tab(id: String, rebuild := true) -> void:
	var w := where(id)
	if w.get("area", "") in areas:
		for other in areas[w["area"]][w["slot"]]:
			active.erase(other)
		active[id] = true
	if rebuild:
		_rebuild()


# ---- building the tree of containers --------------------------------------------------
func _rebuild() -> void:
	for id in panels:
		var n: Control = panels[id]["node"]
		if n.get_parent():
			n.get_parent().remove_child(n)
	for f in _floating.values():
		f.queue_free()
	_floating.clear()
	_slot_nodes.clear()
	for a in _holders:
		var h: Control = _holders[a]
		for c in h.get_children():
			h.remove_child(c)
			c.queue_free()
		var slots: Array = areas[a]
		h.visible = not slots.is_empty()
		if slots.is_empty():
			continue
		var nodes := []
		for i in slots.size():
			var sn := DockSlot.new()
			sn.dock = self
			sn.area = a
			sn.index = i
			sn.build(slots[i])
			nodes.append(sn)
			_slot_nodes.append({"area": a, "index": i, "node": sn})
		h.add_child(_chain(nodes, a == "bottom", a))
	for id in floats:
		var f := DockFloat.new()
		f.dock = self
		f.panel_id = id
		_float_layer.add_child(f)
		f.build(floats[id])
		_floating[id] = f
	_apply_sizes()
	if save_enabled:
		save_layout()
	layout_changed.emit()


## Slots side by side, each pair with a draggable divider (nested splits).
func _chain(nodes: Array, horizontal: bool, area: String) -> Control:
	if nodes.size() == 1:
		return nodes[0]
	var sp: SplitContainer = HSplitContainer.new() if horizontal else VSplitContainer.new()
	sp.add_child(nodes[0])
	sp.add_child(_chain(nodes.slice(1), horizontal, area))
	nodes[0].size_flags_vertical = Control.SIZE_EXPAND_FILL
	nodes[0].size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return sp


func _apply_sizes() -> void:
	_holders["left"].custom_minimum_size.x = 0
	_holders["right"].custom_minimum_size.x = 0
	_holders["bottom"].custom_minimum_size.y = 0
	# The areas keep their size: the chat takes the rest. split_offset counts
	# from where the containers would put the divider by themselves.
	_holders["left"].size_flags_horizontal = Control.SIZE_FILL
	_holders["right"].size_flags_horizontal = Control.SIZE_FILL
	_holders["bottom"].size_flags_vertical = Control.SIZE_FILL
	_holders["left"].custom_minimum_size.x = 160
	_holders["right"].custom_minimum_size.x = 160
	_holders["bottom"].custom_minimum_size.y = 110
	await get_tree().process_frame
	if not is_inside_tree():
		return
	_set_split(_root, sizes["left"], false, true)
	_set_split(_mid, sizes["right"], false, false)
	_set_split(_col, sizes["bottom"], true, false)


## Put a split's divider so that its first (first=true) or second child is `px` big.
func _set_split(sp: SplitContainer, px: float, vertical: bool, first: bool) -> void:
	var total := sp.size.y if vertical else sp.size.x
	var a: Control = sp.get_child(0)
	var b: Control = sp.get_child(1)
	if not (a.visible and b.visible) or total <= 0:
		return
	var sep := float(sp.get_theme_constant("separation"))
	var a_min := a.get_combined_minimum_size().y if vertical else a.get_combined_minimum_size().x
	var b_min := b.get_combined_minimum_size().y if vertical else b.get_combined_minimum_size().x
	var want_a := px if first else total - px - sep
	want_a = clampf(want_a, a_min, total - sep - b_min)
	# Godot puts the divider at a's minimum size plus split_offset when only b
	# expands, at total - b's minimum when only a expands.
	var expand_a := (a.size_flags_vertical if vertical else a.size_flags_horizontal) & Control.SIZE_EXPAND
	var expand_b := (b.size_flags_vertical if vertical else b.size_flags_horizontal) & Control.SIZE_EXPAND
	var base := a_min
	if expand_a and not expand_b:
		base = total - sep - b_min
	elif expand_a and expand_b:
		base = (total - sep) / 2.0
	sp.split_offset = int(want_a - base)


func _remember_sizes() -> void:
	if _holders["left"].visible:
		sizes["left"] = _holders["left"].size.x
	if _holders["right"].visible:
		sizes["right"] = _holders["right"].size.x
	if _holders["bottom"].visible:
		sizes["bottom"] = _holders["bottom"].size.y
	if save_enabled:
		save_layout()


func _clamp_rect(r: Rect2) -> Rect2:
	var s := size if size != Vector2.ZERO else Vector2(1280, 720)
	var sz := Vector2(clampf(r.size.x, MIN_FLOAT.x, s.x), clampf(r.size.y, MIN_FLOAT.y, s.y))
	var pos := Vector2(clampf(r.position.x, 0, maxf(0, s.x - sz.x)), clampf(r.position.y, 0, maxf(0, s.y - sz.y)))
	return Rect2(pos, sz)


func float_moved(id: String, r: Rect2) -> void:
	floats[id] = _clamp_rect(r)
	if save_enabled:
		save_layout()


# ---- drag and drop --------------------------------------------------------------------
## (Floating panels' rects are in the dock's own coordinates; drag positions
## are global.)
## What's under `pos` during a drag: {kind: edge|slot|float, area, index, rect}.
func drop_target(pos: Vector2) -> Dictionary:
	var r := get_global_rect()
	var p := pos - r.position
	if p.x < EDGE:
		return {"kind": "edge", "area": "left", "rect": Rect2(r.position, Vector2(EDGE, r.size.y))}
	if p.x > r.size.x - EDGE:
		return {"kind": "edge", "area": "right", "rect": Rect2(r.position + Vector2(r.size.x - EDGE, 0), Vector2(EDGE, r.size.y))}
	if p.y > r.size.y - EDGE:
		return {"kind": "edge", "area": "bottom", "rect": Rect2(r.position + Vector2(EDGE, r.size.y - EDGE),
																 Vector2(r.size.x - 2 * EDGE, EDGE))}
	for s in _slot_nodes:
		var n: Control = s["node"]
		if is_instance_valid(n) and n.is_visible_in_tree() and n.get_global_rect().has_point(pos):
			return {"kind": "slot", "area": s["area"], "index": s["index"], "rect": n.get_global_rect()}
	return {"kind": "float", "rect": Rect2(pos - Vector2(20, 14), Vector2(440, 360))}  # global, for the highlight


func drop(id: String, pos: Vector2) -> void:
	var t := drop_target(pos)
	match t["kind"]:
		"edge":
			place(id, t["area"], -1)
		"slot":
			place(id, t["area"], int(t["index"]))
		_:
			var keep: Vector2 = floats[id].size if floats.has(id) else Vector2(440, 380)
			place(id, "float", -1, Rect2(pos - get_global_rect().position - Vector2(20, 14), keep))


func _notification(what: int) -> void:
	if not _drop:
		return
	if what == NOTIFICATION_DRAG_BEGIN:
		var d = get_viewport().gui_get_drag_data()
		if d is Dictionary and d.has("dock_panel"):
			_drop.start()
	elif what == NOTIFICATION_DRAG_END:
		_drop.stop()
	elif what == NOTIFICATION_RESIZED and is_inside_tree():
		_apply_sizes()


# ---- saving -------------------------------------------------------------------------
func to_dict() -> Dictionary:
	var fl := {}
	for id in floats:
		var r: Rect2 = floats[id]
		fl[id] = [r.position.x, r.position.y, r.size.x, r.size.y]
	var lp := {}
	for id in last_place:
		var w: Dictionary = last_place[id].duplicate()
		if w.get("rect") is Rect2:
			var r: Rect2 = w["rect"]
			w["rect"] = [r.position.x, r.position.y, r.size.x, r.size.y]
		lp[id] = w
	var act := active.keys()
	act.sort()
	return {"version": 1, "areas": areas, "floats": fl, "active": act, "last": lp, "sizes": sizes}


func from_dict(d: Dictionary) -> void:
	areas = {"left": [], "right": [], "bottom": []}
	for a in areas:
		for slot in d.get("areas", {}).get(a, []):
			var s: Array = (slot as Array).filter(func(id): return panels.has(str(id))).map(func(id): return str(id))
			if not s.is_empty():
				areas[a].append(s)
	floats.clear()
	for id in d.get("floats", {}):
		var v: Array = d["floats"][id]
		if panels.has(id) and v.size() == 4:
			floats[id] = Rect2(v[0], v[1], v[2], v[3])
	active.clear()
	for id in d.get("active", []):
		active[str(id)] = true
	last_place.clear()
	for id in d.get("last", {}):
		var w: Dictionary = d["last"][id]
		if w.has("slot"):
			w["slot"] = int(w["slot"])
		if w.get("rect") is Array and w["rect"].size() == 4:
			w["rect"] = Rect2(w["rect"][0], w["rect"][1], w["rect"][2], w["rect"][3])
		last_place[id] = w
	for k in sizes:
		sizes[k] = float(d.get("sizes", {}).get(k, sizes[k]))
	for a in areas:  # every slot shows one tab
		for slot in areas[a]:
			if not slot.any(func(id): return active.has(id)):
				active[slot[0]] = true
	_rebuild()


func save_layout() -> void:
	var f := FileAccess.open(layout_file, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(to_dict(), "  "))


## Restore the saved layout; false if there was none (the caller sets the default).
func load_layout() -> bool:
	if not FileAccess.file_exists(layout_file):
		return false
	var d = JSON.parse_string(FileAccess.get_file_as_string(layout_file))
	if not d is Dictionary:
		return false
	from_dict(d)
	return true
