extends SceneTree
## Furnaces G3 and G4 and Compressor G1 as installed: they fill their plots without leaving them, and their moving parts stay true to the machine.
const Factory:=preload("res://scripts/power_factory.gd")
const Routes:=preload("res://scripts/module_routes.gd")
const Contract:=preload("res://scripts/asset_contract.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func bounds(node:Node3D,root_node:Node3D,level:="_near") -> AABB:
	var out:=AABB(); var first:=true
	for m in ([node] if node is MeshInstance3D else [])+node.find_children("*"+level,"MeshInstance3D",true,false):
		var to:=Transform3D.IDENTITY; var n:Node=m
		while n!=root_node: to=n.transform*to; n=n.get_parent()
		var box:AABB=to*m.get_aabb(); out=box if first else out.merge(box); first=false
	return out
func _init() -> void:
	for kind in ["compressor_g1","furnace_g3","furnace_g4"]:
		var row:=Routes.row(kind); var model:=Factory.create(kind); expect(model!=null and model.has_method("run"),kind+" moves")
		if model==null: continue
		var half:=Vector2(row.footprint[0],row.footprint[1])
		for level in ["_near","_medium","_far"]:
			var box:=bounds(model,model,level); expect(box.position.x>=-half.x-.01 and box.end.x<=half.x+.01 and box.position.z>=-half.y-.01 and box.end.z<=half.y+.01,"%s%s stays on its plot %s"%[kind,level,box])
			expect(box.size.x>half.x*1.95 and box.size.z>half.y*1.95 and box.end.y<=row.hit_height+.01 and box.end.y>row.hit_height-1.5,"%s%s fills it, %.1f m tall"%[kind,level,box.end.y])
		for port in row.ports:
			var mark:=model.find_child("Port_"+port.id,true,false) as Node3D
			expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.01,kind+" "+port.id)
		if kind=="compressor_g1":
			for i in 24:
				model.pose(i*TAU/12.); var top:=bounds(model,model); expect(top.end.y<=row.hit_height and top.position.y>-.05,"Compressor stays clear at %d"%i)
				for end in ["Front","Back"]:
					var plate:Node3D=model.parts["Plate"+end]; var leather:Node3D=model.parts["Leather"+end]; expect(leather.scale.y>.2 and leather.scale.y<1.6 and plate.position.y>leather.position.y,"Bellows %s at %d"%[end,i])
		else:
			var twin:bool=kind=="furnace_g4"; expect(model.twin()==twin and model.electrodes.size()==(6 if twin else 3),kind+" has its electrodes")
			expect(model.streams.size()==(2 if twin else 1),kind+" pours from every shell"); expect(not model.pool.visible,"Cold until it works")
			var poured:={}; var lowest:=99.; var cycle:float=model.period()*(2. if twin else 1.); var steps:=int(cycle*4.)
			for i in steps:
				model.pose(i*.25)
				for side in model.streams.size():
					if model.streams[side].visible:
						poured[side]=true
						for e in 3: expect(model.electrodes[side*3+e].position.y-model.foot[side*3+e].y>model.lift()*.75,"%s electrode %d is up while shell %d pours at %.1f"%[kind,e,side,i*.25])
				for e in model.electrodes.size(): lowest=minf(lowest,model.electrodes[e].position.y-model.foot[e].y)
				if twin:
					var melting:=range(2).filter(func(side): return range(3).all(func(e): return model.electrodes[side*3+e].position.y-model.foot[side*3+e].y<.4)); expect(melting.size()<=1,"One shell at a time takes the current")
					for side in 2:
						var tub:Node3D=model.skips[side][0]; var rope:Node3D=model.ropes[side]; var hung:float=rope.position.y-rope.scale.y; expect(tub.position.y>=.3 and hung>tub.position.y+1.4 and hung<tub.position.y+1.9 and rope.scale.y>.2,"Rope %d reaches its skip: %.2f, %.2f"%[side,hung,tub.position.y])
			expect(poured.size()==model.streams.size(),kind+" pours from every shell in turn"); expect(lowest>=0.,"Electrodes never sink below their lowest place")
			model.run(100.,false); expect(not model.pool.visible and not model.streams[0].visible,"It goes cold when it stops")
		model.free()
	print("ARC_FURNACE_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
