class_name ThemePack
extends RefCounted
## A visual theme (game/themes/<name>.json), with a world's own overrides
## merged in (the wiki's theme.json, passed on by the service). It holds the
## palette, the fonts, how each bubble kind is drawn ("shapes": layer lists
## that StylePainter interprets) and the window's background (Backdrop), and
## builds a Godot Theme so buttons, the input box and labels follow it too.
## The format is documented in game/themes/README.md.

const DEFAULT := "scifi"

var data := {}
var fonts := {}      # body, italic, bold, title, mono -> Font
var dir := ""        # a theme file's own folder (--theme-file): its SVGs are looked for there first
var _svg_src := {}   # file -> SVG text ("" = not found)
var _svg_tex := {}   # hash of the recoloured SVG text + scale -> ImageTexture


static func load_pack(name: String, overrides: Dictionary = {}) -> ThemePack:
	var p := ThemePack.new()
	var base := _read(name if name != "" else DEFAULT)
	if base.is_empty():
		base = _read(DEFAULT)
	if name == "":
		# a theme of its own: only the default's colours and fonts fill its gaps,
		# not the default's look (its shapes and background pattern)
		base.erase("shapes")
		base["background"] = {"color": base.get("background", {}).get("color", "#111111"), "layers": []}
	p.data = _merge(base, overrides)
	p._load_fonts()
	return p


## A theme file anywhere on disk (a world's wiki/theme.json, or one being
## written): {"base": "<built-in>", ...overrides} or a whole theme of its own,
## laid over the default theme so anything it leaves out still works.
static func from_file(path: String) -> ThemePack:
	var d = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
	if not d is Dictionary:
		push_warning("theme file not found or not JSON: %s" % path)
		return load_pack(DEFAULT)
	var over: Dictionary = d.duplicate(true)
	var base := str(over.get("base", ""))
	over.erase("base")
	var p := load_pack(base, over)
	p.dir = path.get_base_dir()
	return p


static func names() -> PackedStringArray:
	var out := PackedStringArray()
	for f in DirAccess.get_files_at("res://themes"):
		if f.ends_with(".json"):
			out.append(f.get_basename())
	return out


static func _read(name: String) -> Dictionary:
	var path := "res://themes/%s.json" % name
	if not FileAccess.file_exists(path):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(path))
	return d if d is Dictionary else {}


static func _merge(a: Dictionary, b: Dictionary) -> Dictionary:
	var out := a.duplicate(true)
	for k in b:
		if out.has(k) and out[k] is Dictionary and b[k] is Dictionary:
			out[k] = _merge(out[k], b[k])
		else:
			out[k] = b[k]
	return out


func _load_fonts() -> void:
	var f: Dictionary = data.get("fonts", {})
	for key in ["body", "italic", "title", "mono"]:
		var file := str(f.get(key, f.get("body", "")))
		var path := "res://themes/fonts/%s" % file
		fonts[key] = load(path) if file != "" and ResourceLoader.exists(path) else ThemeDB.fallback_font
	var bold := FontVariation.new()
	bold.base_font = fonts["body"]
	bold.variation_embolden = 0.9
	fonts["bold"] = bold


# What a theme gets when it doesn't describe a bubble kind (README: "Fallbacks").
const DEFAULT_SHAPE := {"padding": [20, 12], "layers": [
	{"type": "fill", "outline": {"shape": "rounded", "radius": 12}},
	{"type": "edge", "outline": {"shape": "rounded", "radius": 12}, "width": 1}]}
const DEFAULT_SHOUT := {"padding": [32, 24], "layers": [
	{"type": "fill", "outline": {"shape": "burst", "inset": 8}},
	{"type": "edge", "outline": {"shape": "burst", "inset": 8}, "width": 2}]}


