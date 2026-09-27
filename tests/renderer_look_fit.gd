extends SceneTree
## Renders environment-correction variants for matching a renderer's look to reference
## captures (docs/renderer-look-match.md). Multipliers apply on top of the lighting
## controller's own values for the chosen look and hour.
##   LOOK_FIT_JSON = {"look":"baseline","hour":10,"views":[...],
##                    "variants":[{"id":"v0","amb":1,"exp":1,"sat":1,"con":1,"sky":1,"sun":1,"fogd":1,"fogl":1}]}
##   LOOK_FIT_OUT  = output folder for <view>-<id>.png at 960×540
const Capture=preload("res://tests/river_look_capture.gd")
var app
func _init() -> void: run.call_deferred()
func run() -> void:
	var cfg:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("LOOK_FIT_JSON")))
	var out:String=OS.get_environment("LOOK_FIT_OUT")
	DirAccess.make_dir_recursive_absolute(out)
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	app.ui.hide()
	app.simulation._world.elapsed=float(cfg.hour)*3600.0
	app.simulation.publish(); app._sync_snapshot()
	for key in app.shadow_settings.values: app.shadow_settings.values[key]=true
	app.shadow_settings.water_quality="high"
	app.shadow_settings.lighting_look=cfg.look
	app.shadow_settings.apply_to(app.view,30)
	app.view.update_lighting(1)
	var terrain=app.view.map_layer.get_node("Terrain")
	terrain.water_material.set_shader_parameter("motion_time",12.0)
	# Freeze the meadow wind too: travelling gusts shift field brightness between runs.
	terrain.get_node("MeadowTufts").material_override.set_shader_parameter("motion_time",5.0)
	var env:Environment=app.view.environment_settings
	var sun:DirectionalLight3D=app.view.sunlight
	var base:={"amb":env.ambient_light_energy,"exp":env.tonemap_exposure,"sky":env.ambient_light_sky_contribution,"sun":sun.light_energy,"adj":env.adjustment_enabled,"sat":env.adjustment_saturation,"con":env.adjustment_contrast,"fogd":env.fog_density,"fogl":env.fog_light_energy,"fogs":env.fog_sky_affect}
	for view_name in cfg.views:
		var v:Dictionary=Capture.VIEWS[view_name]
		app.camera_target=v.get("target",Vector3(terrain.river_details.center_at(v.get("z",100.0)),0,v.get("z",100.0)))
		app.distance=v.distance; app.yaw=v.yaw; app.tilt=v.tilt
		app._update_camera()
		for variant in cfg.variants:
			env.ambient_light_energy=base.amb*float(variant.get("amb",1.0))
			env.tonemap_exposure=base.exp*float(variant.get("exp",1.0))
			env.ambient_light_sky_contribution=clampf(base.sky*float(variant.get("sky",1.0)),0.0,1.0)
			sun.light_energy=base.sun*float(variant.get("sun",1.0))
			env.fog_density=base.fogd*float(variant.get("fogd",1.0))
			env.fog_light_energy=base.fogl*float(variant.get("fogl",1.0))
			var sat:=float(variant.get("sat",1.0)); var con:=float(variant.get("con",1.0))
			env.adjustment_enabled=base.adj or sat!=1.0 or con!=1.0
			env.adjustment_saturation=base.sat*sat
			env.adjustment_contrast=base.con*con
			terrain.water_material.set_shader_parameter("debug_view",int(variant.get("wdbg",0)))
			for i in range(4): await process_frame
			RenderingServer.force_draw(false)
			var img:=root.get_texture().get_image()
			img.resize(960,540,Image.INTERPOLATE_BILINEAR)
			img.save_png(out+"/"+view_name+"-"+str(variant.id)+".png")
	print("LOOK_FIT_DONE")
	quit(0)
