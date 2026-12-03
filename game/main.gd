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
## Run:  Godot --path game -- --config=<launcher.json> [--world=<id>]
##       [--autoplay=<playtest.jsonl> --turns=N --log=<out.jsonl> [--audible] [--voice-test]]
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
var scroll: ScrollContainer
var list: VBoxContainer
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
	var box := VBoxContainer.new()
	box.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 16)
	add_child(box)
	status = Label.new()
	box.add_child(status)
	scroll = ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box.add_child(scroll)
	list = VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 10)
	scroll.add_child(list)
	input = LineEdit.new()
	input.placeholder_text = "What do you do?"
	input.text_submitted.connect(_on_submit)
	box.add_child(input)
	player = AudioStreamPlayer.new()
	player.finished.connect(_on_clip_finished)
	add_child(player)
	http = HTTPRequest.new()
	http.timeout = 2.0
	http.request_completed.connect(_on_health)
	add_child(http)


func _status(text: String) -> void:
	status.text = text
	print(text)


# ---- the message list -----------------------------------------------------------
func _add_row(bbcode: String) -> RichTextLabel:
	var label := RichTextLabel.new()
	label.bbcode_enabled = true
	label.fit_content = true
	label.scroll_active = false
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	label.add_theme_font_size_override("normal_font_size", 18)
	label.add_theme_font_size_override("bold_font_size", 18)
	label.text = bbcode
	list.add_child(label)
	_scroll_down()
	return label


func _scroll_down() -> void:
	await get_tree().process_frame
	scroll.scroll_vertical = int(scroll.get_v_scroll_bar().max_value)


func _new_message(id: int, speaker: String) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	var play := Button.new()
	play.text = "Play"
	play.custom_minimum_size = Vector2(72, 0)
	play.pressed.connect(_on_play_pressed.bind(id))
	var replay := Button.new()
	replay.text = "Replay"
	replay.custom_minimum_size = Vector2(72, 0)
	replay.pressed.connect(_on_replay_pressed.bind(id))
	var buttons := VBoxContainer.new()
	buttons.add_child(play)
	buttons.add_child(replay)
	row.add_child(buttons)
	var label := RichTextLabel.new()
	label.bbcode_enabled = true
	label.fit_content = true
	label.scroll_active = false
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	label.add_theme_font_size_override("normal_font_size", 18)
	label.add_theme_font_size_override("bold_font_size", 18)
	label.text = "" if speaker == "DM" else "[b]%s:[/b] " % speaker
	row.add_child(label)
	list.add_child(row)
	messages[id] = {"row": row, "label": label, "play": play, "replay": replay, "buttons": buttons,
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
	_scroll_down()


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
				_send({"type": "start", "world": args["world"]})
			else:
				_send({"type": "worlds"})
		"worlds":
			var ids: Array = m["worlds"].map(func(w): return w["id"])
			_status("Worlds: %s (start one with --world=<id>)" % ", ".join(ids))
		"opened":
			_status("%s | %s" % [m["state"]["location"], m["state"]["clock"]])
		"turn_start":
			current_turn = int(m["turn"])
		"note":
			_mark("first_text")
			_add_row("[i][color=#c9a227](DM, out of character) %s[/color][/i]" % m["text"])
		"sentence":
			_mark("first_text")
			_mark("first_dm_sentence" if m["speaker"] == "DM" else "first_npc_sentence")
			var id := int(m["msg"])
			if not messages.has(id):
				_new_message(id, m["speaker"])
			messages[id]["label"].append_text("%s " % m["text"])
			_scroll_down()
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
			_add_row("[color=red]%s[/color]" % m["message"])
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
	_add_row("[color=#7fb2ff]> %s[/color]" % text)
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
	turn_rec["turn"] = auto_index
	turn_rec["server"] = m.get("timing", {})
	auto_log.store_line(JSON.stringify(turn_rec))
	auto_log.flush()
	if auto_index >= auto_inputs.size():
		_status("Autoplay done.")
		await get_tree().create_timer(1.0).timeout
		_shutdown()
		get_tree().quit()
		return
	var text: String = auto_inputs[auto_index]
	auto_index += 1
	_send_turn(text)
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
