extends SceneTree
const Factory=preload("res://scripts/power_factory.gd")
const Pose=preload("res://scripts/module_pose_model.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func run() -> void:
	var data:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://tools/candidates/hydro.json"))
	var spec:Dictionary={}
	for row in data.candidates:
		if row.id=="kaplan_turbine": spec=row
	var model:Node3D=Factory.create_from("kaplan_turbine","res://assets/buildings/power/kaplan_turbine.glb")
	expect(model!=null,"Kaplan candidate loads through power factory")
	if model==null: quit(1); return
	root.add_child(model)
	var pose:Node=Pose.bind(model,spec)
	var rotor:Node3D=model.find_child("KaplanRotor",true,false)
	for turn in range(4):
		model.rotation.y=-turn*PI/2
		for phase in [0.0,.017,.25,.5,.7,1.0,7.2]:
			pose.sync(fposmod(phase,1.0),"active",phase)
			expect(rotor.basis.is_equal_approx(Basis(Vector3.RIGHT,phase*TAU)),"Saved phase drives the actual rotor about X")
			expect(rotor.position.is_equal_approx(Vector3(0,1.05,0)),"Rotor stays on the pipe/shaft axis")
			var stopped:=rotor.transform
			pose.sync(fposmod(phase,1.0),"blocked",phase)
			expect(rotor.transform.is_equal_approx(stopped),"Blocked state holds the same phase")
	var copy:Node3D=Factory.create_from("kaplan_turbine","res://assets/buildings/power/kaplan_turbine.glb")
	root.add_child(copy)
	var copy_pose:Node=Pose.bind(copy,spec)
	pose.sync(.2,"active",7.2);copy_pose.sync(.2,"active",7.2)
	expect(copy.find_child("KaplanRotor",true,false).transform.is_equal_approx(rotor.transform),"Reload restores phase")
	model.queue_free();copy.queue_free()
	print("KAPLAN_MOTION: %d checks, %d failures"%[checks,failures]);quit(1 if failures else 0)
