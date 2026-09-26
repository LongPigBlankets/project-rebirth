extends SceneTree
const Factory=preload("res://scripts/power_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func run() -> void:
	var model:Node3D=Factory.create_from("hydro_turbine","res://assets/buildings/power/hydro_turbine.glb")
	expect(model!=null,"Factory creates staged hydro G2")
	if model==null: quit(1); return
	root.add_child(model)
	var drive:Node3D=model.find_child("DriveRotor",true,false)
	var turbine:Node3D=model.find_child("TurbineRotor",true,false)
	var apex:=Vector3(-2,1.05,0)
	var contact:=Vector3(38*.011/2,32*.011/2,0)
	# Verify real node transforms and velocity direction, rather than just named groups.
	for turn in range(4):
		model.rotation.y=-turn*PI/2
		for phase in [0.0,.017,.09,.7,1.4,3.0,6.0,17.0,31.0]:
			model.sync_power(phase,true)
			expect(drive.basis.is_equal_approx(Basis(Vector3.RIGHT,phase)),"Drive saved phase")
			expect(turbine.basis.is_equal_approx(Basis(Vector3.UP,-phase*32/38)),"Turbine opposite 32:38 ratio")
			var point:=model.global_transform*(apex+contact)
			var drive_local:=drive.to_local(point);var turbine_local:=turbine.to_local(point)
			model.sync_power(phase+.0001,true)
			var dv:Vector3=drive.to_global(drive_local)-point
			var tv:Vector3=turbine.to_global(turbine_local)-point
			expect(dv.dot(tv)>0,"Pitch contacts move in same direction")
			expect((dv-tv).length()<.000003,"Pitch contact speed agreement")
			model.sync_power(phase,false)
			var stopped:=turbine.transform
			model.sync_power(phase,false)
			expect(turbine.transform.is_equal_approx(stopped),"Stopped saved phase is stable")
	var copy:Node3D=Factory.create_from("hydro_turbine","res://assets/buildings/power/hydro_turbine.glb")
	root.add_child(copy);model.sync_power(23.45);copy.sync_power(23.45)
	expect(copy.find_child("TurbineRotor",true,false).transform.is_equal_approx(turbine.transform),"Recreated asset restores saved turbine phase")
	model.queue_free();copy.queue_free()
	print("HYDRO_G2_MOTION: %d checks, %d failures"%[checks,failures]);quit(1 if failures else 0)
