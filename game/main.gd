extends Control
## Milestone 1 foundation: the bare client.
## Starts llama-server and the game service (plan, section 1: Godot owns the
## processes), connects over WebSocket with a random token, streams each
## turn sentence by sentence and plays the narrator's voice clip by clip.
##
## Run:  Godot --path game -- --config=<launcher.json> [--world=<id>]
##       [--autoplay=<playtest.jsonl> --turns=N --log=<out.jsonl> [--audible]]
## launcher.json (machine-specific, not in the repo):
##   {"llama_server": "<llama-server.exe>", "llama_args": [...],
##    "service": "<service.exe or python.exe>", "service_args": [...],
##    "env": {"ADM_MODELS_DIR": ..., "ADM_DATA_DIR": ..., "ADM_SAMPLES_DIR": ...},
##    "port": 47811}

const LLM_HEALTH := "http://127.0.0.1:8080/health"
const PID_FILE := "user://running_pids.json"  # to clean up after a crash

var cfg := {}
var args := {}
var pids: Array[int] = []
var token := ""
var ws := WebSocketPeer.new()
var connected := false
var pending_audio := {}           # the "audio" message whose PCM frame comes next
var clips: Array = []             # [turn, AudioStreamWAV] waiting to play
var current_turn := 0
var playing_turn := -1

var log_view: RichTextLabel
var status: Label
var input: LineEdit
var player: AudioStreamPlayer
var http: HTTPRequest

# autoplay (tests)
var auto_inputs: Array = []
var auto_index := 0
var auto_log: FileAccess
var turn_rec := {}
var t_sent := 0
var next_connect_ms := 0
var service_pid := 0


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		var kv: PackedStringArray = a.trim_prefix("--").split("=", true, 1)
		args[kv[0]] = kv[1] if kv.size() > 1 else "true"
	_build_ui()
	if not args.has("config"):
		_status("No --config=<launcher.json> given.")
		return
	cfg = JSON.parse_string(FileAccess.get_file_as_string(args["config"]))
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
	log_view = RichTextLabel.new()
	log_view.bbcode_enabled = true
	log_view.scroll_following = true
	log_view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	log_view.add_theme_font_size_override("normal_font_size", 18)
	box.add_child(log_view)
	input = LineEdit.new()
	input.placeholder_text = "What do you do?"
	input.editable = false
	input.text_submitted.connect(_on_submit)
	box.add_child(input)
	player = AudioStreamPlayer.new()
	player.finished.connect(_play_next_clip)
	add_child(player)
	http = HTTPRequest.new()
	http.timeout = 2.0
	http.request_completed.connect(_on_health)
	add_child(http)


func _status(text: String) -> void:
	status.text = text
	print(text)


# ---- processes ---------------------------------------------------------------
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
	_set_env()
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


# ---- the connection ------------------------------------------------------------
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
	var state := ws.get_ready_state()
	if state == WebSocketPeer.STATE_OPEN and not connected:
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
			log_view.append_text("[i][color=#c9a227](DM, out of character) %s[/color][/i]\n\n" % m["text"])
		"sentence":
			_mark("first_text")
			if m["speaker"] == "DM":
				_mark("first_dm_sentence")
				log_view.append_text("%s " % m["text"])
			else:
				_mark("first_npc_sentence")
				log_view.append_text("\n[b]%s:[/b] %s\n" % [m["speaker"], m["text"]])
		"audio":
			pending_audio = m
		"turn_done":
			log_view.append_text("\n\n")
			_status("%s | %s" % [m["state"]["location"], m["state"]["clock"]])
			input.editable = true
			input.grab_focus()
			_turn_finished(m)
		"error":
			log_view.append_text("[color=red]%s[/color]\n" % m["message"])
			input.editable = true
			_turn_finished(m)


func _on_pcm(pcm: PackedByteArray) -> void:
	if pending_audio.is_empty():
		return
	var turn := int(pending_audio["turn"])
	pending_audio = {}
	if turn != current_turn:
		return  # speech from a turn the player already moved on from
	_mark("first_audio_received")
	var clip := AudioStreamWAV.new()
	clip.format = AudioStreamWAV.FORMAT_16_BITS
	clip.mix_rate = 24000
	clip.stereo = false
	clip.data = pcm
	clips.append([turn, clip])
	if not player.playing:
		_play_next_clip()


func _play_next_clip() -> void:
	while not clips.is_empty():
		var item: Array = clips.pop_front()
		if int(item[0]) != current_turn:
			continue
		if int(item[0]) != playing_turn:
			playing_turn = int(item[0])
			_mark("first_audio_playing")
		player.stream = item[1]
		player.play()
		return


func _on_submit(text: String) -> void:
	text = text.strip_edges()
	if text == "" or not input.editable:
		return
	input.clear()
	_send_turn(text)


func _send_turn(text: String) -> void:
	input.editable = false
	player.stop()               # the player moved on: stop the old narration
	clips.clear()
	current_turn += 1           # the service will confirm with turn_start
	log_view.append_text("[color=#7fb2ff]> %s[/color]\n\n" % text)
	turn_rec = {"input": text}
	t_sent = Time.get_ticks_usec()
	_send({"type": "turn", "text": text})


# ---- autoplay: replay a playtest's inputs and log what the player would see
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
