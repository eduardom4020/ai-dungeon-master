extends Control
## Milestone 1 foundation: the bare client.
## Starts llama-server and the game service (plan, section 1: Godot owns the
## processes), connects over WebSocket with a random token, streams each
## turn sentence by sentence and plays the voices.
##
## Voice (decided 3 Dec 2026):
## - Each message (one speaker's block: an NPC's line, the DM's narration)
##   plays by itself when it arrives, after the one before it.
## - The last ADM_VOICE_HISTORY messages (env var, default 10) have Play/Pause
##   and Replay buttons. Clicking the playing message pauses it, and stops the
##   rest of this turn's autoplay. Replay stays off while a message's audio
##   is still being generated.
## - Typing doesn't stop the voice; sending a message fades it out.
## - A message cut off by a new turn is voiced again by the service when the
##   player presses Play on it (its buttons wait until that is done).
##
## Play mode (phase 3): sentences arrive tagged (delivery, emotion) and are
## drawn as bubbles by Chat/Bubble; /dm answers are out-of-character cards;
## a start screen offers "Continue" and a new game per world.
##
## Run:  Godot --path game -- --config=<launcher.json> [--world=<id> | --resume=last|<ref>]
##       [--reduced-motion] [--text-speed=1.0]
##       [--autoplay=<playtest.jsonl> --turns=N --log=<out.jsonl> [--audible] [--voice-test] [--ui-test]
##        [--screenshot=<png>]]
##       --demo-bubbles=<png>   draw one bubble of each kind, save a screenshot, quit (no model needed)
##       --theme=<name>          force a theme (default: the world's, chosen by the service)
##       --theme-file=<json>     force a theme file (a wiki's theme.json, or one being written)
##       --demo-themes=<dir>     the demo in every theme, one screenshot each
##       --demo-speakers=<png>   the demo with a character's and a group's own look, and a
##                               restyle after the fact (as the DM's stylist does)
##       --demo-panels=<dir>     the side panels with sample knowledge: layouts, links, docking
##                               moves; screenshots and checks (no model needed)
##       --demo-prompt=<dir>     the floating prompt: typing (it widens, then grows taller),
##                               Shift+Enter, Enter, and the flight to the chat; checks + shots
##       --demo-reveal=<dir>     each theme's reveal (frames mid-reveal), and the settings
##                               (plain font, text size, motion, effects, speed); checks + shots
##       --settings-file=<json>  where the player's settings are kept (default user://settings.json)
##       --creator-test=<dir> [--creator-mode=new|wiki|style] [--creator-wiki=<folder>]
##                               runs the Creator through the window with the real model,
##                               answering every card by itself; screenshots + checks
##       --demo-creator=<dir>    the Creator's cards with sample messages (no model): checks + shots
##       --layout-file=<json>    where the panel layout is saved (default user://layout.json)
##
## Phase 4: dockable panels (Dock) around the chat: Here and now, Glossary,
## Timeline, What I know, Notes, opened from the top bar. Their content is
## the service's "knowledge" message (poc/knowledge.py: only what the
## character, or out of character the player, knows). Names in the bubbles
## and the speakers' names are glossary links.
## launcher.json (machine-specific, not in the repo): see launcher.example.json.

const LLM_HEALTH := "http://127.0.0.1:8080/health"
const PID_FILE := "user://running_pids.json"  # to clean up after a crash
const FADE_S := 0.5

var cfg := {}
var args := {}
var pids: Array[int] = []
var token := ""
var ws := WebSocketPeer.new()
var connected := false
var next_connect_ms := 0
var service_pid := 0
var llm_pid := 0
var busy := true                  # a turn (or the opening) is being played
var current_turn := 0
var history := 10

# the messages and their voice
var messages := {}                # msg id -> {row, label, play, replay, clips, done, regen, cut, turn}
var voiced: Array = []            # msg ids that still keep their audio, oldest first
var pending_audio := {}           # the "audio" message whose PCM frame comes next
var queue: Array = []             # msg ids waiting to autoplay, in order
var active := -1                  # the message being played (or paused)
var active_clip := 0
var paused := false
var waiting_for_clip := false     # the active message is ahead of its generated audio
var autoplay_on := true           # false once the player paused this turn
var play_after_regen := -1        # the message to play once it has been voiced again
var fade: Tween

var status: Label
var pack: ThemePack
var backdrop: Backdrop
var chat: Chat
var start_panel: VBoxContainer
var setup: SetupScreen            # the setup screen while a session starts (phase 10)
var voice_held := false           # the opening's voice waits for Begin
var input: PromptBox
var player: AudioStreamPlayer
var audio: AudioMix               # the live mix: music, ambience, effects (phase 9)
var task_moment := false          # suggestions are out for this turn: typing puts the music in focus
var pending_name := {}            # a name's audio header for the Creator's ▶ (its PCM comes next)
var last_turn_text := ""          # resent once if the service was still busy with the last turn
var http: HTTPRequest

# phase 4: the panels
var dock: Dock
var topbar: HBoxContainer
var here_panel: HerePanel
var glossary: GlossaryPanel
var timeline: TimelinePanel
var graph_panel: GraphPanel
var notes: NotesPanel
var settings_panel: SettingsPanel
var suggest_bar: SuggestionBar
var creator: CreatorView          # the world Creator (phase 7)
var worlds_list: Array = []
var knowledge := {}
const PANELS := [["here", "Here and now"], ["glossary", "Glossary"], ["timeline", "Timeline"],
				 ["graph", "What I know"], ["notes", "Notes"], ["settings", "Settings"]]

# autoplay (tests)
var auto_inputs: Array = []
var auto_index := 0
var auto_log: FileAccess
var turn_rec := {}
var t_sent := 0
var last_session := ""      # the start screen's "Continue"
var story_has_voice := true  # a voice speaks the open game's language (the service says so)


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		var kv: PackedStringArray = a.trim_prefix("--").split("=", true, 1)
		args[kv[0]] = kv[1] if kv.size() > 1 else "true"
	_load_settings()
	_build_ui()
	setup = SetupScreen.new()  # last: on top of everything
	add_child(setup)
	setup.begun.connect(_on_begun)
	_apply_setting("*")
	if args.has("demo-themes"):
		_demo_all_themes()
		return
	if args.has("demo-bubbles"):
		_demo_bubbles()
		return
	if args.has("demo-speakers"):
		_demo_speakers()
		return
	if args.has("demo-panels"):
		_demo_panels()
		return
	if args.has("demo-prompt"):
		_demo_prompt()
		return
	if args.has("demo-reveal"):
		_demo_reveal()
		return
	if args.has("demo-mix"):
		_demo_mix()
		return
	if args.has("demo-creator"):
		_demo_creator()
		return
	if args.has("demo-setup"):
		_demo_setup()
		return
	if not args.has("config"):
		_status("No --config=<launcher.json> given.")
		return
	cfg = JSON.parse_string(FileAccess.get_file_as_string(args["config"]))
	_set_env()
	history = int(OS.get_environment("ADM_VOICE_HISTORY")) if OS.has_environment("ADM_VOICE_HISTORY") else 10
	if args.has("autoplay"):
		_load_autoplay()
		if not args.has("audible"):
			AudioServer.set_bus_mute(0, true)  # still plays (timings are real), just silent
	_start_llm()


func _build_ui() -> void:
	backdrop = Backdrop.new()
	add_child(backdrop)
	var outer := VBoxContainer.new()
	outer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 16)
	outer.add_theme_constant_override("separation", 8)
	add_child(outer)
	topbar = HBoxContainer.new()
	topbar.add_theme_constant_override("separation", 6)
	outer.add_child(topbar)
	status = Label.new()
	status.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	status.clip_text = true
	topbar.add_child(status)
	for pdef in PANELS:
		# an icon; its name too while the panel is shown, or while hovered
		var b := Button.new()
		b.focus_mode = Control.FOCUS_NONE
		b.toggle_mode = true
		b.name = "open_" + pdef[0]
		b.set_meta("title", pdef[1])
		b.tooltip_text = tr("Show or hide %s. Drag a panel's title to dock it anywhere, or to float it.") % tr(pdef[1])
		b.add_theme_constant_override("h_separation", 7)
		b.pressed.connect(_toggle_panel.bind(pdef[0]))
		b.mouse_entered.connect(func(): b.text = pdef[1])
		b.mouse_exited.connect(func(): b.text = pdef[1] if b.button_pressed else "")
		topbar.add_child(b)
	var box := VBoxContainer.new()  # the chat column, in the middle of the dock
	box.add_theme_constant_override("separation", 8)
	dock = Dock.new()
	dock.size_flags_vertical = Control.SIZE_EXPAND_FILL
	if args.has("layout-file"):
		dock.layout_file = args["layout-file"]
	outer.add_child(dock)
	dock.setup(box)
	start_panel = VBoxContainer.new()
	start_panel.visible = false
	start_panel.add_theme_constant_override("separation", 8)
	box.add_child(start_panel)
	creator = CreatorView.new()
	creator.visible = false
	creator.start_run.connect(func(mode, wname, wiki, world):
		_send({"type": "create", "mode": mode, "name": wname, "wiki": wiki, "world": world}))
	creator.answered.connect(func(id, value): _send({"type": "creator_answer", "id": id, "value": value}))
	creator.cancelled.connect(func(): _send({"type": "creator_cancel"}))
	creator.say_name.connect(func(world, word, say):
		_send({"type": "say_name", "world": world, "word": word, "say": say}))
	creator.preview_theme.connect(_creator_preview)
	creator.play.connect(func(world):
		_close_creator()
		_begin_session({"type": "start", "world": world}))
	creator.closed.connect(func():
		_close_creator()
		_send({"type": "worlds"}))
	box.add_child(creator)
	chat = Chat.new()
	chat.reduced_motion = bool(GameSettings.get_value("reduced_motion"))
	chat.text_speed = float(GameSettings.get_value("text_speed"))
	box.add_child(chat)
	input = PromptBox.new()  # the floating prompt, like a modern AI chat's
	input.reduced_motion = bool(GameSettings.get_value("reduced_motion"))
	input.submitted.connect(_on_submit)
	box.add_child(input)
	_build_panels()
	# suggested actions (phase 6): cards floating at the chat's right, above the prompt
	suggest_bar = SuggestionBar.new()
	suggest_bar.picked.connect(func(t):
		input.set_text(t)
		suggest_bar.set_typing(true))
	suggest_bar.anchor = func() -> Rect2: return input.box_rect()
	suggest_bar.room_right = func() -> float: return chat.get_global_rect().end.x - 8.0
	# typing: the cards step aside; an empty prompt brings them back
	input.edit.text_changed.connect(func():
		suggest_bar.set_typing(input.edit.text.strip_edges() != "")
		audio.set_focus(task_moment and input.edit.text.strip_edges() != ""))
	add_child(suggest_bar)
	audio = AudioMix.new()
	add_child(audio)
	chat.bubble_started.connect(audio.on_bubble)
	player = AudioStreamPlayer.new()
	player.bus = "Voice"
	player.finished.connect(_on_clip_finished)
	add_child(player)
	http = HTTPRequest.new()
	http.timeout = 2.0
	http.request_completed.connect(_on_health)
	add_child(http)
	if args.has("theme-file"):
		args["theme"] = args["theme-file"]  # forced: the service's choice doesn't replace it
		_apply_theme(ThemePack.from_file(args["theme-file"]))
	else:
		_apply_theme(ThemePack.load_pack(str(args.get("theme", ThemePack.DEFAULT))))


## Restyle the whole window: controls, background, and the bubbles drawn from now on.
func _apply_theme(p: ThemePack) -> void:
	pack = p
	theme = p.build_ui_theme()
	backdrop.set_pack(p)
	chat.pack = p
	status.add_theme_font_override("font", p.fonts["title"])
	if input:
		input.set_pack(p)
	if suggest_bar:
		suggest_bar.set_pack(p)
	if creator:
		creator.set_pack(p)
	if dock:
		dock.accent = p.col("accent", "#ffffff")
		dock.pack = p
		_topbar_icons()
		dock._rebuild()
		if creator and creator.visible:  # a style preview: the panels stay out of the Creator's way
			_panels_hidden(true)
		for pn in [here_panel, glossary, timeline, graph_panel, notes, settings_panel]:
			pn.set_pack(p)


# ---- settings (phase 5) -------------------------------------------------------------
## The player's settings: user://settings.json (--settings-file=<json> for
## another). Demos start from the defaults and never save over the player's.
## --reduced-motion and --text-speed still override them for one run.
func _load_settings() -> void:
	var demo := args.keys().any(func(k): return str(k).begins_with("demo-"))
	if demo:
		GameSettings.data = GameSettings.DEFAULTS.duplicate()
		GameSettings.file = "user://settings-demo.json"
	else:
		GameSettings.load_file(str(args.get("settings-file", "")))
	if args.has("reduced-motion"):
		GameSettings.data["reduced_motion"] = true
	if args.has("text-speed"):
		GameSettings.data["text_speed"] = float(args["text-speed"])
	if args.has("language"):
		GameSettings.data["language"] = str(args["language"])
	GameLanguage.apply(str(GameSettings.get_value("language")))
	for bus in ["Voice", "Music", "Ambience", "Effects"]:
		if AudioServer.get_bus_index(bus) == -1:
			AudioServer.add_bus()
			var i := AudioServer.bus_count - 1
			AudioServer.set_bus_name(i, bus)
			AudioServer.set_bus_send(i, "Master")


