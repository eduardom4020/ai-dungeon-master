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
var input: LineEdit
var player: AudioStreamPlayer
var http: HTTPRequest

# autoplay (tests)
var auto_inputs: Array = []
var auto_index := 0
var auto_log: FileAccess
var turn_rec := {}
var t_sent := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		var kv: PackedStringArray = a.trim_prefix("--").split("=", true, 1)
		args[kv[0]] = kv[1] if kv.size() > 1 else "true"
	_build_ui()
	if args.has("demo-themes"):
		_demo_all_themes()
		return
	if args.has("demo-bubbles"):
		_demo_bubbles()
		return
	if args.has("demo-speakers"):
		_demo_speakers()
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
	var box := VBoxContainer.new()
	box.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 16)
	add_child(box)
	status = Label.new()
	box.add_child(status)
	start_panel = VBoxContainer.new()
	start_panel.visible = false
	start_panel.add_theme_constant_override("separation", 8)
	box.add_child(start_panel)
	chat = Chat.new()
	chat.reduced_motion = args.has("reduced-motion")
	chat.text_speed = float(args.get("text-speed", "1.0"))
	box.add_child(chat)
	input = LineEdit.new()
	input.placeholder_text = "What do you do?   (/dm asks the DM out of character; click the story to show it all)"
	input.text_submitted.connect(_on_submit)
	box.add_child(input)
	player = AudioStreamPlayer.new()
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


func _status(text: String) -> void:
	status.text = text
	print(text)


# ---- the start screen ------------------------------------------------------------
func _show_start(worlds: Array, last: String) -> void:
	for c in start_panel.get_children():
		c.queue_free()
	var title := Label.new()
	title.text = "AI Dungeon Master"
	title.add_theme_font_size_override("font_size", 28)
	start_panel.add_child(title)
	if last != "":
		var cont := Button.new()
		cont.text = "Continue  (%s)" % last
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
	start_panel.visible = true
	_status("Choose a game.")


func _begin_session(msg: Dictionary) -> void:
	start_panel.visible = false
	_status("Loading...")
	_send(msg)


## The last exchanges of a resumed session, shown at once (no animation, no voice).
func _show_history(items: Array) -> void:
	var hid := -1
	for it in items:
		if it["role"] == "player":
			chat.add_player(str(it["text"]))
		else:
			chat.start_message(hid, str(it["speaker"]), bool(it.get("ooc", false)), str(it.get("style", "")))
			for s in it["sentences"]:
				chat.add_sentence(hid, str(s["text"]), s["tag"], bool(it.get("ooc", false)), true)
			hid -= 1


func _new_message(id: int, speaker: String, ooc := false, style_key := "") -> void:
	var buttons := chat.start_message(id, speaker, ooc, style_key)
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
	messages[id] = {"play": play, "replay": replay, "buttons": buttons, "sentences": 0,
					"clips": [], "done": false, "regen": false, "cut": false, "turn": current_turn}
	voiced.append(id)
	while voiced.size() > history:  # older messages lose their audio and buttons
		var old: int = voiced.pop_front()
		if old == active:
			_stop_playback(false)
		messages[old]["clips"] = []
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
	if active != -1 or not autoplay_on:
		return
	while not queue.is_empty():
		var id: int = queue.pop_front()
		if messages.has(id) and not messages[id]["cut"]:
			_start(id, 0)
			return


