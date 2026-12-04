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


const PLAIN_FONTS := {"body": "Inter.ttf", "italic": "Inter-Italic.ttf", "title": "Inter.ttf", "mono": "Inter.ttf"}
const REVEALS := ["fade", "typewriter", "subtitle", "ink", "glitch", "emerge", "plain"]


## The player's "plain font" setting overrides every theme's fonts with one
## plain, readable face (Inter); call again when the setting changes.
func _load_fonts() -> void:
	var f: Dictionary = PLAIN_FONTS if bool(GameSettings.get_value("plain_font")) else data.get("fonts", {})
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
	return int(round(float(data.get("font_size", 17)) * clampf(float(GameSettings.get_value("text_scale")), 0.7, 1.8)))


## How the theme's text arrives (RevealFX): its "reveal": {"style": ...}.
func reveal_style() -> String:
	var s := str(data.get("reveal", {}).get("style", "fade")) if data.get("reveal") is Dictionary else "fade"
	return s if s in REVEALS else "fade"


## The settings changed (plain font, text size): fonts again.
func refresh_fonts() -> void:
	_load_fonts()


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
	for state in ["normal", "hover", "pressed", "hover_pressed", "focus", "disabled"]:
		th.set_stylebox(state, "Button", button_box(state))
	th.set_color("font_color", "Button", text)
	th.set_color("font_hover_color", "Button", text)
	th.set_color("font_focus_color", "Button", text)
	th.set_color("font_pressed_color", "Button", text)
	th.set_color("font_hover_pressed_color", "Button", text)
	th.set_color("font_disabled_color", "Button", Color(text, 0.45))
	var input := StyleBoxFlat.new()
	input.bg_color = Color(str(c.get("input_bg", "#111111")))
	input.border_color = border
	input.set_border_width_all(1)
	input.set_corner_radius_all(maxi(10, int(c.get("input_radius", c.get("radius", 2)))))  # modern: always rounded
	input.anti_aliasing = true
	input.set_content_margin_all(10)
	th.set_stylebox("normal", "LineEdit", input)
	th.set_stylebox("focus", "LineEdit", input)
	th.set_color("font_color", "LineEdit", input_text())
	th.set_color("font_placeholder_color", "LineEdit", col("muted", "#888888"))
	th.set_color("caret_color", "LineEdit", col("accent", "#ffffff"))
	th.set_color("font_color", "Label", name_color())
	th.set_font("normal_font", "RichTextLabel", fonts["body"])
	th.set_font("italics_font", "RichTextLabel", fonts["italic"])
	th.set_font("bold_font", "RichTextLabel", fonts["bold"])
	th.set_font("bold_italics_font", "RichTextLabel", fonts["italic"])
	th.set_font("mono_font", "RichTextLabel", fonts["mono"])
	_panel_theme(th, text, border)
	return th


# ---- buttons: layers, like the bubbles -------------------------------------------
## Every theme's buttons are soft and modern by default: rounded, no shadow,
## a faint top-to-bottom gradient in the fill and a soft gradient border.
## A theme can draw its own with "buttons" (see themes/README.md):
##   {"radius": 10, "padding": [14, 7], "layers": [...any bubble layers, SVG too...],
##    "hover": {"layers": [...]}, "pressed": {...}, "disabled": {...}, "focus": {...}}
## The layers' @bg, @border, @text and @accent are the state's colours, so one
## list of layers already looks different when hovered, pressed or disabled.
func button_layers(radius: float) -> Array:
	var o := {"shape": "rounded", "radius": radius}
	var oi := {"shape": "rounded", "radius": radius, "inset": 0.5}
	return [{"type": "fill", "outline": o, "color": "@bg", "lighten": 0.04, "color2": "@bg", "lighten2": -0.03},
			{"type": "edge", "outline": oi, "color": "@border", "lighten": 0.18,
			 "color2": "@border", "alpha2": 0.35, "width": 1.2}]


## The colours of a button state.
func button_colors(state: String) -> Dictionary:
	var c: Dictionary = data.get("controls", {})
	var bg := Color(str(c.get("bg", "#222222")))
	var border := Color(str(c.get("border", "#888888")))
	var text := Color(str(c.get("text", "#eeeeee")))
	var accent := col("accent", "#ffffff")
	var window := Color(str(data.get("background", {}).get("color", "#000000")))
	match state:
		"hover":
			bg = bg.lerp(text, 0.07)
			border = border.lerp(accent, 0.55)
		"pressed":
			bg = bg.lerp(accent, 0.22)
			border = accent
		"hover_pressed":
			bg = bg.lerp(accent, 0.3)
			border = accent
		"disabled":  # faded toward the window, not greyed
			bg = Color(bg.lerp(window, 0.2), 0.45)
			border = Color(border, 0.45)
			text = Color(text, 0.45)
	return {"bg": bg, "border": border, "text": text, "accent": accent}


