extends SceneTree
const Factory=preload("res://scripts/steel_factory.gd")
var output:="/tmp/carbon-motion"
func _init()->void:run.call_deferred()
func run()->void:
	var args:=OS.get_cmdline_user_args()
	if not args.is_empty():output=args[0]
	DirAccess.make_dir_recursive_absolute(output)
	root.size=Vector2i(1000,900);root.msaa_3d=Viewport.MSAA_4X
	var world:=Node3D.new();root.add_child(world)
	var environment:=WorldEnvironment.new();environment.environment=Environment.new();world.add_child(environment)
	var sun:=DirectionalLight3D.new();world.add_child(sun);sun.shadow_enabled=true
	var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(environment.environment,sun);lighting.update(12,1)
	var floor:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(200,200);floor.mesh=plane
	var mat:=StandardMaterial3D.new();mat.albedo_color=Color(.32,.39,.34);mat.roughness=1;floor.material_override=mat;world.add_child(floor)
	var model:=Factory.create("carbon_feeder");world.add_child(model)
	var camera:=Camera3D.new();world.add_child(camera);camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.size=7.4
	camera.position=Vector3(7,8,-10);camera.look_at(Vector3(0,2.65,0));camera.current=true
	for i in range(10):await process_frame
	RenderingServer.force_draw(false)
	var idle_draws:=root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
	var duration:=float(Definitions.recipe_for("carbon_feeder","carbon_coal").duration)
	for frame in range(120):
		var seconds:=frame/24.0
		model.sync_work(duration*.4+seconds/.025,0,duration,2,true)
		await process_frame
		RenderingServer.force_draw(false)
		root.get_texture().get_image().save_png(output+"/frame-%04d.png"%frame)
	var active_draws:=root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
	var sample:Transform3D=model.coal_flow.grains.multimesh.get_instance_transform(0)
	model.sync_work(duration*.4+119.0/24.0/.025,0,duration,2,true)
	assert(sample.is_equal_approx(model.coal_flow.grains.multimesh.get_instance_transform(0)))
	model.sync_work(duration*.5,0,duration,0,false);assert(not model.coal_flow.visible)
	var f:=FileAccess.open(output+"/metrics.json",FileAccess.WRITE)
	f.store_string(JSON.stringify({"frames":120,"fps":24,"scope":"Isolated factory model with game lighting; cosmetic particles, no production simulation", "idle_draws":idle_draws,"active_draws":active_draws,"effect_draw_delta":active_draws-idle_draws,"grains":20,"dust_puffs":36,"renderer":RenderingServer.get_current_rendering_method(),"glb":FileAccess.get_sha256("res://assets/buildings/steelworks/carbon/carbon_grinder.glb")},"\t"));f.close()
	print("CARBON_MOTION_CAPTURE: 120 frames; pause and inactive emission checks passed")
	quit()
