class_name LayerBox
extends StyleBox
## A StyleBox drawn from a theme's layers (StylePainter), like a bubble:
## buttons in every theme (ThemePack.build_ui_theme), and anything else a
## theme describes with layers, SVG artwork included.

var pack: ThemePack
var layers: Array = []
var colors := {}         # bg, border, text, accent for this state
var seed_ := 7


func _init(p: ThemePack = null, layer_list: Array = [], cols := {}, padding := [14, 7]) -> void:
	pack = p
	layers = layer_list
	colors = cols
	var pad: Array = padding if padding.size() == 4 else [padding[0], padding[1], padding[0], padding[1]]
	content_margin_left = float(pad[0])
	content_margin_top = float(pad[1])
	content_margin_right = float(pad[2])
	content_margin_bottom = float(pad[3])


func _draw(to_canvas_item: RID, rect: Rect2) -> void:
	if pack == null or layers.is_empty():
		return
	var painter := StylePainter.new()
	painter.canvas = RidCanvas.new(to_canvas_item)
	painter.rect = rect
	painter.colors = colors
	painter.pack = pack
	painter.rng = RandomNumberGenerator.new()
	painter.rng.seed = seed_ + int(rect.size.x) * 31 + int(rect.size.y)  # the same wobble on every redraw
	painter.paint(layers)
