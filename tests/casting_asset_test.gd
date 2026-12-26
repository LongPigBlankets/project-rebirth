extends SceneTree
## The grade 1 casting wheel: its size and triangle counts, its ports, and that the machinery works as a machine should
## through a whole batch (tools/blender/casting_ingot_wheel_builder.py, scripts/casting_wheel_model.gd).
const Factory=preload("res://scripts/steel_factory.gd")
const Model=preload("res://scripts/casting_wheel_model.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const LIMIT:={"near":102000,"medium":45000,"far":19500}
const LATE:=20 # A batch by which the wheel is full.
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func within(node:Node3D,root_node:Node3D) -> Transform3D:
	var t:=node.transform; var p:=node.get_parent()
	while p!=null and p!=root_node: t=p.transform*t; p=p.get_parent()
	return t
func shown(node:Node3D,root_node:Node3D) -> bool:
	while node!=root_node:
		if not node.visible: return false
		node=node.get_parent()
	return true
func box(model:Node3D,id:String) -> AABB:
	var mesh:MeshInstance3D=model.find_child(id+"_near",true,false); return within(mesh,model)*mesh.get_aabb()
func _init() -> void:
	var model:=Factory.create("casting_mould"); var other:=Factory.create("casting_mould"); var row:Dictionary=Definitions.BUILDING_TYPES.casting_mould
	expect(model!=null and model.get_script()==Model,"The casting wheel is the model")
	if model==null or model.get_script()!=Model: quit(1); return
	expect(DataSchema.vector2i_value(row.footprint)==Vector2i(10,18),"On 20 by 36 m"); expect(row.worker_slots==2,"Two may work there")
	figures(model,other); ports(model,row); batch(model); wheel(model); stopped(model,other)
	model.free(); other.free()
	print("CASTING_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)

func figures(model:Node3D,other:Node3D) -> void:
	for level in LIMIT:
		var total:=0
		for mesh in model.find_children("*_"+level,"MeshInstance3D",true,false):
			total+=mesh.mesh.get_faces().size()/3
			expect(mesh.visibility_range_begin==Factory.RANGES["Steel_"+level].x and mesh.visibility_range_end==Factory.RANGES["Steel_"+level].y,"Shown at the right distance: "+mesh.name)
			for s in mesh.mesh.get_surface_count():
				var m:Material=mesh.get_active_material(s); expect(m is ShaderMaterial or (m as BaseMaterial3D).transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque")
		print("CASTING ",level," ",total); expect(total<LIMIT[level],"%s has %d triangles, castings and all"%[level,total])
		var part:MeshInstance3D=model.find_child("Steel_"+level,true,false); expect(part.mesh==other.find_child("Steel_"+level,true,false).mesh,"Shared mesh")
		var b:AABB=part.get_aabb(); expect(b.position.x>=-10.001 and b.end.x<=10.001 and b.position.z>=-18.001 and b.end.z<=18.001 and b.position.y>=-.001 and b.size.x>19.9 and b.size.z>35.9,"It fills its plot and stays on it: %s"%b)
		expect(b.end.y<10.5 and preload("res://scripts/building_height.gd").of("casting_mould")==10.5,"Under 10.5 m: %.2f"%b.end.y)
	expect(model.find_children("*","Light3D",true,false).is_empty(),"No lights of its own"); expect(not model.is_processing(),"No clock of its own")
	var far:=0.
	for p in (model.find_child("CastingWheel_near",true,false) as MeshInstance3D).mesh.get_faces(): far=maxf(far,Vector2(p.x,p.z).length())
	expect(far>8.6 and far<8.95,"The wheel is 17 m across and clears the plot's edge as it turns: %.2f"%far)
	# One ingot, by the size of those on the lorries (0.73 x 0.25 x 0.15 m).
	var one:AABB=(model.find_child("LooseIngots_near",true,false) as MeshInstance3D).get_aabb()
	expect(absf(one.size.x-(11*.455+.285))<.01 and absf(one.size.y-.14)<.02 and absf(one.size.z-1.66)<.02,"Two rows of twelve ingots 0.72 x 0.28 x 0.14 m: %s"%one.size)
func ports(model:Node3D,row:Dictionary) -> void:
	for port in row.ports:
		var mark:Node3D=model.find_child("Port_"+port.id,true,false)
		expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.01 and is_equal_approx(mark.position.y,.8),"Port "+port.id)
	expect(absf(box(model,"metal_channel").position.y-.8)<.001 and absf(box(model,"metal_channel").position.x+10.)<.001,"The metal comes in at the channel's height, from the plot's edge")

func batch(model:Node3D) -> void:
	var before:={"run":-1.,"turn":0.}; var ropes:=-1.; var poured:=0; var lifted:=false; var most:=0.
	for i in 201:
		var p:=i/200.; model.sync_cycle(p,LATE,true,true,0.,true); var q:Dictionary=model.pose
		# Pan, ropes and weight.
		var rim:float=model.parts.PanLift.position.y; var rope:float=model.parts.PanRope.scale.y+model.parts.WeightRope.scale.y
		if ropes<0.: ropes=rope
		expect(absf(rope-ropes)<.001,"What the pan gains the weight loses: %.3f"%p); expect(model.parts.Counterweight.position.y>=.29 and model.parts.Counterweight.position.y+2.1<9.6,"The weight stays between the ground and the beams")
		if rim>Model.PAN_DOWN+.05: expect(model.parts.ChannelFlap.rotation.z>1.,"The channel's end is folded away before the pan moves past it: %.3f"%p)
		var pan:=box(model,"Pan"); expect(pan.position.y>.14,"The pan stays above the ground"); expect(rim<6.29 or pan.position.y>4.55,"And above the trough: %.2f"%pan.position.y)
		expect(pan.position.z>Model.PAN.z-1.6 and (rim>6.2 or pan.end.z<Model.PAN.z+1.55),"It passes the head of the trough without touching")
		if model.parts.metal_pan.visible:
			var level:Vector3=within(model.parts.metal_pan,model).origin; var lip:float=rim-Model.BORE*sin(model.parts.Pan.rotation.x); expect(level.y<=lip+.002,"Its metal stands no higher than its lip: %.3f"%p); most=maxf(most,model.parts.metal_pan.scale.x)
		if model.parts.metal_pour.visible:
			poured+=1; var from:Vector3=model.parts.metal_pour.position; var foot:=from+Vector3(0,-model.parts.metal_pour.scale.y,model.parts.metal_pour.scale.z)
			expect(absf(foot.y-Model.HEAD)<.001 and foot.z>-9.24 and foot.z<-8.38,"The stream lands in the box at the trough's head: %.2f at %.3f"%[foot.z,p]); expect(rim>6.29,"It is poured from the top")
		# Wheel.
		expect(q.turn>=before.turn,"The wheel only turns forward"); before.turn=q.turn
		if model.parts.metal_mould.visible: expect(q.turn==1.,"Nothing is poured into a moving mould"); expect(q.fill>0. and q.fill<=1.,"It fills")
		# Hoist.
		if q.hung:
			var at:=within(model.carried,model); var middle:=at*Vector3(Model.MIDDLE,0,0)
			if p>.13 and p<.14: expect(middle.distance_to(Vector3(-1,Model.TOP,1.4+Model.MIDDLE))<.01,"The oldest casting stops under the hoist: %s"%middle)
			if at.origin.y>2.: lifted=true
			if absf(middle.z-(1.4+Model.MIDDLE))>.05 and p>.2: expect(at.origin.y>1.9 or middle.z>Model.TABLE_Z-.05,"It clears the wheel's rim before it moves off, %.3f: %.2f"%[p,at.origin.y])
			expect(middle.z<Model.TABLE_Z+.01 and not q.rolling,"One casting, in one place")
			expect(model.parts.HoistRope.scale.y>.2,"The hook stays below its hoist")
		if q.rolling: expect(q.run>=before.run,"The ingots only roll outward"); before.run=q.run; expect(is_equal_approx(model.parts.LooseIngots.position.y,Model.LOOSE),"On the rollers")
	expect(poured>40 and lifted and most>1.1,"A full pan is poured and a casting lifted: %d, %.2f"%[poured,most])
	expect(model.pose.run>5.7,"The last ingots have left at the end"); expect(model.hot[model.parts.LooseIngots][2]<3.2,"And none is drawn beyond the plot's edge: %.2f"%model.hot[model.parts.LooseIngots][2])
	# The end of one batch is the beginning of the next.
	var end:={}; model.sync_cycle(1.,LATE,true,true,0.,true)
	for id in ["PanLift","Counterweight","HoistTrolley","Spreader"]: end[id]=model.parts[id].position
	var was:=range(9).map(func(i): return model.castings[i].rotation.y)
	model.sync_cycle(0.,LATE+1,true,true,0.,true)
	for id in end: expect(model.parts[id].position.distance_to(end[id])<.02,"No jump between batches: "+id)
	for i in range(1,9): expect(absf(angle_difference(model.castings[i].rotation.y,was[i-1]))<.001,"Each casting is where it was, now one batch older: %d"%i)

func wheel(model:Node3D) -> void:
	# It fills one plate for every batch, and only then does the hoist get work.
	for n in 14:
		model.sync_cycle(.7,n,true,true,0.,true)
		expect(model.castings.filter(func(c): return c.visible).size()==mini(9,n+1),"Batch %d: %d castings"%[n,model.castings.filter(func(c): return c.visible).size()]); expect(model.pose.rolling==(n>=Model.FIRST_OUT),"The first ingots come after nine batches: %d"%n)
		model.sync_cycle(0.,n,false,false,0.,true); expect(model.castings.filter(func(c): return c.visible).size()==mini(9,n),"Between batches, %d"%n)
	var last:=2.
	for i in 9: var h:float=Model.heat_at(Model.POUR+i); expect(h<last and h>.3,"Older castings are duller, and none goes dark: %.2f"%h); last=h
	model.sync_cycle(.4,LATE,true,true,0.,true)
	for i in 9: # Poured in the west; then round by the north and the east.
		var c:Vector3=within(model.castings[i],model)*Vector3(Model.MIDDLE,0,0)-Model.HUB; var place:=fposmod(atan2(-c.x,c.z),TAU)/TAU*12.
		expect(absf(place-(Model.POUR+i))<.01,"Station %d is %.2f places clockwise from the south"%[Model.POUR+i,place])
	expect(absf(model.hot[model.castings[0]][2]-(2.9+5.45*model.pose.fill))<.001,"The runner fills from the hub outward")

func stopped(model:Node3D,other:Node3D) -> void:
	for p in [.05,.18,.35,.5,.66,.9]:
		model.sync_cycle(p,LATE,true,true,0.,true); var kept:Array=model.parts.keys().map(func(id): return within(model.parts[id],model))
		model.sync_cycle(p,LATE,false,true,0.,true)
		for id in ["metal_pour","metal_chute","metal_mould","metal_trough","metal_channel","metal_fill"]: expect(not model.parts[id].visible,"Nothing runs while work is stopped: "+id)
		var still:Array=model.parts.keys().map(func(id): return within(model.parts[id],model)); expect(range(kept.size()).all(func(i): return kept[i].is_equal_approx(still[i])),"Stopped work keeps its pose, %.2f"%p)
		other.sync_cycle(p,LATE,false,true,0.,true); expect(other.parts.keys().all(func(id): return within(other.parts[id],other).is_equal_approx(within(model.parts[id],model))),"A saved game reopens in the same pose, %.2f"%p)
	model.sync_cycle(0.,3,false,false,6.,true); expect(model.parts.LooseIngots.visible,"Finished ingots wait on the rollers"); model.sync_cycle(0.,3,false,false,0.,true); expect(not model.parts.LooseIngots.visible,"Until Cooling takes them")
	model.sync_cycle(0.,0,false,false,0.,true); expect(not model.parts.metal_pot.visible and not model.parts.metal_pan.visible and model.castings.all(func(c): return not c.visible),"A new wheel is cold and empty")
	model.sync_cycle(.4,LATE,false,true,6.,false); expect((model.castings+[model.carried,model.parts.LooseIngots]).all(func(c): return not c.visible),"An unusable building shows no hot metal")
	for p in [-1.,99.]: model.sync_cycle(p,0,false,true,0.,true); expect(model.parts.PanLift.position.is_finite(),"Odd progress does no harm")
