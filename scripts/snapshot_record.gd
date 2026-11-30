class_name SnapshotRecord
extends RefCounted
## Detached record. Public properties are getter-only; nested containers are frozen.
var _source:Object
var _fields:Dictionary={}
static var _properties:Dictionary={}
static func properties(source:Object) -> Array:
	var script:Script=source.get_script()
	if not _properties.has(script):
		var names:=[]
		for p in script.get_script_property_list():
			if p.usage & PROPERTY_USAGE_SCRIPT_VARIABLE and p.name!="working_speed": names.append(p.name)
		_properties[script]=names
	return _properties[script]
static func copy_value(value:Variant) -> Variant:
	if value is Dictionary or value is Array: return value.duplicate(true)
	return value
static func clone(source:Object) -> Object:
	var result:Object=source.get_script().new()
	for name in properties(source): result.set(name,copy_value(source.get(name)))
	return result
static func frozen(value:Variant) -> Variant:
	if value is Dictionary:
		var result:Dictionary=value.duplicate()
		for key in result: result[key]=frozen(result[key])
		result.make_read_only()
		return result
	if value is Array:
		var result:Array=value.duplicate()
		for i in range(result.size()): result[i]=frozen(result[i])
		result.make_read_only()
		return result
	return value
func _init(source:Object=null) -> void:
	if source==null: return
	_source=source
	for name in properties(source): _fields[name]=frozen(source.get(name))
	if source is SettlerData: _fields.working_speed=source.working_speed
	_fields.make_read_only()
func _get(name:StringName) -> Variant: return _fields.get(name)
func _set(name:StringName,_value:Variant) -> bool: return _fields.has(name)
func walking_speed() -> float: return _source.walking_speed()
func can_carry(good:String) -> bool: return _source.can_carry(good)
func cargo_capacity() -> int: return _source.cargo_capacity()
func carry_capacity(good:String) -> int: return _source.carry_capacity(good)
func work_hours(now:float) -> float: return _source.work_hours(now)
func footprint() -> Vector2i: return _source.footprint()
func world_position() -> Vector3: return _source.world_position()
func entrance_tile() -> Vector2i: return _source.entrance_tile()
func entry_tiles() -> Array[Vector2i]: return _source.entry_tiles()
func work_tiles() -> Array[Vector2i]: return _source.work_tiles()
func worker_capacity() -> int: return _source.worker_capacity()
func progress(good:String) -> int: return _source.progress(good)
func iron_identified() -> bool: return _source.iron_identified()
func ore_remaining(index:int) -> int: return _source.ore_remaining(index)
func unlocked(topic:String) -> bool: return _source.unlocked(topic)
func goods() -> Array[String]:
	var result:Array[String]=_source.goods()
	result.make_read_only()
	return result
