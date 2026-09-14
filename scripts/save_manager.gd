extends RefCounted
## Named slots, atomic replacement and a last-good backup. No scene nodes in saves.
var directory: String="user://saves"
var legacy_path: String="user://settlement.json"
var last_error: String=""
func read_data(path: String) -> Dictionary:
	var parser:=JSON.new()
	if parser.parse(FileAccess.get_file_as_string(path))!=OK: return {}
	return DataSchema.dictionary(parser.data)
func valid(path: String) -> bool:
	if not FileAccess.file_exists(path): return false
	var data: Dictionary=read_data(path)
	return data is Dictionary and int(DataSchema.number(data.get("version"))) in [1,2,3,4,5,6,DataSchema.VERSION] and data.get("settlers") is Array and data.get("buildings") is Array and data.get("stock") is Dictionary
func save(session,path: String,title: String) -> Error:
	last_error=""
	var error:=DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	if error!=OK: return error
	var temporary:=path+".tmp"
	error=session.save_to(temporary)
	if error!=OK: return error
	if not valid(temporary): return ERR_FILE_CORRUPT
	var data: Dictionary=read_data(temporary)
	data.save_meta={"name":title.strip_edges().left(64),"saved_at":Time.get_datetime_string_from_system(),"day":session.snapshot.day_index()+1,"hour":session.snapshot.hour_of_day(),"settlers":session.snapshot.settlers.size()}
	var file:=FileAccess.open(temporary,FileAccess.WRITE)
	if file==null: return FileAccess.get_open_error()
	file.store_string(JSON.stringify(data))
	file.flush()
	error=file.get_error()
	file.close()
	if error!=OK or not valid(temporary): return ERR_FILE_CORRUPT
	if valid(path):
		error=DirAccess.copy_absolute(path,path+".bak")
		if error!=OK: return error
	return DirAccess.rename_absolute(temporary,path)
func load_slot(session,path: String) -> bool:
	last_error=""
	if not valid(path):
		last_error="Save is missing or damaged. Your current settlement has not changed."
		return false
	if not session.load_from(path):
		last_error="This save could not be loaded. Your current settlement has not changed."
		return false
	return true
func new_path() -> String:
	return directory.path_join("settlement-%d-%d.json"%[int(Time.get_unix_time_from_system()),Time.get_ticks_usec()])
func slots() -> Array[Dictionary]:
	var result: Array[Dictionary]=[]
	var paths: Array[String]=[]
	for file in (DirAccess.get_files_at(directory) if DirAccess.dir_exists_absolute(directory) else PackedStringArray()):
		if file.ends_with(".json") or file.ends_with(".json.bak"): paths.append(directory.path_join(file))
	if FileAccess.file_exists(legacy_path): paths.append(legacy_path)
	if FileAccess.file_exists(legacy_path+".bak"): paths.append(legacy_path+".bak")
	for path in paths:
		var data:=read_data(path)
		var meta:=DataSchema.dictionary(data.get("save_meta"))
		var good:=valid(path)
		result.append({"path":path,"name":DataSchema.string_value(meta.get("name"),"Quicksave" if path.begins_with(legacy_path) else path.get_file().get_basename()),"date":DataSchema.string_value(meta.get("saved_at")),"day":int(DataSchema.number(data.get("elapsed"))/86400)+1,"settlers":DataSchema.array(data.get("settlers")).size(),"valid":good,"backup":path.ends_with(".bak"),"modified":FileAccess.get_modified_time(path)})
	result.sort_custom(func(a,b): return a.modified>b.modified)
	return result
