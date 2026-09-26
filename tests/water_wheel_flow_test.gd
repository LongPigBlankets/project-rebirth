extends SceneTree
## Measure actual rebuilt paddle motion in world space for all orientations.
const Factory=preload("res://scripts/power_factory.gd")
const Terrain=preload("res://scripts/terrain_layer.gd")
var failures:=0
var checks:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok:failures+=1;push_error(label)
func _init() -> void:run.call_deferred()
func run() -> void:
	var world:=WorldState.new();world.create_map()
	var terrain:=Terrain.new();root.add_child(terrain);terrain.build(world)
	var river_flow:Vector2=terrain.river_details.direction_at(Vector2(59,73))
	var model=Factory.create("water_wheel");root.add_child(model)
	var rotor:Node3D=model.find_child("WheelRotor",true,false)
	var mesh:MeshInstance3D=model.find_child("WheelRotor_near",true,false)
	var points:PackedVector3Array=mesh.mesh.get_faces()
	for turn in range(4):
		model.rotation.y=-turn*PI*.5
		var along:Vector2=Vector2(sin(model.rotation.y),cos(model.rotation.y))
		for flow in [along,-along,river_flow,-river_flow]:
			if absf(along.dot(flow))<.001:continue # a perpendicular stream cannot drive this wheel
			model.set_river(-.12,model.river_downstream(turn,flow))
			for phase in [.17,1.3,3.8]:
				model.sync_power(phase)
				var before:Transform3D=model.transform*rotor.transform*mesh.transform
				var lowest:=Vector3.ZERO;var y:=INF
				for point in points:
					var p:Vector3=before*point
					if p.y<y:y=p.y;lowest=point
				model.sync_power(phase+.001)
				var after:Transform3D=model.transform*rotor.transform*mesh.transform
				var velocity:Vector3=(after*lowest-before*lowest)/.001
				expect(Vector2(velocity.x,velocity.z).dot(flow)>0.01,"Submerged paddle travels downstream, turn %d phase %.2f flow %s"%[turn,phase,flow])
				var spray:Node3D=model.find_child("WheelSpray",true,false)
				var spray_world:Vector3=model.transform.basis*spray.position
				expect(Vector2(spray_world.x,spray_world.z).dot(along)*along.dot(flow)>0,"Spray is on downstream exit side")
	# Shader's waves sample p-offset, so features advect in +direction.
	# The same RiverDetails field supplies both river.gdshader and world_view's wheel setup.
	print("WATER_WHEEL_FLOW_TEST: %d checks, %d failures; actual river direction=%s"%[checks,failures,river_flow])
	model.free();terrain.free();quit(1 if failures else 0)