func _stop_playback(fade_out: bool) -> void:
	var id := active
	active = -1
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
	var largs := PackedStringArray(cfg.get("llama_args", []))
	largs.append_array(["--log-file", _log_dir().path_join("llama-server.log")])
	var pid := OS.create_process(cfg["llama_server"], largs, false)
	if pid <= 0:
		_status("Could not start llama-server (%s)." % cfg["llama_server"])
		return
	pids.append(pid)
	_save_pids()
	_check_health()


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
			if args.has("world"):
				_begin_session({"type": "start", "world": args["world"]})
			elif args.has("resume"):
				_begin_session({"type": "resume", "session": args["resume"]})
			else:
				_send({"type": "worlds"})
		"worlds":
			_show_start(m["worlds"], str(m.get("last", "")))
		"opened":
			var th: Dictionary = m.get("theme", {})
			if not args.has("theme") and not th.is_empty():
				_apply_theme(ThemePack.load_pack(str(th.get("name", "")), th.get("overrides", {})))
			turn_rec["theme"] = str(th.get("name", ""))
			_status("%s | %s" % [m["state"]["location"], m["state"]["clock"]])
			_show_history(m.get("history", []))
			if not m.get("history", []).is_empty():
				busy = false  # a resumed session: the player's move
				turn_rec["history_items"] = m["history"].size()
				if args.has("autoplay"):
					_turn_finished({})
		"turn_start":
			current_turn = int(m["turn"])
		"note":
			_mark("first_text")
			chat.add_note(str(m["text"]))
		"sentence":
			_mark("first_text")
			_mark("first_dm_sentence" if m["speaker"] == "DM" else "first_npc_sentence")
			var id := int(m["msg"])
			if not messages.has(id):
				_new_message(id, m["speaker"], bool(m.get("ooc", false)), str(m.get("style", "")))
			messages[id]["sentences"] += 1
			turn_rec["sentences"] = int(turn_rec.get("sentences", 0)) + 1
			if bool(m.get("ooc", false)):
				turn_rec["ooc_sentences"] = int(turn_rec.get("ooc_sentences", 0)) + 1
			var tag: Dictionary = m.get("tag", {})
			var key := str(tag.get("delivery", "normal"))
			turn_rec["deliveries"] = turn_rec.get("deliveries", {})
			turn_rec["deliveries"][key] = int(turn_rec["deliveries"].get(key, 0)) + 1
			chat.add_sentence(id, str(m["text"]), tag, bool(m.get("ooc", false)))
		"speaker_style":  # the DM's stylist gave a new character a look (poc/speaker_style.py)
			var st: Dictionary = m.get("style", {})
			if not st.is_empty():
				pack.add_speaker_style(str(m["key"]), st)
			var restyled := chat.restyle(str(m["speaker"]), str(m["key"]))
			turn_rec["speaker_styles"] = turn_rec.get("speaker_styles", []) + [
				{"speaker": m["speaker"], "key": m["key"], "reason": m.get("reason", ""), "restyled": restyled}]
		"audio":
			pending_audio = m
		"voice_done":
			_on_voice_done(int(m["msg"]))
		"voice_unavailable":
			var id := int(m["msg"])
			if messages.has(id):
				messages[id]["regen"] = false
				messages[id]["cut"] = false  # nothing to replay
				_update_buttons(id)
		"turn_done":
			_status("%s | %s" % [m["state"]["location"], m["state"]["clock"]])
			busy = false
			input.grab_focus()
			_turn_finished(m)
		"error":
			chat.add_note("Error: %s" % m["message"])
			busy = false
			_turn_finished(m)


func _on_pcm(pcm: PackedByteArray) -> void:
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
	var clip := AudioStreamWAV.new()
	clip.format = AudioStreamWAV.FORMAT_16_BITS
	clip.mix_rate = 24000
	clip.stereo = false
	clip.data = pcm
	m["clips"].append(clip)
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
	input.clear()
	_send_turn(text)


func _send_turn(text: String) -> void:
	busy = true
	_stop_playback(true)        # the player moved on: fade the narration out
	queue.clear()
	autoplay_on = true          # the new turn's messages play by themselves
	for id in voiced:           # the service stops voicing the old turn
		if not messages[id]["done"] and not messages[id]["regen"]:
			messages[id]["cut"] = true
	_update_all_buttons()
	current_turn += 1           # the service confirms it with turn_start
	chat.add_player(text)
	turn_rec = {"input": text}
	t_sent = Time.get_ticks_usec()
	_send({"type": "turn", "text": text})


# ---- autoplay: replay a playtest's inputs and log what the player would see -----
func _load_autoplay() -> void:
	var f := FileAccess.open(args["autoplay"], FileAccess.READ)
	while not f.eof_reached():
		var line := f.get_line()
		if line.strip_edges() == "":
			continue
		var r = JSON.parse_string(line)
		if r is Dictionary and r.has("input") and str(r["input"]) != "":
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
	var waited := 0.0
	while chat.is_busy() and waited < 60.0:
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
			if is_instance_valid(b) and b.label.visible_characters != -1:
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
