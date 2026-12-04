class_name TimelineRail
extends Control
## The timeline's line and dot beside one moment.

var color := Color.WHITE
var first := false
var last := false


func _init() -> void:
	custom_minimum_size = Vector2(22, 0)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	var x := size.x / 2.0
	draw_line(Vector2(x, 0.0 if not first else 12.0), Vector2(x, size.y if not last else 12.0), Color(color, 0.45), 2.0)
	draw_circle(Vector2(x, 12), 5.0, color)
