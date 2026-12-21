extends SceneTree
## Compare two full benchmark_day.gd output files, with an optional pre-change run.
## godot --headless --script tests/compare_days.gd -- /tmp/1.log /tmp/5.log [/tmp/before.log] [--strict-minutes]

const STATE_FIELDS := ["digest", "elapsed", "people", "moving", "drinking", "sleeping", "producing"]
const ROUTE_FIELDS := ["paths", "searches", "cache_hits", "detour_hits"]

# Older logs may have only hourly checkpoints or different demand counts.
# Strict mode compares the work as well as the recorded outcome.
var strict := false

func _init() -> void:
	var files := OS.get_cmdline_user_args()
	if files.has("--strict-minutes"):
		strict = true
		files.remove_at(files.find("--strict-minutes"))
	if files.size() not in [2, 3]:
		printerr("Expected the 1x log, the 5x log and optionally the 1x control log.")
		quit(2)
		return
	var first := read_day(files[0], 1)
	var fast := read_day(files[1], 5)
	if first.is_empty() or fast.is_empty() or not compare(first, fast, STATE_FIELDS + ROUTE_FIELDS, "5x"):
		quit(1)
		return
	print("1x and 5x match at all 24 hours. Final SHA-256 ", first[-1].digest)
	if files.size() == 3:
		var control := read_day(files[2], 1)
		# Successful reuse may change how many route lookups are requested.
		if control.is_empty() or not compare(first, control, STATE_FIELDS + ROUTE_FIELDS if strict else STATE_FIELDS, "control"):
			quit(1)
			return
		print("Pre-change state also matches at all 24 hours.")
	if strict: print("All 1,440 minute counters match, excluding timings.")
	quit(0)

func read_day(path: String, speed: int) -> Array:
	var log := FileAccess.open(path, FileAccess.READ)
	if log == null:
		printerr("Could not open ", path)
		return []
	var hours := []
	var minutes := []
	var summary := {}
	while not log.eof_reached():
		var line := log.get_line()
		if line.begins_with("SCRIPT ERROR") or (line.begins_with("ERROR:") and not line.contains("ret != noErr")):
			printerr(path, " ", line)
			return []
		if strict and line.begins_with("MINUTE "):
			var row: Variant = JSON.parse_string(line.substr(7))
			var minute := hours.size() * 60 + minutes.size() + 1
			if not row is Dictionary or row.get("elapsed") != 43200 + minute * 60 or not row.get("water") is Dictionary or not summary.is_empty():
				printerr("Invalid minute ", minute, " in ", path)
				return []
			for key in row.keys():
				if key.ends_with("_ms"): row.erase(key)
			for key in row.water.keys():
				if key.ends_with("_us"): row.water.erase(key)
			minutes.append(row)
			continue
		if not line.begins_with("HOUR ") and not line.begins_with("DAY "): continue
		var data: Variant = JSON.parse_string(line.substr(line.find(" ") + 1))
		if not data is Dictionary or data.get("speed") != speed or not summary.is_empty():
			printerr("Invalid or out-of-order result in ", path)
			return []
		if line.begins_with("DAY "):
			summary = data
			continue
		var hour := hours.size() + 1
		var digest: String = data.get("digest", "")
		if data.get("hour") != hour or data.get("elapsed") != 43200 + hour * 3600 or data.get("people") != 1000 or digest.length() != 64 or not digest.is_valid_hex_number(false):
			printerr("Invalid checkpoint ", hour, " in ", path)
			return []
		if strict:
			if minutes.size() != 60:
				printerr("Incomplete minute log for hour ", hour, " in ", path)
				return []
			data.minutes = minutes
			minutes = []
		hours.append(data)
	if not minutes.is_empty() or hours.size() != 24 or summary.get("hours") != 24 or summary.get("valid") != true or summary.get("pending") != 0 or summary.get("publishes") != 1440:
		printerr("Incomplete day, invalid clock or publication count in ", path)
		return []
	return hours

func compare(first: Array, other: Array, fields: Array, label: String) -> bool:
	for i in first.size():
		if strict:
			for n in 60:
				if first[i].minutes[n] != other[i].minutes[n]:
					printerr("Counter mismatch against ", label, " at minute ", i * 60 + n + 1)
					return false
		for field in fields:
			if not first[i].has(field) or first[i][field] != other[i].get(field):
				printerr("Mismatch against ", label, " at hour ", i + 1, " in ", field)
				return false
	return true
