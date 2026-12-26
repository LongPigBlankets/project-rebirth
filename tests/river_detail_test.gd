extends SceneTree
const Terrain=preload("res://scripts/terrain_layer.gd")
var failures:=0
var checks:=0
func _init() -> void: run.call_deferred()
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func run() -> void:
	var world:=WorldState.new()
	world.create_map()
	var original_water:=world.water_tiles.duplicate(true)
	var original_buildings:=world.buildings.size()
	var original_deposits:int=world.resources.size()
	var terrain:=Terrain.new()
	root.add_child(terrain)
	preload("res://tests/ready_town.gd").bare()
	terrain.build(world)
	var detail=terrain.river_details
	check(world.water_tiles==original_water,"Visual obstacles do not alter water or navigation tiles")
	check(world.buildings.size()==original_buildings and world.resources.size()==original_deposits,"Decoration adds no buildings or deposits")
	check(detail.obstacles.size()>10 and detail.obstacles.size()<400,"River obstacles have a bounded instance budget")
	check(detail.flow_image.get_size()==Vector2i(512,512),"Flow field has fixed 512px resolution")
	check(detail.flow_image.get_format()==Image.FORMAT_RGBAH,"Half-float field costs 2MiB on the GPU")
	var turned:=0.0
	for z in range(0,200,10): turned=maxf(turned,detail.direction_at(Vector2(detail.center_at(z),z)).distance_to(detail.direction_at(Vector2(detail.center_at(z+40),z+40))))
	check(turned>0.1,"Current follows river bends")
	check(terrain.water_material.get_shader_parameter("flow_map")==detail.flow_texture,"Water binds the localized current texture")
	var running:=preload("res://scripts/power_network.gd").flowing_cells(world)
	var deflected:=0
	var slowed:=0
	var turbulent:=0
	var river_speed:=0.0
	var pond_speed:=0.0
	var river_samples:=0
	var pond_samples:=0
	for y in range(0,512,3):
		for x in range(0,512,3):
			var base:Color=detail.base_image.get_pixel(x,y)
			if base.b<0.02: continue
			var flow:Color=detail.flow_image.get_pixel(x,y)
			check(flow.r>=0 and flow.r<=1 and flow.g>=0 and flow.g<=1 and flow.b>0 and flow.b<=1 and flow.a>=0 and flow.a<=1,"Field channels stay finite and bounded")
			check(absf(Vector2(flow.r*2-1,flow.g*2-1).length()-1)<0.005,"Current direction remains normalized")
			if absf(base.r-flow.r)+absf(base.g-flow.g)>0.03: deflected+=1
			if flow.b<base.b*0.8: slowed+=1
			if flow.a>0.1: turbulent+=1
			if running.has(Vector2i(floori(x*detail.PIXEL/2.0),floori(y*detail.PIXEL/2.0))): river_speed+=base.b; river_samples+=1
			else: pond_speed+=base.b; pond_samples+=1
	check(deflected>50,"Current redirects around obstacles")
	check(slowed>50,"Sheltered wakes slow the downstream current")
	check(turbulent>50,"Bow contacts and lee wakes generate localized foam")
	if pond_samples>0: check(river_samples>0 and river_speed/river_samples>pond_speed/pond_samples*2,"Pond stays substantially calmer than river")
	var revision:int=detail.field_revision
	var texture_id:int=detail.flow_texture.get_instance_id()
	var before:PackedByteArray=detail.flow_image.get_data()
	terrain.update_clearings(world)
	check(detail.field_revision==revision,"Unchanged scenery does not rebake the flow field")
	var clearing:=Image.create(175,125,false,Image.FORMAT_R8)
	clearing.fill(Color.WHITE)
	detail.update_clearings(clearing)
	check(detail.flow_image.get_data()==detail.base_image.get_data(),"Cleared obstacles leave no phantom wakes")
	check(detail.field_revision==revision+1,"Structural change rebakes once")
	detail.update_clearings(clearing)
	check(detail.field_revision==revision+1,"Repeated clearance is cached")
	detail.update_clearings(terrain.clearing_image)
	check(detail.flow_image.get_data()==before,"Restoring clearance deterministically restores flow")
	check(detail.flow_texture.get_instance_id()==texture_id,"Rebaking reuses the GPU texture")
	var camera:=Camera3D.new()
	root.add_child(camera)
	camera.position=Vector3(50,500,500)
	camera.look_at(Vector3(50,0,100))
	terrain.update_detail_culling(camera,true)
	for label in ["RiverBoulders","ShoreDriftwood"]:
		var batch=terrain.get_node(label)
		check(batch.stats().active_chunks==0,"Distant "+label+" submit no draws")
		check(batch.material_override.get_shader_parameter("building_clearings")==terrain.clearing_texture,"Debris shares gameplay clearance mask")
		# Boulders are rock_library.gd stones: fine near the camera, coarser with distance.
		var budget:=1500 if label=="RiverBoulders" else 300
		check(batch.full_mesh.get_faces().size()/3<budget,"Each debris instance uses a small mesh")
		# A stone layer (stone_batch.gd) is a batch per shape: chunks share their batch's mesh.
		var parts:Array=batch.batches if "batches" in batch else [batch]
		for part in parts:
			for chunk in part.chunks:
				check(chunk.node.get_child_count()==0,"No per-obstacle physics bodies or processing nodes")
				check(chunk.node.multimesh.mesh==part.full_mesh or chunk.node.multimesh.mesh==part.medium_mesh,"Chunks share obstacle geometry")
				check(chunk.node.material_override==batch.material_override,"Chunks share obstacle material")
	print("RIVER_DETAIL_TEST: %d checks, %d failures; obstacles=%d deflected=%d slowed=%d foam=%d"%[checks,failures,detail.obstacles.size(),deflected,slowed,turbulent])
	quit(failures)
