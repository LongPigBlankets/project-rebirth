extends SceneTree
## The grade 1 Large Exhaust Chimney's model: a 40 m chimney on 10 by 10 m, its pipe, its triangle counts and its colliders' height.
const Factory=preload("res://scripts/steel_factory.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const LIMIT:={"near":37000,"medium":11500,"far":4000}
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
## How far the model reaches from its middle between two heights.
func reach(faces:PackedVector3Array,low:float,high:float) -> float:
	var far:=0.
	for p in faces:
		if p.y>=low and p.y<=high: far=maxf(far,Vector2(p.x,p.z).length())
	return far
func _init() -> void:
	var model:=Factory.create("exhaust_chimneys"); var other:=Factory.create("exhaust_chimneys"); var row:Dictionary=Definitions.BUILDING_TYPES.exhaust_chimneys
	expect(DataSchema.vector2i_value(row.footprint)==Vector2i(5,5),"On 10 by 10 m"); expect(row.worker_slots==0,"Nobody works there")
	for level in LIMIT:
		var part:MeshInstance3D=model.find_child("Steel_"+level,true,false); expect(part!=null,"Drawn at "+level)
		if part==null: continue
		expect(part.mesh==other.find_child("Steel_"+level,true,false).mesh,"Shared mesh"); var total:int=part.mesh.get_faces().size()/3; print(level," ",total); expect(total<LIMIT[level],"%s has %d triangles"%[level,total])
		var box:AABB=part.transform*part.get_aabb(); expect(box.position.x>=-5.001 and box.end.x<=5.001 and box.position.z>=-5.001 and box.end.z<=5.001 and box.position.y>=-.001,"It stays on its plot: %s"%box)
		expect(box.size.x>9.9 and box.size.z>9.9,"It fills the plot: %s"%box.size); expect(absf(box.end.y-40.)<.02 and preload("res://scripts/building_height.gd").of("exhaust_chimneys")==40.,"40 m tall: %.2f"%box.end.y)
		expect(part.visibility_range_begin==Factory.RANGES["Steel_"+level].x and part.visibility_range_end==Factory.RANGES["Steel_"+level].y,"Shown at the right distance")
		for s in part.mesh.get_surface_count(): expect((part.get_active_material(s) as BaseMaterial3D).transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque")
		var f:=part.mesh.get_faces(); expect(reach(f,30.,40.01)<2.2 and reach(f,5.,6.)>4.9,"Slender above, wide and reinforced below"); expect(reach(f,8.6,40.01)<2.9,"The chimney keeps inside its own collider")
	for port in row.ports:
		var mark:Node3D=model.find_child("Port_"+port.id,true,false); expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.01,"The pipe ends at its port")
	var mouth:Node3D=model.find_child("StackMouth",true,false); expect(mouth!=null and mouth.position.is_equal_approx(Vector3(0,40,0)),"The mouth")
	expect(absf(preload("res://scripts/operation_view.gd").PROFILES.exhaust_chimneys[1].y-40.)<.5,"The smoke starts at the mouth"); expect(model.find_children("*","Light3D",true,false).is_empty(),"No lights of its own")
	model.free(); other.free()
	print("LARGE_EXHAUST_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