## Apply one setting (or all, "*") at once, to everything on screen.
func _apply_setting(key: String, _value = null) -> void:
	var all := key == "*"
	chat.text_speed = float(GameSettings.get_value("text_speed"))
	chat.voice_pace = _pace if _voice_on() else 0.0  # the reveal follows the voice
	if audio:
		audio.set_reduced(bool(GameSettings.get_value("reduced_audio")))
	chat.reduced_motion = bool(GameSettings.get_value("reduced_motion"))
	input.reduced_motion = chat.reduced_motion
	if all or key in ["text_scale", "plain_font"]:
		pack.refresh_fonts()
		_apply_theme(pack)
	if all or key in ["text_scale", "plain_font", "reduced_motion", "effects"]:
		chat.refresh_all()
	for pair in [["vol_master", "Master"], ["vol_voice", "Voice"], ["vol_music", "Music"], ["vol_ambience", "Ambience"],
				 ["vol_effects", "Effects"]]:
		var i := AudioServer.get_bus_index(pair[1])
		var v := float(GameSettings.get_value(pair[0]))
		AudioServer.set_bus_volume_db(i, linear_to_db(maxf(v, 0.0001)))
		if pair[1] != "Master" or not args.has("autoplay") or args.has("audible"):
			AudioServer.set_bus_mute(i, v <= 0.0001 or (pair[1] == "Voice" and not _voice_on()))
	if all or key == "language":
		GameLanguage.apply(str(GameSettings.get_value("language")))
		settings_panel.rebuild.call_deferred()
		if start_panel.visible:
			_show_start.call_deferred(worlds_list, last_session)
	if all or key in ["language", "voice", "suggestions", "music_adaptation"]:
		_send_settings()
	if key == "suggestions" and not bool(GameSettings.get_value("suggestions")) and suggest_bar:
		suggest_bar.clear()


## Voices: on, and there is one for the language of the game being played.
func _voice_on() -> bool:
	return bool(GameSettings.get_value("voice")) and story_has_voice


func _send_settings() -> void:
	if connected:
		_send({"type": "settings", "voice": bool(GameSettings.get_value("voice")),
			   "suggestions": bool(GameSettings.get_value("suggestions")),
			   "music_adaptation": bool(GameSettings.get_value("music_adaptation")),
			   "language": str(GameSettings.get_value("language")),
			   "new_opening_sound": bool(GameSettings.get_value("new_opening_sound"))})


# ---- the panels (phase 4) --------------------------------------------------------
func _build_panels() -> void:
	here_panel = HerePanel.new()
	glossary = GlossaryPanel.new()
	timeline = TimelinePanel.new()
	graph_panel = GraphPanel.new()
	notes = NotesPanel.new()
	settings_panel = SettingsPanel.new()
	settings_panel.changed.connect(_apply_setting)
	var nodes := {"here": here_panel, "glossary": glossary, "timeline": timeline, "graph": graph_panel, "notes": notes,
				  "settings": settings_panel}
	for pdef in PANELS:
		dock.add_panel(pdef[0], pdef[1], nodes[pdef[0]])
	for pn in [here_panel, glossary, timeline, graph_panel]:
		pn.open_entry.connect(_open_entry)
	notes.notes_changed.connect(func(t):
		if connected:
			_send({"type": "notes", "text": t}))
	chat.entry_clicked.connect(_open_entry)
	dock.layout_changed.connect(_sync_topbar)
	if args.has("fresh-layout") or not dock.load_layout():
		_default_layout()


## Right: Here and now, the Glossary and the Timeline as tabs, Notes below
## them; What I know (a graph: it wants room) opens floating.
func _default_layout() -> void:
	dock.from_dict({"areas": {"right": [["here", "glossary", "timeline"], ["notes"]]}, "active": ["here", "notes"],
					"last": {"graph": {"area": "float", "rect": [180, 90, 620, 460]},
							 "settings": {"area": "float", "rect": [420, 40, 420, 600]}}})


func _toggle_panel(id: String) -> void:
	dock.toggle(id)
	_sync_topbar()


func _sync_topbar() -> void:
	for pdef in PANELS:
		var b: Button = topbar.get_node("open_" + pdef[0])
		var on := dock.is_open(pdef[0]) and dock._visible_now(pdef[0])
		b.set_pressed_no_signal(on)
		var hovered := b.get_global_rect().has_point(b.get_global_mouse_position()) and b.is_visible_in_tree()
		b.text = pdef[1] if on or hovered else ""


## The top bar's icons, in the theme's button text colour.
func _topbar_icons() -> void:
	var c := Color(str(pack.data.get("controls", {}).get("text", "#eeeeee")))
	for pdef in PANELS:
		var b: Button = topbar.get_node("open_" + pdef[0])
		b.icon = Icons.get_icon(pdef[0], c, 18)


## A glossary link or a name was clicked: the Glossary opens on that entry,
## where the player keeps it (floating if it was closed).
func _open_entry(id: String) -> void:
	if id == "" or not glossary.entries.has(id):
		return
	dock.reveal("glossary", true)
	glossary.show_entry(id)
	graph_panel.select(id)
	_sync_topbar()


## The status line: where and when, by the name the character knows the place by.
func _status_place(state: Dictionary) -> void:
	var here: Dictionary = knowledge.get("here", {})
	var place := str(here.get("place", {}).get("name", "")) if not here.is_empty() else str(state.get("location", ""))
	_status("%s | %s" % [place, state.get("clock", "")], false)


func _on_knowledge(k: Dictionary) -> void:
	knowledge = k
	var here: Dictionary = k.get("here", {})
	if not here.is_empty():
		_status("%s | %s" % [here.get("place", {}).get("name", ""), here.get("clock", "")], false)
	for pn in [here_panel, glossary, timeline, graph_panel]:
		pn.set_knowledge(k)
	var hints := {}
	for e in k.get("glossary", []):
		hints[str(e["id"])] = str(e.get("short", ""))
	chat.update_knowledge(hints, k.get("labels", {}))


func _status(text: String, progress := true) -> void:
	status.text = text
	if progress and setup and setup.visible:
		setup.set_status(text)
	print(text)


# ---- the start screen ------------------------------------------------------------
func _show_start(worlds: Array, last: String) -> void:
	worlds_list = worlds
	last_session = last
	setup.visible = false
	if audio:
		audio.stop_all()
	for c in start_panel.get_children():
		c.queue_free()
	var title := Label.new()
	title.text = "AI Dungeon Master"
	title.add_theme_font_size_override("font_size", 28)
	start_panel.add_child(title)
	if last != "":
		var cont := Button.new()
		cont.text = tr("Continue  (%s)") % last
		cont.pressed.connect(func(): _begin_session({"type": "resume", "session": last}))
		start_panel.add_child(cont)
	var sub := Label.new()
	sub.text = "New game:"
	start_panel.add_child(sub)
	for w in worlds:
		var b := Button.new()
		b.text = "%s   (%s)" % [w["id"], w.get("theme", "")] if w.get("theme", "") != "" else str(w["id"])
		b.pressed.connect(func(): _begin_session({"type": "start", "world": w["id"]}))
		start_panel.add_child(b)
	var make := Button.new()
	make.text = "Create a world..."
	make.name = "create_world"
	make.pressed.connect(_open_creator)
	var gap := MarginContainer.new()
	gap.add_theme_constant_override("margin_top", 12)
	gap.add_child(make)
	start_panel.add_child(gap)
	start_panel.visible = true
	_status("Choose a game.")
	if args.has("creator-test") and not _creator_test_started:
		_creator_test_started = true
		_creator_test()


# ---- the world Creator (phase 7) ----------------------------------------------------------
var _creator_theme := false       # a style preview is on the window


func _open_creator() -> void:
	start_panel.visible = false
	chat.visible = false
	input.visible = false
	_panels_hidden(true)  # the panels are about a game: not shown while making a world
	suggest_bar.clear()
	creator.visible = true
	creator.show_start(worlds_list)
	_status("")  # the Creator screen has its own title


func _close_creator() -> void:
	creator.visible = false
	chat.visible = true
	input.visible = true
	_panels_hidden(false)
	if _creator_theme:  # back to the window's own look
		_creator_theme = false
		if args.has("theme-file"):
			_apply_theme(ThemePack.from_file(args["theme-file"]))
		else:
			_apply_theme(ThemePack.load_pack(str(args.get("theme", ThemePack.DEFAULT))))


func _panels_hidden(on: bool) -> void:
	for pdef in PANELS:
		var b: Button = topbar.get_node("open_" + pdef[0])
		b.visible = not on or pdef[0] == "settings"
	for a in dock._holders:
		dock._holders[a].visible = not on and not dock.areas[a].is_empty()
	dock._float_layer.visible = not on


## A style the Creator proposes: the whole window takes it, to look at.
func _creator_preview(t: Dictionary) -> void:
	var over := t.duplicate(true)
	var base := str(over.get("base", ""))
	over.erase("base")
	_apply_theme(ThemePack.load_pack(base, over))
	_creator_theme = true


# ---- --creator-test: the Creator through the window, with the real model -----------------
var _creator_test_started := false
var _shot_kinds := {}


func _creator_test() -> void:
	var dir: String = args["creator-test"]
	DirAccess.make_dir_recursive_absolute(dir)
	_open_creator()
	await get_tree().create_timer(0.5).timeout
	await _shot(dir, "0-start")
	var mode: String = args.get("creator-mode", "new")
	if mode == "style" or mode == "sound" or mode == "names":
		creator._start(mode, "", "", str(args.get("creator-world", "ashwick")))
	else:
		creator._start(mode, "creator-test", str(args.get("creator-wiki", "")), "")


## Answer each card as a person might: a few typed answers, else the suggested choice.
func _creator_auto(m: Dictionary) -> void:
	var dir: String = args["creator-test"]
	var kind := str(m.get("kind", ""))
	await get_tree().create_timer(0.4).timeout
	if not _shot_kinds.has(kind):
		_shot_kinds[kind] = true
		await _shot(dir, "%d-%s" % [_shot_kinds.size(), kind])
	var id := int(m.get("id", 0))
	match kind:
		"ask":
			var q := str(m.get("question", "")).to_lower()
			var a := ""
			if "tone" in q: a = "eerie and quiet"
			elif "period" in q: a = "the 1920s"
			elif "real world" in q: a = "fictional"
			elif "anything else" in q: a = "a lighthouse keeper's island, cut off by fog"
			if a == "" and GameLanguage.current() != "en" and args.get("creator-mode", "new") == "new" and id <= 4:
				a = ["", "estranho e silencioso", "anos 1920", "fictício", "a ilha de um faroleiro, isolada pela neblina"][id]
			creator.answer(id, a)
		"choose":
			creator.answer(id, str(m.get("default", "")))
		"review":
			if args.has("creator-cancel"):  # Stop, halfway through
				creator._on_close()
				return
			var c: Dictionary = m.get("card", {})
			creator.answer(id, {"pick": "f" if str(c.get("proposal", "")) != "" else "", "text": ""})
		"cancelled":
			_dcheck("Stop cancels the Creator", true)
			await _shot(dir, "stopped")
			_creator_test_end(dir)
		"gap":
			creator.answer(id, str(m.get("default", "")))
		"sound":
			if str(m.get("stage", "")) == "clip" and args.has("creator-cancel-sound") and int(m.get("done", 0)) >= 2:
				creator._on_close()  # Stop, two clips in
		"library":
			var clips: Array = m.get("clips", [])
			var made := clips.filter(func(c): return c.get("status") == "ok")
			_dcheck("the library screen lists the planned clips", clips.size() >= 10, clips.size())
			if not _shot_kinds.has("library-checked"):
				_shot_kinds["library-checked"] = true
				_dcheck("clips were made", made.size() > 0, "%d of %d" % [made.size(), clips.size()])
				var played := await creator.preview(str(made[0]["id"])) if not made.is_empty() else false
				_dcheck("a clip plays in the preview", played)
				if args.has("creator-regen") and not made.is_empty():
					creator.answer(id, {"regen": [str(made[0]["id"])]})
					return
			if args.has("creator-refs"):  # references, added from the library card's settings
				var lcard: Control = creator._current
				if not _shot_kinds.has("refs-asked"):
					_shot_kinds["refs-asked"] = true
					(lcard.find_child("music_settings", true, false) as Button).pressed.emit()
					return
				var listed: Array = m.get("references", [])
				_dcheck("the references are kept with the world", listed.size() == 2, listed)
				_dcheck("after the references, every piece is made", made.size() == clips.size(),
						"%d of %d" % [made.size(), clips.size()])
				await _shot(dir, "library-after-references")
				(lcard.find_child("continue", true, false) as Button).pressed.emit()
				return
			if args.has("creator-settings"):  # the music settings, from the library card
				var card: Control = creator._current
				if not _shot_kinds.has("settings-asked"):
					_shot_kinds["settings-asked"] = true
					var sb: Button = card.find_child("music_settings", true, false)
					_dcheck("the library card offers Music settings", sb != null)
					if sb:
						sb.pressed.emit()
						return
				else:
					var with_takes := clips.filter(func(c): return c.get("takes", []).size() > 1)
					_dcheck("after the new settings, music pieces come in 2 versions", with_takes.size() > 0, with_takes.size())
					if not with_takes.is_empty():
						var tb: Button = card.find_child("take_%s_2" % with_takes[0]["id"], true, false)
						_dcheck("each version can be heard and picked", tb != null)
						if tb:
							tb.button_pressed = true
							tb.pressed.emit()
							await get_tree().create_timer(0.8).timeout
						await _shot(dir, "library-versions")
					var go: Button = card.find_child("continue", true, false)
					go.pressed.emit()
					return
			creator.answer(id, {"done": true})
		"names":  # how the narrator says names (phase 9)
			var ncard: Control = creator._current
			var rows: Array = m.get("rows", [])
			if not _shot_kinds.has("names-checked"):
				_shot_kinds["names-checked"] = true
				_dcheck("the names card lists the names the voice didn't know", rows.size() > 0, rows.size())
				var ok_rows := rows.filter(func(r): return bool(r.get("ok", false)))
				_dcheck("most get a respelling the voice can say", ok_rows.size() * 2 >= rows.size(),
						"%d of %d" % [ok_rows.size(), rows.size()])
				if not ok_rows.is_empty():
					var word := str(ok_rows[0]["word"])
					(ncard.find_child("hear_" + word, true, false) as Button).pressed.emit()
					var t0 := Time.get_ticks_msec()
					while not creator.heard.has(word) and Time.get_ticks_msec() - t0 < 15000:
						await get_tree().process_frame
					_dcheck("▶ plays the name as the narrator says it", creator.heard.has(word), word)
				var bad := rows.filter(func(r): return not bool(r.get("ok", false)))
				if not bad.is_empty():  # the author fixes one
					var le: LineEdit = ncard.find_child("say_" + str(bad[0]["word"]), true, false)
					le.text = "bore* oh"
					le.text_changed.emit(le.text)
				await _shot(dir, "names")
				(ncard.find_child("names_check" if not bad.is_empty() else "names_continue", true, false) as Button).pressed.emit()
				return
			(ncard.find_child("names_continue", true, false) as Button).pressed.emit()
		"music_settings":
			var card: Control = creator._current
			if args.has("creator-refs"):
				var files: PackedStringArray = str(args["creator-refs"]).split(",")
				_dcheck("the settings card offers references", card.find_child("add_reference", true, false) != null)
				creator.clear_references()  # a fresh start: the world may keep some from an earlier run
				creator.add_reference(files[0], "music", "inspired", "the slow foggy piano")
				if files.size() > 1:
					creator.add_reference(files[1], "sfx", "hint", "")
				await get_tree().create_timer(0.3).timeout
				var scroll: ScrollContainer = creator._scroll
				scroll.scroll_vertical = int(scroll.get_v_scroll_bar().max_value)
				await _shot(dir, "references-added")
				(card.find_child("use_settings", true, false) as Button).pressed.emit()
				return
			var sl: HSlider = card.find_child("set_creativity", true, false)
			var t2: Button = card.find_child("set_takes_2", true, false)
			_dcheck("the music settings card shows sliders and choices", sl != null and t2 != null
					and card.find_child("set_rhythm_waltz", true, false) != null)
			if sl and t2:
				sl.value = 0.85
				(card.find_child("set_tone", true, false) as HSlider).value = 0.2
				t2.button_pressed = true
				t2.pressed.emit()
				var inst: LineEdit = card.find_child("set_instruments", true, false)
				inst.text = "add a solo cello"
				inst.text_changed.emit(inst.text)
				await _shot(dir, "music-settings-set")
			(card.find_child("use_settings", true, false) as Button).pressed.emit()
		"done":
			_dcheck("the Creator made a world", str(m.get("world", "")) != "", m.get("world", ""))
			var kinds := creator.asked.map(func(x): return x["kind"])
			_dcheck("it asked through cards", kinds.has("ask") or kinds.has("choose") or kinds.has("review") or kinds.has("library") or kinds.has("names"), kinds)
			var play_btn: Button = creator.find_child("play", true, false)
			_dcheck("the done card offers Play", play_btn != null)
			if play_btn:
				play_btn.pressed.emit()
				var opened := await _wait_until(func(): return busy == false and chat.visible and not creator.visible, 240.0)
				await get_tree().create_timer(2.0).timeout
				await _shot(dir, "9-playing")
				_dcheck("Play starts a game in the new world", opened and chat.groups.size() > 0, chat.groups.size())
			_creator_test_end(dir)
		"error":
			_dcheck("no error", false, m.get("text", ""))
			_creator_test_end(dir)


