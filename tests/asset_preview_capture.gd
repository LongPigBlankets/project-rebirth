extends SceneTree
## Standard review captures, used by tools/asset-preview inside an isolated project copy. Places each
## building on the real map through the game's own view code and photographs it from two opposite
## three-quarter angles and from the strategy camera.
## Arguments after "--": [--kinds a,b,c] [--candidates candidates.json] [--batch-lineup] --out /abs/dir
## Candidates are models not yet in the catalog. Each borrows an existing building kind with the same
## footprint as a stand-in, so grass clearing, ground height and placement rules match, then its visual
## is replaced by the candidate model configured through the candidate's own factory ("stand_in" in the
## spec forces the borrowed kind, e.g. water_wheel for river placement). The lineup shot
## adds the existing buildings listed in the candidate's spec around it. Spec options: "stand_in" (borrowed kind),
## "preview_site": "river_crossing" (placed across the flowing river), and lineup entries {"candidate": id}
## that dress another staged candidate in place. Sizes no catalog building has get a runtime-only stand-in.
const FACTORIES:={"power":"res://scripts/power_factory.gd","retort":"res://scripts/retort_factory.gd","workshop":"res://scripts/workshop_factory.gd"}
# Stand-ins with plain visuals come first; any kind with a matching footprint works.
const STAND_INS:=["retort","coking_furnace","piston_chamber","storage","process_chamber","boiler","workshop","advanced_workshop","tent","furnace","pump","oven","armoury"]
var app
var w:WorldState
var by_id:={}
var runtime_metrics:={}
const Pose=preload("res://scripts/module_pose_model.gd")
const Assembly=preload("res://scripts/module_assembly.gd")
func _init() -> void: run.call_deferred()
func arg(name:String,fallback:String) -> String:
	var args:=OS.get_cmdline_user_args()
	var index:=args.find("--"+name)
	return args[index+1] if index>=0 and index+1<args.size() else fallback
func capture(path:String) -> void:
	for i in range(8): await process_frame
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png(path)
## Building-only mask for the legibility and ladder tests: the same camera with every surface of the building
## swapped for unshaded magenta, which nothing else on the map comes near. Comparing a shown and a hidden frame
## does not work here, because the swaying grass differs between any two frames. White on black, beside the capture.
func capture_mask(path:String,visual:Node3D) -> void:
	var flat:=StandardMaterial3D.new()
	flat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED; flat.albedo_color=Color(1,0,1); flat.disable_fog=true
	var meshes:=visual.find_children("*","GeometryInstance3D",true,false)
	var overrides:=[]
	for mesh in meshes: overrides.append(mesh.material_override); mesh.material_override=flat
	for i in range(4): await process_frame
	RenderingServer.force_draw(false)
	var shown:=root.get_texture().get_image()
	for i in range(meshes.size()): meshes[i].material_override=overrides[i]
	var mask:=Image.create(shown.get_width(),shown.get_height(),false,Image.FORMAT_L8)
	for y in range(shown.get_height()):
		for x in range(shown.get_width()):
			var c:=shown.get_pixel(x,y)
			if c.r>.55 and c.b>.55 and c.g<minf(c.r,c.b)*.6: mask.set_pixel(x,y,Color.WHITE)
	mask.save_png(path)
func find_site(kind:String,turn_choices:Array=[0,1,2,3],anchors:Array=[]) -> Dictionary:
	# Water wheels need the river bank; everything else searches the cleared meadow.
	if anchors.is_empty(): anchors=[Vector2i(28,35)] if kind=="water_wheel" else [Vector2i(38,34),Vector2i(42,42),Vector2i(34,44)]
	for anchor in anchors:
		for radius in range(16):
			for dy in range(-radius,radius+1):
				for dx in range(-radius,radius+1):
					if maxi(absi(dx),absi(dy))!=radius: continue
					for turns in turn_choices:
						var tile:Vector2i=anchor+Vector2i(dx,dy)
						if w.placement_error(kind,tile,turns,-1,true).is_empty(): return {"tile":tile,"turns":turns}
	return {}
