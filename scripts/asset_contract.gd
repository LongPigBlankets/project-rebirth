extends RefCounted
## Runtime mirror of tools/asset_contract.py. The catalogue keeps banks intact; consumers expand endpoints.
const Tokens=preload("res://scripts/style_tokens.gd")
const DIRECTIONS={"north":Vector2i.UP,"east":Vector2i.RIGHT,"south":Vector2i.DOWN,"west":Vector2i.LEFT}
static func ports(spec:Dictionary) -> Array:
	var result:Array=spec.get("ports",[]).duplicate(true)
	for area in spec.get("port_areas",[]):
		var shape:Dictionary=Tokens.section("port_areas").get(str(area.area),{})
		if shape.is_empty(): push_error("Unknown connector area "+str(area.area)); continue
		var columns:=int(shape.grid[0])
		for index in range(area.connections.size()):
			var connection:Dictionary=area.connections[index]
			var slot:=int(connection.get("slot",index))
			var row:=slot/columns; var column:=slot%columns
			var p:Dictionary=connection.duplicate(true)
			p.merge({"id":str(area.id)+"__"+str(connection.id),"connection_id":connection.id,"area_id":area.id,
				"area_type":area.area,"connection_mode":"routed","offset":area.offset,"direction":area.direction,
				"kind":area.kind,"row":row,"column":column,"height":shape.rows_m[row],
				"lateral_m":(column-(columns-1)/2.0)*float(shape.column_pitch_m)},true)
			result.append(p)
	return result
static func position(port:Dictionary,footprint:Array) -> Vector3:
	var direction:Vector2i=DIRECTIONS[str(port.direction)]
	var lateral:=float(port.get("lateral_m",0))
	# Odd metre plots sit centrally inside a whole number of 2 m tiles.
	var reach:=1.0-float(port.get("inset_m",0))
	return Vector3((float(port.offset[0])+.5)*2-float(footprint[0])+direction.x*reach-direction.y*lateral,
		float(port.height),(float(port.offset[1])+.5)*2-float(footprint[1])+direction.y*reach+direction.x*lateral)
static func rotate_position(point:Vector3,turns:int) -> Vector3:
	for i in range(posmod(turns,4)): point=Vector3(-point.z,point.y,point.x)
	return point
static func transform(anchor:Dictionary) -> Transform3D:
	var p:Array=anchor.get("position",[0,0,0]); var r:Array=anchor.get("rotation_deg",[0,0,0])
	# XYZ Euler, matching Blender's contract exporter and animation sampler.
	return Transform3D((Basis(Vector3.RIGHT,deg_to_rad(r[0]))*Basis(Vector3.UP,deg_to_rad(r[1]))*Basis(Vector3.BACK,deg_to_rad(r[2]))),Vector3(p[0],p[1],p[2]))
