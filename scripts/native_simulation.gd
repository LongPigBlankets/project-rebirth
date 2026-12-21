extends RefCounted
## Editor imports register GDExtensions automatically. Script-only runs and
## newly built checkouts can load the same artifact before the next import.
const EXTENSION:="res://simulation_bin/rebirth.gdextension"
static var _checked:=false
static var _enabled:=false

static func enabled() -> bool:
	if _checked: return _enabled
	_checked=true
	if OS.get_environment("REBIRTH_SIM")=="gdscript": return false
	if not ClassDB.class_exists(&"RebirthNavigation") and FileAccess.file_exists(EXTENSION):
		GDExtensionManager.load_extension(EXTENSION)
	_enabled=ClassDB.class_exists(&"RebirthNavigation") and ClassDB.class_has_method(&"RebirthNavigation",&"trip") and ClassDB.class_has_method(&"RebirthNavigation",&"set_mountain_trails")
	var complete:=_enabled and ClassDB.class_exists(&"RebirthWorld") and ClassDB.class_has_method(&"RebirthWorld",&"advance_step") \
		and ClassDB.class_has_method(&"RebirthWorld",&"publish_work") and ClassDB.class_has_method(&"RebirthWorld",&"publish_routes") \
		and ClassDB.class_has_method(&"RebirthWorld",&"crew_changes") and ClassDB.class_has_method(&"RebirthWorld",&"advance_sites")
	if not complete and OS.get_environment("REBIRTH_SIM")=="rust":
		push_error("Missing or outdated Rust simulation extension. Run python3 tools/build_simulation.py")
	if not complete and OS.get_environment("REBIRTH_SIM")!="routing": _enabled=false
	return _enabled
