extends SceneTree
## Photographs models on a lit stage. Called by module.py photo; arguments per shot: OUT.jpg MODEL.glb KIND SCRIPT|- YAW PITCH FIT X Y Z [moment], shots separated by "--next".
const SIZE:=Vector2i(1500,1200)
var stage:SubViewport; var camera:Camera3D
func _init() -> void: run.call_deferred()
func run() -> void:
	create_timer(80).timeout.connect(func(): print("TIMED OUT"); quit(1))
	root.mode=Window.MODE_WINDOWED; root.size=Vector2i(640,400)
	stage=SubViewport.new(); stage.own_world_3d=true; stage.size=SIZE; stage.msaa_3d=Viewport.MSAA_4X; stage.render_target_update_mode=SubViewport.UPDATE_ALWAYS; root.add_child(stage)
	var env:=WorldEnvironment.new(); env.environment=Environment.new(); env.environment.background_mode=Environment.BG_COLOR; env.environment.background_color=Color("b9bdb6"); env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR; env.environment.ambient_light_color=Color("c9d2da"); env.environment.ambient_light_energy=.55; env.environment.tonemap_mode=Environment.TONE_MAPPER_FILMIC; stage.add_child(env)
	if true: # A sky, so that bright steel has something to reflect.
		var m:=ProceduralSkyMaterial.new(); m.sky_top_color=Color("789caf"); m.sky_horizon_color=Color("ced7d7"); m.ground_bottom_color=Color("3b403a"); m.ground_horizon_color=Color("b3b9b4"); m.sky_energy_multiplier=1.45; m.ground_energy_multiplier=1.4
		var e:=env.environment; e.sky=Sky.new(); e.sky.sky_material=m; e.reflected_light_source=Environment.REFLECTION_SOURCE_SKY; e.ambient_light_source=Environment.AMBIENT_SOURCE_SKY; e.ambient_light_sky_contribution=.75; e.ambient_light_energy=.42; e.ambient_light_color=Color("d2dfe5")
	var sun:=DirectionalLight3D.new(); sun.rotation_degrees=Vector3(-48,-38,0); sun.light_energy=1.5; sun.light_color=Color("fff1dc"); sun.shadow_enabled=true; sun.directional_shadow_max_distance=260; stage.add_child(sun)
	var fill:=DirectionalLight3D.new(); fill.rotation_degrees=Vector3(-25,120,0); fill.light_energy=.45; stage.add_child(fill)
	var ground:=MeshInstance3D.new(); var plane:=PlaneMesh.new(); plane.size=Vector2(900,900); ground.mesh=plane; var gm:=StandardMaterial3D.new(); gm.albedo_color=Color("8f948b"); gm.roughness=1.; ground.material_override=gm; ground.position.y=-.02; stage.add_child(ground)
	camera=Camera3D.new(); camera.projection=Camera3D.PROJECTION_ORTHOGONAL; camera.far=400.; stage.add_child(camera)
	var shots:=[[]]
	for a in OS.get_cmdline_user_args():
		if a=="--next": shots.append([])
		else: shots[-1].append(a)
	var models:={}
	for a in shots:
		var key:String=a[1]+a[2] # The same model can be shown twice: for a kind of "-" just as Blender exported it.
		for m in models.values(): m.hide()
		if not models.has(key):
			if not ResourceLoader.exists(a[1]): print("NO MODEL ",a[1]); quit(1); return
			var model:Node3D=load(a[1]).instantiate(); if a[3]!="-": model.set_script(load(a[3]))
			if a[2]!="-": preload("res://scripts/power_factory.gd").configure(model,preload("res://scripts/building_finish.gd").industry(a[2]))
			if a[2]!="-": preload("res://scripts/shared_finish.gd").refine(model,a[2])
			stage.add_child(model)
			for m in model.find_children("*","MeshInstance3D",true,false):
				if m.visibility_range_begin>0 or str(m.name).ends_with("_medium") or str(m.name).ends_with("_far"): m.hide()
				else: m.visibility_range_end=0.
				for i in m.mesh.get_surface_count(): # This stage has no exposure curve as the game has: water that carries its own light would come out white.
					var rain:=m.get_active_material(i) as BaseMaterial3D
					if rain!=null and rain.resource_name.begins_with("Machine_Rain"): rain.emission_energy_multiplier=.34
			if model.has_method("fit"): model.fit()
			models[key]=model
		var it:Node3D=models[key]; it.show()
		if a.size()>10 and it.has_method("pose"): it.pose(float(a[10]))
		camera.basis=Basis.from_euler(Vector3(-deg_to_rad(float(a[5])),deg_to_rad(float(a[4])),0))
		var at:=Vector3.ZERO; var fit:=float(a[6])
		if a.size()>9: at=Vector3(float(a[7]),float(a[8]),float(a[9]))
		if fit<=0.:
			var view:=camera.basis.inverse(); var span:=AABB(); var first:=true
			for m in it.find_children("*","MeshInstance3D",true,false):
				if not m.is_visible_in_tree(): continue
				for q in 8:
					var p:Vector3=view*(m.global_transform*m.get_aabb().get_endpoint(q)); span=AABB(p,Vector3.ZERO) if first else span.expand(p); first=false
			fit=maxf(span.size.y,span.size.x*SIZE.y/SIZE.x)*1.03; at=camera.basis*span.get_center()
		camera.size=fit; camera.position=at+camera.basis.z*150.
		for i in 5: await process_frame
		RenderingServer.force_draw(false); stage.get_texture().get_image().save_jpg(a[0],.9); print("SHOT ",a[0]," %.1f"%fit)
	quit()
