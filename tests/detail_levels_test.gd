extends SceneTree
## A model shows one of its detail levels at every distance, also when it has only just appeared.
const Levels:=preload("res://scripts/detail_levels.gd")
const Cargo:=preload("res://scripts/cargo_visual.gd")
const Trees:=preload("res://scripts/tree_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	create_timer(110).timeout.connect(func(): push_error("Timed out"); quit(1))
	run.call_deferred()

func middle(mesh:MeshInstance3D) -> Vector3:
	var bounds:=mesh.custom_aabb if mesh.custom_aabb.has_volume() else mesh.get_aabb()
	return (mesh.global_transform*bounds).get_center()

## What the engine draws of a mesh nothing has shown before: a margin counts against it.
func drawn(mesh:MeshInstance3D,away:float) -> bool:
	if mesh.visibility_range_end>0 and away>mesh.visibility_range_end-mesh.visibility_range_end_margin: return false
	return mesh.visibility_range_begin<=0 or away>=mesh.visibility_range_begin+mesh.visibility_range_begin_margin

## The parts under `root` with several levels, as arrays of meshes.
func parts(root:Node) -> Array:
	var found:={}
	for mesh:MeshInstance3D in root.find_children("*","MeshInstance3D",true,false):
		var id:=Levels.part(str(mesh.name))
		if id.is_empty() or mesh.mesh==null or (mesh.visibility_range_begin<=0 and mesh.visibility_range_end<=0): continue
		found.get_or_add([mesh.get_parent(),id],[]).append(mesh)
	return found.values().filter(func(list): return list.size()>1)

func gap(levels:Array) -> String:
	var last:=0.0
	for mesh in levels: last=INF if mesh.visibility_range_end<=0 else maxf(last,mesh.visibility_range_end)
	var middles:=levels.map(middle)
	for mesh in levels:
		var edge:float=mesh.visibility_range_begin
		if edge<=0: continue
		for off in [-7.,-2.,-.7,-.2,-.03,.03,.2,.7,2.,7.]:
			var away:float=edge+off
			if away>=last: continue
			for way in [Vector3(0,.6,.8),Vector3(.8,.6,0),Vector3(-.8,.6,0)]:
				var at:Vector3=middles[0]+way*away
				var seen:=false
				for i in levels.size():
					if drawn(levels[i],at.distance_to(middles[i])): seen=true; break
				if not seen: return "%s shows nothing at %.2f m"%[levels[0].name,away]
	return ""

func run() -> void:
	expect(Levels.part("Vent_near_2")=="_Vent_2" and Levels.part("Workshop_far")=="_Workshop" and Levels.part("Roof").is_empty(),"Part names")
	# The old fault, so that this test is known to see it.
	var pair:=Node3D.new(); root.add_child(pair)
	for level in [["near",0,45,0,2],["medium",45,110,2,2]]:
		var mesh:=MeshInstance3D.new(); mesh.name="Box_"+level[0]; mesh.mesh=BoxMesh.new()
		mesh.visibility_range_begin=level[1]; mesh.visibility_range_end=level[2]
		mesh.visibility_range_begin_margin=level[3]; mesh.visibility_range_end_margin=level[4]
		pair.add_child(mesh)
	expect(not gap(parts(pair)[0]).is_empty(),"Margins leave a gap")
	for mesh in pair.get_children(): mesh.visibility_range_begin_margin=0; mesh.visibility_range_end_margin=0
	pair.get_child(1).position.x=3
	expect(not gap(parts(pair)[0]).is_empty(),"So do levels with different middles")
	Levels.join(pair)
	expect(gap(parts(pair)[0]).is_empty(),"Joined, they meet: "+gap(parts(pair)[0]))
	pair.free()

	for seed_id in range(0,60):
		var tree:=Trees.create(seed_id); root.add_child(tree)
		var hole:=gap([tree,tree.get_node("Far")])
		expect(hole.is_empty(),"Tree "+hole)
		tree.free()

	# Goods and vehicles on the ground, which appear and disappear all the time.
	for good in Definitions.GOODS:
		for grade in ([1,3] if good=="construction_equipment" else [1]):
			var pile:=Node3D.new(); root.add_child(pile)
			Cargo.pile(pile,good,3,grade)
			for levels in parts(pile):
				var hole:=gap(levels); expect(hole.is_empty(),"%s: %s"%[good,hole])
			pile.free()
	var app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	var w:WorldState=app.simulation._world
	var several:=0
	for levels in parts(app.view.frontier_view):
		several+=1
		var hole:=gap(levels); expect(hole.is_empty(),"Ruins and vehicles: %s in %s"%[hole,levels[0].get_parent().name])
	expect(several>0,"Ruins with levels were looked at (%d)"%several)
	# Straight into the list: nothing here has to be a legal site.
	w.buildings.clear()
	var kinds:Array=Definitions.BUILDINGS.keys()
	for i in kinds.size():
		var b:=BuildingData.new(); b.id=5000+i; b.kind=kinds[i]; b.tile=Vector2i(20+(i%20)*9,20+(i/20)*9)
		w.buildings.append(b)
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	several=0
	for i in kinds.size():
		var node:Node3D=app.view.building_nodes.get(5000+i)
		if node==null: continue
		var found:=parts(node)
		if not found.is_empty(): several+=1
		for levels in found:
			var hole:=gap(levels); expect(hole.is_empty(),"%s: %s"%[kinds[i],hole])
	expect(several>150,"Most buildings have levels (%d of %d)"%[several,kinds.size()])
	print("DETAIL_LEVELS_TEST: %d checks, %d failures; %d buildings"%[checks,failures,several])
	app.queue_free(); await process_frame; quit(1 if failures else 0)
