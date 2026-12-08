# Prints Godot's own licence and its third-party notices as JSON (make_notices.py).
#   godot --headless -s scripts/notices/godot_notices.gd
extends SceneTree

func _init() -> void:
	print("@@JSON@@" + JSON.stringify({
		"version": Engine.get_version_info()["string"],
		"licence": Engine.get_license_text(),
		"copyright": Engine.get_copyright_info(),
		"licences": Engine.get_license_info(),
	}))
	quit()
