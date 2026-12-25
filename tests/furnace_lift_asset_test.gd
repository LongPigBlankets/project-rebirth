extends SceneTree
## The Basic Furnace: the tall brick-and-iron furnace with the lift winding round it, and nothing else on its plot.
const Factory=preload("res://scripts/steel_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var model:=Factory.create("furnace"); var at:=func(name:String) -> Vector3:
		var mark:=model.find_child(name,true,false) as Node3D; expect(mark!=null,"Has "+name)
		return Vector3.ZERO if mark==null else mark.position
	var foot:Vector3=at.call("LiftFoot"); var discharge:Vector3=at.call("LiftDischarge"); var throat:Vector3=at.call("ChargingThroat"); var bin:Vector3=at.call("ReceivingBin")
	expect(foot.y<1.5 and bin.y<3.5 and foot.x<0. and bin.x<foot.x,"The bins feed the foot of the lift near the ground")
	expect(discharge.y<throat.y and discharge.y>24. and Vector2(discharge.x-throat.x,discharge.z-throat.z).length()<2.9,"The lift ends inside the hopper's rim, just under its lid")
	var takeoff:Vector3=at.call("ExhaustTakeoff"); var back:Vector3=at.call("ExhaustReturn"); var out:Vector3=at.call("Port_exhaust")
	expect(takeoff.y>throat.y and is_equal_approx(back.y,out.y) and is_equal_approx(back.x,out.x) and out.y<3.5,"The gas pipe comes down from the top and runs low to its outlet")
	var previous:=100000
	for level in ["near","medium","far"]:
		var mesh:=model.find_child("Steel_"+level,true,false) as MeshInstance3D
		expect(mesh!=null,"Has a model for "+level); if mesh==null: continue
		var bounds:AABB=mesh.transform*mesh.get_aabb()
		expect(bounds.position.x>=-10.001 and bounds.end.x<=10.001 and bounds.position.z>=-12.001 and bounds.end.z<=12.001 and bounds.position.y>=-.001,"It stays on its 20 x 24 m plot")
		expect(bounds.end.y>29.9 and bounds.end.y<preload("res://scripts/building_height.gd").of("furnace"),"It is 30 m tall: %.2f"%bounds.end.y)
		expect(mesh.mesh.get_surface_count()<=20,"At most twenty materials")
		var triangles:int=mesh.mesh.get_faces().size()/3; expect(triangles<previous,"Lighter further away"); previous=triangles
	expect(model.find_children("Port_*","Node3D",true,false).size()==5,"The ore belt, ventilation, the iron tap, heat and fumes are the only module connectors")
	for port in Definitions.BUILDING_TYPES.furnace.ports: expect((at.call("Port_"+port.id) as Vector3).distance_to(preload("res://scripts/asset_contract.gd").position(port,[10,12]))<.01,port.id+" is where the game has it")
	expect(model.find_child("Yard_slag_ne",true,false).visible and not model.find_child("Yard_slag_se",true,false).visible,"Iron by one tap, slag by the other")
	model.free()
	# Grade 2 stands on the same plot, 45 m tall (owner, 25 December 2026).
	var row:Dictionary=Definitions.BUILDING_TYPES.furnace_g2; expect(Definitions.BUILDINGS.furnace_g2.size==Definitions.BUILDINGS.furnace.size and Definitions.BUILDINGS.furnace.size==Vector2i(10,12),"One plot for both grades")
	var tall:Node3D=load(row.asset).instantiate(); var top:float=(tall.find_child("Steel_near",true,false) as MeshInstance3D).get_aabb().end.y; expect(absf(top-45.)<.3 and top<row.hit_height,"45 m tall: %.2f"%top); tall.free()
	print("FURNACE_LIFT_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
