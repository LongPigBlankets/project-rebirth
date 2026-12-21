extends SceneTree
## Pass the directory for the rendered PNGs after -- .
const Extent=preload("res://scripts/world_extent.gd")
var lighting:=preload("res://scripts/lighting_controller.gd").new()
var horizon:=preload("res://scripts/world_horizon.gd").new()
var rig:=preload("res://scripts/camera_controller.gd").new()

func _init() -> void:
	run.call_deferred()

func run() -> void:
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
	rig.height_sampler=func(point:Vector3)->float: return Extent.ground(point.x,point.z)
	root.add_child(rig)
	rig.input_blocked=true
	await capture("coast",Vector2(-4498,0),0.69,0.16,86.0,60.0)
	await capture("mountains",Vector2(4860,120),-1.08,0.15,540.0,183.0)
	await capture("surf",Vector2(-4504,0),0.53,0.16,29.0,58.0)
	await capture("beach",Vector2(Extent.shore(-850.0),-850),0.42,0.23,144.0,183.4)
	await capture("evening",Vector2(-4550,100),1.49,0.10,158.0,185.45)
	await capture("clear",Vector2(-4498,0),0.69,0.16,86.0,12.0)
	await capture("overcast",Vector2(-4498,0),0.69,0.16,86.0,108.0)
	quit()

func capture(label:String,at:Vector2,bearing:float,angle:float,zoom:float,hours:float) -> void:
	rig.survey(at,bearing,angle,zoom)
	lighting.game_hours=hours
	lighting.update(fmod(hours,24.0),1.0)
	await process_frame
	horizon.sync(hours*3600.0)
	for i in 12: await process_frame
	await RenderingServer.frame_post_draw
	var path:=OS.get_cmdline_user_args()[0].path_join(label+".png")
	if root.get_texture().get_image().save_png(path)!=OK: quit(1)
	print(label," cover ",lighting.cloud_cover," ",rig.camera.position)