## The layers that draw one bubble kind. Looked up from the most specific
## key to the least: the delivery or role (shout, whisper, thought,
## document, ooc, note, player), then who speaks (narration, npc), then the
## theme's "default"; then the built-in fallbacks.
func shape_for(keys: Array) -> Dictionary:
	var shapes: Dictionary = data.get("shapes", {})
	if not keys.is_empty() and shapes.has(keys[0]):
		return shapes[keys[0]]
	# a shout a theme doesn't describe is still a burst (in the theme's colours)
	if "shout" in keys:
		return DEFAULT_SHOUT
	var base: Dictionary = DEFAULT_SHAPE
	for k in keys:
		if shapes.has(k):
			base = shapes[k]
			break
	if "thought" in keys:  # the theme's usual bubble, with a dotted edge
		var t := base.duplicate(true)
		t["layers"] = t.get("layers", []) + [{"type": "edge", "line": "dotted", "outline": {"inset": 4}}]
		return t
	return base


func size() -> int:
	return int(data.get("font_size", 17))


func col(key: String, fallback := "#ffffff") -> Color:
	return Color(str(data.get(key, fallback)))


## Colours of a bubble kind: narration, npc, player, whisper, shout,
## thought, document, ooc, note.
func bubble(kind: String) -> Dictionary:
	var b: Dictionary = data.get("bubbles", {})
	var d: Dictionary = b.get(kind, b.get("npc", {}))
	return {"bg": Color(str(d.get("bg", "#222222"))), "border": Color(str(d.get("border", "#888888"))),
			"text": Color(str(d.get("text", "#eeeeee")))}


func name_color() -> Color:
	return Color(str(data.get("bubbles", {}).get("name", data.get("muted", "#999999"))))


func emotion_tint(emotion: String) -> Color:
	return Color(str(data.get("emotion_tint", {}).get(emotion, "#888888")))


## A Godot Theme for the whole window: fonts, labels, buttons, the input box.
func build_ui_theme() -> Theme:
	var th := Theme.new()
	th.default_font = fonts["body"]
	th.default_font_size = size()
	var c: Dictionary = data.get("controls", {})
	var bg := Color(str(c.get("bg", "#222222")))
	var border := Color(str(c.get("border", "#888888")))
	var text := Color(str(c.get("text", "#eeeeee")))
	for state in ["normal", "hover", "pressed", "focus", "disabled"]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = bg.lightened(0.08) if state == "hover" else (bg.darkened(0.15) if state == "pressed" else bg)
		if state == "disabled":
			sb.bg_color = bg.darkened(0.1)
		sb.border_color = border if state != "disabled" else border.darkened(0.4)
		sb.set_border_width_all(1)
		sb.set_corner_radius_all(int(c.get("radius", 4)))
		sb.set_content_margin_all(6)
		th.set_stylebox(state, "Button", sb)
	th.set_color("font_color", "Button", text)
	th.set_color("font_hover_color", "Button", text)
	th.set_color("font_pressed_color", "Button", text)
	th.set_color("font_disabled_color", "Button", text.darkened(0.45))
	var input := StyleBoxFlat.new()
	input.bg_color = Color(str(c.get("input_bg", "#111111")))
	input.border_color = border
	input.set_border_width_all(1)
	input.set_corner_radius_all(int(c.get("input_radius", c.get("radius", 2))))
	input.set_content_margin_all(10)
	th.set_stylebox("normal", "LineEdit", input)
	th.set_stylebox("focus", "LineEdit", input)
	# The input's text: whichever of the theme's two text colours reads on the box.
	var narration_text := Color(str(data.get("bubbles", {}).get("narration", {}).get("text", "#eeeeee")))
	var box_l := input.bg_color.get_luminance()
	var input_text := narration_text if absf(narration_text.get_luminance() - box_l) > absf(text.get_luminance() - box_l) else text
	th.set_color("font_color", "LineEdit", input_text)
	th.set_color("font_placeholder_color", "LineEdit", col("muted", "#888888"))
	th.set_color("caret_color", "LineEdit", col("accent", "#ffffff"))
	th.set_color("font_color", "Label", name_color())
	th.set_font("normal_font", "RichTextLabel", fonts["body"])
	th.set_font("italics_font", "RichTextLabel", fonts["italic"])
	th.set_font("bold_font", "RichTextLabel", fonts["bold"])
	th.set_font("bold_italics_font", "RichTextLabel", fonts["italic"])
	th.set_font("mono_font", "RichTextLabel", fonts["mono"])
	return th


