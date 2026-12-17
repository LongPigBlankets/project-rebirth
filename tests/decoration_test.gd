extends SceneTree
const Terrain=preload("res://scripts/terrain_layer.gd")
const Batch=preload("res://scripts/detail_batch.gd")
const Meadow=preload("res://scripts/meadow_details.gd")
const Library=preload("res://scripts/grass_library.gd")
const Field=preload("res://scripts/grass_field.gd")
var failures:=0
var checks:=0
func _init() -> void: run.call_deferred()
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
## The grass mask at a world point (terrain_layer.gd: four texels per metre).
func grass_mask(terrain,at:Vector2) -> float:
	var p:=Vector2i(((at-terrain.GRASS_MASK_ORIGIN)*terrain.GRASS_MASK_TEXELS).floor())
	return terrain.grass_clearing_image.get_pixel(p.x,p.y).r
func run() -> void:
	root.size=Vector2i(1920,1080)
	var projection:=Projection.create_perspective(42,16.0/9.0,0.1,600)
	var half_x:float=10.0/projection.x.x
	var half_y:float=10.0/projection.y.y
	for sign_value in [-1,1]:
		check(Batch.sphere_in_view(Vector3(sign_value*half_x*1.38,0,-10),0,projection,0.1,600),"Horizontal 19% outer margin is retained")
		check(not Batch.sphere_in_view(Vector3(sign_value*half_x*1.42,0,-10),0,projection,0.1,600),"Horizontal 21% outer margin is culled")
		check(Batch.sphere_in_view(Vector3(0,sign_value*half_y*1.38,-10),0,projection,0.1,600),"Vertical 19% outer margin is retained")
		check(not Batch.sphere_in_view(Vector3(0,sign_value*half_y*1.42,-10),0,projection,0.1,600),"Vertical 21% outer margin is culled")
	check(Batch.sphere_in_view(Vector3(half_x*1.42,0,-10),0.5,projection,0.1,600),"Chunk intersecting margin remains active even with center outside")
	check(not Batch.sphere_in_view(Vector3(0,0,10),1,projection,0.1,600),"Behind camera is culled")
	check(not Batch.sphere_in_view(Vector3(0,0,-610),1,projection,0.1,600),"Beyond far plane is culled")
	var w:=WorldState.new()
	w.create_map()
	var terrain:=Terrain.new()
	root.add_child(terrain)
	terrain.build(w)
	var location:=Vector2i(51,40)
	var center:=Vector2(103,81)
	var before:=grass_mask(terrain,center)
	var loads:=[{"cell":location,"quantity":5},{"cell":location,"quantity":3}]
	terrain.update_pile_clearings(loads)
	check(grass_mask(terrain,center)>0.9,"Loose goods clear the grass under them")
	loads[0].quantity=0
	terrain.update_pile_clearings(loads)
	check(grass_mask(terrain,center)>0.9,"A second pile keeps the same patch clear")
	terrain.update_pile_clearings(w.ground_goods)
	check(grass_mask(terrain,center)==before,"Taking the last pile restores its ground cover")
	var grass=terrain.get_node("MeadowTufts")
	var rocks=terrain.get_node("FieldRocks")
	# Nine spots per square metre, thinned where the ground mosaic shows bare material.
	check(grass.total_instances>450000 and grass.total_instances<650000,"Terrain-aware fields have a bounded instance budget")
	check(grass.total_instances==grass.field.instance_count,"The batch draws exactly the field's tufts")
	check(rocks.total_instances>500 and rocks.total_instances<1600,"Extra rocks have a bounded instance budget")
	# Pinned layout: rocks draw every random value before filtering, so neither grass
	# density nor a moved shoreline reshuffles the rest of the scatter.
	check(rocks.total_instances==1069,"Grass density does not reshuffle existing rocks")
	var used:=0
	for count in grass.field.variant_counts: used+=1 if count>0 else 0
	check(used==Library.VARIANTS.size(),"Every variant grows somewhere on the map")
	var occupied:Dictionary={}
	var camp_coverage:=0
	# Validate source transforms; the headless dummy renderer does not support
	# reading instance transforms back from a MultiMesh buffer.
	# Candidate coverage stays continuous; the material map intentionally thins survivors.
	for transform in Meadow.grass_positions(terrain,false):
		var p:Vector3=transform.origin
		if Vector2(p.x-100,p.z-100).length()<4: camp_coverage+=1
		if p.x>=80 and p.x<90 and p.z>=110 and p.z<120:
			occupied[Vector2i(floori(p.x*3),floori(p.z*3))]=true
	check(occupied.size()==900,"Dry field has one tuft on every third-of-a-metre spot, without noise holes")
	check(camp_coverage>400,"Starting supplies no longer have a hard-coded bare circle")
	# Spots are found by rule: a second field builds the same cells, and ids find tufts.
	var again=Field.new(terrain)
	var key:Vector2i=grass.field.cells.keys()[40]
	check(again.cell(key).buffer==grass.field.cell(key).buffer,"Grass placement is deterministic cell by cell")
	var id:int=grass.field.cell(key).ids[3]
	check(grass.field.find(id).get("index",-1)==3 and Field.spot_id(Field.spot_of(id).x,Field.spot_of(id).y)==id,"A tuft is found again by its spot id")
	check(Library.bounds().size.y>0.5,"Grass is physically taller")
	var annex:=0
	for cell in grass.field.cells:
		if cell.x<0: annex+=grass.field.cells[cell].count
	check(annex>5000,"Western annex receives grass too")
	# The apron: tufts carry on past the map's edge, built only when the camera comes near.
	check(is_equal_approx(Field.outside_map(125.0,-50.0),0.0) and is_equal_approx(Field.outside_map(-50.0,210.0),10.0) and Field.outside_map(-50.0,50.0)>0.0 and Field.outside_map(100.0,100.0)<0.0,"The map's shape: the main square and the western annex")
	var apron:Array[Vector2i]=grass.field.apron_keys()
	var built_before:int=grass.total_instances
	check(apron.size()>500 and not grass.field.cells.has(apron[0]),"Apron cells wait until the camera comes near")
	# The river's east bank below the cascade (the river itself, at x -87, is water).
	var cascade:=Vector2i(floori(-76.0/Field.CELL),floori(208.0/Field.CELL))
	check(cascade in apron,"The western cascade's southern bank lies in the apron")
	var edge_camera:=Camera3D.new()
	root.add_child(edge_camera)
	edge_camera.global_position=Vector3(-76.0,6.0,216.0)
	edge_camera.look_at(Vector3(-76.0,0.0,196.0))
	for i in range(200):
		grass.update_visibility(edge_camera)
		if not grass.building: break
	check(grass.field.cells.has(cascade) and grass.field.cell(cascade).count>50,"Tufts grow on the apron by the cascade once the camera is near")
	check(grass.total_instances>built_before and grass.total_instances==grass.field.instance_count,"Built apron tufts are counted")
	edge_camera.free()
	for batch in terrain.detail_batches:
		if batch==grass: continue
		var counted:=0
		for chunk in batch.chunks:
			var node:MultiMeshInstance3D=chunk.node
			counted+=node.multimesh.instance_count
			check(node.multimesh.mesh==batch.full_mesh,"Cells share mesh resources")
			check(node.material_override==batch.material_override,"Cells share material resources")
			check(node.get_child_count()==0,"Decorations have no bodies or per-instance nodes")
		check(counted==batch.total_instances,"Partitioning preserves every instance")
	var camera:=Camera3D.new()
	root.add_child(camera)
	camera.fov=42
	camera.position=Vector3(100,14,114)
	camera.look_at(Vector3(100,0,100))
	terrain.update_detail_culling(camera,true)
	var near_stats:Dictionary=grass.stats()
	check(near_stats.active_instances>0 and near_stats.active_instances<grass.total_instances*0.1,"Close camera draws only the tufts around it")
	var levels_seen:={}
	for chunk in grass.all_chunks():
		check(chunk.node.material_override==grass.material_override,"Grass cells share one material")
		check(chunk.node.get_child_count()==0,"Grass has no bodies or per-instance nodes")
		check(chunk.node.multimesh.mesh==Library.template(chunk.lod),"Grass cells draw the shared template of their level")
		if not chunk.node.visible: continue
		levels_seen[chunk.lod]=true
		var nearest:float=maxf(0,camera.global_position.distance_to(chunk.center)-chunk.radius)
		check(nearest<grass.far_reach(chunk),"Tufts are drawn only before they sink into the baked ground")
		check(chunk.lod==grass.level_for(nearest),"Each cell draws the level its nearest tuft needs")
	check(levels_seen.size()>=2,"A close view mixes levels of detail")
	check(grass.material_override.get_shader_parameter("lod_camera_position")==camera.global_position,"Shadow and colour passes share main-camera LOD position")
	camera.position=Vector3(100,68,160)
	camera.look_at(Vector3(100,0,100))
	terrain.update_detail_culling(camera,true)
	# From the opening camera the nearest ground is past where tufts start thinning: only the
	# last few, at the coarsest level, reach it, and the baked ground carries the meadow.
	var far_stats:Dictionary=grass.stats()
	print("STRATEGY_TUFTS drawn=%d of %d"%[far_stats.active_instances,grass.total_instances])
	check(far_stats.levels[0]+far_stats.levels[1]+far_stats.levels[2]==0,"Strategy view draws tufts only at the coarsest level")
	check(far_stats.active_instances<grass.total_instances*0.05,"Strategy view draws only a thin scatter of far tufts")
	check(grass.stats().open_chunks>0,"Cells stay made while their block is within the release range")
	camera.far=10000
	camera.position=Vector3(100,4000,4000)
	camera.look_at(Vector3(100,0,100))
	terrain.update_detail_culling(camera,true)
	check(grass.stats().active_chunks==0 and grass.stats().open_chunks==0,"Far cameras release every cell")
	camera.far=4000
	# A camera looking away must not retain stale cells after a fast turn.
	camera.position=Vector3(100,20,120)
	camera.look_at(Vector3(100,20,2000))
	terrain.update_detail_culling(camera,true)
	for chunk in grass.all_chunks():
		if chunk.node.visible:
			check(Batch.sphere_in_view(camera.global_transform.affine_inverse()*chunk.center,chunk.radius,camera.get_camera_projection(),camera.near,camera.far),"Every retained cell intersects the expanded frustum")
	camera.position=Vector3(100,14,114)
	camera.look_at(Vector3(100,0,100))
	terrain.update_detail_culling(camera,true)
	grass.cast_shadow=0
	for chunk in grass.all_chunks(): check(chunk.node.cast_shadow==0,"Small-caster switch reaches every cell")
	grass.cast_shadow=1
	for chunk in grass.all_chunks(): check(chunk.node.cast_shadow==(1 if chunk.lod<=grass.shadow_lod else 0),"Only the nearest level casts grass shadows")
	var first_buffer:MultiMesh=grass.all_chunks()[0].node.multimesh
	var clearing_id:=terrain.clearing_texture.get_instance_id()
	var grass_clearing_id:=terrain.grass_clearing_texture.get_instance_id()
	var grassy_deposits:=0
	for deposit in w.resources:
		var cell:=DataSchema.vector2i_value(deposit.cell)
		if deposit.good=="wood" or cell.x<0 or cell.x>=100 or cell.y<0 or cell.y>=100: continue
		if grass_mask(terrain,Vector2(cell)*2.0+Vector2.ONE)<0.5:
			grassy_deposits+=1
			check(terrain.clearing_image.get_pixel(cell.x+50,cell.y+25).r==1,"Deposits keep rocks clear but allow grass underneath")
	check(grassy_deposits>10,"Grass coverage reaches resource deposits")
	check(grass_mask(terrain,Vector2(w.depot)*2.0+Vector2.ONE)==0,"Supplies allow grass beneath them")
	var fixture:=BuildingData.new()
	fixture.kind="workshop"
	fixture.tile=Vector2i(-30,75)
	w.buildings.append(fixture)
	terrain.update_clearings(w)
	var mask:Image=terrain.clearing_image
	check(mask.get_pixel(20,100).r==1,"Buildings clear grass and rocks in the annex")
	check(grass_mask(terrain,Vector2(-60,150)+Vector2.ONE)==1,"Separate grass mask still clears buildings")
	# Grass grows to within half a metre of the footprint, doors and work spots included.
	var edge:=Vector2(fixture.tile)*2.0
	check(grass_mask(terrain,edge-Vector2(0.2,-1.0))==1 and grass_mask(terrain,edge-Vector2(0.4,-1.0))==0,"Grass reaches to within half a metre of a building")
	for tile in fixture.entry_tiles()+fixture.work_tiles():
		if not Rect2i(fixture.tile,fixture.footprint()).has_point(tile): check(grass_mask(terrain,Vector2(tile)*2.0+Vector2.ONE)==0,"Doors and work spots keep their grass until it is trodden away")
	for tile in fixture.entry_tiles()+fixture.work_tiles(): check(mask.get_pixel(tile.x+50,tile.y+25).r==1,"Entry and work areas remain clear")
	fixture.tile=Vector2i(-20,75)
	terrain.update_clearings(w)
	check(terrain.clearing_image.get_pixel(20,100).r==0,"Relocation restores old decorative area")
	check(terrain.clearing_texture.get_instance_id()==clearing_id,"Clearings reuse the GPU texture")
	check(terrain.grass_clearing_texture.get_instance_id()==grass_clearing_id,"Grass clearings reuse their GPU texture")
	check(grass.all_chunks()[0].node.multimesh==first_buffer,"Structural changes do not rebuild instance buffers")
	check(rocks.material_override.get_shader_parameter("building_clearings")==terrain.clearing_texture,"Rocks keep deposit clearance mask")
	check(grass.material_override.get_shader_parameter("building_clearings")==terrain.grass_clearing_texture,"Grass uses its own building-only clearance mask")
	# Bushes (bush_layer.gd): three kinds in clumps and drifts, clear of the camp, water and
	# trunks, hidden where a building takes the ground, no grass up through them.
	var bush_layer=terrain.get_node("Bushes")
	var Bushes=preload("res://scripts/bush_library.gd")
	var kinds:=[0,0,0]
	var trunks:Array[Vector2]=[]
	for resource in w.resources:
		if resource.good!="wood": continue
		var c:=Definitions.tile_center(DataSchema.vector2i_value(resource.cell))
		trunks.append(Vector2(c.x,c.z))
	var placed_well:=true
	var points:Array[Vector2]=[]
	for bush in bush_layer.bushes:
		kinds[bush.kind]+=1
		var o:Vector3=bush.transform.origin
		var at:=Vector2(o.x,o.z)
		points.append(at)
		if at.distance_to(Field.CAMP)<bush_layer.CAMP_CLEAR or float(terrain.wetness(at.x,at.y))>0.3: placed_well=false
		for t in trunks:
			if t.distance_to(at)<2.99: placed_well=false
	check(bush_layer.bushes.size()>300 and bush_layer.bushes.size()<1500,"Bushes grow across the valley (%d)"%bush_layer.bushes.size())
	check(kinds[Bushes.WISPY]>0 and kinds[Bushes.WISPY]*2<kinds[Bushes.SQUAT] and kinds[Bushes.WISPY]*2<kinds[Bushes.WAIST],"Squat and waist-high bushes, and a few wispy ones (%s)"%str(kinds))
	check(placed_well,"Bushes keep clear of the camp, the water and the trees' trunks")
	# Clumped: evenly spread at this density, about a fifth would have a neighbour within
	# 3.5 m.
	var close:=0
	for i in range(points.size()):
		for j in range(points.size()):
			if i!=j and points[i].distance_to(points[j])<3.5:
				close+=1
				break
	check(close>points.size()*0.45,"Bushes grow in clumps and drifts, not spread evenly (%d of %d have a neighbour within 3.5 m)"%[close,points.size()])
	var instanced:=0
	for batch in bush_layer.batches: instanced+=batch.total_instances
	check(instanced==bush_layer.bushes.size(),"Every bush is drawn by its kind's batch")
	# A standing bush in the map: no grass at its core. Clearing its ground hides it.
	var inside:Dictionary={}
	for bush in bush_layer.bushes:
		var o:Vector3=bush.transform.origin
		if Field.outside_map(o.x,o.z)<-10.0 and o.x>0.0:
			inside=bush
			break
	check(not inside.is_empty() and grass_mask(terrain,Vector2(inside.transform.origin.x,inside.transform.origin.z))>0.5,"No grass grows up through a bush")
	var cleared:Image=terrain.clearing_image.duplicate()
	var o:Vector3=inside.transform.origin
	cleared.set_pixel(floori(o.x/2.0)+50,floori(o.z/2.0)+25,Color.WHITE)
	var cores:Array[Vector3]=bush_layer.update_clearings(cleared)
	var standing:=0
	var slots_fit:=true
	for bush in bush_layer.bushes:
		if not bush.hidden: standing+=1
		if bush.slot>=bush.cell.multimesh.instance_count: slots_fit=false
	check(slots_fit,"Every bush has its own slot in its cell")
	check(bush_layer.bushes[inside.index].hidden and standing==cores.size(),"A bush gives way where a building clears its ground")
	var still:=true
	for core in cores:
		if Vector2(core.x,core.y).distance_to(Vector2(o.x,o.z))<0.01: still=false
	check(still,"A hidden bush clears no grass")
	terrain.update_clearings(w)
	check(grass_mask(terrain,Vector2(o.x,o.z))>0.5,"The bush stands again when its ground is free")
	print("DECORATION_TEST: %d checks, %d failures; grass=%d rocks=%d"%[checks,failures,grass.total_instances,rocks.total_instances])
	quit(failures)
