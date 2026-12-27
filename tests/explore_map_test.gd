extends SceneTree
## The player can look round the whole map: pan north, east, south and west from the camp to the edge of the world and always have land or water
## under the view, find rivers and hills on the way, and be stopped at the edge instead of flying off it. No place is written down here, so the
## map can change freely. With a window open (AGENT_GODOT_WINDOW=1) every stop is also photographed and must not come out blank;
## EXPLORE_OUT=<folder> keeps the pictures.
const Elevation=preload("res://scripts/terrain_elevation.gd")
const Spurs=preload("res://scripts/ridge_spurs.gd")
const Extent=preload("res://scripts/world_extent.gd")
## Screen direction of the pan, the key that does the same, and which way the ground should move (x east, y south) when north is up.
const WAYS:={"north":[Vector2(0,-1),KEY_W,Vector2(0,-1)],"south":[Vector2(0,1),KEY_S,Vector2(0,1)],"west":[Vector2(-1,0),KEY_A,Vector2(-1,0)],"east":[Vector2(1,0),KEY_D,Vector2(1,0)]}
## Stops on the way to the edge: close together near the camp, further apart beyond.
const STOPS:=[0.0,60.0,150.0,300.0,600.0,1200.0,2400.0,4800.0,9600.0,19200.0]
var checks:=0
var failures:=0
var app
var windowed:=DisplayServer.get_name()!="headless"
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()

func pan(way:Vector2) -> void:
	var event:=InputEventPanGesture.new(); event.delta=way; event.position=root.get_visible_rect().size/2; root.push_input(event)
func at() -> Vector2: return Vector2(app.camera_target.x,app.camera_target.z)
func start(range_m:float) -> void:
	app.camera_controller.survey(home,0.0,0.85,range_m)
var home:Vector2

## What lies under a grid of points on the screen: how many hit nothing though they look down, and the lowest and highest land and the water seen.
func look() -> Dictionary:
	var world:WorldState=app.simulation._world; var size:=root.get_visible_rect().size; var seen:={"holes":0,"land":0,"water":0,"low":INF,"high":-INF}
	for j in range(1,6):
		for i in range(1,8):
			var point:=size*Vector2(i/8.0,j/6.0); var ray:Vector3=app.camera.project_ray_normal(point)
			if ray.y>-0.05: continue
			var hit=Elevation.raycast(world.terrain_heights,app.camera.project_ray_origin(point),ray,Spurs.surface)
			if hit==null: seen.holes+=1; continue
			var tile:=Definitions.world_tile(hit)
			if world.water_tiles.has(tile) or Extent.sea(tile) or (not Extent.CORE.has_point(tile) and Extent.bank(hit.x,hit.z)<0.0): seen.water+=1
			else: seen.land+=1; seen.low=minf(seen.low,hit.y); seen.high=maxf(seen.high,hit.y)
	return seen

## Past a land border the mountains go on: no step at the border itself, and no last row of the map drawn out into straight ridges behind it.
func beyond(limit:Vector2,heading:Vector2,way:String) -> void:
	var tall:=func(p:Vector2) -> float: return Spurs.surface(Vector3(p.x,0,p.y),Extent.ground(p.x,p.y))
	var rim:=Vector2.ZERO; var side:=heading.orthogonal(); var step:=0.0; var flat:=0; var lines:=0
	for metres in range(0,6000):
		rim=limit+heading*metres
		if Extent.past_border(rim.x,rim.y)>0.0: break
	expect(Extent.past_border(rim.x,rim.y)>0.0,"The map has a border to the "+way)
	for i in range(-20,21):
		var from:=rim+side*i*90.0
		if Extent.past_border(from.x,from.y)>1.5 or from.y<Extent.shore(from.x)+600.0: continue
		lines+=1; step=maxf(step,absf(tall.call(from+heading*0.2)-tall.call(from-heading*1.2)))
		var ups:=0.0; var was:float=tall.call(from+heading*400.0)
		for out in range(420,2400,20): var now:float=tall.call(from+heading*out); ups+=absf(now-was); was=now
		if ups<300.0: flat+=1
	expect(lines>=10 and flat==0,"The land past the %s border has shape: %d of %d lines out are drawn-out stripes"%[way,flat,lines])
	expect(step<9.0,"The land joins up at the %s border: a step of %.1f m"%[way,step])

func picture(label:String) -> void:
	for i in range(12): await process_frame
	RenderingServer.force_draw(false); var img:=root.get_texture().get_image()
	if not OS.get_environment("EXPLORE_OUT").is_empty(): img.save_jpg(OS.get_environment("EXPLORE_OUT").path_join(label+".jpg"),.9)
	img.resize(64,36,Image.INTERPOLATE_BILINEAR); var shades:={}
	for y in range(36):
		for x in range(64): shades[Vector3i((Vector3(img.get_pixel(x,y).r,img.get_pixel(x,y).g,img.get_pixel(x,y).b)*24.0).floor())]=true
	expect(shades.size()>12,"The picture shows a landscape, not a blank: %s has %d shades"%[label,shades.size()])

