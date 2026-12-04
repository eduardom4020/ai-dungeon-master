class_name LinkText
extends RefCounted
## Text with glossary links ([{start, end, entry}]) as BBCode for a RichTextLabel.


static func markup(text: String, links: Array) -> String:
	var out := ""
	var at := 0
	var sorted := links.duplicate()
	sorted.sort_custom(func(a, b): return int(a["start"]) < int(b["start"]))
	for lk in sorted:
		var s := int(lk["start"])
		var e := int(lk["end"])
		if s < at or e > text.length() or e <= s:
			continue
		out += esc(text.substr(at, s - at))
		out += "[url=%s][u]%s[/u][/url]" % [str(lk["entry"]), esc(text.substr(s, e - s))]
		at = e
	return out + esc(text.substr(at))


static func esc(t: String) -> String:
	return t.replace("[", "[lb]")


static func rich(fit := true) -> RichTextLabel:
	var r := RichTextLabel.new()
	r.bbcode_enabled = true
	r.fit_content = fit
	r.scroll_active = not fit
	r.meta_underlined = false
	r.selection_enabled = false
	r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return r
