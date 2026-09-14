extends SceneTree
const Factory=preload("res://scripts/steel_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var model:=Factory.create("furnace")
	var discharge:Node3D=model.find_child("LiftDischarge",true,false)
	var throat:Node3D=model.find_child("ChargingThroat",true,false)
	expect(discharge!=null and throat!=null,"Lift has an explicit top-hopper discharge")
	if discharge!=null and throat!=null:
		expect(discharge.position.y<throat.position.y and is_equal_approx(discharge.position.y,.77+5.03*tan(deg_to_rad(55))),"Direct lift exits inside the intermediate-height furnace cap")
		expect(Vector2(discharge.position.x-throat.position.x,discharge.position.z-throat.position.z).length()<.96,"Feed is inside the furnace")
	var base:Node3D=model.find_child("LiftAxisBase",true,false)
	var mid:Node3D=model.find_child("LiftAxisMid",true,false)
	expect(base!=null and mid!=null,"Straight lift has alignment anchors")
	if base!=null and mid!=null and discharge!=null:
		var lower:=mid.position-base.position; var upper:=discharge.position-mid.position
		expect(lower.normalized().dot(upper.normalized())>.99999,"Lift feeds directly along one straight trajectory")
		expect(is_equal_approx(rad_to_deg(atan2(lower.y,lower.x)),55.0) and is_zero_approx(upper.z),"55 degree incline without lateral dogleg")
		if throat!=null:
			expect(is_equal_approx(base.position.z,throat.position.z) and is_equal_approx(mid.position.z,throat.position.z) and is_equal_approx(discharge.position.z,throat.position.z),"Entire lift axis shares the furnace midline")
	expect(model.find_child("ExhaustTakeoff",true,false)!=null and model.find_child("ExhaustReturn",true,false)!=null,"Furnace owns the top-to-ventilation exhaust return")
	var takeoff:Node3D=model.find_child("ExhaustTakeoff",true,false)
	var outlet:Node3D=model.find_child("ExhaustSideOutlet",true,false)
	expect(outlet!=null,"Horizontal side exhaust anchor exists")
	if takeoff!=null and outlet!=null and throat!=null:
		expect(outlet.position.x>takeoff.position.x and is_equal_approx(outlet.position.y,takeoff.position.y) and is_equal_approx(outlet.position.z,takeoff.position.z),"Exhaust leaves horizontally from the side")
		expect(takeoff.position.x>throat.position.x+.95 and takeoff.position.y<throat.position.y-.3,"Exhaust enters the side casing below the crown")
	var bin:Node3D=model.find_child("ReceivingBin",true,false)
	expect(bin!=null and bin.position.y<1.5 and bin.position.x<0,"Ground-level receiving bin retained in runtime model")
	for level in ["near","medium","far"]:
		var mesh:=model.find_child("Steel_"+level,true,false) as MeshInstance3D
		expect(mesh!=null,"Merged lift exists at "+level)
		if mesh==null: continue
		var bounds:AABB=mesh.transform*mesh.get_aabb()
		expect(bounds.position.x>=-6.001 and bounds.end.x<=6.001 and bounds.position.z>=-3.001 and bounds.end.z<=3.001 and bounds.end.y<9 and bounds.end.y>8,"Intermediate-height furnace stays inside updated selection bounds")
		expect(mesh.mesh.get_surface_count()==5,"No new material passes for lift")
	expect(model.find_children("Port_*","Node3D",true,false).size()==1,"Ventilation remains the only module connector")
	model.free()
	var compact:=Factory.create("furnace",true)
	expect(compact!=null,"Legacy compact model remains available for existing saves")
	compact.free()
	print("FURNACE_LIFT_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
