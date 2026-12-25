extends SceneTree
## The grade 1 Exhaust Chimney: one 22 m chimney on 6 by 6 m, which takes all that one furnace and its Heat Source give off.
const Factory=preload("res://scripts/steel_factory.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const Gas=preload("res://scripts/gas_pipes.gd")
const LIMIT:={"near":15000,"medium":5000,"far":2000}
const AT:=Vector2i(60,112) # Clear, level ground.
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	create_timer(60).timeout.connect(func(): push_error("Out of time"); quit(1))
	model(); works(); wall(); pipes()
	print("SMALL_EXHAUST_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
func model() -> void:
	var made:=Factory.create("exhaust_tower"); var row:Dictionary=Definitions.BUILDING_TYPES.exhaust_tower
	expect(DataSchema.vector2i_value(row.footprint)==Vector2i(3,3) and row.worker_slots==0,"On 6 by 6 m, with nobody there")
	for level in LIMIT:
		var part:MeshInstance3D=made.find_child("Steel_"+level,true,false); expect(part!=null,"Drawn at "+level)
		if part==null: continue
		var total:int=part.mesh.get_faces().size()/3; print(level," ",total); expect(total<LIMIT[level],"%s has %d triangles"%[level,total])
		var box:AABB=part.transform*part.get_aabb(); expect(box.position.x>=-3.001 and box.end.x<=3.001 and box.position.z>=-3.001 and box.end.z<=3.001 and box.position.y>=-.001,"It stays on its plot: %s"%box)
		expect(absf(box.end.y-22.)<.02 and preload("res://scripts/building_height.gd").of("exhaust_tower")==22.,"22 m tall: %.2f"%box.end.y)
		var wide:=0.; var slim:=0.
		for p in part.mesh.get_faces():
			if p.y>1.95 and p.y<2.9: wide=maxf(wide,absf(p.x))
			if p.y>5.8: slim=maxf(slim,maxf(absf(p.x),absf(p.z)))
		expect(wide>1.15 and wide<1.45,"A straight brick foot about 2.4 m wide: %.2f"%wide); expect(slim>.85 and slim<1.1,"A straight tube a bit slimmer than the brick: %.2f"%slim)
	for port in row.ports:
		var mark:Node3D=made.find_child("Port_"+port.id,true,false); expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.01,"The pipe ends at its port")
	expect(made.find_children("StackMouth*","",true,false).size()==1,"One mouth")
	expect(absf(preload("res://scripts/operation_view.gd").PROFILES.exhaust_tower[1].y-22.)<.5,"The smoke starts at the mouth"); made.free()
func put(w:WorldState,kind:String,tile:Vector2i,turn:=0) -> BuildingData:
	var b:=w.place_building(kind,tile,turn,true); expect(b!=null,"Room for %s: %s"%[kind,w.placement_error(kind,tile,turn,-1,true)]); return b
## As in the 80 by 80 m plan: the chimney leans on the furnace and the Heat Source at once, whichever way it is turned.
func works() -> void:
	for turn in 4:
		var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true; w.stock.hematite=500.; w.stock.coal=100.
		var furnace:=put(w,"furnace",AT); var fire:=put(w,"heat_source",AT+Vector2i(10,2)); var small:=put(w,"exhaust_tower",AT+Vector2i(10,9),turn); w.set_recipe(furnace,"preheat_hematite")
		for b in [furnace,fire]:
			var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.skills.metallurgy=3; w.settlers.append(s); s.position=Definitions.tile_center(b.work_tiles()[0])
			w.assign(s,"Work",b.id); s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
		for i in 75: w.advance(Definitions.TICK)
		expect(furnace.stats.exhaust_destination==small.id and fire.stats.exhaust_destination==small.id,"Turn %d takes both"%turn)
		expect(small.stats.exhaust_received_per_hour==100. and small.stats.exhaust_overflow_per_hour==0.,"75 and 25 fill it exactly: %s · %s · %s"%[small.status,furnace.status,fire.status])
## A pipe may come to three of its walls, but not to the side the soot is raked out on.
func wall() -> void:
	for turn in 4:
		var b:=BuildingData.new(); b.kind="exhaust_tower"; b.tile=Vector2i(10,10); b.quarter_turns=turn; var shut:=[]
		for side in [Vector2i.UP,Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT]:
			var cells:=range(3).map(func(i): return Vector2i(11,11)+side+Vector2i(side.y,side.x)*(i-1))
			var open:=cells.filter(func(c): return not Gas.wall(b,c,side).is_empty()).size(); expect(open in [0,3],"A whole side or none")
			if open==0: shut.append(side)
		expect(shut==[preload("res://scripts/industrial_modules.gd").rotate(Vector2i.UP,turn)],"Only the soot door's side is shut: %s"%[shut])
## The chimney stands in the middle of its plot, so what meets it at the edge must run on into the brickwork.
func pipes() -> void:
	for turn in 4:
		var w:=WorldState.new(); w.research.cheat_unlock_all=true
		var furnace:=put(w,"furnace",AT); var small:=put(w,"exhaust_tower",AT+Vector2i(10,9),turn); put(w,"heat_source",AT+Vector2i(10,2)); var middle:=small.world_position(); middle.y=0.
		var Slide:=preload("res://scripts/port_slide.gd"); var joints:=Slide.joints(w.buildings); joints.append_array(Slide.flues(w.buildings,joints))
		var met:=joints.filter(func(j): return j.to==small.id and j.transport=="exhaust"); expect(met.any(func(j): return j.from==furnace.id),"The furnace's fumes come over the edge")
		for joint in met:
			var pipe:MeshInstance3D=Slide.draw(joint,0.); var near:=INF
			for p in pipe.mesh.get_faces(): near=minf(near,Vector2(p.x-middle.x,p.z-middle.z).length())
			expect(near<1.,"It reaches the brickwork: %.2f"%near); expect(joint.height<2.6,"Below the top of the brick"); pipe.free()
		for side in [Vector2i.UP,Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT]:
			for i in 3:
				var inlet:=Gas.wall(small,small.tile+Vector2i.ONE+side+Vector2i(side.y,side.x)*(i-1),side)
				if not inlet.is_empty(): expect(Vector2(Gas.fitting(inlet,0.).points[-1].x-middle.x,Gas.fitting(inlet,0.).points[-1].z-middle.z).length()<1.,"So does a Gas Pipe")