## --demo-setup=<dir>: the setup screen with a sample world, waiting then ready (no model).
func _demo_setup() -> void:
	var dir: String = args["demo-setup"]
	DirAccess.make_dir_recursive_absolute(dir)
	setup.open()  # what _begin_session does, without a service
	chat.held = true
	voice_held = true
	setup.show_card({"title": "Lanternfall", "tone": "Noir-fantasy steampunk: magical tech (glasslings) in a rain-soaked republic with medieval religion, corporate dystopia, and underground grit.",
					 "place": "The Undercroft", "clock": "412th of King Aldric, 12th of Saint Ignatius (Iron-Month), dawn"})
	_status("Making this session's sounds: 2 of 5...")
	await get_tree().create_timer(1.0).timeout
	get_viewport().get_texture().get_image().save_png(dir.path_join("setup-waiting.png"))
	var begin: Button = setup.find_child("begin", true, false)
	_dcheck("Begin is off while the session is set up", begin.disabled)
	_dcheck("the progress is shown", (setup.find_child("setup_status", true, false) as Label).text.begins_with("Making this session's sounds"))
	chat.add_note("The opening would be here.")
	_dcheck("the story waits behind the screen", chat.held)
	_setup_ready()
	await get_tree().create_timer(0.5).timeout
	get_viewport().get_texture().get_image().save_png(dir.path_join("setup-ready.png"))
	_dcheck("Begin is on once the opening is there", not begin.disabled)
	begin.pressed.emit()
	await get_tree().create_timer(0.3).timeout
	_dcheck("Begin closes the screen and the story reveals", not setup.visible and not chat.held and not voice_held)
	_creator_test_end(dir)


func _creator_test_end(dir: String) -> void:
	var bad := _demo_checks.filter(func(c): return not c["pass"]).size()
	var fl := FileAccess.open(dir.path_join("checks.json"), FileAccess.WRITE)
	fl.store_string(JSON.stringify({"checks": _demo_checks, "asked": creator.asked}, "  "))
	print("%s (%d checks)" % ["ALL OK" if bad == 0 else "%d FAILED" % bad, _demo_checks.size()])
	await get_tree().create_timer(1.0).timeout
	_shutdown()
	get_tree().quit()


func _begin_session(msg: Dictionary) -> void:
	start_panel.visible = false
	story_has_voice = true
	_apply_setting("voice")
	setup.open(msg.get("type", "") == "resume")
	chat.held = true      # the opening reveals and speaks once the player presses Begin
	voice_held = true
	_status("Loading...")
	_send(msg)


## The opening (or the resumed story) is there: the setup screen offers Begin.
func _setup_ready(text := "Your story is ready.") -> void:
	if not setup.visible or setup.ready_now:
		return
	setup.set_ready(text)
	if args.has("autoplay"):  # tests: read the screen, then press Begin like a player
		_check("setup screen: the world's card and how to play",
			   setup.card.get("title", "") != "" and setup.find_child("how_to_play", true, false).get_child_count() >= 5,
			   str(setup.card.get("title", "")))
		await get_tree().create_timer(0.3).timeout
		(setup.find_child("begin", true, false) as Button).pressed.emit()


func _on_begun() -> void:
	chat.release()
	voice_held = false
	_next_in_queue()
	turn_rec["setup_begun"] = (Time.get_ticks_usec() - t_sent) / 1000000.0
	if input.visible:
		input.grab_focus()


## The last exchanges of a resumed session, shown at once (no animation, no voice).
func _show_history(items: Array) -> void:
	var hid := -1
	for it in items:
		if it["role"] == "player":
			chat.add_player(str(it["text"]))
		else:
			chat.start_message(hid, str(it["speaker"]), bool(it.get("ooc", false)), str(it.get("style", "")),
							   str(it.get("label", "")), str(it.get("entry", "")))
			for s in it["sentences"]:
				chat.add_sentence(hid, str(s["text"]), s["tag"], bool(it.get("ooc", false)), true, s.get("links", []))
			hid -= 1


func _new_message(id: int, speaker: String, ooc := false, style_key := "", label := "", entry := "") -> void:
	var buttons := chat.start_message(id, speaker, ooc, style_key, label, entry)
	var play := Button.new()
	play.text = "Play"
	play.custom_minimum_size = Vector2(72, 0)
	play.pressed.connect(_on_play_pressed.bind(id))
	var replay := Button.new()
	replay.text = "Replay"
	replay.custom_minimum_size = Vector2(72, 0)
	replay.pressed.connect(_on_replay_pressed.bind(id))
	buttons.add_child(play)
	buttons.add_child(replay)
	buttons.visible = story_has_voice
	messages[id] = {"play": play, "replay": replay, "buttons": buttons, "sentences": 0,
					"clips": [], "spans": [], "done": false, "regen": false, "cut": false, "turn": current_turn}
	voiced.append(id)
	while voiced.size() > history:  # older messages lose their audio and buttons
		var old: int = voiced.pop_front()
		if old == active:
			_stop_playback(false)
		messages[old]["clips"] = []
		messages[old]["spans"] = []
		messages[old]["buttons"].queue_free()
	if autoplay_on:
		queue.append(id)
	_update_buttons(id)


func _update_buttons(id: int) -> void:
	if not messages.has(id) or not is_instance_valid(messages[id]["buttons"]):
		return
	var m: Dictionary = messages[id]
	var playing_this := id == active and not paused
	m["play"].text = "Pause" if playing_this else ("..." if m["regen"] else "Play")
	# Play: pause/resume the active one; start a finished one; ask a cut-off one to be voiced again.
	m["play"].disabled = m["regen"] or (id != active and not m["done"] and not m["cut"])
	m["replay"].disabled = not m["done"] or m["regen"]  # never while its audio is being generated


func _update_all_buttons() -> void:
	for id in voiced:
		_update_buttons(id)


# ---- playback ---------------------------------------------------------------------
func _on_play_pressed(id: int) -> void:
	var m: Dictionary = messages[id]
	if id == active:
		paused = not paused
		player.stream_paused = paused
		if paused:
			autoplay_on = false  # the player stopped it: no more autoplay this turn
			queue.clear()
			chat.voice_stopped()
		elif waiting_for_clip:
			_play_clip()
	elif m["done"]:
		_start(id, 0)
	elif m["cut"]:
		m["regen"] = true
		play_after_regen = id
		_send({"type": "voice_message", "msg": id})
	_update_all_buttons()


func _on_replay_pressed(id: int) -> void:
	if not messages[id]["done"] or messages[id]["regen"]:
		return  # its audio is still being generated
	_start(id, 0)


func _start(id: int, clip: int) -> void:
	_kill_fade()
	var before := active
	active = id
	active_clip = clip
	paused = false
	player.stream_paused = false
	queue.erase(id)
	_play_clip()
	_update_buttons(before)
	_update_buttons(id)


func _play_clip() -> void:
	var clips: Array = messages[active]["clips"]
	if active_clip < clips.size():
		waiting_for_clip = false
		player.stream = clips[active_clip]
		player.play()
		if messages[active]["turn"] == current_turn:
			_mark("first_audio_playing")
	else:
		waiting_for_clip = true  # its audio is still being generated: continue when it comes


func _on_clip_finished() -> void:
	if active == -1:
		return
	active_clip += 1
	var m: Dictionary = messages[active]
	if active_clip < m["clips"].size():
		_play_clip()
	elif m["done"]:
		_finish_active()
	else:
		waiting_for_clip = true


func _finish_active() -> void:
	var id := active
	active = -1
	waiting_for_clip = false
	_update_buttons(id)
	_next_in_queue()


func _next_in_queue() -> void:
	if active != -1 or not autoplay_on or voice_held:
		return
	while not queue.is_empty():
		var id: int = queue.pop_front()
		if messages.has(id) and not messages[id]["cut"]:
			_start(id, 0)
			return


func _stop_playback(fade_out: bool) -> void:
	var id := active
	active = -1
	chat.voice_stopped()
	waiting_for_clip = false
	paused = false
	if fade_out and player.playing:
		_kill_fade()
		fade = create_tween()
		fade.tween_property(player, "volume_db", -40.0, FADE_S)
		fade.tween_callback(func():
			player.stop()
			player.volume_db = 0.0)
	else:
		_kill_fade()
		player.stop()
	if id != -1:
		_update_buttons(id)


func _kill_fade() -> void:
	if fade and fade.is_valid():
		fade.kill()
	player.volume_db = 0.0


# ---- processes ---------------------------------------------------------------------
func _log_dir() -> String:
	var d: String = str(cfg.get("env", {}).get("ADM_DATA_DIR", OS.get_user_data_dir())).path_join("logs")
	DirAccess.make_dir_recursive_absolute(d)
	return d


func _kill_leftovers() -> void:
	# Processes from a run that crashed or was force-closed (Windows doesn't
	# end a parent's children with it).
	if FileAccess.file_exists(PID_FILE):
		var old = JSON.parse_string(FileAccess.get_file_as_string(PID_FILE))
		if old is Array:
			for pid in old:
				if OS.is_process_running(int(pid)):
					OS.kill(int(pid))
	_save_pids()


func _save_pids() -> void:
	var f := FileAccess.open(PID_FILE, FileAccess.WRITE)
	f.store_string(JSON.stringify(pids))


func _set_env() -> void:
	for k in cfg.get("env", {}):
		OS.set_environment(k, str(cfg["env"][k]))


func _start_llm() -> void:
	_kill_leftovers()
	_status("Starting the language model...")
	var pid := _spawn_llm()
	if pid <= 0:
		_status("Could not start llama-server (%s)." % cfg["llama_server"])
		return
	_check_health()


func _spawn_llm() -> int:
	var largs := PackedStringArray(cfg.get("llama_args", []))
	largs.append_array(["--log-file", _log_dir().path_join("llama-server.log")])
	var pid := OS.create_process(cfg["llama_server"], largs, false)
	if pid > 0:
		pids.append(pid)
		_save_pids()
		llm_pid = pid
	return pid


## The service asks to free the GPU for the audio models, then to take it back
## (phase 8: one big model at a time on an 8 GB card). Godot owns the processes.
func _llm_switch(m: Dictionary) -> void:
	var ok := false
	if str(m.get("action", "")) == "stop":
		if llm_pid > 0 and OS.is_process_running(llm_pid):
			OS.kill(llm_pid)
			var t := 0.0
			while OS.is_process_running(llm_pid) and t < 20.0:
				await get_tree().create_timer(0.2).timeout
				t += 0.2
			await get_tree().create_timer(1.0).timeout  # the driver frees its memory
		pids.erase(llm_pid)
		_save_pids()
		ok = llm_pid == 0 or not OS.is_process_running(llm_pid)
		llm_pid = 0
		_status("Making music and sounds (the story model is resting)...")
	else:
		if llm_pid == 0 or not OS.is_process_running(llm_pid):
			_spawn_llm()
		var probe := HTTPRequest.new()
		add_child(probe)
		var t0 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t0 < 180000:
			if probe.request(LLM_HEALTH) == OK:
				var r: Array = await probe.request_completed
				if int(r[1]) == 200:
					ok = true
					break
			await get_tree().create_timer(0.5).timeout
		probe.queue_free()
		_status("Ready.")
	_send({"type": "llm_done", "id": m.get("id"), "ok": ok})


func _check_health() -> void:
	http.request(LLM_HEALTH)


func _on_health(_result: int, code: int, _headers: PackedStringArray, _body: PackedByteArray) -> void:
	if code == 200:
		_start_service()
	else:
		await get_tree().create_timer(0.25).timeout
		_check_health()


func _start_service() -> void:
	_status("Starting the game...")
	token = Crypto.new().generate_random_bytes(16).hex_encode()
	var sargs := PackedStringArray(cfg.get("service_args", []))
	sargs.append_array(["--port", str(int(cfg.get("port", 47811))), "--token", token,
						"--log", _log_dir().path_join("service.log")])
	var pid := OS.create_process(cfg["service"], sargs, false)
	if pid <= 0:
		_status("Could not start the game service.")
		return
	pids.append(pid)
	_save_pids()
	service_pid = pid
	_connect_ws()


