class_name NotesPanel
extends VBoxContainer
## The player's own notes, saved with the session (the service writes
## notes.md next to its state.json) a moment after typing stops.

signal notes_changed(text: String)

var edit: TextEdit
var _timer: Timer
var _quiet := false


func _init() -> void:
	edit = TextEdit.new()
	edit.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	edit.placeholder_text = "Your notes. They're saved with this game."
	edit.size_flags_vertical = Control.SIZE_EXPAND_FILL
	edit.text_changed.connect(_on_changed)
	add_child(edit)
	_timer = Timer.new()
	_timer.one_shot = true
	_timer.wait_time = 0.8
	_timer.timeout.connect(func(): notes_changed.emit(edit.text))
	add_child(_timer)


func set_pack(_p: ThemePack) -> void:
	pass


func set_notes(t: String) -> void:
	_quiet = true
	edit.text = t
	_quiet = false


func _on_changed() -> void:
	if not _quiet:
		_timer.start()
