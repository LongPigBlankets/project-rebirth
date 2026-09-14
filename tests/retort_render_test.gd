extends SceneTree
const Factory=preload("res://scripts/retort_factory.gd")
const OUT="/private/tmp/rebirth-retort/"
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
	var model:=Factory.create(); scene.add_child(model)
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
	camera=Camera3D.new(); camera.projection=Camera3D.PROJECTION_ORTHOGONAL; camera.size=8.4; camera.position=Vector3(6,5.8,16); scene.add_child(camera); camera.look_at(Vector3(.15,2.20,0)); camera.current=true
	var title:=Label.new(); title.position=Vector2(42,30); title.text="RETORT  /  COPPER"; title.add_theme_font_size_override("font_size",28); root.add_child(title)
	var subtitle:=Label.new(); subtitle.position=Vector2(42,1017); subtitle.text="Continuous copper body · top-emerging tapered neck · low gas connector"; subtitle.add_theme_font_size_override("font_size",20); subtitle.modulate=Color("e3c29f"); root.add_child(subtitle)
	await capture("copper-retort")
	camera.position=Vector3(9,4.4,9); camera.size=5; camera.look_at(Vector3(1.65,1.7,0)); await capture("copper-retort-outlet")
	camera.position=Vector3(-9,6,-12); camera.size=8.4; camera.look_at(Vector3(.1,2.2,0)); await capture("copper-retort-rear")
	print("RETORT_RENDER_TEST: completed"); quit()
