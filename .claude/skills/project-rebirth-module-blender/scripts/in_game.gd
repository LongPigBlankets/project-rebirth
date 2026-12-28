extends SceneTree
## Puts real buildings with crews and stock into the running game and photographs them at work. Called by module.py play; the argument is a JSON file:
## {"out":folder,"kinds":["id" or "id=recipe"],"heights":{id:metres},"views":{"front":[x,y,z],...}}
const FROM:=Vector2i(62,116) # Clear, level ground on the current map.
const SEARCH:=24
var app
func _init() -> void: run.call_deferred()
func room(w:WorldState,kind:String,near:Vector2i) -> Vector2i:
	for r in SEARCH:
		for y in range(-r,r+1):
			for x in range(-r,r+1):
				if maxi(absi(x),absi(y))==r and w.placement_error(kind,near+Vector2i(x,y),0,-1,true)=="": return near+Vector2i(x,y)
	return Vector2i(-1,-1)
func recipe_for(kind:String,asked:String) -> Dictionary:
	if asked!="": return Definitions.RECIPES.get(asked,{})
	for id in Definitions.BUILDING_TYPES[kind].get("allowed_recipes",[]):
		if Definitions.RECIPES.has(id) and not Definitions.RECIPES[id].get("production",{}).has("line"): return Definitions.RECIPES[id]
	return {}
func run() -> void:
	create_timer(100).timeout.connect(func(): print("TIMED OUT"); quit(1))
	var job:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	root.size=Vector2i(1500,1000); app=load("res://scenes/main.tscn").instantiate(); root.add_child(app); app.speed=0
	var w:WorldState=app.simulation._world; w.research.cheat_unlock_all=true; w.needs_enabled=false; w.apply_research()
	w.resources.clear(); w.elapsed=ceilf(w.elapsed/86400.)*86400.+9.*3600.; w.rebuild_navigation()
	w.stock["electricity"]=500.; w.stock["diesel"]=500.
	var made:=[]; var at:=FROM; var row:=0
	for i in job.kinds.size():
		var spec:PackedStringArray=str(job.kinds[i]).split("="); var kind:=spec[0]
		var tile:=room(w,kind,at)
		if tile.x<0: print("NOT PLACED ",kind," ",w.placement_error(kind,at,0,-1,true)); continue
		var b:BuildingData=w.place_building(kind,tile,0,true)
		if b==null: print("NOT PLACED ",kind); continue
		var size:=b.footprint(); b.under_construction=false; made.append([b,size])
		var r:=recipe_for(kind,spec[1] if spec.size()>1 else "")
		if not r.is_empty():
			if not w.set_recipe(b,r.id): print("RECIPE REFUSED ",kind," ",r.id)
			for c in r.get("consumes",[]):
				var key:String=preload("res://scripts/graded_inventory.gd").key(c.good,int(c.get("min_grade",1)))
				# Steam and heat are never in stock: a neighbour hands them over.
				if c.good=="steam": preload("res://scripts/thermal_pipes.gd").add(b,key,20.,1000*int(c.get("min_grade",1)))
				elif c.good=="heat": b.inventory_buffers[key]=20.
				elif kind=="rolling_mill": w.production_state["hot_cast_"+key]=1000. # The first grade takes ingots only while they glow.
				else: w.stock[key]=1000.
		for work in b.work_tiles():
			var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; w.settlers.append(s); s.job="Work"; s.workplace_id=b.id; s.inside_building=b.id; s.position=Definitions.tile_center(work)
			for d in ["mechanical","digging","metallurgy","chemistry","electrical"]: s.skills[d]=4
		row=maxi(row,size.y); at.x+=size.x+6
		if i%2==1: at=Vector2i(FROM.x,at.y+row+13); row=0
	w.rebuild_navigation(); app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	for n in app.get_children(): if n is CanvasLayer: n.hide()
	app.speed=1
	for i in 150: await process_frame
	for it in made:
		var b:BuildingData=it[0]; var node=app.view.building_nodes.get(b.id); var m=node.find_child("Detailed*_"+b.kind,true,false) if node else null
		print("AT WORK ",b.kind," | ",b.status," | clock ",m.clock if m!=null and "clock" in m else "-"," | click areas ",node.find_children("*","CollisionObject3D",true,false).size() if node else 0)
		var c:=Definitions.tile_center(b.tile)+Vector3(it[1].x-1,0,it[1].y-1)*Definitions.TILE_SIZE*.5; c.y=w.walking_surface_height(c); var tall:float=job.heights.get(b.kind,6.); var h:float=maxf(maxf(it[1].x,it[1].y)*2.1,tall*1.75); var up:=Vector3.UP*maxf(h*.05,tall*.3)
		for view in job.views:
			var v:Array=job.views[view]; var cam:=Camera3D.new(); app.view.add_child(cam); cam.fov=36.; cam.far=900.
			cam.position=c+up+Vector3(v[0],v[1],v[2]).normalized()*h*1.6; cam.look_at(c+up); cam.make_current()
			for i in 14: await process_frame
			RenderingServer.force_draw(false); root.get_texture().get_image().save_jpg("%s/%s_%s.jpg"%[job.out,b.kind,view],.93); cam.queue_free()
	print("DONE ",made.size()); quit()
