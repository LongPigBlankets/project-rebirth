extends SceneTree
## Headless checks for the outer scenery. The two tree LODs count as one site.
const Scenery=preload("res://scripts/outer_scenery.gd")
const Anywhere=preload("res://tests/any_map.gd")
const Spurs=preload("res://scripts/ridge_spurs.gd")
const Elevation=preload("res://scripts/terrain_elevation.gd")
const Land=preload("res://scripts/world_extent.gd")
var scenery:=Scenery.new()
var failures:=0

func check(ok:bool,message:String) -> void:
	if ok: return
	failures+=1
	if failures<8: push_error(message)

func sites() -> Dictionary:
	var found:={}
	# The dummy headless renderer does not retain instance transforms.
	for key in scenery.patches:
		var batches:=scenery.placements(key)
		for kind in batches.size():
			for t:Transform3D in batches[kind]:
				found[t.origin]=kind
	return found

func check_verges() -> void:
	var patches:={}
	var shoulder_count:=0
	for key in scenery.shoulders:
		for prop:Vector4 in scenery.shoulders[key]:
			var point:=Vector2(prop.x,prop.z)
			var cut:=Spurs.Trails.road_field(point)
			check(absf(Spurs.cut_height(point,cut)-prop.y)<.002,"Floating pass scenery")
			check(not Land.trails.has(Vector2i((point/2.).floor())),"Pass lane obstructed")
			shoulder_count+=1
	check(shoulder_count>0,"No mountain pass scenery")
	for site in Spurs.Trails.sites:
		for prop:Vector4 in site.props:
			var at:=Vector2(prop.x,prop.z)
			var key:=Vector2i((at/Scenery.SIZE).floor())
			if not patches.has(key):
				var kinds:={}
				var batches:=scenery.placements(key)
				for kind in [Scenery.FIR,Scenery.FRACTURE]:
					for t:Transform3D in batches[kind]:
						kinds[Vector2(t.origin.x,t.origin.z)]=kind
				patches[key]=kinds
			if prop.w>0.:
				check(prop.y<128. and scenery._gradient(at).length()<=.65,"Roadside fir above the tree line or on a cliff")
			var expected:int=Scenery.FIR if prop.w>0. else Scenery.FRACTURE
			check(patches[key].get(at,-1)==expected,"Missing roadside instance at "+str(at))

func clear_of_road(p:Vector2,road:int,half_width:float) -> bool:
	# The low saddle atlas fades its lateral channel to zero beyond
	# the verge. Measure against the straight surveyed neck there.
	if road<0:
		var gate:Dictionary=Land.blockades[-road]
		var delta:Vector2=p-gate.centre
		return absf(delta.dot(gate.direction))<48. and absf(delta.cross(gate.direction))>gate.width*.5
	# The atlas already accounts for widening at passing bays.
	var cut:=Spurs.Trails.road_field(p)
	return cut.a<=.02 or absf(cut.b*25.5-12.8)>half_width

func supported(rock:Vector4,fill:PackedVector3Array) -> bool:
	# Check the actual mesh, including the diagonal through each curved
	# bench. The middle of the rock should be just above the fill.
	var p:=Vector3(rock.x,rock.y,rock.z)
	for i in range(0,fill.size(),3):
		if Geometry3D.segment_intersects_triangle(p,p-Vector3.UP*rock.w*.25,
				fill[i],fill[i+1],fill[i+2])!=null: return true
	return false

func check_walls() -> void:
	var covered:={}
	var runs:=0
	var caught:=0
	for patch in scenery.walls.values():
		var arrays:=Scenery.Walls.mesh(patch).surface_get_arrays(0)
		var colors:PackedColorArray=arrays[Mesh.ARRAY_COLOR]
		check(colors.has(Scenery.Walls.PIER) and colors.has(Scenery.Walls.CAP),"Missing masonry details")
		for normal:Vector3 in arrays[Mesh.ARRAY_NORMAL]:
			check(normal.is_normalized(),"Degenerate wall face")
		var fill:=PackedVector3Array()
		var points:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		for index in arrays[Mesh.ARRAY_INDEX]:
			if colors[index]==Scenery.Walls.FILL: fill.append(points[index])
		for wall in patch:
			var rows:PackedFloat32Array=wall.rows
			var lanes:int=4 if wall.road<0 else Land.passes[wall.road].lanes
			var half_width:float={1:2.25,2:4.25,4:7.75}[lanes]
			covered[wall.road]=true
			runs+=1
			check(rows.size()%Scenery.Walls.STRIDE==0 and not wall.rocks.is_empty(),"Incomplete retaining wall")
			for i in range(0,rows.size(),Scenery.Walls.STRIDE):
				var p:=Vector2(rows[i],rows[i+2])
				var side:=Vector2(rows[i+4],rows[i+5])
				var h:=Spurs.cut_height(p,Spurs.Trails.road_field(p))
				check(absf(h-rows[i+3]-.91)<.02,"Wall foundation must follow the hillside")
				# The end caps can disappear into the bank.
				if i>0 and i+Scenery.Walls.STRIDE<rows.size():
					check(h<rows[i+1],"Buried wall")
				check(clear_of_road(p-side*1.67,wall.road,half_width),"Pillar foot on the road")
			for rock:Vector4 in wall.rocks:
				var at:=Vector2(rock.x,rock.z)
				check(supported(rock,fill),"Rock missing its retaining shelf")
				check(clear_of_road(at,wall.road,half_width),"Rock on the road")
				for j in 8:
					check(clear_of_road(at+Vector2.from_angle(j*PI/4.)*rock.w*1.25,wall.road,half_width),
						"Rock projects into the road")
				caught+=1
	for road in Land.passes.size():
		check(covered.has(road),"Pass missing a retaining wall")
	for gate in Land.blockades.values():
		if gate.road<0: check(covered.has(-gate.id),"Low crossing missing a retaining wall")
	print("WALLS ",runs," sections, ",caught," stones")

