class_name DebugLog
extends RefCounted
## Local structured diagnostics. No simulation state or random-number use.
## Inspired by Price of Everything's session_log.gd; flushed as events arrive.

const MAX_BYTES: int = 2 * 1024 * 1024
const MAX_RECENT: int = 150
static var file: FileAccess
static var path: String = ""
static var recent: Array[String] = []
static var sequence: int = 0
static var revision: int = 0
static var mutex := Mutex.new()
static var sink: EngineSink

class EngineSink extends Logger:
	var pending: Array[Dictionary] = []
	var pending_mutex := Mutex.new()
	func _log_error(function: String, source: String, line: int, code: String, rationale: String, _notify: bool, error_type: int, _backtraces: Array) -> void:
		pending_mutex.lock()
		if pending.size() < 100:
			pending.append({"function": function, "source": source, "line": line, "code": code, "rationale": rationale, "type": error_type})
		pending_mutex.unlock()

static func flush_engine_errors() -> void:
	if sink == null: return
	sink.pending_mutex.lock()
	var entries := sink.pending.duplicate()
	sink.pending.clear()
	sink.pending_mutex.unlock()
	for entry in entries: write("ERROR", "engine_error", entry)

static func start(directory: String = "user://logs") -> Error:
	close()
	var error := DirAccess.make_dir_recursive_absolute(directory)
	if error != OK: return error
	path = directory.path_join("session_%s_%d.jsonl" % [Time.get_datetime_string_from_system().replace(":", "-"), OS.get_process_id()])
	file = FileAccess.open(path, FileAccess.WRITE)
	if file == null: return FileAccess.get_open_error()
	recent.clear()
	sequence = 0
	revision += 1
	sink = EngineSink.new()
	OS.add_logger(sink)
	write("INFO", "session_started", {"godot": Engine.get_version_info().string, "log": path})
	return OK

static func write(level: String, event: String, details: Dictionary = {}, sim_time: float = -1) -> void:
	mutex.lock()
	if file == null:
		mutex.unlock()
		return
	sequence += 1
	var entry: Dictionary = {"sequence": sequence, "time": Time.get_datetime_string_from_system(), "sim_seconds": snappedf(sim_time, 0.001), "level": level, "event": event, "details": details}
	var line := JSON.stringify(entry)
	# Rotate within this session: active + two bounded backup files.
	if file.get_position() + line.length() >= MAX_BYTES:
		file.close()
		if FileAccess.file_exists(path + ".1"):
			DirAccess.rename_absolute(path + ".1", path + ".2")
		DirAccess.rename_absolute(path, path + ".1")
		file = FileAccess.open(path, FileAccess.WRITE)
	if file != null:
		file.store_line(line)
		file.flush()
	recent.append("%s  %s  %s  %s" % [level, "%.1fs" % sim_time if sim_time >= 0 else "system", event, JSON.stringify(details)])
	if recent.size() > MAX_RECENT: recent.pop_front()
	revision += 1
	mutex.unlock()

static func tail() -> String:
	mutex.lock()
	var text := "\n".join(recent)
	mutex.unlock()
	return text

static func close() -> void:
	flush_engine_errors()
	if sink != null:
		OS.remove_logger(sink)
		sink = null
	if file != null:
		write("INFO", "session_closed")
		file.close()
		file = null