func button_box(state: String) -> StyleBox:
	var b: Dictionary = data.get("buttons", {})
	var radius := float(b.get("radius", 10))
	var pad: Array = b.get("padding", [14, 7])
	var layers: Array = b.get("layers", button_layers(radius))
	if state == "focus":
		var ring := [{"type": "edge", "outline": {"shape": "rounded", "radius": radius + 2, "inset": -2},
					  "color": "@accent", "alpha": 0.55, "width": 1.5}]
		layers = b.get("focus", {}).get("layers", ring)
	elif b.get(state, {}) is Dictionary and b.get(state, {}).has("layers"):
		layers = b[state]["layers"]
	elif state == "hover_pressed" and b.get("pressed", {}) is Dictionary and b.get("pressed", {}).has("layers"):
		layers = b["pressed"]["layers"]
	var box := LayerBox.new(self, layers, button_colors(state), pad)
	return box


## The input's text: whichever of the theme's two text colours reads on the box.
func input_text() -> Color:
	var c: Dictionary = data.get("controls", {})
	var text := Color(str(c.get("text", "#eeeeee")))
	var narration_text := Color(str(data.get("bubbles", {}).get("narration", {}).get("text", "#eeeeee")))
	var box_l := Color(str(c.get("input_bg", "#111111"))).get_luminance()
	return narration_text if absf(narration_text.get_luminance() - box_l) > absf(text.get_luminance() - box_l) else text


## The floating prompt (PromptBox): the theme's "prompt" layers, else a soft
## rounded box with a gradient border that turns to the accent when focused.
## {"radius": 22, "layers": [...], "focus": {"layers": [...]}}; @bg is the
## input box's colour.
func prompt_box(focused: bool, radius: float) -> StyleBox:
	var p: Dictionary = data.get("prompt", {})
	var c: Dictionary = data.get("controls", {})
	var cols := {"bg": Color(str(c.get("input_bg", "#111111"))), "border": Color(str(c.get("border", "#888888"))),
				 "text": input_text(), "accent": col("accent", "#ffffff")}
	var o := {"shape": "rounded", "radius": radius}
	var oi := {"shape": "rounded", "radius": radius, "inset": 0.5}
	var layers: Array = [{"type": "fill", "outline": o, "color": "@bg", "lighten": 0.03, "color2": "@bg", "lighten2": -0.02},
		{"type": "edge", "outline": oi, "color": "@border", "lighten": 0.2, "color2": "@border", "alpha2": 0.3, "width": 1.2}]
	if focused:
		layers[1] = {"type": "edge", "outline": oi, "color": "@accent", "alpha": 0.85, "color2": "@border", "alpha2": 0.5, "width": 1.5}
	if p.get("layers") is Array:
		layers = p["layers"]
	if focused and p.get("focus", {}) is Dictionary and p.get("focus", {}).get("layers") is Array:
		layers = p["focus"]["layers"]
	return LayerBox.new(self, layers, cols, [0, 0])


# ---- the side panels (phase 4) ---------------------------------------------------
## A colour written as in the layers: "@accent", "@muted", "@text", "$palette", "#hex".
func token(s: String, fallback: Color) -> Color:
	if s == "":
		return fallback
	if s.begins_with("@"):
		var k := s.substr(1)
		if k in ["accent", "muted", "text"]:
			return col(k, fallback.to_html())
		if k == "window":
			return Color(str(data.get("background", {}).get("color", "#000000")))
		return Color(str(data.get("controls", {}).get(k, fallback.to_html())))
	if s.begins_with("$"):
		return Color(str(data.get("palette", {}).get(s.substr(1), fallback.to_html())))
	return Color(s) if Color.html_is_valid(s) else fallback


