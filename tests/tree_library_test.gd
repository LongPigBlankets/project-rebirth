extends SceneTree
## The tree library grows every species, variant, form and level within budget, with a
## picking proxy, and the factory spreads species over the map by site.
const Library=preload("res://scripts/tree_library.gd")
const Factory=preload("res://scripts/tree_factory.gd")
var checks:=0
var failures:=0
func _init() -> void: run.call_deferred()
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func triangles(mesh:ArrayMesh,surface:int) -> int:
	var arrays:=mesh.surface_get_arrays(surface)
	var indices:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
	return indices.size()/3 if not indices.is_empty() else (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()/3
func run() -> void:
	var started:=Time.get_ticks_msec()
	var most:=[0,0]
	for species in range(Library.COUNT):
		var p:Dictionary=Library.SPECIES[species]
		for variant in range(Library.VARIANTS):
			for form in [Library.OPEN,Library.STAND]:
				var plan:=Library.plan(species,variant,form)
				var range_h:Vector2=p.height
				check(plan.height>=range_h.x and plan.height<=range_h.y*1.1+0.001,"%s height %.1f in range"%[Library.NAMES[species],plan.height])
				for level in range(Library.LEVELS):
					var mesh:=Library.tree(species,variant,form,level)
					var label:="%s %d %s level %d"%[Library.NAMES[species],variant,["open","stand"][form],level]
					check(mesh.get_surface_count()==2,label+" has bark and leaves")
					var wood:=triangles(mesh,0)
					var leaves:=triangles(mesh,1)
					most[level]=maxi(most[level],wood+leaves)
					check(wood>200 and leaves>100,label+" has wood (%d) and leaves (%d)"%[wood,leaves])
					check(wood+leaves<=[16000,5000][level],label+" within budget (%d triangles)"%(wood+leaves))
					var box:=mesh.get_aabb()
					check(box.size.y>plan.height*0.85 and box.size.y<plan.height*1.25,label+" stands its height (%.1f of %.1f)"%[box.size.y,plan.height])
					check(Library.proxy_for(mesh)==Library.proxy(species,variant,form),label+" finds its proxy")
				var open_width:float=Library.plan(species,variant,Library.OPEN).width
				var stand_width:float=Library.plan(species,variant,Library.STAND).width
				check(stand_width<open_width,"%s %d grows narrower in a stand"%[Library.NAMES[species],variant])
	print("TREE_LIBRARY built 84 meshes in %d ms; most triangles near %d, far %d"%[Time.get_ticks_msec()-started,most[0],most[1]])
	check(Library.tree(0,0)==Library.tree(0,0),"Meshes are cached")
	var tree:=Factory.create(17,Library.BIRCH,Library.STAND)
	check(tree.mesh==Library.tree(Library.BIRCH,posmod(17*7+3,Library.VARIANTS),Library.STAND,0),"The factory draws the chosen species and form")
	var far:=tree.get_node("Far") as MeshInstance3D
	check(far!=null and far.visibility_range_begin==tree.visibility_range_end,"The far mesh takes over where the near one ends")
	var shade:=tree.get_node("Shade") as MeshInstance3D
	check(tree.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and far.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and shade.mesh==far.mesh and shade.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY,"Shadows come from the lighter mesh alone")
	var shape:=Factory.collision_for(tree.mesh)
	check(shape is ConcavePolygonShape3D and (shape as ConcavePolygonShape3D).get_faces().size()<2000,"Picking uses the light proxy")
	tree.free()
	# Species by site over the real map.
	var world:=WorldState.new()
	world.create_map()
	var counts:=PackedInt32Array()
	counts.resize(Library.COUNT)
	var by_water:=PackedInt32Array()
	by_water.resize(Library.COUNT)
	var stands:=0
	var total:=0
	for r in world.resources:
		if r.good!="wood": continue
		var site:=Factory.site(world,r)
		counts[site.x]+=1
		total+=1
		if site.y==Library.STAND: stands+=1
		var cell:=DataSchema.vector2i_value(r.cell)
		for d in [Vector2i(1,0),Vector2i(-1,0),Vector2i(0,1),Vector2i(0,-1)]:
			if world.water_tiles.has(cell+d): by_water[site.x]+=1
	var names:=[]
	for i in range(Library.COUNT): names.append("%s %d"%[Library.NAMES[i],counts[i]])
	print("TREE_SITES %d trees, %d in stands: %s"%[total,stands,", ".join(names)])
	for i in range(Library.COUNT): check(counts[i]>0,"Some %s grow in the valley"%Library.NAMES[i])
	check(by_water[Library.SPRUCE]+by_water[Library.FIR]==0,"No conifers at the water's edge")
	check(stands>total/3,"Most woodland trees grow as a stand (%d of %d)"%[stands,total])
	print("TREE_LIBRARY_TEST: %d checks, %d failures"%[checks,failures])
	quit(failures)
