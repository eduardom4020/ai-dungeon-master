class_name GameSettings
extends RefCounted
## The player's settings (phase 5: accessibility, reading, sound, play),
## saved per player in user://settings.json and read from anywhere:
## GameSettings.get_value("text_speed"). The Settings panel edits them.

const DEFAULTS := {
	"language": "en",         # the window and the story (game/lang, poc/lang)
	"text_speed": 1.0,        # the reveal's speed, times each delivery's own pace
	"text_scale": 1.0,        # text size, times the theme's
	"plain_font": false,      # one plain, readable font everywhere, over every theme
	"reduced_motion": false,  # shakes and weaves become simple fades
	"effects": "full",        # emotion and reveal effects: off | subtle | full
	"voice": true,            # the narrator and characters' voices
	"vol_master": 1.0,
	"vol_voice": 1.0,
	"vol_music": 0.8,
	"vol_ambience": 0.7,
	"vol_effects": 0.8,
	"music_adaptation": true, # the music follows the story (with the sound library, phase 8-9)
	"suggestions": true,      # suggested actions in task situations (phase 6)
	"new_opening_sound": false, # a new opening sound for each new session (1 to 3 minutes first); off: the world's own
	"reduced_audio": false,   # no sudden sounds: no stingers, effects, swells; steady soft music (phase 9)
}

static var data := DEFAULTS.duplicate()
static var file := "user://settings.json"


static func get_value(key: String):
	return data.get(key, DEFAULTS.get(key))


static func set_value(key: String, value) -> void:
	data[key] = value
	save()


static func load_file(path := "") -> void:
	if path != "":
		file = path
	data = DEFAULTS.duplicate()
	if FileAccess.file_exists(file):
		var d = JSON.parse_string(FileAccess.get_file_as_string(file))
		if d is Dictionary:
			for k in d:
				if not DEFAULTS.has(k):
					continue
				if DEFAULTS[k] is float and (d[k] is float or d[k] is int):
					data[k] = float(d[k])
				elif typeof(d[k]) == typeof(DEFAULTS[k]):
					data[k] = d[k]


static func save() -> void:
	var f := FileAccess.open(file, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(data, "  "))


static func reset() -> void:
	data = DEFAULTS.duplicate()
	save()


## 0 (off), 0.5 (subtle) or 1 (full): how strong emotion and reveal effects are.
static func effect_strength() -> float:
	if bool(get_value("reduced_motion")) and str(get_value("effects")) == "full":
		return 0.5
	return {"off": 0.0, "subtle": 0.5}.get(str(get_value("effects")), 1.0)