func _connect_ws() -> void:
	ws = WebSocketPeer.new()
	ws.inbound_buffer_size = 64 * 1024 * 1024
	ws.max_queued_packets = 8192
	ws.connect_to_url("ws://127.0.0.1:%d" % int(cfg.get("port", 47811)))


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_PREDELETE:
		_shutdown()


func _shutdown() -> void:
	if connected:
		ws.send_text(JSON.stringify({"type": "bye"}))
	for pid in pids:
		OS.kill(pid)
	pids.clear()
	_save_pids()


# ---- the connection -------------------------------------------------------------
func _process(_delta: float) -> void:
	_follow_voice()
	if ws.get_ready_state() == WebSocketPeer.STATE_CLOSED and not connected and token != "":
		if service_pid and not OS.is_process_running(service_pid):
			_status("The game service stopped unexpectedly. See %s" % _log_dir().path_join("service.log"))
			token = ""
			return
		if Time.get_ticks_msec() >= next_connect_ms:  # the service is still starting: retry
			next_connect_ms = Time.get_ticks_msec() + 300
			_connect_ws()
		return
	ws.poll()
	if ws.get_ready_state() == WebSocketPeer.STATE_OPEN and not connected:
		connected = true
		ws.send_text(JSON.stringify({"type": "hello", "token": token}))
	while ws.get_available_packet_count() > 0:
		var pkt := ws.get_packet()
		if ws.was_string_packet():
			_on_message(JSON.parse_string(pkt.get_string_from_utf8()))
		else:
			_on_pcm(pkt)


func _send(msg: Dictionary) -> void:
	ws.send_text(JSON.stringify(msg))


func _on_message(m: Dictionary) -> void:
	match m["type"]:
		"ready":
			_status("Ready%s." % ("" if m.get("voice") else " (no voice)"))
			_send_settings()
			if args.has("world"):
				_begin_session({"type": "start", "world": args["world"]})
			elif args.has("resume"):
				_begin_session({"type": "resume", "session": args["resume"]})
			else:
				_send({"type": "worlds"})
		"worlds":
			_show_start(m["worlds"], str(m.get("last", "")))
		"mix":  # the live mix (phase 9, poc/sound_mix.py)
			audio.apply(m)
			turn_rec["mix"] = turn_rec.get("mix", []) + [m]
		"llm":  # free the GPU for the audio models, or take it back (phase 8)
			_llm_switch(m)
		"topup":  # the session's own sounds, before its first turn (phase 8)
			_status(str(m.get("text", "")))
		"setup":  # the world's card for the setup screen (phase 10)
			setup.show_card(m)
		"creator":  # the world Creator (phase 7, poc/creator_remote.py)
			creator.on_message(m)
			if args.has("creator-test"):
				_creator_auto(m)
		"opened":
			story_has_voice = bool(m.get("voice", true))
			_apply_setting("voice")
			var th: Dictionary = m.get("theme", {})
			if not args.has("theme") and not th.is_empty():
				_apply_theme(ThemePack.load_pack(str(th.get("name", "")), th.get("overrides", {})))
			turn_rec["theme"] = str(th.get("name", ""))
			notes.set_notes(str(m.get("notes", "")))
			_status_place(m["state"])
			_show_history(m.get("history", []))
			if not m.get("history", []).is_empty():
				busy = false  # a resumed session: the player's move
				turn_rec["history_items"] = m["history"].size()
				_setup_ready()
				if args.has("autoplay"):
					_turn_finished({})
		"turn_start":
			current_turn = int(m["turn"])
		"note":
			_mark("first_text")
			chat.add_note(str(m["text"]))
			_setup_ready()
		"sentence":
			_mark("first_text")
			_mark("first_dm_sentence" if m["speaker"] == "DM" else "first_npc_sentence")
			_setup_ready()
			var id := int(m["msg"])
			if not messages.has(id):
				_new_message(id, m["speaker"], bool(m.get("ooc", false)), str(m.get("style", "")),
							 str(m.get("label", "")), str(m.get("entry", "")))
			messages[id]["sentences"] += 1
			turn_rec["sentences"] = int(turn_rec.get("sentences", 0)) + 1
			if bool(m.get("ooc", false)):
				turn_rec["ooc_sentences"] = int(turn_rec.get("ooc_sentences", 0)) + 1
			var tag: Dictionary = m.get("tag", {})
			var key := str(tag.get("delivery", "normal"))
			turn_rec["deliveries"] = turn_rec.get("deliveries", {})
			turn_rec["deliveries"][key] = int(turn_rec["deliveries"].get(key, 0)) + 1
			var meta := {"delivery": key}  # set before it can start revealing: its sounds play then
			if not m.get("sfx", []).is_empty():  # the world's sounds this sentence names (phase 9)
				meta["sfx"] = m["sfx"]
				turn_rec["sfx"] = turn_rec.get("sfx", []) + m["sfx"]
			chat.add_sentence(id, str(m["text"]), tag, bool(m.get("ooc", false)), false, m.get("links", []), meta)
			if not m.get("links", []).is_empty():
				turn_rec["links"] = turn_rec.get("links", []) + m["links"]
		"suggestions":  # things the character could try now (phase 6)
			turn_rec["suggestions"] = m.get("actions", [])
			if int(m.get("turn", -1)) == current_turn and not m.get("actions", []).is_empty():
				task_moment = true  # a task situation: typing now puts the music in focus
			if int(m.get("turn", -1)) == current_turn and bool(GameSettings.get_value("suggestions")):
				suggest_bar.reduced_motion = bool(GameSettings.get_value("reduced_motion"))
				suggest_bar.typing = input.edit.text.strip_edges() != ""  # already typing: they wait, hidden
				suggest_bar.show_actions(m.get("actions", []))
				chat._scroll_down()  # the bubbles took some room: keep the last line in view
		"links":  # a sentence gained links after the turn (the tracker made what it names)
			chat.set_links(int(m["msg"]), int(m["index"]), m.get("links", []))
			turn_rec["late_links"] = int(turn_rec.get("late_links", 0)) + 1
			turn_rec["links"] = turn_rec.get("links", []) + m.get("links", [])
		"knowledge":
			_on_knowledge(m)
			turn_rec["knowledge"] = int(turn_rec.get("knowledge", 0)) + 1
		"speaker_style":  # the DM's stylist gave a new character a look (poc/speaker_style.py)
			var st: Dictionary = m.get("style", {})
			if not st.is_empty():
				pack.add_speaker_style(str(m["key"]), st)
			var restyled := chat.restyle(str(m["speaker"]), str(m["key"]))
			turn_rec["speaker_styles"] = turn_rec.get("speaker_styles", []) + [
				{"speaker": m["speaker"], "key": m["key"], "reason": m.get("reason", ""), "restyled": restyled}]
		"audio":
			pending_audio = m
		"name_audio":  # the Creator's ▶ on a name (phase 9)
			if bool(m.get("ok", false)):
				pending_name = m
			else:
				creator.name_problem(str(m.get("word", "")), str(m.get("why", "")))
		"voice_done":
			_on_voice_done(int(m["msg"]))
		"voice_unavailable":
			var id := int(m["msg"])
			if messages.has(id):
				messages[id]["regen"] = false
				messages[id]["cut"] = false  # nothing to replay
				_update_buttons(id)
		"turn_done":
			_status_place(m["state"])
			busy = false
			input.grab_input_focus()
			_setup_ready()  # an opening with nothing to say
			_turn_finished(m)
		"error":
			if str(m.get("message", "")).begins_with("busy") and last_turn_text != "":
				# the service was finishing the last turn's work: send this move again, once it can take it
				await get_tree().create_timer(0.6).timeout
				_send({"type": "turn", "text": last_turn_text})
				return
			chat.add_note(tr("Error: %s") % m["message"])
			_setup_ready(tr("Something went wrong: %s") % m["message"])
			busy = false
			_turn_finished(m)


## Where the voice is reading, for the text to keep up with it (playtest Dec
## 8): the clip playing, its sentence, and how far into it. Messages the
## voice reads again (Replay) are already on screen.
func _follow_voice() -> void:
	if active == -1 or paused or not player.playing or not messages.has(active):
		return
	var m: Dictionary = messages[active]
	if m["turn"] != current_turn or active_clip >= m["spans"].size() or player.stream == null:
		return
	var sp: Array = m["spans"][active_clip]
	if int(sp[0]) < 0:
		return
	var length := player.stream.get_length()
	var f := clampf(player.get_playback_position() / length, 0.0, 1.0) if length > 0.0 else 0.0
	chat.voice_follow(active, int(sp[0]), lerpf(float(sp[1]), float(sp[2]), f))


## The narrator's real speaking rate (seconds per character), from the clips
## that arrive: the text reveals at the same pace, so they finish together.
var _pace := 0.0


func _learn_pace(text: String, secs: float) -> void:
	if text.length() < 12 or secs <= 0.2:
		return
	var spc := secs / text.length()
	_pace = spc if _pace == 0.0 else lerpf(_pace, spc, 0.3)
	chat.voice_pace = _pace if _voice_on() else 0.0
	turn_rec["voice_pace"] = snappedf(chat.voice_pace, 0.0001)


func _on_pcm(pcm: PackedByteArray) -> void:
	if not pending_name.is_empty():
		var n := pending_name
		pending_name = {}
		creator.play_pcm(str(n.get("word", "")), pcm, int(n.get("rate", 24000)))
		return
	if pending_audio.is_empty():
		return
	var a := pending_audio
	pending_audio = {}
	var id := int(a["msg"])
	if not messages.has(id) or not voiced.has(id):
		return
	var m: Dictionary = messages[id]
	if m["cut"] and not a.get("regen", false):
		return  # a clause that was still on its way when the message was cut off
	if a.get("regen", false) and not m.get("regen_started", false):
		m["regen_started"] = true
		m["clips"] = []  # voiced again from the start
		m["spans"] = []
	var clip := AudioStreamWAV.new()
	clip.format = AudioStreamWAV.FORMAT_16_BITS
	clip.mix_rate = 24000
	clip.stereo = false
	clip.data = pcm
	m["clips"].append(clip)
	# which sentence (bubble) this clip reads, and which part of it: the text follows it
	m["spans"].append([int(a.get("index", -1)), float(a.get("from", 0.0)), float(a.get("to", 1.0))])
	_learn_pace(str(a.get("text", "")), pcm.size() / 2.0 / 24000.0)
	if m["turn"] == current_turn:
		_mark("first_audio_received")
	if id == active and waiting_for_clip and not paused:
		_play_clip()
	elif active == -1 and not m["regen"]:
		_next_in_queue()


func _on_voice_done(id: int) -> void:
	if not messages.has(id):
		return
	var m: Dictionary = messages[id]
	m["done"] = true
	m["cut"] = false
	m["regen"] = false
	m["regen_started"] = false
	if id == play_after_regen:
		play_after_regen = -1
		_start(id, 0)
	elif id == active and waiting_for_clip and active_clip >= m["clips"].size():
		_finish_active()
	_update_buttons(id)


func _on_submit(text: String) -> void:
	text = text.strip_edges()
	if text == "":
		return
	if busy:
		_status("The DM is still answering; send it when the turn is done.")
		return
	var from := input.box_rect()
	var radius := input.radius()
	input.clear()
	_send_turn(text, from, radius)


func _send_turn(text: String, from := Rect2(), from_radius := 22.0) -> void:
	task_moment = false
	audio.set_focus(false)  # the action is sent: the music comes out of focus with the verdict
	busy = true
	_stop_playback(true)        # the player moved on: fade the narration out
	chat.reveal_all()           # and show the rest of it at once: the reveal follows the voice
								# (phase 9), and the new turn's text would wait behind it
	queue.clear()
	autoplay_on = true          # the new turn's messages play by themselves
	for id in voiced:           # the service stops voicing the old turn
		if not messages[id]["done"] and not messages[id]["regen"]:
			messages[id]["cut"] = true
	_update_all_buttons()
	current_turn += 1           # the service confirms it with turn_start
	suggest_bar.clear()
	var b := chat.add_player(text)
	if from.size != Vector2.ZERO and not args.has("reduced-motion"):
		_fly(text, from, from_radius, b)
	turn_rec = {"input": text}
	t_sent = Time.get_ticks_usec()
	last_turn_text = text
	_send({"type": "turn", "text": text})


## The sent text flies from the prompt into the chat and becomes the bubble.
func _fly(text: String, from: Rect2, from_radius: float, b: Bubble) -> PromptFlight:
	b.modulate.a = 0.0
	input.modulate.a = 0.0  # the box has become the flight
	var f := PromptFlight.new()
	f.from = from
	f.text = text
	f.from_radius = from_radius
	f.from_bg = Color(str(pack.data.get("controls", {}).get("input_bg", "#111111")))
	f.to_bg = pack.bubble("ooc" if text.to_lower().begins_with("/dm") else "player")["bg"]
	f.accent = pack.col("accent", "#ffffff")
	f.ink = pack.input_text()
	f.font = pack.fonts["body"]
	f.font_size = pack.size()
	for i in 3:  # the bubble is laid out and the chat scrolled to it
		await get_tree().process_frame
	if not is_instance_valid(b):
		return f
	f.to = b.get_global_rect()
	add_child(f)
	f.fly(b, input)
	return f


# ---- autoplay: replay a playtest's inputs and log what the player would see -----
func _load_autoplay() -> void:
	var f := FileAccess.open(args["autoplay"], FileAccess.READ)
	while not f.eof_reached():
		var line := f.get_line()
		if line.strip_edges() == "":
			continue
		var r = JSON.parse_string(line)
		if r is Dictionary and r.get("input") != null and str(r["input"]) != "":  # (a null input is the opening)
			auto_inputs.append(str(r["input"]))
	auto_inputs = auto_inputs.slice(0, int(args.get("turns", "10")))
	auto_log = FileAccess.open(args.get("log", "user://autoplay.jsonl"), FileAccess.WRITE)
	t_sent = Time.get_ticks_usec()  # the opening is timed from "start"
	turn_rec = {"input": "(opening)"}


