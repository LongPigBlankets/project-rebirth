extends SceneTree
## Pass the directory for the rendered PNGs after -- .
const Extent=preload("res://scripts/world_extent.gd")
var lighting:=preload("res://scripts/lighting_controller.gd").new()
var horizon:=preload("res://scripts/world_horizon.gd").new()
var rig:=preload("res://scripts/camera_controller.gd").new()

func _init() -> void:
	run.call_deferred()

func run() -> void:
	root.mode=Window.MODE_WINDOWED
	root.size=Vector2i(1280,768)
	var sky:=WorldEnvironment.new()
	sky.environment=Environment.new()
	root.add_child(sky)
	var sun:=DirectionalLight3D.new()
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=350.0
	root.add_child(sun)
	lighting.configure(sky.environment,sun)
	lighting.set_look("pristine")
	root.add_child(horizon)
	horizon.build({})
	rig.height_sampler=func(point:Vector3)->float: return horizon.spurs.surface(point,Extent.ground(point.x,point.z))
	root.add_child(rig)
	rig.input_blocked=true
	for i in horizon.trails.sites.size():
		var site:Dictionary=horizon.trails.sites[i]
		var bearing:=horizon.trails.bearing(site)
		await capture("climb%d"%i,Vector2(site.origin)+Vector2.ONE*160.,bearing,.59,285.,60.)
		await capture("landing%d"%i,Vector2(site.goal),bearing-.51,.68,2.85*sqrt(float(site.area)),60.)
		var fork:Dictionary=site.fork
		if not fork.is_empty():
			var centre:Vector2=fork.junction.lerp(Vector2(fork.goal),.5)
			await capture("fork%d"%i,centre,bearing,.8,170.,60.)
	for i in Extent.passes.size():
		var road:Dictionary=Extent.passes[i]
		var dir:Vector2=road.bearing
		var bearing:=atan2(dir.x,dir.y)+.28
		await capture("road%d"%i,Vector2(road.crest),bearing,.59,185.,60.)
		var facing:Vector2=road.facing
		await capture("bend%d"%i,road.bend,atan2(facing.x,facing.y)+.25,.99,235.,60.)
		if not road.bays.is_empty():
			var axis:=Vector2(road.goal-road.start)
			await capture("bay%d"%i,road.bays[road.bays.size()/2],atan2(axis.x,axis.y)+.45,.94,100.,60.)
	quit()

func capture(label:String,at:Vector2,bearing:float,angle:float,zoom:float,hours:float) -> void:
	rig.survey(at,bearing,angle,zoom)
	lighting.game_hours=hours
	lighting.update(fmod(hours,24.0),1.0)
	await process_frame
	horizon.sync(hours*3600.0)
	for i in 4:
		await process_frame
		RenderingServer.force_draw(false)
	var path:=OS.get_cmdline_user_args()[0].path_join(label+".png")
	if root.get_texture().get_image().save_png(path)!=OK: quit(1)
	print(label," cover ",lighting.cloud_cover," ",rig.camera.position)