func stand_in(footprint:Vector2i) -> Dictionary:
	var kinds:Array=STAND_INS.duplicate()
	for kind in Definitions.BUILDINGS:
		if kind not in kinds: kinds.append(kind)
	for kind in kinds:
		if not Definitions.BUILDINGS.has(kind): continue
		var size:Vector2i=Definitions.BUILDINGS[kind].size
		if size==footprint: return {"kind":kind,"turns":0}
		if Vector2i(size.y,size.x)==footprint: return {"kind":kind,"turns":1}
	return {}
func publish() -> void:
	w.industry.tick(w)
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1); app.view.update_people()
func dress(proxy:BuildingData,candidate:Dictionary) -> bool:
	# Hide the stand-in's own visuals (model, labels, lights) and mount the candidate model instead.
	var node:Node3D=app.view.building_nodes.get(proxy.id)
	if node==null: return false
	for child in node.get_children():
		if child is Node3D and not (child is StaticBody3D): child.visible=false
	var scene:=load(str(candidate.glb)) as PackedScene
	if scene==null: push_error("Candidate model did not load: "+str(candidate.glb)); return false
	var model:Node3D=scene.instantiate()
	model.name="Candidate_"+str(candidate.id)
	load(FACTORIES[str(candidate.factory)]).configure(model,str(candidate.get("industry",candidate.get("category","metallurgy"))))
	Pose.bind(model,candidate)
	if candidate.get("kind","") in ["attachment","slot_section"]:
		var mounting:Dictionary=candidate.preview_mount
		var host_spec:Dictionary=by_id[str(mounting.host)]
		var host:Node3D=load(str(host_spec.glb)).instantiate()
		load(FACTORIES[str(host_spec.factory)]).configure(host,str(host_spec.get("industry","metallurgy")))
		var errors:=Assembly.mount(host,host_spec,model,candidate,str(mounting.socket))
		if not errors.is_empty(): push_error(str(errors)); model.free(); host.free(); return false
		host.name="Candidate_"+str(candidate.id); node.add_child(host)
	else:
		model.rotation.y=-int(candidate.get("turns",0))*PI*.5
		node.add_child(model)
	return true
func render_count(info:Viewport.RenderInfo) -> int:
	return root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,info)+root.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW,info)

