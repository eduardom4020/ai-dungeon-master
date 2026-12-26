class_name GameLanguage
extends RefCounted
## The window's language: res://lang/<code>.json, {"name", "voice", "strings":
## {English: translated}}. Godot translates every Label, Button and tooltip whose
## whole text is a key by itself; texts built in code go through tr(). What the
## story says is translated by the service (poc/language.py), not here.
## English needs no file.

const DIR := "res://lang"
static var _packs := {}   # code -> the file's data


static func packs() -> Dictionary:
	if _packs.is_empty():
		for f in DirAccess.get_files_at(DIR):
			if f.ends_with(".json"):
				var d = JSON.parse_string(FileAccess.get_file_as_string(DIR.path_join(f)))
				if d is Dictionary:
					_packs[f.get_basename()] = d
	return _packs


## [[code, name]] for the Settings panel, English first.
static func choices() -> Array:
	var out := [["en", "English"]]
	for code in packs():
		out.append([code, str(packs()[code].get("name", code))])
	return out


## Can the narrator speak it?
static func has_voice(code: String) -> bool:
	return not packs().has(code) or bool(packs()[code].get("voice", false))


static func apply(code: String) -> void:
	if not packs().has(code):
		TranslationServer.set_locale("en")
		return
	var locale := code.replace("-", "_")
	if not locale in TranslationServer.get_loaded_locales():
		var t := Translation.new()
		t.locale = locale
		var strings: Dictionary = packs()[code].get("strings", {})
		for k in strings:
			t.add_message(k, str(strings[k]))
		TranslationServer.add_translation(t)
	TranslationServer.set_locale(locale)