# ---- characters' and groups' own looks (poc/speaker_style.py) --------------------
## "speaker:<name>" or "group:<name>" -> that style ({} if none):
## {"colors": {bg, border, text}, "name": "#..", "shape": {padding, layers}}
func speaker_style(key: String) -> Dictionary:
	var kind := key.get_slice(":", 0)
	var who := key.substr(kind.length() + 1)
	var section := "speakers" if kind == "speaker" else ("groups" if kind == "group" else "")
	if section == "" or who == "":
		return {}
	var st = data.get(section, {}).get(who, {})
	return st if st is Dictionary else {}


## A style that arrived during play (the DM's stylist).
func add_speaker_style(key: String, style: Dictionary) -> void:
	var kind := key.get_slice(":", 0)
	var section := "speakers" if kind == "speaker" else "groups"
	if not data.has(section) or not data[section] is Dictionary:
		data[section] = {}
	data[section][key.substr(kind.length() + 1)] = style


# ---- SVG artwork ------------------------------------------------------------------
## The text of an SVG a theme names ("file": "romance/paper.svg"), looked for:
## 1. in the theme's "assets" (a world's wiki SVGs, inlined by the service);
## 2. next to a theme file opened with --theme-file;
## 3. in res://themes/ (the built-in themes' artwork).
## Paths stay inside those folders: no "..", no absolute paths.
func svg_source(file: String) -> String:
	if _svg_src.has(file):
		return _svg_src[file]
	var text := ""
	var assets: Dictionary = data.get("assets", {})
	if assets.has(file):
		text = str(assets[file])
	elif file != "" and not file.contains("..") and not file.is_absolute_path():
		for root in ([dir] if dir != "" else []) + ["res://themes"]:
			var path: String = root.path_join(file)
			if FileAccess.file_exists(path):
				text = FileAccess.get_file_as_string(path)
				break
	if text == "":
		push_warning("theme SVG not found: %s" % file)
	_svg_src[file] = text
	return text


## The SVG as a texture, recoloured: "@bg", "@border", "@text", "@accent",
## "@muted" and "$palette" written in the SVG become those colours, and
## `recolor` maps the drawing's own colours ({"#ff00ff": "@bg"}) the same way,
## so an SVG drawn with real colours in any editor can follow the theme.
func svg_texture(file: String, tokens: Dictionary, recolor: Dictionary, scale := 1.0) -> Texture2D:
	var text := svg_source(file)
	if text == "":
		return null
	for from in recolor:  # the drawing's colours first (case-insensitive: #FF00FF and #ff00ff)
		var to := str(recolor[from])
		var c: String = tokens.get(to, to)
		text = text.replacen(str(from), c)
	var keys := tokens.keys()
	keys.sort_custom(func(a, b): return str(a).length() > str(b).length())  # "$gold_dark" before "$gold"
	for k in keys:
		text = text.replace(str(k), str(tokens[k]))
	var key := "%d|%s" % [text.hash(), scale]
	if _svg_tex.has(key):
		return _svg_tex[key]
	var img := Image.new()
	if img.load_svg_from_string(text, scale) != OK:
		push_warning("theme SVG could not be read: %s" % file)
		_svg_tex[key] = null
		return null
	var tex := ImageTexture.create_from_image(img)
	_svg_tex[key] = tex
	return tex


## Colour tokens for SVGs: the general ones and the palette, plus `own`
## (a bubble kind's @bg/@border/@text). Colours become #rrggbb; opacity
## belongs in the SVG (fill-opacity) or the layer's "alpha".
func svg_tokens(own: Dictionary = {}) -> Dictionary:
	var t := {"@accent": "#" + col("accent", "#ffffff").to_html(false),
			  "@muted": "#" + col("muted", "#888888").to_html(false),
			  "@text": "#" + col("text", "#eeeeee").to_html(false),
			  "@window": "#" + Color(str(data.get("background", {}).get("color", "#111111"))).to_html(false)}
	var pal: Dictionary = data.get("palette", {})
	for k in pal:
		if pal[k] is String:
			t["$" + str(k)] = "#" + Color(str(pal[k])).to_html(false)
	for k in own:
		t["@" + str(k)] = "#" + Color(own[k]).to_html(false)
	return t