## The panels' colours: the theme's "panels" ({bg, border, text, title}),
## else made from its controls and window. bg keeps an alpha: the window's
## background shows through a little.
func panel_colors() -> Dictionary:
	var c: Dictionary = data.get("controls", {})
	var pc: Dictionary = data.get("panels", {})
	var bg := Color(str(pc.get("bg", c.get("input_bg", "#111111"))))
	if not pc.has("bg"):
		bg.a = 0.92
	var text := Color(str(pc.get("text", "")) if pc.has("text") else str(c.get("text", "#eeeeee")))
	var narration := Color(str(data.get("bubbles", {}).get("narration", {}).get("text", "#eeeeee")))
	if not pc.has("text") and absf(narration.get_luminance() - bg.get_luminance()) > absf(text.get_luminance() - bg.get_luminance()):
		text = narration
	# headings and muted text must read on the panel: the window's colours
	# (made for a dark window) don't on a parchment panel
	var title := Color(str(pc.get("title", "")) if pc.has("title") else name_color().to_html())
	for cand in [title, col("accent", "#ffffff"), text]:
		if _contrast(cand, bg) >= 3.0:
			title = cand
			break
	var muted := col("muted", "#888888")
	if _contrast(muted, bg) < 2.6:
		muted = text.lerp(bg, 0.35)
	return {"bg": bg, "border": Color(str(pc.get("border", c.get("border", "#888888")))), "text": text,
			"title": title, "muted": muted, "accent": col("accent", "#ffffff") if _contrast(col("accent", "#ffffff"), bg) >= 2.5 else title}


static func _contrast(a: Color, b: Color) -> float:
	var la := a.get_luminance() + 0.05
	var lb := b.get_luminance() + 0.05
	return maxf(la, lb) / minf(la, lb)


## How glossary links look in the bubbles: the theme's "links"
## {"color": "@accent" | "$name" | "#hex" | "" (the text's own), "line":
## "dotted" | "solid" | "none", "alpha": 0-1 (the line's)}. Default: a faint
## dotted line in the text's own colour.
func link_style() -> Dictionary:
	var l: Dictionary = data.get("links", {})
	var c := str(l.get("color", ""))
	return {"color": token(c, Color(0, 0, 0, 0)) if c != "" else null,
			"line": str(l.get("line", "dotted")), "alpha": clampf(float(l.get("alpha", 0.55)), 0.0, 1.0)}


