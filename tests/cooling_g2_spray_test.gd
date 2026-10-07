extends SceneTree
const Pose=preload("res://scripts/module_pose_model.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String)->void:
	checks+=1
	if not ok: failures+=1;push_error(label)
func _init()->void:
	var args:=OS.get_cmdline_user_args()
	var spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(args[0]))[0]
	var model:Node3D=load(str(spec.glb)).instantiate()
	var driver=Pose.bind(model,spec)
	expect(not driver.groups.RackSpray.visible,"No spray before first snapshot")
	for i in range(201):
		var p:=float(i)/200
		driver.sync(p,"active")
		var wet:=p>=.65 and p<.76
		expect(driver.groups.RackSpray.visible==wet,"Spray only in seated wash interval")
		if wet:
			var pose:Dictionary=Pose.sample(spec,p).QuenchBasket
			expect(Vector3(pose.pos[0],pose.pos[1],pose.pos[2]).is_equal_approx(Vector3(1.25,.94,3.6)),"Basket seated throughout spray")
		for state in ["idle","blocked","disabled","construction"]:
			driver.sync(p,state)
			expect(not driver.groups.RackSpray.visible,"Stopped states remain dry")
	for mesh in driver.groups.RackSpray.find_children("*","MeshInstance3D",true,false):
		expect(mesh.material_override is ShaderMaterial,"All spray LODs use water shader")
		for s in range(mesh.mesh.get_surface_count()):
			var uv:PackedVector2Array=mesh.mesh.surface_get_arrays(s)[Mesh.ARRAY_TEX_UV]
			for point in uv:expect(point.x>=-.001 and point.x<=1.001 and point.y>=-.001 and point.y<=1.001,"Spray UVs retained inside unit square")
	driver.sync(.70,"active")
	var first=driver.spray_materials[0].get_shader_parameter("phase")
	driver.sync(.70,"active")
	expect(first==driver.spray_materials[0].get_shader_parameter("phase"),"Repeated saved progress has identical droplet phase")
	model.free()
	print("COOLING_G2_SPRAY_TEST: %d checks, %d failures"%[checks,failures]);quit(1 if failures else 0)
