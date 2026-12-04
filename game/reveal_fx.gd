class_name RevealFX
extends RichTextEffect
## How a theme's text arrives (phase 5), one effect per bubble:
## [reveal]...[/reveal] around the whole sentence; `progress` (characters
## shown, a float) is tweened by Bubble.reveal. Styles (a theme's
## "reveal": {"style": ...}):
##   fade        letters fade in (the default; reduced motion always uses it)
##   typewriter  letters typed in, the newest bright and flickering, a block
##               cursor blinking ahead (sci-fi, noir, post-apocalyptic)
##   subtitle    words fade in and rise a little, like film subtitles
##               (contemporary, fairy tale, elemental)
##   ink         letters drawn in: they darken from faint ink and weave into
##               place (medieval, victorian, romance...)
##   glitch      the newest letters scramble through symbols before they
##               settle (cyberpunk)
##   emerge      letters rise out of the dark, trembling, then still (horror)
##   plain       no effect: letters simply appear (effects off)

var bbcode := "reveal"
var progress := 0.0
var style := "fade"
var strength := 1.0       # 0.5 subtle, 1 full
var accent := Color.WHITE  # the cursor, and the glitch's colour
var dark := Color.BLACK    # where "emerge" starts from
var _ts: TextServer
const GLITCH := "#%&@$*!?<>/|=+~"


func _init() -> void:
	resource_local_to_scene = true
	_ts = TextServerManager.get_primary_interface()


func _glyph(fx: CharFXTransform, ch: int) -> int:
	return _ts.font_get_glyph_index(fx.font, 16, ch, 0)


func _process_custom_fx(fx: CharFXTransform) -> bool:
	var i := float(fx.relative_index)
	var d := progress - i  # how far this letter is behind the newest one
	if d <= 0.0:
		if style == "typewriter" and d > -1.0 and progress < 1e8:
			# the cursor: a blinking block where the next letter will be
			var g := 0
			for ch in [0x2588, 0x258C, 0x25AE, 0x5F]:  # a block if the font has one, else an underscore
				g = _glyph(fx, ch)
				if g != 0:
					break
			if g != 0:
				fx.glyph_index = g
				fx.color = Color(accent, 0.75 if fmod(fx.elapsed_time, 0.9) < 0.55 else 0.15)
				return true
		fx.color.a = 0.0
		return true
	var s := strength
	match style:
		"plain":
			pass
		"typewriter":
			if d < 2.0:
				var flick := 0.75 + 0.25 * sin(fx.elapsed_time * 70.0 + i * 3.0)
				fx.color = fx.color.lerp(Color(1, 1, 1, fx.color.a), 0.45 * s * (1.0 - d / 2.0))
				fx.color.a *= lerpf(1.0, flick, s)
		"subtitle":
			var a := clampf(d / 9.0, 0.0, 1.0)
			a = a * a * (3.0 - 2.0 * a)
			fx.color.a *= a
			fx.offset += Vector2(0, (1.0 - a) * 7.0 * s)
		"ink":
			var a := clampf(d / 12.0, 0.0, 1.0)
			fx.color.a *= lerpf(0.15, 1.0, a)
			var w := (1.0 - a) * s
			fx.offset += Vector2(sin(i * 1.7 + fx.elapsed_time * 5.0) * 1.2, cos(i * 0.9 + fx.elapsed_time * 6.0) * 2.2) * w
		"glitch":
			if d < 4.0:
				var k := int(fx.elapsed_time * 24.0 + i * 7.0)
				if s > 0.0 and d < 3.0:
					var g := _glyph(fx, GLITCH.unicode_at(k % GLITCH.length()))
					if g != 0:
						fx.glyph_index = g
				fx.color = fx.color.lerp(accent, 0.7 * s * (1.0 - d / 4.0))
				fx.offset += Vector2((k % 3 - 1) * 1.5 * s, 0)
		"emerge":
			var a := clampf(d / 14.0, 0.0, 1.0)
			fx.color = Color(dark.lerp(fx.color, a), fx.color.a * lerpf(0.2, 1.0, a))
			var w := (1.0 - a) * s
			fx.offset += Vector2(sin(fx.elapsed_time * 40.0 + i) * 1.4, cos(fx.elapsed_time * 37.0 + i * 2.0) * 1.4) * w
		_:  # fade
			fx.color.a *= clampf(d / 5.0, 0.0, 1.0)
	return true