func _panel_theme(th: Theme, text: Color, border: Color) -> void:
	var p := panel_colors()
	var sb := StyleBoxFlat.new()
	sb.bg_color = p["bg"]
	sb.border_color = p["border"]
	sb.set_border_width_all(1)
	sb.set_corner_radius_all(int(data.get("panels", {}).get("radius", 12)))
	sb.border_color = Color(p["border"], 0.55)
	sb.anti_aliasing = true
	sb.set_content_margin_all(10)
	th.set_stylebox("panel", "PanelContainer", sb)
	# thin, rounded scroll bars that keep out of the way
	for kind in ["VScrollBar", "HScrollBar"]:
		var track := StyleBoxEmpty.new()
		track.set_content_margin_all(3)
		th.set_stylebox("scroll", kind, track)
		th.set_stylebox("scroll_focus", kind, track)
		for st in [["grabber", 0.22], ["grabber_highlight", 0.38], ["grabber_pressed", 0.5]]:
			var g := StyleBoxFlat.new()
			g.bg_color = Color(p["text"], st[1])
			g.set_corner_radius_all(4)
			g.set_content_margin_all(3)
			g.anti_aliasing = true
			th.set_stylebox(st[0], kind, g)
	# check boxes: rounded, the accent when on (drawn from SVG in the theme's colours)
	var box_svg := '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18"><rect x="1" y="1" width="16" height="16" rx="5" fill="none" stroke="%s" stroke-opacity="0.7" stroke-width="1.4"/></svg>' % ("#" + p["text"].to_html(false))
	var on_svg := '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18"><rect x="1" y="1" width="16" height="16" rx="5" fill="%s"/><path d="M5 9.4l2.6 2.6L13 6.4" fill="none" stroke="%s" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>' % ["#" + p["accent"].to_html(false), "#" + (Color.BLACK if p["accent"].get_luminance() > 0.55 else Color.WHITE).to_html(false)]
	for pair in [["unchecked", box_svg], ["checked", on_svg], ["unchecked_disabled", box_svg], ["checked_disabled", on_svg]]:
		var img := Image.new()
		if img.load_svg_from_string(pair[1], 1.0) == OK:
			th.set_icon(pair[0], "CheckBox", ImageTexture.create_from_image(img))
	var flat := StyleBoxEmpty.new()
	th.set_stylebox("panel", "Tree", flat)
	th.set_stylebox("focus", "Tree", flat)
	th.set_color("font_color", "Tree", p["text"])
	th.set_color("font_selected_color", "Tree", p["text"])
	th.set_color("children_hl_line_color", "Tree", p["border"])
	var sel := StyleBoxFlat.new()
	sel.bg_color = Color(p["accent"], 0.25)
	sel.set_corner_radius_all(3)
	th.set_stylebox("selected", "Tree", sel)
	th.set_stylebox("selected_focus", "Tree", sel)
	th.set_color("default_color", "RichTextLabel", p["text"])
	var te := StyleBoxFlat.new()
	te.bg_color = Color(p["bg"].darkened(0.25), 0.6)
	te.border_color = p["border"]
	te.set_border_width_all(1)
	te.set_content_margin_all(8)
	th.set_stylebox("normal", "TextEdit", te)
	th.set_stylebox("focus", "TextEdit", te)
	th.set_color("font_color", "TextEdit", p["text"])
	th.set_color("caret_color", "TextEdit", p["accent"])
	th.set_color("font_placeholder_color", "TextEdit", Color(p["text"], 0.55))
	th.set_color("font_color", "CheckBox", p["text"])
	th.set_color("font_hover_color", "CheckBox", p["text"])
	th.set_color("font_pressed_color", "CheckBox", p["text"])
	th.set_stylebox("normal", "CheckBox", StyleBoxEmpty.new())
	th.set_stylebox("hover", "CheckBox", StyleBoxEmpty.new())
	th.set_stylebox("pressed", "CheckBox", StyleBoxEmpty.new())
	th.set_color("font_color", "LinkButton", p["text"])
	th.set_color("font_hover_color", "LinkButton", p["accent"])
	th.set_color("font_pressed_color", "LinkButton", p["accent"])
	for kind in ["HSplitContainer", "VSplitContainer"]:
		th.set_constant("separation", kind, 8)
	# sliders: a thin rounded track, filled in the accent, a round grabber
	var track := StyleBoxFlat.new()
	track.bg_color = Color(p["text"], 0.16)
	track.set_corner_radius_all(3)
	track.content_margin_top = 3
	track.content_margin_bottom = 3
	var fill := StyleBoxFlat.new()
	fill.bg_color = p["accent"]
	fill.set_corner_radius_all(3)
	fill.content_margin_top = 3
	fill.content_margin_bottom = 3
	th.set_stylebox("slider", "HSlider", track)
	th.set_stylebox("grabber_area", "HSlider", fill)
	th.set_stylebox("grabber_area_highlight", "HSlider", fill)
	var acc: String = "#" + (p["accent"] as Color).to_html(false)
	var surf: String = "#" + Color(p["bg"], 1.0).to_html(false)
	for pair in [["grabber", 0.0], ["grabber_highlight", 2.0], ["grabber_disabled", 0.0]]:
		var g := '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20"><circle cx="10" cy="10" r="%s" fill="%s" stroke="%s" stroke-width="2"/></svg>' % [str(7.0 + pair[1] * 0.5), acc, surf]
		_svg_icon(th, pair[0], "HSlider", g)
	# switches (CheckButton): a pill with a knob, the accent when on
	var ink: String = "#" + (p["text"] as Color).to_html(false)
	var off := '<svg xmlns="http://www.w3.org/2000/svg" width="38" height="22"><rect x="1" y="1" width="36" height="20" rx="10" fill="%s" fill-opacity="0.18" stroke="%s" stroke-opacity="0.35"/><circle cx="11" cy="11" r="7" fill="%s" fill-opacity="0.75"/></svg>' % [ink, ink, ink]
	var on := '<svg xmlns="http://www.w3.org/2000/svg" width="38" height="22"><rect x="1" y="1" width="36" height="20" rx="10" fill="%s"/><circle cx="27" cy="11" r="7" fill="%s"/></svg>' % [acc, "#" + (Color.BLACK if p["accent"].get_luminance() > 0.55 else Color.WHITE).to_html(false)]
	for pair in [["unchecked", off], ["checked", on], ["unchecked_disabled", off], ["checked_disabled", on]]:
		_svg_icon(th, pair[0], "CheckButton", pair[1])
	th.set_color("font_color", "CheckButton", p["text"])
	th.set_color("font_hover_color", "CheckButton", p["text"])
	th.set_color("font_pressed_color", "CheckButton", p["text"])
	th.set_color("font_hover_pressed_color", "CheckButton", p["text"])
	for st in ["normal", "hover", "pressed", "hover_pressed", "focus"]:
		th.set_stylebox(st, "CheckButton", StyleBoxEmpty.new())


func _svg_icon(th: Theme, name: String, kind: String, svg: String) -> void:
	var img := Image.new()
	if img.load_svg_from_string(svg, 1.0) == OK:
		th.set_icon(name, kind, ImageTexture.create_from_image(img))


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

