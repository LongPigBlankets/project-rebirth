extends SceneTree
## Spray, mist, reeds, lily pads and the water shaders' field inputs (phase 5 effects).
const RiverCourse=preload("res://scripts/river_course.gd")
const Mist=preload("res://scripts/river_mist.gd")
var failures:=0
var checks:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func _init() -> void:
	var w:=WorldState.new()
	w.create_map()
	var terrain=preload("res://scripts/terrain_layer.gd").new()
	root.add_child(terrain)
	terrain.build(w)
	# Spray and mist over each rapid of the western river.
	var spray:Node3D=terrain.get_node("RiverSpray")
	expect(spray.get_child_count()==RiverCourse.WEST_RAPIDS.size()*2,"Every rapid has spray and a mist veil")
	for particles in spray.get_children():
		expect(particles is GPUParticles3D and particles.use_fixed_seed,"Spray is seeded, so captures can pin it: "+particles.name)
		var span:=RiverCourse.west_span(floori(particles.position.z*0.5))
		expect(particles.position.x>=span.x*2.0 and particles.position.x<=(span.y+1)*2.0,"Spray rises from the river: "+particles.name)
	# Mist follows the day.
	expect(Mist.amount_at(6.0)>0.95 and Mist.amount_at(12.0)==0.0 and absf(Mist.amount_at(2.0)-0.22)<0.01,"Mist is thick at dawn, gone by noon, faint at night")
	var mist:MeshInstance3D=terrain.get_node("RiverMist")
	expect(mist.mesh!=null and mist.mesh.get_faces().size()>1000,"Mist lies over the rivers and the pond")
	# Reeds at the waterline of still water, lily pads floating on it.
	var reeds=terrain.get_node("RiverReeds")
	var pads=terrain.get_node("LilyPads")
	expect(reeds.total_instances>=200 and reeds.total_instances<=1500,"A bounded number of reed clumps: %d" % reeds.total_instances)
	expect(pads.total_instances>=100 and pads.total_instances<=1200,"A bounded number of lily pads: %d" % pads.total_instances)
	for t in terrain.river_plants.reeds:
		var wet:float=terrain.wetness(t.origin.x,t.origin.z)
		expect(wet>=0.40 and wet<=0.62,"Reeds grow at the waterline: %s" % t.origin)
		expect(t.origin.x>=100.0 or t.origin.x<75.0,"Reeds grow by the pond or the floodplain river: %s" % t.origin)
	for t in terrain.river_plants.pads:
		var level:float=terrain.water_level_at(t.origin.x,t.origin.z)
		expect(absf(t.origin.y-level-0.012)<0.005,"Lily pads float on the surface: %s" % t.origin)
		var depth:float=level-terrain.surface_height(t.origin.x,t.origin.z)
		expect(depth>=0.3 and depth<=1.2,"Lily pads grow in 0.3-1.2 m of water: %s" % t.origin)
	for t in terrain.river_plants.reeds+terrain.river_plants.pads:
		expect(not terrain._building_at(w,Vector2i(floori(t.origin.x*0.5),floori(t.origin.z*0.5))),"Plants keep off buildings: %s" % t.origin)
	# The water shaders read silt, pollution and wet memory from the water field.
	var high:String=load("res://shaders/river_hq.gdshader").code
	expect(high.contains("quality.g") and high.contains("quality.b"),"High water takes silt and pollution from the field")
	expect(high.contains("white"),"High water draws whitewater on fast, turbulent water")
	expect(load("res://shaders/river.gdshader").code.contains("quality.g"),"Standard water takes silt and pollution from the field")
	var ground:String=load("res://shaders/ground.gdshader").code
	expect(ground.contains("field_b"),"Banks stay dark while the water field's wet memory fades")
	# Compatibility gives materials about 13 texture units; more fail silently (black ground).
	for path in ["res://shaders/ground.gdshader","res://shaders/river_hq.gdshader","res://shaders/river_mid.gdshader","res://shaders/river.gdshader","res://shaders/meadow.gdshader"]:
		expect(_compatibility_samplers(load(path).code)<=13,"Compatibility can bind every texture of "+path)
	expect(terrain.get_node("MeadowTufts").material_override.get_shader_parameter("field_bound")==true,"Grass reads the water field")
	print("water_effects_test: %d checks, %d failures" % [checks,failures])
	terrain.free()
	quit(1 if failures else 0)

## Texture uniforms a shader declares outside Forward+-only blocks.
func _compatibility_samplers(code:String) -> int:
	var count:=0
	var skipping:=false
	for line in code.split("\n"):
		var text:=line.strip_edges()
		if text.begins_with("#if CURRENT_RENDERER != RENDERER_COMPATIBILITY"): skipping=true
		elif text.begins_with("#endif"): skipping=false
		elif not skipping and text.begins_with("uniform sampler2D"): count+=1
	return count
