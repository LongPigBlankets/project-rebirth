extends SceneTree
## Standard review captures for any placeable building kind, used by tools/asset-preview inside an
## isolated project copy. Places each kind on the real map through the game's own view code and
## photographs it from two opposite three-quarter angles and from the strategy camera.
## Arguments after "--": --kinds a,b,c --out /absolute/folder
var app
func _init() -> void: run.call_deferred()
func arg(name:String,fallback:String) -> String:
	var args:=OS.get_cmdline_user_args()
	var index:=args.find("--"+name)
	return args[index+1] if index>=0 and index+1<args.size() else fallback
func capture(path:String) -> void:
	for i in range(8): await process_frame
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png(path)
func find_site(w,kind:String) -> Dictionary:
	# Water wheels need the river bank; everything else searches the cleared meadow.
	var anchors:Array=[Vector2i(28,35)] if kind=="water_wheel" else [Vector2i(38,34),Vector2i(42,42),Vector2i(34,44)]
	for anchor in anchors:
		for radius in range(8):
			for dy in range(-radius,radius+1):
				for dx in range(-radius,radius+1):
					if maxi(absi(dx),absi(dy))!=radius: continue
					for turns in range(4):
						var tile:Vector2i=anchor+Vector2i(dx,dy)
						if w.placement_error(kind,tile,turns,-1,true).is_empty(): return {"tile":tile,"turns":turns}
	return {}
func run() -> void:
	var kinds:=arg("kinds","").split(",",false)
	var out:=arg("out","/private/tmp/rebirth-asset-preview/")
	if not out.ends_with("/"): out+="/"
	DirAccess.make_dir_recursive_absolute(out)
	root.size=Vector2i(1600,900); root.content_scale_size=Vector2i(1600,900)
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var region:=Rect2i(25,28,30,24)
	for resource in w.resources:
		if region.has_point(resource.cell): resource.quantity=0; resource.exhausted=true
	for y in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var failures:=0
	var captured:=0
	w.elapsed=9*3600
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,30)
	app.camera_controller.input_blocked=true; app.camera_controller.height_sampler=Callable(); app.ui.hide(); app.view.selection.hide()
	# One building at a time on the same site, so every capture shows only the asset under review.
	for kind in kinds:
		if not Definitions.BUILDING_TYPES.has(kind): failures+=1; push_error("Unknown building kind "+kind); continue
		var site:=find_site(w,kind)
		if site.is_empty(): failures+=1; push_error("No valid site for "+kind); continue
		var b:BuildingData=w.place_building(kind,site.tile,site.turns,true)
		w.industry.tick(w)
		app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1); app.view.update_people()
		var reach:=float(maxi(b.footprint().x,b.footprint().y))*Definitions.TILE_SIZE
		for view in [["sw",-.65,.50,reach*1.1+3.5],["ne",-.65+PI,.50,reach*1.1+3.5],["strategy",-.65,.60,reach*2.2+12.0]]:
			app.camera_target=b.world_position()+Vector3(0,1.0,0); app.yaw=view[1]; app.tilt=view[2]; app.distance=view[3]; app._update_camera()
			await capture("%s%s-%s.png"%[out,kind,view[0]])
		captured+=1
		w.buildings.erase(b); w.rebuild_navigation()
	print("ASSET_PREVIEW_CAPTURE: %d kinds captured, %d failures"%[captured,failures]); quit(1 if failures else 0)
