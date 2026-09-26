extends SceneTree
const H=preload("res://scripts/hydro_connections.gd")
const V=preload("res://scripts/hydro_connection_visual.gd")
const B=preload("res://scripts/data/building_data.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
var failures:=0
var checks:=0
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1;push_error(label)
func _init() -> void: run.call_deferred()
func run() -> void:
	for kind in H.contract().profiles:
		var p:Dictionary=H.profile(kind);var max_height:float=H.contract().grade_ranges_m[str(int(p.grade))][1]
		var b:=B.new();b.kind=kind
		Definitions.BUILDING_TYPES[kind]={"id":kind,"footprint":[3,3],"ports":[{"id":"water_in","offset":[0,1],"direction":"west","kind":"in","transport_class":"hydro_water","height":1.05},{"id":"water_out","offset":[1,2],"direction":"south","kind":"out","transport_class":"hydro_water","height":1.05},{"id":"mechanical_out","offset":[2,1],"direction":"east","kind":"out","transport_class":"mechanical","height":1.05}]}
		Definitions.BUILDINGS[kind]={"name":kind}
		for i in range(2,int(max_height*2)+1):
			for o in range(2,int(max_height*2)+1):
				var before:=b.hydro_connections.duplicate(true)
				var err:=b.set_hydro_heights(i*.5,o*.5,-.99)
				check(err.is_empty()==(o<i),"strict height rule "+kind)
				if o>=i: check(b.hydro_connections==before,"failed edit is atomic")
		b.set_hydro_heights(max_height,1,-.99)
		check(not b.set_hydro_heights(2,1,-2).is_empty(),"height edit cannot move bed datum")
		var loaded=B.from_dict(JSON.parse_string(JSON.stringify(b.to_dict())))
		check(loaded.hydro_connections==b.hydro_connections,"instance save/load "+kind)
		check(loaded.hydro_connection_error.is_empty(),"valid saved record")
		check(not b.set_hydro_heights(2,1,-.99,0).is_empty(),"stale edit rejected")
		var visual:=V.create(kind,b.hydro_connections,true);root.add_child(visual)
		for turn in range(4):
			b.quarter_turns=turn;visual.rotation.y=-turn*PI/2;visual.position=b.world_position()
			for endpoint in Modules.ports(b):
				if endpoint.id=="mechanical_out": check(endpoint.height==1.05,"shaft height unchanged");continue
				var marker:Node3D=visual.get_node(endpoint.id+"/MatingPlane")
				check(marker.global_position.is_equal_approx(endpoint.position),"visual and logical mating positions agree")
				check(Vector3(endpoint.direction.x,0,endpoint.direction.y).is_equal_approx(marker.global_basis.x),"visual and logical port directions agree")
				check(endpoint.connection_mode=="routed","external adapter uses pipe route")
		await physics_frame;await physics_frame
		for id in p.ports:
			var marker:Node3D=visual.get_node(id+"/MatingPlane")
			var outward:Vector3=marker.global_basis.x
			for radius in [0.0,.3,.55]:
				var offset:Vector3=Vector3.UP*float(radius)
				var query:=PhysicsRayQueryParameters3D.create(marker.global_position+outward*.03+offset,marker.global_position-outward*.18+offset)
				check(visual.get_world_3d().direct_space_state.intersect_ray(query).is_empty(),"collision preserves open mouth bore")
		visual.free()
		var damaged:=b.to_dict();damaged.hydro_connections.input=1;damaged.hydro_connections.output=2
		var bad=B.from_dict(damaged);check(not bad.hydro_connection_error.is_empty(),"invalid persisted record reported")
		check(bad.to_dict().hydro_connections==damaged.hydro_connections,"invalid record retained for repair")
	var upgrade:=B.new();upgrade.kind="hydro_turbine";upgrade.set_hydro_heights(5,1,-.99)
	var original:=upgrade.hydro_connections.duplicate(true);upgrade.kind="kaplan_turbine"
	check(H.error(upgrade.kind,upgrade.hydro_connections).is_empty() and upgrade.hydro_connections==original,"turbine grade upgrade preserves heights")
	for invalid in [NAN,INF,-INF,0.5,10.5,2.25]:check(not upgrade.set_hydro_heights(invalid,1,-.99).is_empty(),"bad height rejected")
	var wheel:=B.new();wheel.kind="water_wheel";check(not wheel.set_hydro_heights(2,1,-.99).is_empty(),"passive wheel stays unchanged")
	var legacy:=B.from_dict({"kind":"water_wheel"});check(legacy.hydro_connections.is_empty(),"old saves stay unconfigured")
	check(V.meshes.size()<=64,"bounded shared mesh cache")
	for m in V.materials.values():
		check(m.albedo_texture!=null and m.roughness_texture!=null and m.normal_texture!=null,"shared finish textures loaded")
	for mesh in V.meshes.values():
		var arrays=mesh.surface_get_arrays(0);var positions:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX];var normals:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL];var indices:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
		var outward:=true
		for i in range(0,indices.size(),3):
			var a:int=indices[i];var c:int=indices[i+1];var d:int=indices[i+2]
			if (positions[c]-positions[a]).cross(positions[d]-positions[a]).dot(normals[a]+normals[c]+normals[d])>.00001:outward=false
		check(outward,"clockwise faces match outward normals")
	print("HYDRO_CONNECTIONS: %d checks, %d failures; %d cached meshes"%[checks,failures,V.meshes.size()]);quit(1 if failures else 0)