func _mark(name: String) -> void:
	if not turn_rec.has(name):
		turn_rec[name] = (Time.get_ticks_usec() - t_sent) / 1000000.0


func _turn_finished(m: Dictionary) -> void:
	if not args.has("autoplay"):
		return
	_mark("done")
	# The voice usually starts a moment after the text: wait for it (up to
	# 5 s) before writing the record, unless the turn had nothing to say.
	var spoke := turn_rec.has("first_dm_sentence") or turn_rec.has("first_npc_sentence")
	var waited := 0.0
	while spoke and not turn_rec.has("first_audio_playing") and waited < 5.0:
		await get_tree().create_timer(0.05).timeout
		waited += 0.05
	if args.has("voice-test"):
		await _voice_checks()
	if args.has("ui-test"):
		await _ui_checks()
		if bool(m.get("suggesting", false)):  # phase 6: the suggestions come a moment after the reply
			var got := await _wait_until(func(): return turn_rec.has("suggestions"), 10.0)
			var acts: Array = turn_rec.get("suggestions", [])
			_check("the suggestions call answers after a turn that might be a task",
				   got and (acts.is_empty() or (suggest_bar.visible and suggest_bar.cards().size() == acts.size())),
				   JSON.stringify(acts.map(func(a): return a["label"])))
	turn_rec["turn"] = auto_index
	turn_rec["server"] = m.get("timing", {})
	auto_log.store_line(JSON.stringify(turn_rec))
	auto_log.flush()
	if auto_index >= auto_inputs.size():
		_status("Autoplay done.")
		if args.has("screenshot"):
			chat.reveal_all()
			await get_tree().create_timer(0.5).timeout
			get_viewport().get_texture().get_image().save_png(args["screenshot"])
		await get_tree().create_timer(1.0).timeout
		_shutdown()
		get_tree().quit()
		return
	var text: String = auto_inputs[auto_index]
	auto_index += 1
	_send_turn(text)
	if args.has("ui-test") and auto_index % 3 == 0:
		_check_click_reveal()
	if args.has("voice-test"):
		await _check_fade()


# ---- --voice-test: press the buttons like a player and check what happens ----------
func _check(name: String, ok: bool, detail = "") -> void:
	if not turn_rec.has("checks"):
		turn_rec["checks"] = []
	turn_rec["checks"].append({"check": name, "pass": ok, "detail": str(detail)})


func _wait_until(cond: Callable, timeout: float) -> bool:
	var t := 0.0
	while not cond.call() and t < timeout:
		await get_tree().create_timer(0.05).timeout
		t += 0.05
	return cond.call()


func _voice_checks() -> void:
	var turn_msgs: Array = voiced.filter(func(i): return messages[i]["turn"] == current_turn)
	if turn_msgs.is_empty():
		return
	_check("autoplay: a message of this turn played by itself", turn_rec.has("first_audio_playing"))
	# Replay is refused while a message's audio is still being generated.
	var live: Array = turn_msgs.filter(func(i): return not messages[i]["done"])
	if not live.is_empty():
		var id: int = live[-1]
		var before := [active, active_clip]
		_on_replay_pressed(id)
		_check("replay refused while generating", messages[id]["replay"].disabled and [active, active_clip] == before,
			   "msg %d replay disabled=%s" % [id, messages[id]["replay"].disabled])
	# Pause, then resume where it was.
	if active != -1 and player.playing and not paused:
		var id := active
		_on_play_pressed(id)
		var pos := player.get_playback_position()
		await get_tree().create_timer(0.6).timeout
		var still := player.get_playback_position()
		_check("pause holds the position", paused and absf(still - pos) < 0.05, "%.2f -> %.2f" % [pos, still])
		_on_play_pressed(id)
		await get_tree().create_timer(0.4).timeout
		_check("play resumes from there", not paused and (player.get_playback_position() > still or active_clip > 0 or active != id),
			   "%.2f" % player.get_playback_position())
	# Once a message's audio is complete, Replay starts it from the beginning.
	var target: int = turn_msgs[0]
	var complete := await _wait_until(func(): return messages[target]["done"], 60.0)
	if complete:
		_on_replay_pressed(target)
		await get_tree().create_timer(0.3).timeout
		_check("replay restarts a finished message", active == target and active_clip == 0
			   and player.get_playback_position() < 0.6, "active %d clip %d pos %.2f" % [active, active_clip, player.get_playback_position()])
	# A message cut off by an earlier turn is voiced again on Play, then plays.
	var cut: Array = voiced.filter(func(i): return messages[i]["cut"])
	if not cut.is_empty():
		var id: int = cut[-1]
		_on_play_pressed(id)
		_check("play on a cut-off message asks for it again (buttons off meanwhile)",
			   messages[id]["regen"] and messages[id]["play"].disabled and messages[id]["replay"].disabled)
		var ok := await _wait_until(func(): return active == id and player.playing, 60.0)
		_check("the cut-off message plays once voiced again", ok, "msg %d" % id)
	# Only the last `history` messages keep their audio and buttons.
	var with_buttons := 0
	for id in messages:
		if is_instance_valid(messages[id]["buttons"]) and not messages[id]["buttons"].is_queued_for_deletion():
			with_buttons += 1
	_check("only the last %d messages have buttons" % history, with_buttons <= history and voiced.size() <= history,
		   "%d with buttons, %d voiced" % [with_buttons, voiced.size()])


func _check_fade() -> void:
	# Called right after sending: the narration must fade, then stop.
	if not (fade and fade.is_valid()):
		turn_rec["fade_check"] = "nothing was playing"
		return
	await get_tree().create_timer(FADE_S / 2).timeout
	var mid := player.volume_db
	await get_tree().create_timer(FADE_S).timeout
	# Stopped, or already playing the new turn's first message (a fast turn
	# can start speaking within the fade: the new message wins, at full volume).
	var new_msg_playing: bool = active != -1 and messages[active]["turn"] == current_turn
	turn_rec["fade_check"] = {"pass": mid < -3.0 and mid > -40.0 and (not player.playing or new_msg_playing)
									  and player.volume_db == 0.0,
							  "volume_mid_db": mid, "stopped": not player.playing, "new_message_playing": new_msg_playing}


# ---- --ui-test: the play-mode checks, every turn ----------------------------------
func _ui_checks() -> void:
	# Wait for the reveal to finish (the text keeps arriving while it reveals).
	# Since phase 9 the reveal follows the voice (up to 20 s a bubble), so a
	# long opening takes minutes: wait up to 20 s per sentence.
	var waited := 0.0
	var limit := maxf(60.0, 20.0 * float(turn_rec.get("sentences", 0)))
	while chat.is_busy() and waited < limit:
		await get_tree().create_timer(0.1).timeout
		waited += 0.1
	var bubbles := 0
	for id in messages:
		if int(messages[id]["turn"]) == current_turn:
			bubbles += chat.groups[id]["bubbles"].size() if chat.groups.has(id) else 0
	_check("one bubble per sentence", bubbles == int(turn_rec.get("sentences", 0)),
		   "%d bubbles, %d sentences" % [bubbles, int(turn_rec.get("sentences", 0))])
	_check("never more than one sentence revealing at once", chat.max_concurrent <= 1, str(chat.max_concurrent))
	var all_done := true
	for g in chat.groups.values():
		for b in g["bubbles"]:
			if is_instance_valid(b) and not b.is_done:
				all_done = false
	_check("every bubble fully revealed by the end of the turn", all_done)
	# phase 4: the panels and the glossary links (on a resume, the knowledge
	# comes just after the history that ends the "opening" record)
	await _wait_until(func(): return int(turn_rec.get("knowledge", 0)) > 0, 5.0)
	_check("the panels' knowledge arrived this turn", int(turn_rec.get("knowledge", 0)) > 0, turn_rec.get("knowledge", 0))
	var lks: Array = turn_rec.get("links", [])
	var missing := lks.filter(func(lk): return not glossary.entries.has(str(lk["entry"])))
	_check("every link points at a Glossary entry", missing.is_empty(), "%d links, missing %s" % [lks.size(), missing])
	if not lks.is_empty():
		var target := str(lks[0]["entry"])
		var found: Bubble = null
		for g in chat.groups.values():
			for b in g["bubbles"]:
				if is_instance_valid(b) and b.links.any(func(lk): return str(lk["entry"]) == target):
					found = b
		if found:
			found.label.meta_clicked.emit(target)
			await get_tree().process_frame
			_check("clicking a link opens the Glossary on it", glossary.current == target and dock._visible_now("glossary"),
				   "%s -> %s" % [target, glossary.current])
	turn_rec["glossary_entries"] = glossary.entries.size()
	turn_rec["timeline_items"] = timeline.items.size()
	if turn_rec.has("ooc_sentences"):
		_check("a /dm answer is drawn as an out-of-character card",
			   str(turn_rec["input"]).to_lower().begins_with("/dm"), str(turn_rec["ooc_sentences"]))


## Called right after sending: the first time two or more sentences are
## waiting, a click must show all of them at once.
func _check_click_reveal() -> void:
	var waited := 0.0
	while chat.queue.size() < 1 and waited < 60.0:
		await get_tree().create_timer(0.05).timeout
		waited += 0.05
	if chat.queue.is_empty():
		return
	chat.reveal_all()
	await get_tree().process_frame
	var hidden := 0
	for g in chat.groups.values():
		for b in g["bubbles"]:
			if is_instance_valid(b) and not b.is_done:
				hidden += 1
	turn_rec["click_reveal_check"] = {"pass": hidden == 0 and not chat.is_busy(), "hidden_after_click": hidden}


# ---- --demo-bubbles: one bubble of each kind, for a screenshot -----------------------
func _demo_all_themes() -> void:
	var dir: String = args["demo-themes"]
	DirAccess.make_dir_recursive_absolute(dir)
	for name in ThemePack.names():
		chat.clear()
		_apply_theme(ThemePack.load_pack(name))
		await get_tree().process_frame
		await _demo_content("Theme: %s  (%s)" % [name, pack.data.get("label", "")])
		chat.reveal_all()
		await get_tree().create_timer(0.8).timeout
		chat.scroll_vertical = 0
		await get_tree().create_timer(0.3).timeout
		get_viewport().get_texture().get_image().save_png(dir.path_join("%s-top.png" % name))
		chat.scroll_vertical = int(chat.get_v_scroll_bar().max_value)
		await get_tree().create_timer(0.3).timeout
		get_viewport().get_texture().get_image().save_png(dir.path_join("%s-bottom.png" % name))
	get_tree().quit()


func _demo_bubbles() -> void:
	await _demo_content("Every bubble style (demo, no model running)")
	await get_tree().create_timer(6.0).timeout
	_demo_shots(args["demo-bubbles"])


func _demo_content(title: String) -> void:
	_status(title)
	chat.add_player("I ask Tomás who wrote the last line in the ledger.")
	var demo := [
		["DM", "The fog comes up the cerro like a slow tide, swallowing the stairs one by one.", {"delivery": "normal", "emotion": "tension", "intensity": 1}],
		["Tomás Ilabaca", "His voice drops to a whisper.", {"delivery": "normal", "emotion": "tension", "intensity": 1}],
		["Tomás Ilabaca", "\"The stairs don't know me anymore.\"", {"delivery": "whisper", "emotion": "fear", "intensity": 2}],
		["Rook", "\"Get down! NOW!\" Rook shouts.", {"delivery": "shout", "emotion": "anger", "intensity": 3}],
		["DM", "You wonder whether she lied to you about the badge.", {"delivery": "thought", "emotion": "none", "intensity": 0}],
		["DM", "CRACK!", {"delivery": "sound", "emotion": "fear", "intensity": 2}],
		["DM", "The note reads: \"Meet me at the pier at midnight. Come alone.\"", {"delivery": "document", "emotion": "tension", "intensity": 1}],
		["DM", "Something wet drags itself closer in the dark, and the corpse's fingers twitch.", {"delivery": "normal", "emotion": "fear", "intensity": 3}],
		["DM", "Tomás laughs, warm and sudden, and pours you a second cup.", {"delivery": "normal", "emotion": "joy", "intensity": 2}],
	]
	var id := 1
	var last_speaker := ""
	for d in demo:
		if d[0] != last_speaker:
			id += 1
			chat.start_message(id, d[0], false)
			last_speaker = d[0]
		chat.add_sentence(id, d[1], d[2], false)
	chat.add_player("/dm how much is a room at the inn?")
	chat.start_message(99, "DM", true)
	chat.add_sentence(99, "A room costs two copper a night; a meal, one more.", {"delivery": "normal"}, true)
	chat.add_note("Your character can't decide that the guard trusts you. What do you do instead?")
	# the theme's buttons in each state, side by side (normal, hovered, pressed, disabled)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	for st in [["normal", "Continue"], ["hover", "Hovered"], ["pressed", "Pressed"], ["disabled", "Disabled"]]:
		var b := Button.new()
		b.text = st[1]
		b.focus_mode = Control.FOCUS_NONE
		b.add_theme_stylebox_override("normal", pack.button_box(st[0]))
		if st[0] == "disabled":
			b.disabled = true
		row.add_child(b)
	chat.list.add_child(row)


