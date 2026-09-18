extends SceneTree
const Factory=preload("res://scripts/boiler_factory.gd")
const OUT="/private/tmp/rebirth-boiler-entry/"
func _init() -> void: run.call_deferred()
func label_at(parent:Node,text:String,pos:Vector2,font_size:int,color:Color=Color.WHITE) -> Label:
	var label:=Label.new(); label.text=text; label.position=pos; label.add_theme_font_size_override("font_size",font_size); label.modulate=color; parent.add_child(label); return label
func studio(viewport:SubViewport,exploded:bool) -> Camera3D:
	var scene:=Node3D.new(); viewport.add_child(scene)
	var model:=Factory.create()
	scene.add_child(model)
	var env:=WorldEnvironment.new(); env.environment=Environment.new()
	env.environment.background_mode=Environment.BG_SKY
	var sky:=Sky.new(); var sky_material:=ProceduralSkyMaterial.new()
	sky_material.sky_top_color=Color("849baa"); sky_material.sky_horizon_color=Color("d5d5cb"); sky_material.ground_horizon_color=Color("777b76"); sky_material.ground_bottom_color=Color("384139")
	sky.sky_material=sky_material; env.environment.sky=sky
	env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR; env.environment.ambient_light_color=Color("c5ced0"); env.environment.ambient_light_energy=.48
	env.environment.tonemap_mode=Environment.TONE_MAPPER_FILMIC; scene.add_child(env)
	var sun:=DirectionalLight3D.new(); sun.rotation_degrees=Vector3(-44,-32,0); sun.light_color=Color("ffefdd"); sun.light_energy=1.35; sun.shadow_enabled=true; sun.directional_shadow_max_distance=40; scene.add_child(sun)
	var fill:=DirectionalLight3D.new(); fill.rotation_degrees=Vector3(-25,125,0); fill.light_color=Color("c2d7eb"); fill.light_energy=.48; scene.add_child(fill)
	var ground:=MeshInstance3D.new(); var mesh:=PlaneMesh.new(); mesh.size=Vector2(200,200); ground.mesh=mesh
	var mat:=StandardMaterial3D.new(); mat.albedo_color=Color("39413b"); mat.roughness=.96; ground.material_override=mat; ground.position.y=-.015; scene.add_child(ground)
	var camera:=Camera3D.new(); camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.size=6.5; camera.position=Vector3(-8,5,-10) if exploded else Vector3(-10,4,7)
	scene.add_child(camera); camera.look_at(Vector3(0,1.7,0)); camera.current=true; return camera
func run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	root.size=Vector2i(1920,1080); root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var bg:=ColorRect.new(); bg.color=Color("17211f"); bg.size=Vector2(1920,1080); root.add_child(bg)
	label_at(root,"INTERNALLY FIRED BOILER",Vector2(36,25),30)
	label_at(root,"ENTRY FACE: DIALS + FUEL DOOR",Vector2(36,88),22,Color("e3c29f"))
	label_at(root,"STEAM HEADER + HOT-WATER OUTLET",Vector2(996,88),22,Color("e3c29f"))
	for i in range(2):
		var panel:=SubViewportContainer.new(); panel.position=Vector2(i*960,145); panel.size=Vector2(960,765); root.add_child(panel)
		var viewport:=SubViewport.new(); viewport.size=Vector2i(960,765); viewport.own_world_3d=true; viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS; viewport.msaa_3d=Viewport.MSAA_4X; panel.add_child(viewport)
		studio(viewport,i==1)
	label_at(root,"WEST: Fuel in → dry internal firebox\nSOUTH: Water in → feed manifold / separate heating coil",Vector2(36,930),21)
	label_at(root,"WEST: Steam out → raised, supported header\nNORTH: Hot water out → lower, independent pipe",Vector2(996,930),21)
	label_at(root,"Select Steam or Hot Water · coal / wood recipes · smoke and relief outlets are separate from product ports",Vector2(36,1031),18,Color("c4ccc7"))
	for i in range(24): await process_frame
	RenderingServer.force_draw(false); root.get_texture().get_image().save_png(OUT+"boiler-review.png")
	print("BOILER_RENDER_TEST: completed"); quit()