func mountain_height(p:Vector2) -> float:
	return Land.ground(p.x,p.y)+Spurs.offset(p)

func check_woodland() -> void:
	var total:=0
	var upper:=0
	var mix:=PackedInt32Array()
	mix.resize(Scenery.Trees.COUNT)
	for key in scenery.woodland:
		for tree:Vector4 in scenery.woodland[key]:
			var p:=Vector2(tree.x,tree.z)
			check(Vector2i((p/Scenery.SIZE).floor())==key,"Tree in wrong scenery patch")
			check(tree.y<1000. and Land.bank(p.x,p.y)>7.9 and p.y-Land.shore(p.x)>37.9,"Tree in water or on the beach")
			check(absf(mountain_height(p)-tree.y)<.02,"Floating mountain tree")
			check(not Spurs.Trails.cut(p),"Tree in a road or trail cutting")
			var kind:=int(tree.w)
			check(kind>=0 and kind<Scenery.Trees.COUNT,"Unknown tree species")
			mix[kind]+=1
			check((tree.w-kind)*2.>.3 and (tree.w-kind)*2.<1.2,"Bad tree scale")
			if tree.y>=100.: check(kind in [Scenery.FIR,Scenery.Trees.PINE],"Broadleaf above upper band")
			if tree.y>300.: upper+=1
			if total%10==0:
				for radius:float in [1.,4.]:
					var dx:=Vector2.RIGHT*radius
					var dz:=Vector2.DOWN*radius
					var slope:=Vector2(mountain_height(p+dx)-mountain_height(p-dx),
						mountain_height(p+dz)-mountain_height(p-dz))/(2.*radius)
					check(slope.length()<.652,"Tree on steep rock")
			total+=1
	check(upper>0,"Missing upper mountain groves")
	check(not mix.has(0),"Missing woodland species")
	print("WOODLAND ",total," sites, ",upper," above 300 m, species ",mix)

## The most wooded patch that has fallen rock among its firs.
func thickest() -> Vector2i:
	var keys:Array=scenery.woodland.keys()
	keys.sort_custom(func(a,b): return scenery.woodland[a].size()>scenery.woodland[b].size())
	for key in keys:
		var patch:=scenery.placements(key)
		if not patch[Scenery.FIR].is_empty() and not patch[Scenery.FRACTURE].is_empty(): return key
	return keys[0]

func check_stones() -> void:
	var shapes:={}
	for mesh in scenery.stone_meshes:
		var arrays:=mesh.surface_get_arrays(0)
		var points:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		var normals:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
		var indices:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
		shapes[hash(points)]=true
		check(indices.size()>0 and indices.size()<=900,"At most 300 triangles per detailed rock")
		for i in range(0,indices.size(),3):
			var a:=indices[i]
			var b:=indices[i+1]
			var c:=indices[i+2]
			var face:=(points[c]-points[a]).cross(points[b]-points[a])
			check(face.length_squared()>1e-12 and face.dot(normals[a]+normals[b]+normals[c])>0.,
				"Rock faces must have area and outward winding")
	check(shapes.size()==3*Scenery.Rocks.VARIANTS,"Distinct boulder, ledge and slab variants")
	# Close up, on the most wooded slope. Check placements independently of the bins.
	var patch:=scenery.placements(thickest())
	check(not patch[Scenery.FIR].is_empty() and not patch[Scenery.FRACTURE].is_empty(),"Mixed rock and tree sites")
	for kind in Scenery.Trees.COUNT:
		for tree:Transform3D in patch[kind]:
			for rock_kind in [Scenery.FRACTURE,Scenery.BLOCK,Scenery.SLAB]:
				for stone:Transform3D in patch[rock_kind]:
					var radius:=stone.basis.x.length()*.83
					var offset:=stone.origin-tree.origin
					check(radius<.58 or Vector2(offset.x,offset.z).length()>=radius,"Keep trunks clear of large stones")

