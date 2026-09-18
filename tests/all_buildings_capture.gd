extends SceneTree
## Places every catalog building that accepts scenario placement on a grid and captures fixed views.
## Used to compare renders before and after an asset-pipeline change (texture de-duplication, shell repaint).
## Output directory: REBIRTH_CAPTURE_OUT (default /private/tmp/rebirth-all-buildings).
var app
var out:String
func _init() -> void: run.call_deferred()
func shot(label:String,target:Vector3,distance:float) -> void:
	app.camera_target=target; app.distance=distance; app.tilt=0.85; app.yaw=0.3; app._update_camera()
	for i in range(12):
		await process_frame
		RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png(out+"/"+label+".png")
func run() -> void:
	out=OS.get_environment("REBIRTH_CAPTURE_OUT"); if out.is_empty(): out="/private/tmp/rebirth-all-buildings"
	DirAccess.make_dir_recursive_absolute(out)
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.mode=Window.MODE_WINDOWED; root.size=Vector2i(1920,1080)
	root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var region:=Rect2i(20,14,80,60)
	for r in w.resources:
		if region.has_point(r.cell): r.quantity=0; r.exhausted=true
	for y in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var kinds:Array=Definitions.BUILDINGS.keys(); kinds.sort()
	# REBIRTH_CAPTURE_KINDS=a,b,c places only those kinds and adds one close shot of each.
	var only:=OS.get_environment("REBIRTH_CAPTURE_KINDS")
	if not only.is_empty(): kinds=Array(only.split(","))
	var placed:Array=[]; var skipped:Array=[]
	var free:Array=[]
	for i in range(72): free.append(i)
	var slot:=0
	for kind in kinds:
		var done:=false
		for i in free:
			var tile:=Vector2i(24+(i%9)*8,18+(i/9)*8)
			if w.placement_error(kind,tile,0,-1,true)=="" and w.place_building(kind,tile,0,true)!=null:
				placed.append(kind); free.erase(i); slot=maxi(slot,i+1); done=true; break
		if not done: skipped.append(kind+": "+w.placement_error(kind,Vector2i(24,18),0,-1,true))
	print("ALL_BUILDINGS placed ",placed.size()," skipped ",skipped)
	w.elapsed=11*3600; w.industry.rebuild(w)
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.ui.hide(); app.camera_controller.input_blocked=true; app.view.selection.hide()
	app.view.map_layer.get_node("Terrain/MeadowTufts").material_override.set_shader_parameter("motion_time",5.)
	if not only.is_empty():
		for b in w.buildings:
			if b.kind in kinds: await shot("close_"+b.kind,Definitions.tile_center(b.tile)+Vector3(b.footprint().x,0,b.footprint().y),26)
	var rows:int=(slot+8)/9
	for row in range(rows):
		for half in range(2):
			await shot("row%d_%s"%[row,"w" if half==0 else "e"],Vector3(2*(24+(16 if half==0 else 52)),0,2*(18+row*8+2)),62)
	await shot("overview",Vector3(2*(24+34),0,2*(18+rows*4)),210)
	print("ALL_BUILDINGS_DONE ",out)
	app.queue_free(); await process_frame; quit(0)
