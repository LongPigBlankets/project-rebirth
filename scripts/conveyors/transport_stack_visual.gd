extends RefCounted
## Shared visual rack contract. Gameplay placement must adopt the same occupancy rules.
const Belts=preload("res://scripts/conveyors/flat_conveyor_visual.gd")
static func contract()->Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://data/catalog/transport_stack_visuals.json"))
static func valid(routes:Array)->bool:
	var spec:=contract();var used:Array=[]
	if routes.is_empty() or routes.size()>int(spec.maximum_routes):return false
	for route in routes:
		if not route is Dictionary:return false
		var tier=route.get("tier",-1);var grade=route.get("grade",-1)
		if not (tier is int or tier is float) or not (grade is int or grade is float):return false
		if not is_finite(float(tier)) or not is_finite(float(grade)):return false
		if tier!=int(tier) or tier<0 or tier>=spec.levels_m.size() or int(tier) in used:return false
		if grade!=int(grade) or grade<1 or grade>4:return false
		var family=route.get("family","");var variant=route.get("variant","")
		if not spec.variants.has(family) or variant not in spec.variants[family]:return false
		used.append(int(tier))
	return true
static func level(tier:int)->float:
	return float(contract().levels_m[tier]) if tier>=0 and tier<4 else NAN
static func load_candidate(path:String,lod:String="near")->Node3D:
	return Belts.load_candidate(path,lod)
static func set_tier_travel(root:Node3D,tier:int,travel_m:float)->bool:
	if tier<0 or tier>3 or not is_finite(travel_m) or travel_m<0:return false
	var changed:=false
	for mesh in root.find_children("Tier%d_*"%tier,"MeshInstance3D",true,false):
		for i in mesh.mesh.get_surface_count():
			var material=mesh.get_surface_override_material(i)
			if material is ShaderMaterial and material.shader==Belts.SHADER:
				material.set_shader_parameter("travel_m",travel_m);changed=true
	return changed