func measure_runtime(candidate:Dictionary,model:Node3D) -> bool:
	var samples:Array[float]=[]; var draws:Array[float]=[]; var primitives:Array[float]=[]
	for i in range(10): await process_frame
	var before:=Time.get_ticks_usec()
	for i in range(60):
		await process_frame
		var now:=Time.get_ticks_usec(); samples.append(float(now-before)/1000.0); before=now
		draws.append(render_count(Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
		primitives.append(render_count(Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME))
	samples.sort(); draws.sort(); primitives.sort()
	RenderingServer.force_draw(false)
	var scene_draws:=render_count(Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME); model.visible=false
	for i in range(8): await process_frame
	RenderingServer.force_draw(false)
	var hidden_draws:=render_count(Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME); model.visible=true
	var values:={"frame_p50_ms":samples[30],"frame_p95_ms":samples[56],"scene_draw_calls_max":scene_draws,"visible_draw_call_delta":scene_draws-hidden_draws,
		"scene_primitives_max":primitives[-1],"texture_memory_bytes":Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED),
		"draw_measurement":"viewport counters after explicit visible/hidden renders","visible_draws":scene_draws,"hidden_draws":hidden_draws,
		"samples":60,"renderer":RenderingServer.get_current_rendering_method(),"device":RenderingServer.get_video_adapter_name(),"viewport":[1600,900],
		"scope":"single asset (mounted parts include host) in real paused scene at strategy view; frame intervals include vsync; scene cost is not per-asset GPU time"}
	var passed:bool=float(values.visible_draw_call_delta)>0
	if not passed: push_error("Invalid visible/hidden draw measurement for "+str(candidate.id))
	for key in candidate.get("runtime_budget",{}):
		if not values.has(key) or float(values[key])>float(candidate.runtime_budget[key]): passed=false; push_error("Runtime budget exceeded: "+str(candidate.id)+" "+str(key))
	values["budget"]=candidate.get("runtime_budget",{}); values["budget_status"]="measured_only" if values.budget.is_empty() else ("passed" if passed else "failed"); values["passed"]=passed; runtime_metrics[str(candidate.id)]=values
	return passed
func synthetic_kind(candidate:Dictionary) -> String:
	# A runtime-only building type with the candidate's footprint, for sizes no catalog building has.
	var kind:="candidate_"+str(candidate.id)
	if Definitions.BUILDING_TYPES.has(kind): return kind
	var size:=Vector2i(int(candidate.footprint[0]),int(candidate.footprint[1]))
	var type:Dictionary=Definitions.BUILDING_TYPES["storage"].duplicate(true)
	type.footprint=[size.x,size.y]; type.ports=[]; type.module=false; type.allowed_recipes=[]
	Definitions.BUILDING_TYPES[kind]=type
	var view:Dictionary=Definitions.BUILDINGS["storage"].duplicate(true)
	view.size=size; view.name=str(candidate.get("name",candidate.id))
	Definitions.BUILDINGS[kind]=view
	return kind
func force_place(kind:String,tile:Vector2i,turns:int) -> BuildingData:
	# Preview-only placement that skips placement rules (water, access tiles, overlap).
	var b:=BuildingData.new()
	b.id=w.next_id; w.next_id+=1
	b.kind=kind; b.under_construction=false; b.status="Unstaffed"
	b.current_recipe=str(Definitions.recipe_for(kind).get("id",""))
	b.hp=DataSchema.normalize("building_type",Definitions.BUILDING_TYPES[kind]).max_hp
	b.display_name=Definitions.BUILDINGS[kind].name
	b.tile=tile; b.quarter_turns=turns
	w.buildings.append(b); w.rebuild_navigation()
	return b
func area_clear(rect:Rect2i,margin:int) -> bool:
	var grown:=rect.grow(margin)
	if not Definitions.map_region().encloses(grown): return false
	for b in w.buildings:
		if Rect2i(b.tile,b.footprint()).intersects(grown): return false
	for y in range(grown.position.y,grown.end.y):
		for x in range(grown.position.x,grown.end.x):
			if w.water_tiles.has(Vector2i(x,y)): return false
	return true
func free_land_site(size:Vector2i,anchors:Array) -> Vector2i:
	if anchors.is_empty(): anchors=[Vector2i(38,34),Vector2i(42,42),Vector2i(34,44)]
	for margin in [4,0]:
		for anchor in anchors:
			for radius in range(16):
				for dy in range(-radius,radius+1):
					for dx in range(-radius,radius+1):
						if maxi(absi(dx),absi(dy))!=radius: continue
						var tile:Vector2i=anchor+Vector2i(dx,dy)
						if area_clear(Rect2i(tile,size),margin): return tile
	return Vector2i(-1,-1)
func river_site(size:Vector2i) -> Vector2i:
	# A crossing of the flowing river along X, banks at both ends where possible. Buildings narrower
	# than 4 tiles (a turbine under a dam) take a 4-wide crossing and sit one tile in from the west.
	var width:=maxi(size.x,4)
	var flowing:Dictionary=preload("res://scripts/power_network.gd").flowing_cells(w)
	var region:=Definitions.map_region()
	var best:=Vector2i(-1,-1); var best_score:=-1.0
	for y in range(region.position.y,region.end.y-size.y):
		for x in range(region.position.x,region.end.x-width):
			var score:=0.0; var ok:=true
			for row in range(size.y):
				var wet:=0
				for i in range(1,width-1):
					if flowing.has(Vector2i(x+i,y+row)): wet+=1
				if wet==0: ok=false; break
				score+=wet
				for end in [x,x+width-1]:
					if not w.water_tiles.has(Vector2i(end,y+row)): score+=2
				for bay in [x+1,x+2]:
					if flowing.has(Vector2i(bay,y+row)): score+=1
			if not ok: continue
			score-=Vector2(x,y).distance_to(Vector2(28,35))*.01
			if score>best_score: best_score=score; best=Vector2i(x,y)
	if best.x<0: return best
	return best if size.x>=4 else best+Vector2i(1,0)
func place_candidate(candidate:Dictionary,anchors:Array=[]) -> BuildingData:
	if candidate.get("kind","") in ["attachment","slot_section"]: return place_candidate(by_id[str(candidate.preview_mount.host)],anchors)
	var footprint:=Vector2i(int(candidate.footprint[0]),int(candidate.footprint[1]))
	if str(candidate.get("preview_site",""))=="river_crossing":
		var crossing:=river_site(footprint)
		if crossing.x<0: push_error("No river crossing for candidate "+str(candidate.id)); return null
		return force_place(synthetic_kind(candidate),crossing,0)
	var proxy:=stand_in(footprint)
	# A spec may name its stand-in when placement matters, e.g. water_wheel for the river bank.
	if not str(candidate.get("stand_in","")).is_empty(): proxy={"kind":str(candidate.stand_in),"turns":0}
	if proxy.is_empty():
		var free:=free_land_site(footprint,anchors)
		if free.x<0: push_error("No free land for candidate "+str(candidate.id)); return null
		return force_place(synthetic_kind(candidate),free,0)
	var site:=find_site(proxy.kind,[proxy.turns],anchors)
	if site.is_empty(): push_error("No valid site for candidate "+str(candidate.id)); return null
	return w.place_building(proxy.kind,site.tile,site.turns,true)
func model_bounds(node:Node) -> AABB:
	var result:=AABB()
	if node is MeshInstance3D and not str(node.name).ends_with("_medium") and not str(node.name).ends_with("_far"):
		result=node.global_transform*node.get_aabb()
	for child in node.get_children():
		var box:=model_bounds(child)
		if box.size!=Vector3.ZERO: result=box if result.size==Vector3.ZERO else result.merge(box)
	return result
func subject_bounds(b:BuildingData) -> AABB:
	return model_bounds(app.view.building_nodes[b.id])
func aim(b:BuildingData,yaw:float,tilt:float,distance:float) -> void:
	var bounds:=subject_bounds(b)
	# Tall candidates must be centred on their actual near geometry; low assets
	# keep the established camera framing and strategy distance.
	app.camera_target=b.world_position()+Vector3(0,1.0,0)
	if bounds.size.y>6.0:
		app.camera_target=bounds.get_center()
		distance=maxf(distance,bounds.size.length()*.5/sin(deg_to_rad(21.0))*1.08)
	app.yaw=yaw; app.tilt=tilt; app.distance=distance; app._update_camera()
func frame(buildings:Array,yaw:float,tilt:float,margin:float) -> void:
	var lo:=Vector2(1e9,1e9); var hi:=Vector2(-1e9,-1e9); var bounds:=AABB()
	for b in buildings:
		var top_left:Vector2=Vector2(b.tile)*Definitions.TILE_SIZE
		var bottom_right:Vector2=Vector2(b.tile+b.footprint())*Definitions.TILE_SIZE
		lo=lo.min(top_left); hi=hi.max(bottom_right)
		var box:=subject_bounds(b)
		bounds=box if bounds.size==Vector3.ZERO else bounds.merge(box)
	var centre:=(lo+hi)*.5; var extent:=(hi-lo).length()
	app.camera_target=Vector3(centre.x,1.0,centre.y); app.distance=extent*.8+margin
	if bounds.size.y>6.0:
		app.camera_target=bounds.get_center()
		app.distance=maxf(app.distance,bounds.size.length()*.5/sin(deg_to_rad(21.0))*1.08)
	app.yaw=yaw; app.tilt=tilt; app._update_camera()
func views(b:BuildingData) -> Array:
	var reach:=float(maxi(b.footprint().x,b.footprint().y))*Definitions.TILE_SIZE
	return [["sw",-.65,.50,reach*1.1+3.5],["ne",-.65+PI,.50,reach*1.1+3.5],["strategy",-.65,.60,reach*2.2+12.0]]
func run() -> void:
	var kinds:=arg("kinds","").split(",",false)
	var candidates:Array=[]
	var candidates_path:=arg("candidates","")
	if not candidates_path.is_empty():
		var parsed=JSON.parse_string(FileAccess.get_file_as_string(candidates_path))
		if parsed is Array: candidates=parsed
		else: push_error("Candidates file is not a JSON array: "+candidates_path)
		for c in candidates: by_id[str(c.id)]=c
	var out:=arg("out","/private/tmp/rebirth-asset-preview/")
	if not out.ends_with("/"): out+="/"
	DirAccess.make_dir_recursive_absolute(out)
	root.size=Vector2i(1600,900); root.content_scale_size=Vector2i(1600,900)
	root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	w=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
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
		var site:=find_site(kind)
		if site.is_empty(): failures+=1; push_error("No valid site for "+kind); continue
		var b:BuildingData=w.place_building(kind,site.tile,site.turns,true)
		publish()
		for view in views(b):
			aim(b,view[1],view[2],view[3])
			await capture("%s%s-%s.png"%[out,kind,view[0]])
			if view[0]=="strategy": await capture_mask("%s%s-strategy-mask.png"%[out,kind],app.view.building_nodes[b.id])
		if not await measure_runtime({"id":kind},app.view.building_nodes[b.id]): failures+=1
		captured+=1
		w.buildings.erase(b); w.rebuild_navigation()
	for candidate in candidates:
		var proxy:=place_candidate(candidate)
		if proxy==null: failures+=1; continue
		publish()
		if not dress(proxy,candidate): failures+=1; w.buildings.erase(proxy); w.rebuild_navigation(); continue
		for view in views(proxy):
			aim(proxy,view[1],view[2],view[3])
			await capture("%s%s-%s.png"%[out,candidate.id,view[0]])
			if view[0]!="ne":
				var subject:Node3D=app.view.building_nodes[proxy.id].get_node("Candidate_"+str(candidate.id))
				if candidate.get("kind","") in ["attachment","slot_section"]: subject=subject.find_child("Candidate_"+str(candidate.id),true,false)
				await capture_mask("%s%s-%s-mask.png"%[out,candidate.id,view[0]],subject)
		var visual:Node3D=app.view.building_nodes[proxy.id].get_node("Candidate_"+str(candidate.id))
		if not await measure_runtime(candidate,visual): failures+=1
		if candidate.get("motion","")=="animated":
			var driver:Node=visual.find_child("ModulePose",true,false)
			if driver==null: failures+=1; push_error("No pose driver for "+str(candidate.id))
			else:
				for state in ["active","idle","blocked","disabled","construction"]:
					for i in range(5):
						driver.sync(float(i)/4.0,state)
						await capture("%s%s-phase-%s-%d.png"%[out,candidate.id,state,i])
				driver.sync(0,"idle")
		# Lineup: the existing buildings this candidate sits beside in play, placed relative to its tile.
		var neighbours:Array=[]
		var dressed:Array=[]
		for entry in candidate.get("lineup",[]):
			var tile:Vector2i=proxy.tile+Vector2i(int(entry.offset[0]),int(entry.offset[1]))
			var turns:=int(entry.get("turns",0))
			if entry.has("candidate"):
				# Another staged candidate (pass it with --also), e.g. a turbine under a dam.
				var other:Dictionary=by_id.get(str(entry.candidate),{})
				if other.is_empty(): push_warning("Lineup candidate %s is not staged; pass it with --also"%entry.candidate); continue
				var placed:=force_place(synthetic_kind(other),tile,turns)
				neighbours.append(placed); dressed.append([placed,other])
				continue
			var kind:=str(entry.kind)
			var error:String=w.placement_error(kind,tile,turns,-1,true)
			if not error.is_empty(): push_warning("Lineup %s placed despite placement rules at %s: %s"%[kind,tile,error])
			neighbours.append(w.place_building(kind,tile,turns,true) if error.is_empty() else force_place(kind,tile,turns))
		publish()
		dress(proxy,candidate)
		for pair in dressed: dress(pair[0],pair[1])
		frame([proxy]+neighbours,-.65,.55,5.0)
		await capture("%s%s-lineup.png"%[out,candidate.id])
		captured+=1
		for b in neighbours+[proxy]: w.buildings.erase(b)
		w.rebuild_navigation()
	if "--batch-lineup" in OS.get_cmdline_user_args() and candidates.size()>1:
		var placed:Array=[]
		var pairs:Array=[]
		for candidate in candidates:
			var proxy:=place_candidate(candidate,[Vector2i(40,38),Vector2i(36,46),Vector2i(46,32)])
			if proxy==null: failures+=1; continue
			placed.append(proxy); pairs.append([proxy,candidate])
			w.rebuild_navigation()
		publish()
		for pair in pairs: dress(pair[0],pair[1])
		frame(placed,-.65,.50,10.0)
		await capture(out+"batch-lineup-sw.png")
		frame(placed,-.65,.72,24.0)
		await capture(out+"batch-lineup-strategy.png")
	var metric_file:=FileAccess.open(out+"runtime.json",FileAccess.WRITE)
	metric_file.store_string(JSON.stringify(runtime_metrics,"\t")); metric_file.close()
	print("ASSET_PREVIEW_CAPTURE: %d captured, %d failures"%[captured,failures]); quit(1 if failures else 0)