func run() -> void:
	app=preload("res://tests/ready_town.gd").open(); root.add_child(app); app.speed=0
	await process_frame
	home=Vector2(Definitions.tile_center(app.simulation._world.depot).x,Definitions.tile_center(app.simulation._world.depot).z)
	if windowed: app.ui.hide(); app.simulation._world.elapsed=11*3600; app.simulation.publish(); app._sync_snapshot(); app.view.update_lighting(1)
	else: app.camera_controller.set_process(false)
	var horizon=app.view.map_layer.get_node("Terrain").horizon; var rivers:=0; var low:=INF; var high:=-INF
	for way:String in WAYS:
		var push:Vector2=WAYS[way][0]; var heading:Vector2=WAYS[way][2]
		# The key held down moves the same way as the trackpad.
		start(90.0); var before:=at(); var key:=InputEventKey.new(); key.physical_keycode=WAYS[way][1]; key.pressed=true
		Input.parse_input_event(key); Input.flush_buffered_events(); app.camera_controller._process(0.1)
		key=key.duplicate(); key.pressed=false; Input.parse_input_event(key); Input.flush_buffered_events()
		var moved:=at()-before
		expect(moved.dot(heading)>0.5 and absf(moved.cross(heading))<0.01,"The key pans %s: %s"%[way,moved])
		start(90.0); var stuck:=false; var stops:=0
		for stop:float in STOPS:
			# Nobody pans for kilometres close up: the view draws back as the trip gets longer.
			app.distance=clampf(stop*0.25,90.0,500.0); app._update_camera()
			for step in range(2000):
				var from:=at()
				if (from-home).dot(heading)>=stop: break
				pan(push*clampf((stop-(from-home).dot(heading))/(app.distance*0.015),0.5,20.0))
				if from.distance_to(at())<0.001: stuck=true; break
				if step==0: expect((at()-from).dot(heading)>0.0,"The view pans %s from %s"%[way,from])
			app._update_camera(); horizon._process(0.0)
			var place:="%s, %d m from the camp"%[way,roundi((at()-home).length())]; var seen:=look(); stops+=1
			expect(seen.holes==0 and seen.land+seen.water>=12,"There is ground or water wherever you look %s: %s"%[place,seen])
			expect(app.camera.global_position.y>app.camera_controller.height_sampler.call(app.camera.global_position)+1.0,"The camera stays above the ground "+place)
			expect(horizon.ground.visible or horizon._inside_apron(app.camera),"The land beyond the valley is drawn when it is in view "+place)
			if seen.water>0: rivers+=1
			low=minf(low,seen.low); high=maxf(high,seen.high)
			if windowed: await picture("%s-%02d"%[way,stops])
			if stuck: break
		var limit:=at(); expect(stuck,"The world has an edge to the "+way)
		var missed:=0.0
		for metres in range(0,30000,20):
			var tile:=Vector2i(((limit+heading*metres)/2.0).floor())
			if not Extent.REGION.has_point(tile): break
			if Extent.usable(tile): missed=metres
		expect(missed<=500.0,"The view reaches the last open land to the %s, not %.0f m short of it"%[way,missed])
		if way!="north": beyond(limit,heading,way)
		pan(push*20.0); expect(limit.distance_to(at())<0.01,"The view stops at the edge: "+way)
		pan(-push*20.0); expect((at()-limit).dot(heading)<-0.5,"The view comes back from the edge: "+way)
	expect(rivers>=2,"Rivers, lakes or the sea come into view on the way round: %d stops"%rivers)
	expect(high-low>20.0,"There are heights and lowlands to see: %.0f m between them"%(high-low))
	# Closer and further, from any side, without going through the ground.
	start(90.0)
	for zoom in [0.2,0.02,30.0,100.0]:
		var pinch:=InputEventMagnifyGesture.new(); pinch.factor=1.0/zoom; pinch.position=root.get_visible_rect().size/2; var was:float=app.distance; root.push_input(pinch)
		expect(app.distance<was if zoom<1.0 and was>14.0 else app.distance>=was or was==14.0,"Pinching changes the distance: %.0f to %.0f"%[was,app.distance])
		for turn in range(4):
			app.yaw=turn*PI/2; app._update_camera(); var seen:=look()
			expect(seen.holes==0 and seen.land+seen.water>0,"There is ground to see from %.0f m, turned %d degrees"%[app.distance,turn*90])
	print("EXPLORE_MAP_TEST: %d checks, %d failures; water at %d stops, %.0f to %.0f m high"%[checks,failures,rivers,low,high])
	app.queue_free(); await process_frame; quit(1 if failures else 0)
