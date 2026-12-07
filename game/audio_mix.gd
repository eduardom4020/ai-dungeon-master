class_name AudioMix
extends Node
## The live mix (phase 9; plan section 4). The service decides what plays
## (poc/sound_mix.py); this plays it:
##   {"type": "mix", "music"?, "ambience"?, "sting"?, "mood"?}   ("" = silence)
##   a sentence's "sfx": [paths], played when its bubble starts revealing
## Music and ambience crossfade between two players each; a stinger ducks the
## music; a whispered line dips it, a shouted one swells it a little; in a task
## situation, while the player types, the music goes to a held, muffled "focus".
## Buses: Music, Ambience, Effects (the player's volume sliders drive them).

const MUSIC_FADE := 2.5
const AMB_FADE := 3.0
const DUCK_DB := -8.0       # under a stinger
const WHISPER_DB := -7.0    # under a whispered line
const SHOUT_DB := 2.5       # a shouted line's swell
const FOCUS_DB := -4.0      # the focus state

var music_a: AudioStreamPlayer
var music_b: AudioStreamPlayer
var amb_a: AudioStreamPlayer
var amb_b: AudioStreamPlayer
var sting: AudioStreamPlayer
var sfx_pool: Array[AudioStreamPlayer] = []
var music_path := ""
var ambience_path := ""
var mood := ""
var focus := false
var reduced := false                # "Reduced audio": no sudden sounds, steady soft music and beds
var _comp: AudioEffectCompressor    # on the master output, while reduced
var log: Array = []                 # for tests: what was asked and when
var _streams := {}                  # path -> AudioStream
var _music_gain := 0.0              # ducks and swells, on top of the bus volume (dB)
var _duck_tween: Tween
var _fade := {}                     # player -> Tween
var _lowpass: AudioEffectLowPassFilter


func _ready() -> void:
	for bus in ["Music", "Ambience", "Effects"]:
		if AudioServer.get_bus_index(bus) == -1:
			AudioServer.add_bus()
			var i := AudioServer.bus_count - 1
			AudioServer.set_bus_name(i, bus)
			AudioServer.set_bus_send(i, "Master")
	var mi := AudioServer.get_bus_index("Music")
	_lowpass = AudioEffectLowPassFilter.new()
	_lowpass.cutoff_hz = 900.0
	AudioServer.add_bus_effect(mi, _lowpass)
	AudioServer.set_bus_effect_enabled(mi, AudioServer.get_bus_effect_count(mi) - 1, false)
	_comp = AudioEffectCompressor.new()
	_comp.threshold = -18.0
	_comp.ratio = 6.0
	_comp.attack_us = 2000.0
	AudioServer.add_bus_effect(0, _comp)
	AudioServer.set_bus_effect_enabled(0, AudioServer.get_bus_effect_count(0) - 1, false)
	music_a = _player("Music")
	music_b = _player("Music")
	amb_a = _player("Ambience")
	amb_b = _player("Ambience")
	sting = _player("Effects")
	for i in 3:
		sfx_pool.append(_player("Effects"))


func _player(bus: String) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.bus = bus
	p.volume_db = -80.0
	add_child(p)
	return p


func _stream(path: String, loop: bool) -> AudioStream:
	if path == "":
		return null
	if not _streams.has(path):
		var s: AudioStream = null
		match path.get_extension().to_lower():
			"ogg":
				s = AudioStreamOggVorbis.load_from_file(path)
			"wav":
				s = AudioStreamWAV.load_from_file(path)
		if s == null:
			push_warning("can't load sound: " + path)
			return null
		_streams[path] = s
	var st: AudioStream = _streams[path]
	if st is AudioStreamOggVorbis:
		(st as AudioStreamOggVorbis).loop = loop
	return st


# ---- what the service says ------------------------------------------------------------
func apply(m: Dictionary) -> void:
	log.append({"t": Time.get_ticks_msec(), "msg": m.duplicate()})
	if m.has("music"):
		set_music(str(m["music"]))
	if m.has("ambience"):
		set_ambience(str(m["ambience"]))
	if m.has("mood"):
		mood = str(m["mood"])
	if str(m.get("sting", "")) != "" and not reduced:
		play_sting(str(m["sting"]))


## Reduced audio (an accessibility setting): no stingers, sounds, swells or dips,
## slower crossfades, music and beds 3 dB softer, a compressor on the output.
func set_reduced(on: bool) -> void:
	reduced = on
	AudioServer.set_bus_effect_enabled(0, AudioServer.get_bus_effect_count(0) - 1, on)
	if on:
		set_focus(false)
		for p in [sting] + sfx_pool:
			p.stop()
	for p in [music_a, amb_a]:
		if p.playing:
			p.volume_db = _rest_db()