## Characters' own looks (poc/speaker_style.py): Tomás has his own (from the
## theme's "speakers" if it has one, else a sample), Rook gets a group's look
## only after his line is on screen, as when the DM's stylist decides.
func _demo_speakers() -> void:
	var sample := {"label": "Old keeper", "colors": {"bg": "#2a3b2f", "border": "#c9a227", "text": "#f1ead2"},
				   "name": "#e8c25a", "shape": {"padding": [26, 18], "layers": [
					   {"type": "shadow", "offset": [3, 3], "color": "#00000055"},
					   {"type": "fill", "outline": {"shape": "chamfer", "cut": 12, "corners": [1, 1, 1, 1], "inset": [0, 0, 3, 3]}},
					   {"type": "edge", "outline": {"shape": "chamfer", "cut": 12, "corners": [1, 1, 1, 1], "inset": [0, 0, 3, 3]},
						"line": "double", "width": 1.6, "gap": 3}]}}
	# the theme's own first character and group (a Creator's preview), else samples
	var own: Dictionary = pack.data.get("speakers", {})
	var grp: Dictionary = pack.data.get("groups", {})
	var hero: String = own.keys()[0] if not own.is_empty() else "Tomás Ilabaca"
	var group: String = grp.keys()[0] if not grp.is_empty() else "watch"
	if own.is_empty():
		pack.add_speaker_style("speaker:" + hero, sample)
	if grp.is_empty():
		pack.add_speaker_style("group:watch", {"label": "The city watch", "match": "guard|watch",
			"colors": {"bg": "#1d2a44", "border": "#7fb2ff", "text": "#e6efff"}, "name": "#9cc4ff"})
	chat.add_player("I ask Tomás who wrote the last line in the ledger.")
	chat.start_message(2, hero, false, "speaker:" + hero)
	chat.add_sentence(2, "He taps the ledger twice, the way he always does.", {"delivery": "normal"}, false)
	chat.add_sentence(2, "\"The stairs don't know me anymore.\"", {"delivery": "whisper", "emotion": "fear", "intensity": 1}, false)
	chat.start_message(3, "DM", false)
	chat.add_sentence(3, "Boots on the stairs. A lantern swings into view.", {"delivery": "normal"}, false)
	chat.start_message(4, "Rook", false)
	chat.add_sentence(4, "\"Nobody leaves this lobby until I say so.\"", {"delivery": "normal", "emotion": "anger", "intensity": 1}, false)
	chat.add_sentence(4, "\"Get down! NOW!\"", {"delivery": "shout", "emotion": "anger", "intensity": 3}, false)
	chat.start_message(5, hero, false, "speaker:" + hero)
	chat.add_sentence(5, "He wonders whether the watch already knows.", {"delivery": "thought"}, false)
	chat.reveal_all()
	await get_tree().create_timer(0.5).timeout
	var n := chat.restyle("Rook", "group:" + group)  # the stylist put him in the group, after the fact
	_status("Own looks: %s (their own); Rook, restyled into the group \"%s\" (%d bubbles)" % [hero, group, n])
	await get_tree().create_timer(1.5).timeout
	_demo_shots(args["demo-speakers"])


func _demo_shots(out: String) -> void:
	chat.reveal_all()
	await get_tree().create_timer(1.0).timeout
	chat.scroll_vertical = 0  # two pictures: the top of the conversation, then the bottom
	await get_tree().create_timer(0.3).timeout
	get_viewport().get_texture().get_image().save_png(out.get_basename() + "-top.png")
	chat.scroll_vertical = int(chat.get_v_scroll_bar().max_value)
	await get_tree().create_timer(0.3).timeout
	get_viewport().get_texture().get_image().save_png(out.get_basename() + "-bottom.png")
	get_tree().quit()


# ---- --demo-panels: the side panels, docking and links, with checks ------------------
## Replays what the service sent on resuming a session (--replay=<json>, made
## by poc/evals/probe_knowledge.py --dump), adds live sentences with links,
## then clicks links and names, moves panels around (as a drag would, and
## with a real mouse drag), saves and restores the layout. Screenshots and
## checks go to <dir> (checks.json).
var _demo_checks: Array = []


func _dcheck(name: String, ok: bool, detail = "") -> void:
	_demo_checks.append({"check": name, "pass": ok, "detail": str(detail)})
	print("%s %s  %s" % ["ok " if ok else "BAD", name, str(detail)])


func _shot(dir: String, name: String) -> void:
	await get_tree().create_timer(0.5).timeout
	get_viewport().get_texture().get_image().save_png(dir.path_join(name + ".png"))


