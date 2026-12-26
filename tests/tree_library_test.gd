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
	print("TREE_LIBRARY built 96 meshes in %d ms; most triangles near %d, far %d"%[Time.get_ticks_msec()-started,most[0],most[1]])
	check(Library.tree(0,0)==Library.tree(0,0),"Meshes are cached")
	# Bushes (bush_library.gd), drawn by the tree library: squat mounds wider than tall,
	# waist-high shrubs, thin wispy fountains; bark and leaves, light meshes, leaves that
	# sway a little.
	var Bushes=preload("res://scripts/bush_library.gd")
	for kind in range(Bushes.COUNT):
		for variant in range(Bushes.VARIANTS):
			var bush_plan:Dictionary=Bushes.plan(kind,variant)
			var label:="%s bush %d"%[Bushes.NAMES[kind],variant]
			for level in range(2):
				var mesh:=Bushes.mesh(kind,variant,level)
				var wood:=triangles(mesh,0)
				var leaves:=triangles(mesh,1)
				check(mesh.get_surface_count()==2 and wood>20 and leaves>20,label+" level %d has stems and leaves"%level)
				check(wood+leaves<=[2500,400][level],label+" level %d within budget (%d triangles)"%[level,wood+leaves])
			var box:=Bushes.mesh(kind,variant,0).get_aabb()
			var tall:float=bush_plan.height
			match kind:
				Bushes.SQUAT: check(tall<1.0 and box.size.x>tall*1.8,label+" is squat (%.2f m high, %.2f m across)"%[tall,box.size.x])
				Bushes.WAIST: check(tall>=0.9 and tall<=1.4,label+" stands about waist high (%.2f m)"%tall)
				Bushes.WISPY: check(bush_plan.cards.size()<60 and float(bush_plan.base_radius)<0.01,label+" is thin and wispy (%d cards)"%bush_plan.cards.size())
			check(float(bush_plan.sway_height)>tall*2.0,label+" sways a little, its leaves staying on their stems")
	# Leaf cards carry each corner's place off the card's spine (CUSTOM1), so the leaf shader
	# can turn the card about its spine toward the viewer: every corner, taken back by it,
	# lands on the spine's line.
	for species in [Library.MAPLE,Library.FIR]:
		for level in range(Library.LEVELS):
			var arrays:=Library.tree(species,0,Library.OPEN,level).surface_get_arrays(1)
			var verts:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
			var tangents:PackedFloat32Array=arrays[Mesh.ARRAY_TANGENT]
			var faces:PackedFloat32Array=arrays[Mesh.ARRAY_CUSTOM0]
			var offsets:PackedFloat32Array=arrays[Mesh.ARRAY_CUSTOM1]
			var index:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
			var worst:=0.0
			var off_spine:=0
			for t in range(0,index.size(),3):
				var spine:Array[Vector3]=[]
				var along:=Vector3.ZERO
				for k in range(3):
					var i:=index[t+k]
					var right:=Vector3(tangents[i*4],tangents[i*4+1],tangents[i*4+2])
					var face:=Vector3(faces[i*4],faces[i*4+1],faces[i*4+2])
					spine.append(verts[i]-right*offsets[i*2]+face*offsets[i*2+1])
					along=face.cross(right).normalized()
					if absf(offsets[i*2])>0.01: off_spine+=1
				for k in [1,2]:
					var gap:=spine[k]-spine[0]
					worst=maxf(worst,(gap-along*gap.dot(along)).length())
			check(offsets.size()==verts.size()*2 and off_spine>0 and worst<0.002,"%s level %d leaf corners lie off their spine as CUSTOM1 says (worst %.4f m)"%[Library.NAMES[species],level,worst])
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
	counts.resize(Library.VALLEY_COUNT)
	var by_water:=PackedInt32Array()
	by_water.resize(Library.VALLEY_COUNT)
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
	for i in range(Library.VALLEY_COUNT): names.append("%s %d"%[Library.NAMES[i],counts[i]])
	print("TREE_SITES %d trees, %d in stands: %s"%[total,stands,", ".join(names)])
	for i in range(Library.VALLEY_COUNT): check(counts[i]>0,"Some %s grow in the valley"%Library.NAMES[i])
	check(by_water[Library.SPRUCE]+by_water[Library.FIR]==0,"No conifers at the water's edge")
	check(stands>total/3,"Most woodland trees grow as a stand (%d of %d)"%[stands,total])
	print("TREE_LIBRARY_TEST: %d checks, %d failures"%[checks,failures])
	quit(failures)
