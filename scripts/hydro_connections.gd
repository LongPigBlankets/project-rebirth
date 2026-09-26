extends RefCounted
## One committed record drives save data, external mating points and pipe assembly.
static var _contract:Dictionary={}
static func contract() -> Dictionary:
	if _contract.is_empty(): _contract=JSON.parse_string(FileAccess.get_file_as_string("res://data/catalog/hydro_connections.json"))
	return _contract
static func profile(kind:String) -> Dictionary: return contract().profiles.get(kind,{})
static func numeric(v:Variant) -> bool: return (v is float or v is int) and is_finite(float(v))
static func error(kind:String,record:Dictionary) -> String:
	var p:=profile(kind)
	if p.is_empty(): return "This building has no adjustable pressure-water connections."
	if record.get("version")!=1: return "Unsupported hydraulic record version."
	for key in ["input","output","bed_local_y","revision"]:
		if not numeric(record.get(key)): return "Invalid hydraulic value: "+key
	if record.revision<1 or record.revision>2147483646 or record.revision!=floor(record.revision): return "Invalid hydraulic revision."
	if record.bed_local_y < -10 or record.bed_local_y > 0: return "River-bed datum must be within 10m below the foundation."
	var limits:Array=contract().grade_ranges_m[str(int(p.grade))]
	for key in ["input","output"]:
		var value:float=record[key]
		if value<limits[0] or value>limits[1]: return "Height is outside this grade's range."
		if not is_equal_approx(value/.5,round(value/.5)): return "Heights must use 0.5m increments."
	if record.output>=record.input: return "Outlet must be strictly lower than inlet."
	return ""
static func commit(b,input_m:float,output_m:float,bed_local_y:float,expected_revision:int=-1) -> String:
	var raw:Variant=b.hydro_connections.get("revision",0)
	var revision:int=int(raw) if numeric(raw) and raw>=0 and raw<2147483646 else 0
	if expected_revision>=0 and expected_revision!=revision: return "Connection settings changed; reopen the editor."
	if not b.hydro_connections.is_empty() and error(b.kind,b.hydro_connections).is_empty() and not is_equal_approx(float(b.hydro_connections.bed_local_y),bed_local_y): return "Changing heights cannot move the shared bed datum."
	var record:Dictionary={"version":1,"input":input_m,"output":output_m,"bed_local_y":bed_local_y,"revision":revision+1}
	var problem:=error(b.kind,record)
	if not problem.is_empty(): return problem
	b.hydro_connections=record; b.hydro_connection_error=""
	return ""
static func local_endpoint(kind:String,record:Dictionary,id:String) -> Vector3:
	var p:Dictionary=profile(kind); var port:Dictionary=p.ports[id]
	var dock:Array=port.dock_m; var direction:Array=port.direction
	return Vector3(dock[0]+direction[0]*p.external_route_length_m,record.bed_local_y+record[port.field],dock[2]+direction[2]*p.external_route_length_m)
static func endpoint(b,source:Dictionary) -> Dictionary:
	if b.hydro_connections.is_empty() or not error(b.kind,b.hydro_connections).is_empty(): return source
	var p:=profile(b.kind)
	if not p.ports.has(source.id): return source
	var result:=source.duplicate(true)
	var local:=local_endpoint(b.kind,b.hydro_connections,source.id)
	result.position=b.world_position()+preload("res://scripts/asset_contract.gd").rotate_position(local,b.quarter_turns)
	var direction:Array=p.ports[source.id].direction
	var rotated:=preload("res://scripts/asset_contract.gd").rotate_position(Vector3(direction[0],direction[1],direction[2]),b.quarter_turns)
	result.direction=Vector2i(roundi(rotated.x),roundi(rotated.z))
	result.height=local.y; result.connection_mode="routed"
	result.hydraulic_revision=b.hydro_connections.revision
	return result
