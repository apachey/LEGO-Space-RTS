extends Node2D

var scenes: Array
var scene_index := 0
var shown_tick := 0.0
var font: Font
var evidence: String

func _ready() -> void:
	get_window().unfocusable = true
	OS.low_processor_usage_mode = false
	font = ThemeDB.fallback_font
	if OS.get_cmdline_user_args().is_empty():
		get_tree().quit(1)
		return
	evidence = OS.get_cmdline_user_args()[0]
	if not FileAccess.file_exists(evidence + "/visual-scenes.json"):
		printerr("Trace evidence file missing: ", evidence)
		get_tree().quit(1)
		return
	scenes = JSON.parse_string(FileAccess.get_file_as_string(evidence + "/visual-scenes.json"))
	await get_tree().process_frame
	# Six equivalent sequences; the HTML exposes additional scenes and scrubbing.
	for si in range(6):
		scene_index = si
		var folder := evidence + "/GodotFrames/scene-%02d" % si
		DirAccess.make_dir_recursive_absolute(folder)
		for fi in range(120):
			var filename := folder + "/%04d.png" % fi
			if FileAccess.file_exists(filename): continue
			shown_tick = lerpf(float(scenes[si].begin), float(scenes[si].end), fi / 119.0)
			queue_redraw()
			await get_tree().process_frame
			# Force a real renderer frame even when macOS occludes this no-focus
			# disposable window. No game viewport/input is involved.
			RenderingServer.force_draw(false)
			var result := get_viewport().get_texture().get_image().save_png(filename)
			if result != OK:
				printerr("CAPTURE FAIL ", result)
				get_tree().quit(1)
				return
		print("CAPTURED scene ", si, " ticks ", scenes[si].begin, "..", scenes[si].end)
	print("T075_ISOLATED_TRACE_RENDER_PASS Godot ", Engine.get_version_info().string)
	# Only this disposable capture process exits; no production shutdown changes.
	get_tree().quit(0)

func label(p: Vector2, text: String, size: int = 16, color: Color = Color.WHITE) -> void:
	draw_string(font, p, text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, color)

func tint(u: Dictionary) -> Color:
	if int(u.id) == 14: return Color("f282dc")
	return Color("ffc46a") if float(u.r) > 30000 else Color("70c8ff")

func point(x: float, y: float, roi: Array, origin: Vector2, scale_value: float) -> Vector2:
	return origin + Vector2(x - float(roi[0]), y - float(roi[1])) * scale_value

func _draw() -> void:
	if scenes.is_empty(): return
	var scene_data: Dictionary = scenes[scene_index]
	label(Vector2(22, 32), "T075 / " + str(scene_data.title), 22)
	label(Vector2(22, 60), "Actual SimCore traces / 20 Hz / tick %d / %.1f s" % [shown_tick, shown_tick / 20.0])
	label(Vector2(22, 88), "Canonical collision discs. No LEGO animation. Experimental evidence; no director acceptance.", 15, Color("bccbdb"))
	var titles := ["CURRENT BASELINE", "EXPERIMENT A", "EXPERIMENT B"]
	var roi: Array = scene_data.roi
	var scale_value := 360.0 / maxf(float(roi[2]), float(roi[3]))
	for mi in range(3):
		var d: Dictionary = scene_data.modes[mi]
		var origin := Vector2(26 + mi * 410, 152) + Vector2(360 - float(roi[2]) * scale_value, 360 - float(roi[3]) * scale_value) / 2
		label(Vector2(26 + mi * 410, 126), titles[mi], 19)
		var rect := Rect2(Vector2(22 + mi * 410, 143), Vector2(390, 392))
		draw_rect(rect, Color("142031"))
		for run in d.terrain:
			var r := Rect2(point(float(run[0]) / 2, float(run[1]) / 2, roi, origin, scale_value), Vector2(float(run[2]) / 2 * scale_value, scale_value / 2))
			if r.intersects(rect): draw_rect(r.intersection(rect), Color("34404d"))
		for b in d.map.buildings:
			var r := Rect2(point(b.x, b.y, roi, origin, scale_value), Vector2(b.width, b.height) * scale_value)
			if r.intersects(rect): draw_rect(r.intersection(rect), Color("49634b"))
		for r in d.map.resources:
			var pos := point(r.x / 65536.0, r.y / 65536.0, roi, origin, scale_value)
			if rect.has_point(pos): draw_circle(pos, maxf(3, scale_value * 0.4), Color("e3cc74"))
		var frames: Array = d.frames
		var index := 0
		while index + 1 < frames.size() and float(frames[index + 1].tick) <= shown_tick: index += 1
		var paths := {}
		for j in range(index + 1):
			for u in frames[j].units:
				if not paths.has(u.id): paths[u.id] = PackedVector2Array()
				var p := point(u.x / 65536.0, u.y / 65536.0, roi, origin, scale_value)
				if rect.has_point(p): paths[u.id].append(p)
		for id in paths:
			if paths[id].size() > 1: draw_polyline(paths[id], Color(0.4, 0.7, 0.9, 0.4), 1.0)
		var goals := {}
		for u in frames[index].units:
			var pos := point(u.x / 65536.0, u.y / 65536.0, roi, origin, scale_value)
			if u.gx != null:
				var g := point(u.gx / 65536.0, u.gy / 65536.0, roi, origin, scale_value)
				if not goals.has(g) and rect.has_point(g):
					goals[g] = true
					label(g + Vector2(-8, 6), "*", 30, Color("fff3ad"))
			if not rect.has_point(pos): continue
			draw_circle(pos, maxf(0.8, u.r / 65536.0 * scale_value), tint(u))
			draw_arc(pos, maxf(0.8, u.r / 65536.0 * scale_value), 0, TAU, 24, Color.WHITE if u.HasTarget else Color("537057"), 1)
			if scale_value > 12: label(pos + Vector2(-4, 4), str(int(u.id)), 11, Color("102030"))
		var metrics: Dictionary = d.metrics
		var travel := 0.0
		var reversals := 0
		var delivery := 0
		var unfinished := 0
		for u in metrics.units:
			travel += float(u.Travel)
			reversals += int(u.Reversals)
			delivery += int(u.Delivered)
			unfinished += int(u.Unfinished)
		label(Vector2(26 + mi * 410, 570), "Final run: travel %.2f / reversals %d" % [travel, reversals], 15)
		label(Vector2(26 + mi * 410, 597), "Unfinished %d / delivered %d" % [unfinished, delivery], 15)
		label(Vector2(26 + mi * 410, 624), "Replay + snapshot match / p95 %.3f ms" % metrics.p95Ms, 15)
	label(Vector2(22, 671), "Blue: Crew / orange: larger radii / magenta: Large 14 / green: receiver / yellow: resource + requested point", 15)
	label(Vector2(22, 698), "Same ticks and view in all panels. Use comparison.html for 1x playback, exact tick scrubbing and physical goals.", 15)
