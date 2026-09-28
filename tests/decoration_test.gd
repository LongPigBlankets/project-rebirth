extends SceneTree
const Terrain=preload("res://scripts/terrain_layer.gd")
const Batch=preload("res://scripts/detail_batch.gd")
const Meadow=preload("res://scripts/meadow_details.gd")
var failures:=0
var checks:=0
func _init() -> void: run.call_deferred()
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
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
	var grass=terrain.get_node("MeadowTufts")
	var rocks=terrain.get_node("FieldRocks")
	check(grass.total_instances>220000 and grass.total_instances<290000,"Terrain-aware fields have a bounded instance budget")
	check(rocks.total_instances>500 and rocks.total_instances<1600,"Extra rocks have a bounded instance budget")
	check(grass.full_mesh.get_faces().size()/3==56,"Full field tuft uses 24 blades / 56 triangles")
	check(grass.medium_mesh.get_faces().size()/3==8,"Medium grass preserves eight blades with 86% fewer triangles")
	check(grass.far_mesh.get_faces().size()/3==4,"Far fields use four triangles instead of disappearing")
	# Pinned layout: rocks draw every random value before filtering, so neither grass
	# density nor a moved shoreline reshuffles the rest of the scatter.
	check(rocks.total_instances==1069,"Grass density does not reshuffle existing rocks")
	var occupied:Dictionary={}
	var camp_coverage:=0
	# Validate source transforms; the headless dummy renderer does not support
	# reading instance transforms back from a MultiMesh buffer.
	# Candidate coverage stays continuous; the material map intentionally thins survivors.
	for transform in Meadow.grass_positions(terrain,false):
		var p:Vector3=transform.origin
		if Vector2(p.x-100,p.z-100).length()<4: camp_coverage+=1
		if p.x>=80 and p.x<90 and p.z>=110 and p.z<120:
			occupied[Vector2i(floori(p.x*2),floori(p.z*2))]=true
	check(occupied.size()==400,"Dry field has one tuft in every half-metre cell, without noise holes")
	check(camp_coverage>180,"Starting supplies no longer have a hard-coded bare circle")
	var near_vertices:PackedVector3Array=grass.full_mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var mid_vertices:PackedVector3Array=grass.medium_mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	check(near_vertices.slice(0,mid_vertices.size())==mid_vertices,"Medium LOD preserves identical surviving blades")
	var far_vertices:PackedVector3Array=grass.far_mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	check(mid_vertices.slice(0,far_vertices.size())==far_vertices,"Far LOD preserves identical surviving blades")
	check(rocks.full_mesh.get_faces().size()/3<=100,"Rock instances remain low-poly")
	check(grass.full_mesh.get_aabb().size.y>0.5,"Grass is physically taller")
	check(grass.full_mesh.surface_get_arrays(0)==Meadow.grass_mesh(true).surface_get_arrays(0),"Grass mesh generation is deterministic")
	var annex:=0
	for batch in terrain.detail_batches:
		var counted:=0
		for chunk in batch.chunks:
			var node:MultiMeshInstance3D=chunk.node
			counted+=node.multimesh.instance_count
			check(node.multimesh.mesh==batch.full_mesh,"Cells share mesh resources")
			check(node.material_override==batch.material_override,"Cells share material resources")
			check(node.get_child_count()==0,"Decorations have no bodies or per-instance nodes")
			if batch==grass and node.position.x<0: annex+=node.multimesh.instance_count
		check(counted==batch.total_instances,"Partitioning preserves every instance")
	check(annex>5000,"Western annex receives grass too")
	var camera:=Camera3D.new()
	root.add_child(camera)
	camera.fov=42
	camera.position=Vector3(100,14,114)
	camera.look_at(Vector3(100,0,100))
	terrain.update_detail_culling(camera,true)
	var near_stats:Dictionary=grass.stats()
	check(near_stats.active_instances>0 and near_stats.active_instances<grass.total_instances*0.30,"Close camera activates less than 30% of grass cells including the safety margin")
	camera.position=Vector3(100,80,170)
	camera.look_at(Vector3(100,0,100))
	terrain.update_detail_culling(camera,true)
	var medium_count:=0
	for chunk in grass.chunks:
		if chunk.node.visible and chunk.lod==1: medium_count+=1
	check(medium_count>0,"Medium camera switches visible cells to cheap mesh")
	camera.position=Vector3(100,220,250)
	camera.look_at(Vector3(100,0,100))
	terrain.update_detail_culling(camera,true)
	check(grass.stats().active_chunks>0,"Far zoom retains visible field silhouettes")
	for chunk in grass.chunks:
		if chunk.node.visible: check(chunk.lod==2,"Wide overview uses only four-triangle tufts")
	camera.position=Vector3(100,25,160)
	camera.look_at(Vector3(100,0,105))
	terrain.update_detail_culling(camera,true)
	var distant_visible:=0
	for chunk in grass.chunks:
		if chunk.node.visible and camera.position.distance_to(chunk.center)-chunk.radius>105: distant_visible+=1
	check(distant_visible>0,"Tilted view cone retains visible grass beyond the former 105m circle")
	check(grass.material_override.get_shader_parameter("lod_camera_position")==camera.global_position,"Shadow and colour passes share main-camera LOD position")
	check(grass.material_override.get_shader_parameter("lod_camera_forward")==-camera.global_basis.z,"Shadow and colour passes share the angled view direction")
	camera.far=10000
	camera.position=Vector3(100,4000,4000)
	camera.look_at(Vector3(100,0,100))
	terrain.update_detail_culling(camera,true)
	check(grass.stats().active_chunks==0,"Subpixel grass still stops submitting geometry")
	camera.far=4000
	# A camera looking away must not retain stale batches after a fast turn.
	camera.position=Vector3(100,20,120)
	camera.look_at(Vector3(100,20,2000))
	terrain.update_detail_culling(camera,true)
	for chunk in grass.chunks:
		if chunk.node.visible:
			check(Batch.sphere_in_view(camera.global_transform.affine_inverse()*chunk.center,chunk.radius,camera.get_camera_projection(),camera.near,camera.far),"Every retained cell intersects the expanded frustum")
	grass.cast_shadow=0
	for chunk in grass.chunks: check(chunk.node.cast_shadow==0,"Small-caster switch reaches every cell")
	grass.cast_shadow=1
	for chunk in grass.chunks: check(chunk.node.cast_shadow==1,"Small-caster switch is reversible")
	var first_buffer:MultiMesh=grass.chunks[0].node.multimesh
	var clearing_id:=terrain.clearing_texture.get_instance_id()
	var grass_clearing_id:=terrain.grass_clearing_texture.get_instance_id()
	var grassy_deposits:=0
	for deposit in w.resources:
		var cell:=DataSchema.vector2i_value(deposit.cell)
		if deposit.good=="wood" or cell.x<0 or cell.x>=100 or cell.y<0 or cell.y>=100: continue
		if terrain.grass_clearing_image.get_pixel(cell.x+50,cell.y+25).r<0.5:
			grassy_deposits+=1
			check(terrain.clearing_image.get_pixel(cell.x+50,cell.y+25).r==1,"Deposits keep rocks clear but allow grass underneath")
	check(grassy_deposits>10,"Grass coverage reaches resource deposits")
	check(terrain.grass_clearing_image.get_pixel(w.depot.x+50,w.depot.y+25).r==0,"Supplies allow grass beneath them")
	var fixture:=BuildingData.new()
	fixture.kind="workshop"
	fixture.tile=Vector2i(-30,75)
	w.buildings.append(fixture)
	terrain.update_clearings(w)
	var mask:Image=terrain.clearing_image
	check(mask.get_pixel(20,100).r==1,"Buildings clear grass and rocks in the annex")
	check(terrain.grass_clearing_image.get_pixel(20,100).r==1,"Separate grass mask still clears buildings")
	for tile in fixture.entry_tiles()+fixture.work_tiles(): check(mask.get_pixel(tile.x+50,tile.y+25).r==1,"Entry and work areas remain clear")
	fixture.tile=Vector2i(-20,75)
	terrain.update_clearings(w)
	check(terrain.clearing_image.get_pixel(20,100).r==0,"Relocation restores old decorative area")
	check(terrain.clearing_texture.get_instance_id()==clearing_id,"Clearings reuse the GPU texture")
	check(terrain.grass_clearing_texture.get_instance_id()==grass_clearing_id,"Grass clearings reuse their GPU texture")
	check(grass.chunks[0].node.multimesh==first_buffer,"Structural changes do not rebuild instance buffers")
	check(rocks.material_override.get_shader_parameter("building_clearings")==terrain.clearing_texture,"Rocks keep deposit clearance mask")
	check(grass.material_override.get_shader_parameter("building_clearings")==terrain.grass_clearing_texture,"Grass uses its own building-only clearance mask")
	print("DECORATION_TEST: %d checks, %d failures; grass=%d rocks=%d"%[checks,failures,grass.total_instances,rocks.total_instances])
	quit(failures)
