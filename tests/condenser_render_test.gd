extends SceneTree
const Factory=preload("res://scripts/retort_factory.gd")
const OUT="/private/tmp/rebirth-condenser/"
var camera:Camera3D
func _init() -> void: run.call_deferred()
func capture(label:String) -> void:
	for i in range(16): await process_frame
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png(OUT+label+".png")
func run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	root.size=Vector2i(1920,1080); root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	root.msaa_3d=Viewport.MSAA_4X
	var scene:=Node3D.new(); root.add_child(scene)
	var model:=Factory.create("condenser"); scene.add_child(model)
	var env:=WorldEnvironment.new(); env.environment=Environment.new()
	env.environment.background_mode=Environment.BG_SKY
	var sky:=Sky.new(); var sky_material:=ProceduralSkyMaterial.new()
	sky_material.sky_top_color=Color("849baa"); sky_material.sky_horizon_color=Color("d5d5cb"); sky_material.ground_horizon_color=Color("777b76"); sky_material.ground_bottom_color=Color("384139")
	sky.sky_material=sky_material; env.environment.sky=sky
	env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR; env.environment.ambient_light_color=Color("c5ced0"); env.environment.ambient_light_energy=.40
	env.environment.tonemap_mode=Environment.TONE_MAPPER_FILMIC; scene.add_child(env)
	var sun:=DirectionalLight3D.new(); sun.rotation_degrees=Vector3(-44,-32,0); sun.light_color=Color("ffefdd"); sun.light_energy=1.35; sun.shadow_enabled=true; sun.directional_shadow_max_distance=40; scene.add_child(sun)
	var fill:=DirectionalLight3D.new(); fill.rotation_degrees=Vector3(-25,125,0); fill.light_color=Color("c2d7eb"); fill.light_energy=.35; scene.add_child(fill)
	var ground:=MeshInstance3D.new(); var mesh:=PlaneMesh.new(); mesh.size=Vector2(200,200); ground.mesh=mesh
	var mat:=StandardMaterial3D.new(); mat.albedo_color=Color("39413b"); mat.roughness=.96; ground.material_override=mat; ground.position.y=-.015; scene.add_child(ground)
	camera=Camera3D.new(); camera.projection=Camera3D.PROJECTION_ORTHOGONAL; camera.size=7.4; camera.position=Vector3(-7,5.4,14); scene.add_child(camera); camera.look_at(Vector3(0,1.8,.1)); camera.current=true
	var title:=Label.new(); title.position=Vector2(42,30); title.text="CONDENSER  /  SATIN STEEL"; title.add_theme_font_size_override("font_size",28); root.add_child(title)
	var subtitle:=Label.new(); subtitle.position=Vector2(42,1017); subtitle.text="West gas inlet · separate fine coolant coils · south coolant dock"; subtitle.add_theme_font_size_override("font_size",20); subtitle.modulate=Color("e3c29f"); root.add_child(subtitle)
	await capture("condenser-steel")
	model.free(); model=Factory.create("coolant_valve"); scene.add_child(model)
	title.text="COOLANT VALVE  /  GREY METAL"; subtitle.text="Neutral grey tank · hand-height valve · feed and return dock"
	camera.position=Vector3(-7,5.8,-12); camera.look_at(Vector3(0,1.6,-.4)); await capture("coolant-valve-grey")
	model.position=Vector3(0,0,6)
	var condenser:=Factory.create("condenser"); scene.add_child(condenser)
	var retort:=Factory.create(); retort.position=Vector3(-7,0,0); scene.add_child(retort)
	title.text="RETORT  →  CONDENSER  +  COOLANT VALVE"; subtitle.text="Matching gas dock at 45cm · coolant dock at 65cm · prototype processing not yet configured"
	camera.size=16; camera.position=Vector3(-16,14,-18); camera.look_at(Vector3(-3,1.5,2)); await capture("connected-mixed-metal-modules")
	print("CONDENSER_RENDER_TEST: completed"); quit()