func _rest_db() -> float:
	return -3.0 if reduced else 0.0


func set_music(path: String) -> void:
	if path == music_path:
		return
	music_path = path
	_crossfade(music_a, music_b, path, MUSIC_FADE * (2.0 if reduced else 1.0), true)
	var t := music_a
	music_a = music_b
	music_b = t


func set_ambience(path: String) -> void:
	if path == ambience_path:
		return
	ambience_path = path
	_crossfade(amb_a, amb_b, path, AMB_FADE * (2.0 if reduced else 1.0), false)
	var t := amb_a
	amb_a = amb_b
	amb_b = t


## The playing one (old) fades out; the other (new) starts the new piece and fades in.
func _crossfade(old: AudioStreamPlayer, new: AudioStreamPlayer, path: String, secs: float, music: bool) -> void:
	_fade_to(old, -80.0, secs, true)
	var st := _stream(path, true)
	if st == null:
		return
	new.stream = st
	new.volume_db = -60.0
	new.play()
	_fade_to(new, (_music_gain if music else 0.0) + _rest_db(), secs, false)


func _fade_to(p: AudioStreamPlayer, db: float, secs: float, stop_after: bool) -> void:
	if _fade.has(p) and _fade[p].is_valid():
		_fade[p].kill()
	if not p.playing:
		return
	var tw := create_tween()
	tw.tween_property(p, "volume_db", db, secs)
	if stop_after:
		tw.tween_callback(p.stop)
	_fade[p] = tw


func play_sting(path: String) -> void:
	var st := _stream(path, false)
	if st == null:
		return
	sting.stream = st
	sting.volume_db = 0.0
	sting.play()
	_duck(DUCK_DB, 0.15, maxf(1.0, st.get_length()) + 0.3, 1.2)


func play_sfx(paths: Array) -> void:
	if reduced:
		return
	for path in paths:
		var st := _stream(str(path), false)
		if st == null:
			continue
		var p: AudioStreamPlayer = sfx_pool[0]
		for q in sfx_pool:  # a free player, else the oldest
			if not q.playing:
				p = q
				break
		p.stream = st
		p.volume_db = 0.0
		p.play()
		log.append({"t": Time.get_ticks_msec(), "sfx": str(path)})


## A bubble starts revealing: its sounds play now, and its delivery colours the music.
func on_bubble(b: Node) -> void:
	if reduced:
		return
	if b.has_meta("sfx"):
		play_sfx(b.get_meta("sfx"))
	match str(b.get_meta("delivery", "")):
		"whisper":
			_duck(WHISPER_DB, 0.4, 3.5, 1.5)
		"shout":
			_duck(SHOUT_DB, 0.1, 0.8, 1.0)


## In a task situation, while the player types: a held, muffled, quieter music.
func set_focus(on: bool) -> void:
	if on == focus or (on and reduced):
		return
	focus = on
	var mi := AudioServer.get_bus_index("Music")
	AudioServer.set_bus_effect_enabled(mi, AudioServer.get_bus_effect_count(mi) - 1, on)
	_duck(FOCUS_DB if on else 0.0, 0.8, -1.0, 0.0, true)
	log.append({"t": Time.get_ticks_msec(), "focus": on})


## Music gain: `db` above the resting level (0, or the focus level) over
## `attack`, held `hold` seconds, then back over `release`. hold < 0: stay.
## absolute: `db` is the new resting level itself (the focus state).
func _duck(db: float, attack: float, hold: float, release: float, absolute := false) -> void:
	if _duck_tween and _duck_tween.is_valid():
		_duck_tween.kill()
	var base := FOCUS_DB if focus else 0.0
	var target := db if absolute else base + db
	_duck_tween = create_tween()
	_duck_tween.tween_method(_set_gain, _music_gain, target, attack)
	if hold >= 0.0:
		_duck_tween.tween_interval(hold)
		_duck_tween.tween_method(_set_gain, target, base, release)


## After a crossfade music_a holds the current piece: it follows the gain (a
## piece still fading in or out keeps its fade).
func _set_gain(db: float) -> void:
	_music_gain = db
	var cur := music_a
	if cur.playing and not (_fade.has(cur) and _fade[cur].is_valid() and _fade[cur].is_running()):
		cur.volume_db = db + _rest_db()


func music_gain() -> float:
	return _music_gain


func stop_all() -> void:
	for p in [music_a, music_b, amb_a, amb_b, sting] + sfx_pool:
		p.stop()
	music_path = ""
	ambience_path = ""
