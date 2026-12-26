extends SceneTree
## The grade 1 Ventilation's model: its plot, connections, triangle counts and moving parts. industry_test.gd covers its electricity.
const Factory=preload("res://scripts/steel_factory.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const MOVING:=["VentilationRotor","VentilationMotorWheel","VentilationEngineWheel","MountedEngine"]
const LIMIT:={"near":85000,"medium":31000,"far":14000}
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
## How hard the turning blades push the air: along the shaft (x) and outwards from it (y). A snail shell needs the second.
func push(model:Node3D) -> Vector2:
	var part:MeshInstance3D=model.find_child("VentilationRotor_near",true,false); var f:=part.mesh.get_faces(); var result:=Vector2.ZERO
	for i in range(0,f.size(),3):
		var a:=part.transform*f[i]; var b:=part.transform*f[i+1]; var c:=part.transform*f[i+2]; var p:=(a+b+c)/3.; var flat:=Vector3(p.x,p.y,0)
		var n:=(c-a).cross(b-a)*.5; if flat.length()<1.9 or flat.length()>3.1 or absf(n.normalized().z)>.9: continue # The blades alone, not the plates that hold them.
		var hit:=n.dot(Vector3.BACK.cross(p)) # It turns anticlockwise seen from the front.
		if hit>0.: result+=Vector2(absf(n.normalized().z),n.normalized().dot(flat.normalized()))*hit
	return result
func _init() -> void:
	var model:=Factory.create("rudimentary_ventilation"); var other:=Factory.create("rudimentary_ventilation"); var row:Dictionary=Definitions.BUILDING_TYPES.rudimentary_ventilation
	expect(model.has_method("blow"),"The blower is the default"); expect(DataSchema.vector2i_value(row.footprint)==Vector2i(10,10),"On 20 by 20 m")
	expect(row.worker_slots==0 and row.motor_kw==5,"Its motor takes 5 kW and nobody works there")
	var span:=AABB()
	for level in LIMIT:
		var total:=0
		for group in ["Steel"]+MOVING:
			var part:MeshInstance3D=model.find_child(group+"_"+level,true,false); expect(part!=null,"%s at %s"%[group,level])
			if part==null: continue
			expect(part.mesh==other.find_child(str(part.name),true,false).mesh,"Shared mesh "+group); total+=part.mesh.get_faces().size()/3
			var spot:Transform3D=part.transform if group=="Steel" else part.get_parent().transform*part.transform
			var box:AABB=spot*part.get_aabb(); span=box if span.size==Vector3.ZERO else span.merge(box)
			expect(box.position.x>=-10.001 and box.end.x<=10.001 and box.position.z>=-10.001 and box.end.z<=10.001 and box.position.y>=-.001,"%s stays on its plot: %s"%[group,box])
			expect(part.visibility_range_begin==Factory.RANGES["Steel_"+level].x and part.visibility_range_end==Factory.RANGES["Steel_"+level].y,"Shown at the right distance: "+group)
			for s in part.mesh.get_surface_count(): expect((part.get_active_material(s) as BaseMaterial3D).transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque")
		print(level," ",total); expect(total<LIMIT[level],"%s has %d triangles"%[level,total])
	expect(span.size.x>19.5 and span.size.z>19.5,"It fills the plot: %s"%span.size); expect(absf(span.end.y-preload("res://scripts/building_height.gd").of("rudimentary_ventilation"))<.2,"Its height: %.2f"%span.end.y)
	for port in row.ports:
		var mark:Node3D=model.find_child("Port_"+port.id,true,false); expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.01,"The %s pipe ends at its port"%port.id)
	var great:Node3D=model.parts.VentilationRotor; var small:Node3D=model.parts.VentilationMotorWheel
	expect(not model.parts.MountedEngine.visible,"The Engine's bed starts empty")
	var air:=push(model); expect(air.y>20. and air.x<air.y*.05,"The blades throw the air outwards into the shell, not along the shaft: %s"%air)
	for i in 20: model.blow(.1,0.,false)
	expect(model.phase==0. and great.rotation.z==0.,"Still without air to give")
	model.blow(.1,6.,true); expect(model.parts.MountedEngine.visible and model.speed<.1,"The heavy wheel starts slowly, with the Engine on its bed")
	for i in 60: model.blow(.1,6.,false)
	expect(is_equal_approx(model.speed,model.PACE) and not model.parts.MountedEngine.visible,"And reaches full speed")
	var before:float=model.phase; model.blow(.05,6.,false)
	expect(model.phase>before,"Anticlockwise from the front, towards the outlet at the lower right")
	expect(absf(angle_difference(small.rotation.z,model.phase*model.RADIUS.x/model.RADIUS.y))<.001,"The belt drives both wheels alike")
	for i in 60: model.blow(.1,1.,false)
	expect(model.speed<model.PACE*.35 and model.speed>0.,"Short of power it turns slowly")
	for i in 100: model.blow(.1,0.,false)
	expect(model.speed==0.,"And it runs down")
	model.pose(TAU*model.RADIUS.y*50.-.001); var a:float=small.rotation.z; model.pose(TAU*model.RADIUS.y*50.+.001)
	expect(absf(angle_difference(a,small.rotation.z))<.02,"No jump where the count starts again")
	expect(not model.is_processing(),"Nothing runs by itself")
	model.free(); other.free()
	print("VENTILATION_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