func _demo_panels() -> void:
	var dir: String = args["demo-panels"]
	DirAccess.make_dir_recursive_absolute(dir)
	dock.layout_file = dir.path_join("layout.json")
	_default_layout()
	var msgs = JSON.parse_string(FileAccess.get_file_as_string(args.get("replay", "")))
	if not msgs is Array:
		_status("--demo-panels needs --replay=<messages.json> (poc/evals/probe_knowledge.py --dump)")
		get_tree().quit(1)
		return
	for m in msgs:
		_on_message(m)
	await get_tree().process_frame
	# a live turn: the stranger speaks, then is named (links as the service marks them)
	var gl := {}
	for e in knowledge.get("glossary", []):
		gl[str(e["name"])] = str(e["id"])
	var vexin: String = gl.get("Vexin", "")
	var tavern: String = gl.get("The Red Griffin tavern", "")
	_on_message({"type": "turn_start", "turn": 3})
	var line := "Vexin taps the table twice and glances toward the door of the Red Griffin."
	_on_message({"type": "sentence", "turn": 3, "msg": 900, "speaker": "DM", "text": line,
				 "tag": {"delivery": "normal"}, "ooc": false, "style": "", "links": [
					{"start": 0, "end": 5, "entry": vexin},
					{"start": line.find("the Red Griffin"), "end": line.find("the Red Griffin") + 15, "entry": tavern}]})
	_on_message({"type": "sentence", "turn": 3, "msg": 901, "speaker": "Vexin", "text": "\"The mill pays better than the Watch, soldier.\"",
				 "tag": {"delivery": "whisper", "emotion": "tension", "intensity": 1}, "ooc": false, "style": "",
				 "label": "Vexin", "entry": vexin, "links": []})
	chat.reveal_all()
	await get_tree().create_timer(0.6).timeout
	await _shot(dir, "1-default-layout")
	_dcheck("default layout: Here and now, Glossary, Timeline as tabs on the right, Notes below",
			dock.areas["right"] == [["here", "glossary", "timeline"], ["notes"]], dock.areas)

	# a link in a bubble opens the Glossary on its entry (it's a tab behind Here and now)
	var b: Bubble = chat.groups[900]["bubbles"][0]
	_dcheck("the bubble's text carries its links", "[url=%s]" % vexin in b.label.text, b.label.text.substr(0, 120))
	b.label.meta_clicked.emit(vexin)
	await get_tree().process_frame
	_dcheck("clicking a link shows the Glossary tab, on that entry",
			dock.active.get("glossary", false) and glossary.current == vexin, "%s %s" % [dock.active, glossary.current])
	await _shot(dir, "2-link-opens-glossary")
	# the speaker's name above the bubbles
	var nl = chat.groups[901]["name_label"]
	_dcheck("a speaker's name is a link", nl is LinkButton, nl.get_class())
	dock.show_tab("here")
	if nl is LinkButton:
		nl.pressed.emit()
	await get_tree().process_frame
	_dcheck("clicking the name opens their entry", dock.active.get("glossary", false) and glossary.current == vexin)
	# a closed Glossary opens floating
	dock.close("glossary")
	b.label.meta_clicked.emit(tavern)
	await get_tree().process_frame
	_dcheck("with the Glossary closed, a link opens it floating", dock.where("glossary").get("area") == "float"
			and glossary.current == tavern, dock.where("glossary"))
	await _shot(dir, "3-glossary-floating")

	# docking moves, as a drop does
	var r := dock.get_global_rect()
	dock.drop("timeline", r.position + Vector2(10, r.size.y / 2))
	_dcheck("a tab dropped on the left edge docks left", dock.where("timeline").get("area") == "left", dock.where("timeline"))
	dock.drop("graph", r.position + Vector2(r.size.x / 2, r.size.y - 10))
	_dcheck("on the bottom edge, docks at the bottom", dock.where("graph").get("area") == "bottom", dock.where("graph"))
	await get_tree().process_frame
	var notes_slot: Control = null
	for s in dock._slot_nodes:
		if "notes" in s["node"].ids:
			notes_slot = s["node"]
	dock.drop("glossary", notes_slot.get_global_rect().get_center())
	_dcheck("on another panel, becomes a tab beside it", "glossary" in dock.areas["right"][dock.where("notes")["slot"]],
			dock.areas)
	graph_panel.player_box.button_pressed = true
	await get_tree().create_timer(2.5).timeout  # the graph lays itself out
	await _shot(dir, "4-docked-left-bottom")

	dock.place("graph", "float", -1, Rect2(300, 60, 760, 520))
	await get_tree().create_timer(2.5).timeout
	await _shot(dir, "4b-what-i-know-floating")
	var kg := graph_panel.graph
	kg.hover = vexin
	kg.queue_redraw()
	await _shot(dir, "4c-what-i-know-hover")
	kg.hover = ""
	dock.drop("graph", r.position + Vector2(r.size.x / 2, r.size.y - 10))
	# a real mouse drag: the Here and now tab to the bottom-right, as a player would
	await get_tree().process_frame
	var tab: Control = null
	for s in dock._slot_nodes:
		for c in s["node"].get_child(0).get_child(0).get_children():
			if c is DockTab and c.panel_id == "here":
				tab = c
	if tab:
		var from := tab.get_global_rect().get_center()
		var to := Vector2(r.position.x + r.size.x * 0.4, r.position.y + r.size.y * 0.35)
		await _mouse_drag(from, to)
		# Windows keeps the PC's real cursor as the mouse position, so the drop
		# lands under it, wherever it is, not where the simulated drag ended.
		var cur := get_global_mouse_position()
		var at := cur - r.position
		var aim := dock.drop_target(cur)  # an edge docks there; over the chat it floats
		var landed := dock.where("here")
		var ok := false
		if aim["kind"] == "float":
			ok = landed.get("area") == "float" and landed["rect"].has_point(at + Vector2(30, 10))
		else:
			ok = landed.get("area") == aim.get("area")
		_dcheck("dragging a tab with the mouse (a real drag and drop) puts it where the cursor points",
				ok, "%s, cursor at %s (%s)" % [landed, at, aim["kind"]])
	else:
		_dcheck("dragging a tab with the mouse onto the chat floats it there", false, "no Here and now tab found")
	await _shot(dir, "5-dragged-float")

	# the layout is saved and comes back
	var saved := JSON.stringify(dock.to_dict())
	dock.save_enabled = false   # scramble the layout without saving it
	dock.from_dict({"areas": {"right": [["notes"]]}})
	dock.save_enabled = true
	var ok := dock.load_layout()
	_dcheck("the layout is saved and restored", ok and JSON.stringify(dock.to_dict()) == saved,
			"" if JSON.stringify(dock.to_dict()) == saved else "%s
   vs %s" % [saved, JSON.stringify(dock.to_dict())])
	# close and reopen: back where it was
	var before := dock.where("timeline")
	_toggle_panel("timeline")
	var closed := not dock.is_open("timeline")
	_toggle_panel("timeline")
	_dcheck("a panel closed from the top bar reopens where it was", closed and dock.where("timeline") == before,
			dock.where("timeline"))
	# the panels follow the theme
	for th in ["medieval", "romance", "cyberpunk"]:
		_apply_theme(ThemePack.load_pack(th))
		chat.clear()
		_show_history(msgs[0].get("history", []))
		_on_knowledge(knowledge)
		chat.reveal_all()
		dock.place("graph", "float", -1, Rect2(300, 60, 760, 520))
		await get_tree().create_timer(2.0).timeout
		await _shot(dir, "6-theme-" + th)
	var f := FileAccess.open(dir.path_join("checks.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(_demo_checks, "  "))
	var bad := _demo_checks.filter(func(c): return not c["pass"]).size()
	print("%s (%d checks)" % ["ALL OK" if bad == 0 else "%d FAILED" % bad, _demo_checks.size()])
	get_tree().quit()


func _mouse_drag(from_vp: Vector2, to_vp: Vector2) -> void:
	# input events are in window pixels; the game's are the viewport's (the window may be scaled)
	var xf := get_viewport().get_screen_transform()
	var from := xf * from_vp
	var to := xf * to_vp
	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	press.position = from
	press.global_position = from
	Input.parse_input_event(press)
	await get_tree().process_frame
	for i in 12:
		var mv := InputEventMouseMotion.new()
		mv.position = from.lerp(to, (i + 1) / 12.0)
		mv.global_position = mv.position
		mv.button_mask = MOUSE_BUTTON_MASK_LEFT
		mv.relative = (to - from) / 12.0
		Input.parse_input_event(mv)
		await get_tree().process_frame
	var rel := InputEventMouseButton.new()
	rel.button_index = MOUSE_BUTTON_LEFT
	rel.pressed = false
	rel.position = to
	rel.global_position = to
	Input.parse_input_event(rel)
	await get_tree().process_frame
	await get_tree().process_frame


# ---- --demo-prompt: the floating prompt and the flight of a sent line -------------------
func _press_key(key: Key, shift := false) -> void:
	var e := InputEventKey.new()
	e.keycode = key
	e.physical_keycode = key
	e.shift_pressed = shift
	e.pressed = true
	Input.parse_input_event(e)
	await get_tree().process_frame
	var up := e.duplicate()
	up.pressed = false
	Input.parse_input_event(up)
	await get_tree().process_frame


func _type(t: String) -> void:
	input.edit.grab_focus()
	input.edit.insert_text_at_caret(t)
	await get_tree().create_timer(0.7).timeout


func _demo_prompt() -> void:
	var dir: String = args["demo-prompt"]
	DirAccess.make_dir_recursive_absolute(dir)
	dock.save_enabled = false
	dock.from_dict({"areas": {"right": [["here", "glossary"]]}})
	if args.has("replay"):
		var msgs = JSON.parse_string(FileAccess.get_file_as_string(args["replay"]))
		if msgs is Array:
			for m in msgs:
				_on_message(m)
	busy = false
	chat.reveal_all()
	await get_tree().create_timer(0.8).timeout
	var single := input._goal_h
	var min_w := input._goal_w
	var avail := input._avail()
	await _shot(dir, "1-empty")
	min_w = input._min_w()
	avail = input._avail()
	_dcheck("an empty prompt is compact, centred, one line", absf(input._w - min_w) < 3.0 and min_w < avail
			and absf(input.frame.get_global_rect().get_center().x - input.get_global_rect().get_center().x) < 2.0,
			"%d of %d px" % [input._w, avail])
	await _type("I sit at the bar.")
	_dcheck("short text: it stays compact", absf(input._w - input._min_w()) < 3.0, input._w)
	await _type(" I ask Grimbold about the man in the black coat.")  # short enough for a narrow column
	await _shot(dir, "2-wider")
	_dcheck("longer text: it widens to follow it, still one line", input._w > min_w + 20 and input._w < avail
			and is_equal_approx(input._goal_h, single), "%d px wide, %d px high" % [input._w, input._goal_h])
	await _type(" Has he been coming here long? Then I slide a coin across the counter, keep my voice low, and say that I can keep a secret if the pay is right, and that I have no friends in this town who would ask where the money came from.")
	await _shot(dir, "3-full-width-taller")
	_dcheck("past the margins: full width, then taller", absf(input._w - input._avail()) < 3.0 and input._goal_h > single,
			"%d px wide, %d px high" % [input._w, input._goal_h])
	var h_before := input._goal_h
	await _press_key(KEY_ENTER, true)
	await _type("(He knows more than he says.)")
	await _shot(dir, "4-shift-enter")
	_dcheck("Shift+Enter: a new line, the box grows", input.edit.get_line_count() == 2 and input._goal_h > h_before,
			"%d lines, %d px high" % [input.edit.get_line_count(), input._goal_h])
	# a short line with a break: a full-width text area at once
	input.clear()
	await _type("Two things:")
	await _press_key(KEY_ENTER, true)
	await _type("the coin, and the coat.")
	await get_tree().create_timer(0.4).timeout
	_dcheck("a line break makes it a full-width text area", absf(input._w - input._avail()) < 3.0, input._w)
	await _shot(dir, "5-break-short")
	# Enter sends: the flight
	var n_before := chat.list.get_child_count()
	await _press_key(KEY_ENTER)
	_dcheck("Enter sends, and the prompt empties", input.edit.text == "" and chat.list.get_child_count() == n_before + 1,
			"'%s'" % input.edit.text)
	var flights := get_children().filter(func(c): return c is PromptFlight)
	for i in 6:
		await get_tree().create_timer(0.03).timeout
		flights = get_children().filter(func(c): return c is PromptFlight)
		if not flights.is_empty():
			break
	_dcheck("the sent text flies to the chat", not flights.is_empty())
	if not flights.is_empty():
		var f: PromptFlight = flights[0]
		for at in [0.18, 0.38, 0.6, 0.85]:
			while is_instance_valid(f) and f.t < at:
				await get_tree().process_frame
			get_viewport().get_texture().get_image().save_png(dir.path_join("6-flight-%02d.png" % int(at * 100)))
	await get_tree().create_timer(0.8).timeout
	var row: Control = chat.list.get_child(chat.list.get_child_count() - 1)
	var bub: Bubble = row.get_child(1) if row.get_child_count() > 1 else null
	_dcheck("it lands as the player's bubble, fully shown", bub != null and bub.text == "Two things:" + String.chr(10) + "the coin, and the coat."
			and is_equal_approx(bub.modulate.a, 1.0) and get_children().filter(func(c): return c is PromptFlight).is_empty(),
			"%s alpha %s flights %s" % [JSON.stringify(bub.text) if bub else "no bubble", bub.modulate.a if bub else -1.0,
				get_children().filter(func(c): return c is PromptFlight).map(func(c): return c.t)])
	_dcheck("the prompt is compact again", absf(input._w - input._min_w()) < 3.0, input._w)
	await _shot(dir, "7-landed")
	# phase 6: suggested actions above the prompt
	var acts := [{"label": "Climb the drainpipe", "text": "I climb the drainpipe."},
				 {"label": "Wait for the guard to turn", "text": "I wait for the guard to turn."},
				 {"label": "Throw a stone to distract him", "text": "I throw a stone to distract him."}]
	_on_message({"type": "suggestions", "turn": current_turn, "task": true, "why": "a sentry", "actions": acts})
	await get_tree().create_timer(0.6).timeout
	await _shot(dir, "8-suggestions")
	var deck := suggest_bar.get_global_rect()
	var pr := input.box_rect()
	var beside := deck.position.x > pr.end.x and deck.position.y <= pr.get_center().y and deck.end.y >= pr.get_center().y
	var above := deck.end.y <= pr.position.y and deck.end.x <= pr.end.x + 1.0  # no room beside it (a wide font)
	_dcheck("suggestions: three numbered cards beside the prompt (or above it if there's no room), on screen",
			suggest_bar.visible and suggest_bar.cards().size() == 3 and (beside or above)
			and deck.end.y <= get_viewport_rect().size.y
			and suggest_bar.cards().map(func(c): return c.number) == [1, 2, 3], "%s beside %s" % [deck, pr])
	# hovered, a card slides out to the left; left, it slides back
	var card: SuggestionCard = suggest_bar.cards()[1]
	card.mouse_entered.emit()
	await get_tree().create_timer(0.3).timeout
	await _shot(dir, "8b-suggestion-hover")
	var out := card.shift
	card.mouse_exited.emit()
	await get_tree().create_timer(0.3).timeout
	_dcheck("hovered, a card slides left; left alone, it slides back", is_equal_approx(out, 1.0) and is_equal_approx(card.shift, 0.0),
			"%.2f -> %.2f" % [out, card.shift])
	(suggest_bar.cards()[0] as SuggestionCard).chosen.emit()
	await get_tree().create_timer(0.3).timeout
	_dcheck("a click puts it in the prompt (first person), not sent; the cards step aside",
			input.edit.text == "I climb the drainpipe." and not suggest_bar.visible
			and chat.list.get_child_count() == n_before + 1, input.edit.text)
	await _shot(dir, "9-suggestion-picked")
	input.edit.select_all()
	input.edit.delete_selection()
	input.edit.text_changed.emit()
	await get_tree().create_timer(0.4).timeout
	_dcheck("clearing the prompt brings them back", suggest_bar.visible and suggest_bar.cards().size() == 3
			and is_equal_approx(suggest_bar.modulate.a, 1.0))
	await _type("I look ")
	_dcheck("typing makes them vanish", not suggest_bar.visible)
	input.clear()
	input.edit.text_changed.emit()
	await get_tree().create_timer(0.4).timeout
	suggest_bar.clear()
	_on_message({"type": "suggestions", "turn": current_turn - 1, "actions": acts})
	_dcheck("suggestions for an earlier turn are ignored", not suggest_bar.visible)
	GameSettings.data["suggestions"] = false
	_on_message({"type": "suggestions", "turn": current_turn, "actions": acts})
	_dcheck("with the setting off, none are shown", not suggest_bar.visible)
	GameSettings.data["suggestions"] = true
	_on_message({"type": "suggestions", "turn": current_turn, "actions": acts})
	busy = false  # (no service here: the earlier send never got its turn_done)
	input.set_text("I climb the drainpipe.")
	await _press_key(KEY_ENTER)
	_dcheck("sending a turn clears them", not suggest_bar.visible)
	var bad := _demo_checks.filter(func(c): return not c["pass"]).size()
	var fl := FileAccess.open(dir.path_join("checks.json"), FileAccess.WRITE)
	fl.store_string(JSON.stringify(_demo_checks, "  "))
	print("%s (%d checks)" % ["ALL OK" if bad == 0 else "%d FAILED" % bad, _demo_checks.size()])
	get_tree().quit()


# ---- --demo-reveal: how each theme's text arrives, and the settings ------------------------
const REVEAL_LINE := "The fog comes up the cerro like a slow tide, swallowing the stairs one by one, and somewhere below a door slams."


## The text follows the voice (playtest Dec 8), with a simulated voice: the
## voice reads two messages at its own pace (slower than the text's clock at
## first, then faster), then goes quiet.
func _demo_voice_follow() -> void:
	chat.clear()
	var pace := 0.07  # seconds per character, about Kokoro's narrator
	chat.voice_pace = pace
	var lines := [[40, "DM", "Grimbold Ironfist wipes the bar with a rag and scowls at the ring on your hand."],
				  [40, "DM", "He leans in, voice dropping to a growl."],
				  [41, "Grimbold Ironfist", "You're not just passing through, are you?"],
				  [41, "Grimbold Ironfist", "Folks with your kind of gold get sniffed at till they're gone."],
				  [42, "DM", "The mug thuds down with a clink before he can finish."]]
	var seen := {}
	var bubbles := []
	for l in lines:
		if not seen.has(l[0]):
			seen[l[0]] = true
			chat.start_message(l[0], l[1], false)
		bubbles.append(chat.add_sentence(l[0], l[2], {"delivery": "normal"}, false))
	var behind := 0.0   # the worst the text fell behind the voice (characters)
	var ahead := 0.0    # the furthest it ran ahead
	var idx := {40: 0, 41: 0, 42: 0}
	for i in 4:
		var b: Bubble = bubbles[i]
		var msg: int = lines[i][0]
		var speed := 1.25 if i < 2 else 0.7  # the voice slower than the text's clock, then faster
		var dur: float = b.char_count() * pace * speed
		var t0 := Time.get_ticks_msec() / 1000.0
		while true:
			var f := clampf((Time.get_ticks_msec() / 1000.0 - t0) / dur, 0.0, 1.0)
			chat.voice_follow(msg, idx[msg], f)
			await get_tree().process_frame
			if b.is_revealing or b.is_done:
				var shown := float(b._chars) if b.is_done else b._timed
				behind = maxf(behind, f * b._chars - shown)
				ahead = maxf(ahead, shown - f * b._chars)
			if f >= 1.0:
				break
		idx[msg] += 1
	_dcheck("voice: the text never falls behind the voice", behind <= 1.0, "%.1f characters" % behind)
	_dcheck("voice: ...and never runs far ahead of it", ahead <= 1.6 / pace + 1.0, "%.1f characters" % ahead)
	_dcheck("voice: each sentence is all there when its voice ends", bubbles.slice(0, 4).all(func(x): return x.is_done))
	# the voice goes quiet (paused, or no audio): the last sentence finishes by itself
	var t1 := Time.get_ticks_msec()
	var last: Bubble = bubbles[4]
	while not last.is_done and Time.get_ticks_msec() - t1 < 12000:
		await get_tree().process_frame
	_dcheck("voice: quiet, the text goes on by itself", last.is_done, "%.1f s" % ((Time.get_ticks_msec() - t1) / 1000.0))
	# the voice jumps ahead (the text was held): everything before it shows at once
	chat.clear()
	chat.start_message(50, "DM", false)
	var a1 := chat.add_sentence(50, "The fire crackles in the hearth.", {"delivery": "normal"}, false)
	var a2 := chat.add_sentence(50, "Grimbold doesn't smile.", {"delivery": "normal"}, false)
	chat.start_message(51, "Grimbold Ironfist", false)
	var a3 := chat.add_sentence(51, "First time in Ashwick?", {"delivery": "normal"}, false)
	await get_tree().process_frame
	chat.voice_follow(51, 0, 0.3)
	await get_tree().process_frame
	_dcheck("voice: ahead of the text, the sentences before it show at once and its own starts",
			a1.is_done and a2.is_done and (a3.is_revealing or a3.is_done))
	await _shot(args["demo-reveal"], "4-speakers")
	_dcheck("the narration is named DM, the character by name",
			str(chat.groups[50]["name_label"].text) == tr("DM") and str(chat.groups[51]["name_label"].text) == "Grimbold Ironfist",
			"%s / %s" % [chat.groups[50]["name_label"].text, chat.groups[51]["name_label"].text])
	chat.voice_stopped()
	chat.voice_pace = 0.0
	chat.reveal_all()


func _reveal_bubble(id: int, text: String, tag := {"delivery": "normal"}, links := []) -> Bubble:
	chat.start_message(id, "DM", false)
	return chat.add_sentence(id, text, tag, false, false, links)


## --demo-mix=<dir> --mix-audio=<a world's audio folder>: the live mix with no
## model (phase 9): what the service would send, played through AudioMix.
func _demo_mix() -> void:
	var dir: String = args["demo-mix"]
	var A: String = args.get("mix-audio", "")
	DirAccess.make_dir_recursive_absolute(dir)
	AudioServer.set_bus_mute(0, true)  # really plays, silently
	dock.save_enabled = false
	dock.from_dict({"areas": {}})
	_apply_theme(ThemePack.load_pack("noir"))
	var amb := ""
	var sfx := ""
	for n in DirAccess.get_files_at(A):
		if amb == "" and n.begins_with("amb-") and n.ends_with("-day.ogg"):
			amb = A.path_join(n)
		if sfx == "" and n.begins_with("sfx-") and n.ends_with(".ogg"):
			sfx = A.path_join(n)
	# 1. the opening: music and ambience fade in
	audio.apply({"music": A.path_join("music-calm.ogg"), "ambience": amb, "mood": "calm"})
	await get_tree().create_timer(3.2).timeout
	_dcheck("the music fades in and loops", audio.music_a.playing and audio.music_a.volume_db > -1.0
			and (audio.music_a.stream as AudioStreamOggVorbis).loop, audio.music_a.volume_db)
	_dcheck("the place's ambience plays on its own bus", audio.amb_a.playing and audio.amb_a.bus == "Ambience")
	# 2. a mood change: a crossfade, then the old piece stops
	var old := audio.music_a
	audio.apply({"music": A.path_join("music-tense.ogg"), "mood": "tense"})
	await get_tree().create_timer(1.0).timeout
	_dcheck("a mood change crossfades (both play for a moment)", old.playing and audio.music_a.playing and old != audio.music_a)
	await get_tree().create_timer(2.5).timeout
	_dcheck("then only the new piece plays", not old.playing and audio.music_a.playing
			and audio.music_path.ends_with("music-tense.ogg"))
	# 3. a stinger ducks the music, which comes back
	audio.apply({"sting": A.path_join("sting-reveal.ogg")})
	await get_tree().create_timer(0.5).timeout
	var ducked := audio.music_gain()
	_dcheck("a stinger plays and ducks the music", audio.sting.playing and ducked < -6.0, ducked)
	var t0 := Time.get_ticks_msec()
	while audio.music_gain() < -0.5 and Time.get_ticks_msec() - t0 < 9000:
		await get_tree().process_frame
	_dcheck("after the stinger the music comes back", audio.music_gain() > -0.5, audio.music_gain())
	# 4. a sentence's sound waits for that sentence to appear
	chat.clear()
	chat.start_message(1, "DM", false)
	var started := {}
	chat.bubble_started.connect(func(b): started[b] = Time.get_ticks_msec())
	chat.add_sentence(1, "The fog rolls in slowly over the harbour, thick and grey, swallowing the lamps one by one.",
					  {"delivery": "normal"}, false)
	var b2 := chat.add_sentence(1, "Somewhere below, a door slams shut.", {"delivery": "normal"}, false, false, [],
								{"sfx": [sfx]})
	await get_tree().create_timer(0.3).timeout
	var early := audio.log.filter(func(e): return e.has("sfx")).size()
	_dcheck("the sound doesn't play while an earlier sentence is still appearing", early == 0 and not started.has(b2))
	var t1 := Time.get_ticks_msec()
	while not started.has(b2) and Time.get_ticks_msec() - t1 < 20000:
		await get_tree().process_frame
	await get_tree().process_frame
	var played := audio.log.filter(func(e): return e.has("sfx"))
	_dcheck("it plays as its own sentence starts", played.size() == 1
			and absi(int(played[0]["t"]) - int(started.get(b2, 0))) < 200, played)
	# 5. a whispered line dips the music
	chat.reveal_all()
	chat.add_sentence(1, "\"Keep your voice down,\" she whispers.", {"delivery": "whisper"}, false, false, [],
					  {"delivery": "whisper"})
	await get_tree().create_timer(0.8).timeout
	_dcheck("a whisper dips the music", audio.music_gain() < -4.0, audio.music_gain())
	chat.reveal_all()
	await get_tree().create_timer(6.0).timeout
	# 6. the focus state: muffled and quieter while typing in a task situation
	audio.set_focus(true)
	await get_tree().create_timer(1.0).timeout
	var mi := AudioServer.get_bus_index("Music")
	var lp_on := AudioServer.is_bus_effect_enabled(mi, AudioServer.get_bus_effect_count(mi) - 1)
	_dcheck("focus: the music is muffled and quieter", lp_on and absf(audio.music_gain() - AudioMix.FOCUS_DB) < 0.6,
			audio.music_gain())
	audio.set_focus(false)
	await get_tree().create_timer(1.0).timeout
	lp_on = AudioServer.is_bus_effect_enabled(mi, AudioServer.get_bus_effect_count(mi) - 1)
	_dcheck("sending the action ends the focus", not lp_on and absf(audio.music_gain()) < 0.6, audio.music_gain())
	# 7. the Ambience slider drives its bus
	GameSettings.data["vol_ambience"] = 0.25
	_apply_setting("vol_ambience")
	var ai := AudioServer.get_bus_index("Ambience")
	_dcheck("the Ambience volume setting drives its bus", absf(AudioServer.get_bus_volume_db(ai) - linear_to_db(0.25)) < 0.1)
	GameSettings.data["vol_ambience"] = GameSettings.DEFAULTS["vol_ambience"]
	# 8. reduced audio: no stinger, no sound, no dip; the compressor on
	GameSettings.data["reduced_audio"] = true
	_apply_setting("reduced_audio")
	audio.apply({"sting": A.path_join("sting-reveal.ogg")})
	audio.play_sfx([sfx])
	await get_tree().create_timer(0.5).timeout
	_dcheck("reduced audio: no stinger, no sound effect", not audio.sting.playing
			and audio.sfx_pool.all(func(p): return not p.playing))
	_dcheck("reduced audio: the output compressor is on, the music softer",
			AudioServer.is_bus_effect_enabled(0, AudioServer.get_bus_effect_count(0) - 1) and audio.music_a.volume_db < -2.0,
			audio.music_a.volume_db)
	GameSettings.data["reduced_audio"] = false
	_apply_setting("reduced_audio")
	# 9. silence: an empty piece fades the music out
	audio.apply({"music": ""})
	await get_tree().create_timer(3.0).timeout
	_dcheck("an empty piece means silence", not audio.music_a.playing and not audio.music_b.playing)
	var bad := _demo_checks.filter(func(c): return not c["pass"]).size()
	var fl := FileAccess.open(dir.path_join("checks.json"), FileAccess.WRITE)
	fl.store_string(JSON.stringify({"checks": _demo_checks, "log": audio.log}, "  "))
	print("%s (%d checks)" % ["ALL OK" if bad == 0 else "%d FAILED" % bad, _demo_checks.size()])
	get_tree().quit()


func _demo_reveal() -> void:
	var dir: String = args["demo-reveal"]
	DirAccess.make_dir_recursive_absolute(dir)
	dock.save_enabled = false
	dock.from_dict({"areas": {}})
	var frames := []
	for th in ["scifi", "contemporary", "medieval", "cyberpunk", "horror", "noir"]:
		_apply_theme(ThemePack.load_pack(th))
		chat.clear()
		await get_tree().process_frame
		var b := _reveal_bubble(1, REVEAL_LINE)
		while b.fx.progress < 62.0:
			await get_tree().process_frame
		var img := get_viewport().get_texture().get_image()
		var r := b.get_global_rect()
		frames.append(img.get_region(Rect2i(Vector2i(r.position) - Vector2i(6, 6), Vector2i(r.size) + Vector2i(12, 12))))
		_dcheck("%s: its own reveal (%s)" % [th, pack.reveal_style()], b.fx.style == pack.reveal_style() and b.fx.style != "fade",
				b.fx.style)
		var t0 := Time.get_ticks_msec()
		while not b.is_done and Time.get_ticks_msec() - t0 < 6000:
			await get_tree().process_frame
		_dcheck("%s: the reveal finishes" % th, b.is_done)
	# one picture: each theme's sentence caught mid-reveal
	var w := 0
	var h := 0
	for f in frames:
		w = maxi(w, f.get_width())
		h += f.get_height() + 8
	var sheet := Image.create(w, h, false, Image.FORMAT_RGBA8)
	sheet.fill(Color(0.1, 0.1, 0.1))
	var y := 0
	for f in frames:
		f.convert(Image.FORMAT_RGBA8)
		sheet.blit_rect(f, Rect2i(Vector2i.ZERO, f.get_size()), Vector2i(0, y))
		y += f.get_height() + 8
	sheet.save_png(dir.path_join("1-reveals-mid.png"))

	# links wait for the letters: no underline while they arrive
	_apply_theme(ThemePack.load_pack("scifi"))
	chat.clear()
	var lb := _reveal_bubble(2, "Grimbold wipes the bar.", {"delivery": "normal"}, [{"start": 0, "end": 8, "entry": "C4"}])
	await get_tree().process_frame
	var during := lb.label.text
	chat.reveal_all()
	await get_tree().process_frame
	_dcheck("a link's underline waits until its sentence is all there",
			"[u " not in during and "[hint" not in during and ("[u " in lb.label.text or "[hint" in lb.label.text),
			lb.label.text.substr(0, 90))

	# the settings, applied live
	_apply_theme(ThemePack.load_pack("medieval"))
	chat.clear()
	var old := _reveal_bubble(3, "Snow at the north gate, and a lantern swinging in the wind.", {"delivery": "normal", "emotion": "fear", "intensity": 3})
	chat.reveal_all()
	dock.place("settings", "float", -1, Rect2(820, 20, 420, 700))
	await get_tree().create_timer(0.4).timeout
	await _shot(dir, "2-settings")
	var size_before := old.label.get_theme_font_size("normal_font_size")
	(settings_panel.box.find_child("set_text_scale", true, false) as HSlider).value = 1.3
	await get_tree().process_frame
	_dcheck("text size: the bubbles already on screen grow", old.label.get_theme_font_size("normal_font_size") > size_before,
			"%d -> %d" % [size_before, old.label.get_theme_font_size("normal_font_size")])
	(settings_panel.box.find_child("set_plain_font", true, false) as CheckButton).button_pressed = true
	await get_tree().process_frame
	_dcheck("plain font: one readable face over the theme's", str(pack.fonts["body"].resource_path).ends_with("Inter.ttf")
			and str(pack.fonts["title"].resource_path).ends_with("Inter.ttf"), pack.fonts["body"].resource_path)
	await _shot(dir, "3-plain-font-bigger")
	_dcheck("effects full: fear trembles", "[shake" in old.label.text)
	(settings_panel.box.find_child("set_reduced_motion", true, false) as CheckButton).button_pressed = true
	await get_tree().process_frame
	var rm := _reveal_bubble(4, REVEAL_LINE)
	_dcheck("reduced motion: no trembling, and every reveal a simple fade", "[shake" not in old.label.text and rm.fx.style == "fade",
			rm.fx.style)
	(settings_panel.box.find_child("set_reduced_motion", true, false) as CheckButton).button_pressed = false
	var seg: HBoxContainer = settings_panel.box.find_child("set_effects", true, false)
	(seg.get_child(0) as Button).button_pressed = true
	(seg.get_child(0) as Button).pressed.emit()
	await get_tree().process_frame
	var off := _reveal_bubble(5, REVEAL_LINE)
	_dcheck("effects off: plain reveal, no trembling, no tint", off.fx.style == "plain" and "[shake" not in old.label.text
			and old._text_color() == old._colors()["text"], off.fx.style)
	chat.reveal_all()
	# text speed: twice as fast, half the time
	(seg.get_child(2) as Button).button_pressed = true
	(seg.get_child(2) as Button).pressed.emit()
	var times := []
	for sp in [1.0, 2.0]:
		(settings_panel.box.find_child("set_text_speed", true, false) as HSlider).value = sp
		var tb := _reveal_bubble(10 + int(sp), REVEAL_LINE)
		var t0 := Time.get_ticks_msec()
		while not tb.is_done and Time.get_ticks_msec() - t0 < 8000:
			await get_tree().process_frame
		times.append((Time.get_ticks_msec() - t0) / 1000.0)
	_dcheck("text speed 2x: the reveal takes about half the time", times[1] < times[0] * 0.65, "%.2f s -> %.2f s" % times)
	(settings_panel.box.find_child("set_text_speed", true, false) as HSlider).value = 1.0
	await _demo_voice_follow()
	# saved, and read back
	GameSettings.save()
	var saved := GameSettings.data.duplicate()
	GameSettings.load_file()
	_dcheck("the settings are saved and read back", GameSettings.data == saved, JSON.stringify(GameSettings.data))
	var bad := _demo_checks.filter(func(c): return not c["pass"]).size()
	var fl := FileAccess.open(dir.path_join("checks.json"), FileAccess.WRITE)
	fl.store_string(JSON.stringify(_demo_checks, "  "))
	print("%s (%d checks)" % ["ALL OK" if bad == 0 else "%d FAILED" % bad, _demo_checks.size()])
	get_tree().quit()


# ---- --demo-creator: every Creator card, with sample messages (no model) -------------------
func _demo_creator() -> void:
	var dir: String = args["demo-creator"]
	DirAccess.make_dir_recursive_absolute(dir)
	dock.save_enabled = false
	var sent: Array = []
	creator.answered.connect(func(id, value): sent.append([id, value]))
	worlds_list = [{"id": "ashwick"}, {"id": "lanternfall"}]
	_open_creator()
	await get_tree().create_timer(0.4).timeout
	await _shot(dir, "1-start")
	_dcheck("the Creator hides the game's panels", not dock._holders["right"].visible
			and not topbar.get_node("open_glossary").visible)
	creator._start("wiki", "harbour", "C:/notes", "")
	for m in [{"kind": "step", "text": "Reading the wiki: 12 pages"},
			  {"kind": "say", "text": "entities found: 14; kinds: character, place, faction"},
			  {"kind": "step", "text": "Review (Enter keeps the proposal; type to replace it)"},
			  {"kind": "review", "id": 1, "card": {"title": "Money and prices", "provenance": "Defined by the creator",
				"sources": ["economy.md"], "answer": "Silver marks and copper pennies; a night at an inn costs two pennies.",
				"note": "", "proposal": ""}}]:
		creator.on_message(m)
	await _shot(dir, "2-review")
	(creator.find_child("keep", true, false) as Button).pressed.emit()
	_dcheck("Keep answers the review with no change", sent.back() == [1, {"pick": "", "text": ""}], sent.back())
	creator.on_message({"kind": "review", "id": 2, "card": {"title": "Time and calendar",
		"provenance": "Defined by the creator", "sources": ["campaign.md", "history.md"],
		"answer": "The story starts in the 14th of Frostmonth, Year 200.",
		"note": "campaign.md says Year 200; history.md says the war ended 10 years ago, in Year 195.",
		"proposal": "The story starts on the 14th of Frostmonth, Year 205, ten years after the war."}})
	await _shot(dir, "3-contradiction")
	(creator.find_child("pick_f", true, false) as Button).pressed.emit()
	_dcheck("a contradiction offers three ways; the DM's fix is sent", sent.back() == [2, {"pick": "f", "text": ""}], sent.back())
	creator.on_message({"kind": "review", "id": 3, "card": {"title": "Technology", "provenance": "Generated by DM",
		"sources": [], "answer": "Oil lamps, sailing ships and black-powder pistols; no electricity.", "note": "", "proposal": ""}})
	creator.on_message({"kind": "gap", "id": 4, "card": {"kind": "the lighthouse keeper's past",
		"why": "Three pages mention him; none says who he was."}, "default": "g"})
	await _shot(dir, "4-gap")
	(creator.find_child("gap_o", true, false) as Button).pressed.emit()
	_dcheck("a missing page: leave it a mystery", sent.back() == [4, "o"], sent.back())
	creator.on_message({"kind": "theme", "theme": {"base": "nautical"}, "demo": "bubbles"})
	await get_tree().create_timer(0.6).timeout
	_dcheck("the panels stay hidden when the look changes", not dock._holders["right"].visible)
	_dcheck("a proposed look is shown on the whole window", pack.data.get("label", "") == ThemePack.load_pack("nautical").data.get("label", ""),
			pack.data.get("label", ""))
	creator.on_message({"kind": "choose", "id": 5, "question": "   Keep it, pick another built-in theme, change colours, describe your own style, or use your own SVG drawing as the bubble frame? (k=keep/b=built-in/c=colours/d=describe/s=svg)",
		"options": {"k": "keep", "b": "built-in", "c": "colours", "d": "describe", "s": "svg"}, "default": "k"})
	await _shot(dir, "5-look")
	creator.on_message({"kind": "done", "world": "harbour-3f9a"})
	await _shot(dir, "6-done")
	_dcheck("done: the world's card with Play", creator.find_child("play", true, false) != null)
	creator.closed.emit()
	await get_tree().process_frame
	_dcheck("closing brings back the panels and the window's own look", dock._holders["right"].visible == not dock.areas["right"].is_empty()
			and topbar.get_node("open_glossary").visible and pack.data.get("label", "") == ThemePack.load_pack(str(args.get("theme", ThemePack.DEFAULT))).data.get("label", ""))
	var bad := _demo_checks.filter(func(c): return not c["pass"]).size()
	print("%s (%d checks)" % ["ALL OK" if bad == 0 else "%d FAILED" % bad, _demo_checks.size()])
	get_tree().quit()
