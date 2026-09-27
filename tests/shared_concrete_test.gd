extends SceneTree
const Finish=preload("res://scripts/building_finish.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String)->void:
	checks+=1
	if not ok:failures+=1;push_error(label)
func _init()->void:
	var names:=["Power_FineConcrete","Retort_FineConcrete","Steelworks_Concrete","Pilot_Steelworks_Concrete","Pipe_FineConcrete"]
	for label in names:
		var m:=StandardMaterial3D.new();m.resource_name=label;m.albedo_color=Color.BLACK;m.vertex_color_use_as_albedo=true;m.uv1_scale=Vector3(9,2,5)
		Finish.concrete(m)
		expect(m.albedo_texture!=null and m.albedo_texture.resource_path.ends_with("FineConcrete_color.png"),label+": shared colour map")
		expect(m.normal_texture!=null and m.roughness_texture!=null,label+": shared normal/roughness")
		expect(m.albedo_color==Color.WHITE and not m.vertex_color_use_as_albedo,label+": no inherited tint")
		expect(m.uv1_world_triplanar and m.uv1_triplanar and m.uv1_scale==Vector3(.24,.24,.24),label+": common scale")
	for label in ["Power_Brick","Power_Stone","Retort_Refractory","Power_InsulationLagging","Power_SatinSteel"]:
		var m:=StandardMaterial3D.new();m.resource_name=label;m.albedo_color=Color(.2,.3,.4);m.uv1_scale=Vector3(2,2,2)
		Finish.concrete(m)
		expect(m.albedo_texture==null and m.albedo_color==Color(.2,.3,.4) and m.uv1_scale==Vector3(2,2,2),label+": preserved")
	print("SHARED_CONCRETE_TEST: %d checks, %d failures"%[checks,failures]);quit(1 if failures else 0)