func check_ridges() -> void:
	var ridges:=Spurs.new()
	var count:=0
	for key:Vector2i in ridges.sites:
		var buffer:PackedFloat32Array=ridges.sites[key]
		check(buffer.size()%12==0,"Three transform rows per rock group")
		for i in range(0,buffer.size(),12):
			var p:=Vector2(buffer[i+3],buffer[i+11])
			check(Vector2i((p/Spurs.SIZE).floor())==key,"Group belongs to its sector")
			check(absf(Land.ground(p.x,p.y)+Spurs.offset(p)-buffer[i+7])<.02,"Group sits on the rendered slope")
			check(Land.bank(p.x,p.y)>35. and p.y>Land.shore(p.x),"No cliff group in water")
			count+=1
	check(count>0,"The mountain bake includes rock groups")
	for tile in Anywhere.places(200,func(at): return Land.region_id(at)>0 and Land.usable(at) and Land.level(at)<12.): check(absf(Spurs.offset(Vector2(tile)*2.+Vector2.ONE))<.001,"Keep low open country unchanged at %s"%tile)
	check(absf(Spurs.offset(Vector2(Land.CORE.get_center())*2.))<.001,"Keep the core unchanged")
	# The steepest carving there is: the rock group that stands highest above its survey.
	var focus:=Vector3.ZERO
	for key:Vector2i in ridges.sites:
		var buffer:PackedFloat32Array=ridges.sites[key]
		for i in range(0,buffer.size(),12):
			var p:=Vector2(buffer[i+3],buffer[i+11])
			if Spurs.offset(p)>focus.y: focus=Vector3(p.x,Spurs.offset(p),p.y)
	focus.y=Land.ground(focus.x,focus.z)+400.
	var hit=Elevation.raycast({},focus,Vector3.DOWN,Spurs.surface)
	var ground:=Land.ground(focus.x,focus.z)
	check(hit!=null and absf(hit.y-Spurs.surface(focus,ground))<.01 and absf(hit.y-ground)>1.,
		"Ground pick follows the sculpted, impassable face")
	ridges.follow(focus)
	var original:=ridges.get_child_count()
	check(original>0 and ridges.patches.size()==(2*Spurs.RADIUS+1)**2,"Local cliff batches")
	ridges.follow(focus+Vector3(5000.,0.,5000.))
	ridges.follow(focus)
	var active:=0
	for patch in ridges.patches.values():
		if patch!=null: active+=1
	check(active==original,"Same batches after a camera jump")
	print("RIDGES ",count," groups, ",active," active batches")
	ridges.free()

func _init() -> void:
	run.call_deferred()

func run() -> void:
	check_verges()
	check_walls()
	check_woodland()
	root.add_child(scenery)
	scenery.cover.material=ShaderMaterial.new()
	scenery.cover.material.shader=preload("res://shaders/outer_land.gdshader")
	var middle:=(Vector2(thickest())+Vector2(.5,.5))*Scenery.SIZE
	var focus:=Vector3(middle.x,Land.ground(middle.x,middle.y),middle.y)
	scenery.follow(focus)
	check_stones()
	check_ridges()
	var initial:=sites()
	var counts:=PackedInt32Array()
	counts.resize(Scenery.SLAB+1)
	var slope_trees:=0
	var tree:=Vector3.ZERO
	for p:Vector3 in initial:
		var kind:int=initial[p]
		counts[kind]+=1
		check(Land.bank(p.x,p.z)>=0. and p.z>=Land.shore(p.x),"Decorations stay out of water")
		if kind<Scenery.FRACTURE:
			tree=p
			var grade:=scenery._gradient(Vector2(p.x,p.z)).length()
			if grade>.2 and p.y>40.: slope_trees+=1
			check(p.y<1000.,"Tree above the tree line")
			if p.y>100.: check(kind in [Scenery.FIR,Scenery.Trees.PINE],"Unexpected high-altitude tree")
	check(counts[Scenery.FIR]>0 and counts[Scenery.Trees.PINE]>0 and not counts.slice(Scenery.FRACTURE).has(0) and slope_trees>0,"Tree and rock variety on the slopes")
	for far_tree in scenery.far_trees:
		var triangles:=0
		for surface in far_tree.get_surface_count():
			triangles+=far_tree.surface_get_array_len(surface)/3
		check(triangles>0 and triangles<=150,"Distant tree triangle count")
	scenery.set_trees_shown(false)
	for patch in scenery.patches.values():
		for batch in patch.get_children():
			check(batch.visible==(batch.material_override!=null),"Tree toggle keeps rocks visible")
	scenery.set_trees_shown(true)
	var b:=BuildingData.new()
	b.kind="storage"
	b.tile=Definitions.world_tile(tree)
	scenery.clear_sites([b])
	scenery.follow(focus)
	var cleared:=sites()
	for p:Vector3 in initial:
		var inside:=Rect2i(b.tile,b.footprint()).grow(3).has_point(Definitions.world_tile(p))
		check(cleared.has(p)!=inside,"Clear only sites near a building")
	scenery.clear_sites([])
	scenery.follow(focus+Vector3(5000.,0.,5000.))
	scenery.follow(focus)
	check(scenery.patches.size()==(2*Scenery.RADIUS+1)**2,"Bound the loaded area")
	check(initial==sites(),"Reloading a patch gives the original sites")
	print("ALPINE_SCENERY ",counts," slope trees ",slope_trees," failures ",failures)
	scenery.queue_free()
	await process_frame
	quit(1 if failures else 0)
