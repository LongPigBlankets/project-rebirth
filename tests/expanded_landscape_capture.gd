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
	await capture("coast",Vector2(-400,Extent.shore(-400)+2),0.88,0.16,86.0,60.0)
	await capture("mountains",Definitions.Extent.placed(Vector2(4860,120)),-1.08,0.15,540.0,183.0)
	await capture("lake",Definitions.Extent.placed(Vector2(2300,9990)),3.34,.32,820.,60.)
	await capture("shelf",Definitions.Extent.placed(Vector2(-3190,10490)),2.78,.53,810.,60.)
	await capture("uplands",Definitions.Extent.placed(Vector2(40,10290)),-.67,.84,735.,60.)
	await capture("highland",Definitions.Extent.placed(Vector2(-3990,8550)),-.65,.37,815.,60.)
	await capture("boulders",Definitions.Extent.placed(Vector2(2494,-3587)),.26,.37,22.,60.)
	await capture("ledges",Definitions.Extent.placed(Vector2(2469,-3603)),.72,.32,53.,60.)
	await capture("scree",Definitions.Extent.placed(Vector2(2567,-3641)),1.03,.42,41.,60.)
	await capture("scarp",Definitions.Extent.placed(Vector2(2525,-3660)),.83,.27,195.,60.)
	await capture("talus",Definitions.Extent.placed(Vector2(2580,-3610)),.73,.24,72.,60.)
	await capture("flank",Definitions.Extent.placed(Vector2(2920,-4000)),-1.34,.36,375.,60.)
	await capture("tableland",Definitions.Extent.placed(Vector2(2320,-3860)),.43,.35,815.,60.)
	await capture("shoulder",Definitions.Extent.placed(Vector2(2320,-3860)),.43,.287,772.,183.35)
	await capture("ridge",Definitions.Extent.placed(Vector2(2590,-4210)),.16,.249,676.,60.)
	await capture("southwest",Definitions.Extent.placed(Vector2(-4160,9410)),3.03,.41,820.,60.)
	await capture("foothills",Definitions.Extent.placed(Vector2(-2310,9980)),3.48,.33,820.,60.)
	await capture("corner",Definitions.Extent.placed(Vector2(4570,2210)),-1.1,.78,810.,60.)
	await capture("river",Definitions.Extent.placed(Vector2(1570,7490)),.22,.86,815.,60.)
	await capture("delta",Definitions.Extent.placed(Vector2(1450,-8450)),.04,.56,815.,60.)
	await capture("pass",Definitions.Extent.placed(Vector2(-640,-3720)),.32,.35,680.,60.)
	await capture("divide",Definitions.Extent.placed(Vector2(-1310,-3090)),-.42,.47,820.,183.4)
	await capture("surf",Vector2(-400,Extent.shore(-400)-4),1.04,0.16,29.0,58.0)
	await capture("beach",Vector2(-850,Extent.shore(-850.0)),1.15,0.23,144.0,183.4)
	await capture("evening",Vector2(-400,Extent.shore(-400)-50),0.08,0.10,158.0,185.45)
	await capture("clear",Vector2(-400,Extent.shore(-400)+2),0.88,0.16,86.0,12.0)
	await capture("overcast",Vector2(-400,Extent.shore(-400)+2),0.88,0.16,86.0,108.0)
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
