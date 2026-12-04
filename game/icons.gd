class_name Icons
extends RefCounted
## Line icons for the panels (24x24, stroke-drawn, our own), rasterised in
## any colour: the top bar's buttons and the panels' titles.

const PATHS := {
	"here": '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
	"glossary": '<path d="M2 5h6a4 4 0 0 1 4 4v11a3 3 0 0 0-3-3H2z"/><path d="M22 5h-6a4 4 0 0 0-4 4v11a3 3 0 0 1 3-3h7z"/>',
	"timeline": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
	"graph": '<circle cx="5.5" cy="6" r="2.5"/><circle cx="18.5" cy="8" r="2.5"/><circle cx="9" cy="18.5" r="2.5"/><path d="M8 6.4l8 1.2M6.2 8.4l2 7.6M16.7 10l-5.8 6.6"/>',
	"notes": '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
	"settings": '<path d="M4 6h9M17 6h3M4 12h3M11 12h9M4 18h11M19 18h1"/><circle cx="15" cy="6" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="17" cy="18" r="2"/>',
	"close": '<path d="M6 6l12 12M18 6L6 18"/>',
	"plus": '<path d="M12 5v14M5 12h14"/>',
	"minus": '<path d="M5 12h14"/>',
	"fit": '<path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/>',
	"rearrange": '<path d="M20 11a8 8 0 0 0-14.6-4.5L4 8"/><path d="M4 3v5h5"/><path d="M4 13a8 8 0 0 0 14.6 4.5L20 16"/><path d="M20 21v-5h-5"/>',
}

static var _cache := {}


static func get_icon(name: String, color: Color, size := 18) -> Texture2D:
	var key := "%s|%s|%d" % [name, color.to_html(), size]
	if _cache.has(key):
		return _cache[key]
	var svg := '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#%s" stroke-opacity="%.3f" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">%s</svg>' % [
		color.to_html(false), color.a, PATHS.get(name, "")]
	var img := Image.new()
	var tex: Texture2D = null
	if img.load_svg_from_string(svg, size / 24.0) == OK:
		tex = ImageTexture.create_from_image(img)
	_cache[key] = tex
	return tex
