class_name SetupScreen
extends Control
## The setup screen (phase 10): covers the window while a session is being set
## up -- starting the story model, making the session's own sounds (about a
## minute), writing the opening -- and shows the world and how to play.
## main.gd holds the opening's reveal and voice until the player presses
## Begin, so nothing is missed behind the screen.
##
##   show_card(card)   the world's card from the service ({"type": "setup"})
##   set_status(text)  what is happening now
##   set_ready()       the opening is there: Begin turns on
##   begun             the player pressed Begin (or Enter)

signal begun

const HOW_TO_PLAY := [
	["Say what you do", "Type what your character does or says and press Enter. Put spoken words in quotes. Shift+Enter starts a new line."],
	["The world pushes back", "You can try anything, and the Referee decides how it goes. You can't invent facts about the world, like a key you never had."],
	["Ask the Dungeon Master", "Start a line with /dm to ask out of character: \"/dm what do I know about this place?\""],
	["Read and listen", "The narrator reads the story aloud. Click the story to show the rest of a reply at once. Each message has Play and Replay buttons."],
	["Your panels", "The icons at the top open Here and now, the Glossary, the Timeline, What I know and your Notes. They hold only what your character has seen and heard."],
	["Settings", "Text speed and size, the voice, the music, ambience and effect volumes, and Reduced audio."],
]

var card := {}
var ready_now := false
var _caption: Label
var _title: Label
var _tone: Label
var _where: Label
var _status: Label
var _begin: Button
var _tips: VBoxContainer
var _dots := 0.0
var _status_text := ""


func _init() -> void:
	name = "setup_screen"
	visible = false
	mouse_filter = Control.MOUSE_FILTER_STOP  # the game underneath waits
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var shade := ColorRect.new()
	shade.color = Color(0.03, 0.03, 0.05, 0.94)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(shade)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var panel := PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.09, 0.09, 0.12)
	sb.border_color = Color(1, 1, 1, 0.12)
	sb.set_border_width_all(1)
	sb.set_corner_radius_all(10)
	sb.set_content_margin_all(28)
	panel.add_theme_stylebox_override("panel", sb)
	panel.custom_minimum_size = Vector2(640, 0)
	center.add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 10)
	panel.add_child(box)
	_caption = _label(box, "Setting up your session", 14, Color(1, 1, 1, 0.55))
	_title = _label(box, "", 30, Color(1, 1, 1))
	_tone = _label(box, "", 16, Color(1, 1, 1, 0.82))
	_where = _label(box, "", 15, Color(0.85, 0.8, 0.6))
	box.add_child(HSeparator.new())
	_label(box, "How to play", 18, Color(1, 1, 1))
	var tips := VBoxContainer.new()
	tips.name = "how_to_play"
	tips.add_theme_constant_override("separation", 6)
	box.add_child(tips)
	_tips = tips
	_fill_tips()
	box.add_child(HSeparator.new())
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	box.add_child(row)
	_status = _label(row, "", 14, Color(1, 1, 1, 0.65))
	_status.name = "setup_status"
	_status.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_begin = Button.new()
	_begin.name = "begin"
	_begin.text = "Getting ready..."
	_begin.disabled = true
	_begin.custom_minimum_size = Vector2(150, 40)
	_begin.pressed.connect(_on_begin)
	row.add_child(_begin)


## How to play, in the window's language (again when it changes).
func _fill_tips() -> void:
	for c in _tips.get_children():
		_tips.remove_child(c)
		c.queue_free()
	for t in HOW_TO_PLAY:
		var l := RichTextLabel.new()
		l.add_theme_color_override("default_color", Color(1, 1, 1, 0.82))  # (a light theme's own text is dark, like this card)
		l.bbcode_enabled = true
		l.fit_content = true
		l.scroll_active = false
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size = Vector2(580, 0)
		l.add_theme_font_size_override("normal_font_size", 14)
		l.add_theme_font_size_override("bold_font_size", 14)
		l.text = "[b]%s.[/b] %s" % [tr(t[0]), tr(t[1]).replace("[", "[lb]")]
		_tips.add_child(l)


func _label(parent: Control, text: String, size: int, color: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size = Vector2(580, 0)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	parent.add_child(l)
	return l


## Shown from the moment a game is chosen; the card comes a moment later.
func open(resuming := false) -> void:
	card = {}
	ready_now = false
	_fill_tips()
	_caption.text = "Resuming your session" if resuming else "Setting up your session"
	_title.text = ""
	_tone.text = ""
	_where.text = ""
	_begin.text = "Getting ready..."
	_begin.disabled = true
	set_status("Loading...")
	visible = true


func show_card(c: Dictionary) -> void:
	card = c
	_title.text = str(c.get("title", ""))
	_tone.text = str(c.get("tone", ""))
	_tone.visible = _tone.text != ""
	var place := str(c.get("place", ""))
	var clock := str(c.get("clock", ""))
	if bool(c.get("resumed", false)):
		_where.text = "You're back where you left off."
	elif place != "":
		_where.text = tr("You begin at %s%s.") % [place, (", " + clock) if clock != "" else ""]
	else:
		_where.text = ""


func set_status(text: String) -> void:
	if ready_now or text == "":
		return
	text = tr(text)
	_status_text = text.trim_suffix("...").trim_suffix(".")
	_status.text = text


func set_ready(text := "Your story is ready.") -> void:
	if ready_now:
		return
	ready_now = true
	_status.text = text
	_begin.text = "Begin"
	_begin.disabled = false
	_begin.grab_focus()


func _on_begin() -> void:
	if not ready_now:
		return
	visible = false
	begun.emit()


func _unhandled_key_input(e: InputEvent) -> void:
	if visible and ready_now and e is InputEventKey and e.pressed and not e.echo \
			and (e.keycode == KEY_ENTER or e.keycode == KEY_KP_ENTER or e.keycode == KEY_SPACE):
		get_viewport().set_input_as_handled()
		_on_begin()


func _process(delta: float) -> void:
	if not visible or ready_now or _status_text == "":
		return
	_dots = fmod(_dots + delta * 2.0, 4.0)  # the status breathes while the player waits
	_status.text = _status_text + ".".repeat(int(_dots))
