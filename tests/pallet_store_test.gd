extends SceneTree
## The Palletised Storage: its model, what it takes, who brings goods to it and how its racks fill.
const Pallets=preload("res://scripts/pallet_store.gd")
const Loose=preload("res://scripts/loose_store.gd")
const Factory=preload("res://scripts/power_factory.gd")
const KIND:="pallet_store_g1"
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	create_timer(60).timeout.connect(func(): push_error("timed out"); quit(1))
	run.call_deferred()
func batches(model:Node3D,part:String) -> int:
	var sum:=0
	for batch:MultiMeshInstance3D in model.find_children("Pallets_*_"+part,"MultiMeshInstance3D",true,false):
		if batch.visible: sum+=batch.multimesh.instance_count
	return sum
func model() -> void:
	var row:Dictionary=Definitions.BUILDING_TYPES[KIND]; var liquid:Dictionary=Definitions.BUILDING_TYPES.liquid_storage_g1
	expect(row.footprint==liquid.footprint,"The same plot as the Liquid Storage"); expect(is_equal_approx(row.hit_height-liquid.hit_height,2.),"and 2 m taller")
	var m:=Factory.create(KIND); preload("res://scripts/shared_finish.gd").refine(m,KIND); var top:=0.
	for level in ["near","medium","far"]:
		var count:=0
		for mesh:MeshInstance3D in m.find_children("*_"+level,"MeshInstance3D",true,false):
			var box:=mesh.mesh.get_aabb(); count+=mesh.mesh.get_faces().size()/3; top=maxf(top,box.end.y)
			expect(box.position.x>=-5.005 and box.end.x<=5.005 and box.position.z>=-3.005 and box.end.z<=3.005,"%s stays on its plot"%mesh.name)
			expect(mesh.visibility_range_begin==Pallets.RANGES[level].x,"%s is drawn at its distance"%mesh.name)
			for i in mesh.mesh.get_surface_count(): expect(mesh.get_active_material(i).vertex_color_use_as_albedo,"%s shows its painted colours"%mesh.name)
		var goods:=0
		for batch:MultiMeshInstance3D in m.find_children("Pallets_*_"+level,"MultiMeshInstance3D",true,false):
			expect(batch.visibility_range_begin==Pallets.RANGES[level].x and batch.visibility_range_end==Pallets.RANGES[level].y,"%s is drawn at its distance"%batch.name)
			expect(batch.multimesh.mesh.surface_get_material(0).vertex_color_use_as_albedo,"%s shows its painted colours"%batch.name)
			goods+=batch.multimesh.instance_count*batch.multimesh.mesh.get_faces().size()/3
		print("%s: %d triangles, %d more in goods"%[level,count,goods]); expect(count+goods<={"near":62000,"medium":20000,"far":6000}[level],"%d triangles %s"%[count+goods,level])
	expect(row.hit_height>=top-.1 and row.hit_height<top+.3,"Click box %.1f m for %.1f m"%[row.hit_height,top])
	expect(m.find_children("Load_*","",true,false).is_empty(),"The sample pallets are gone")
	for port in row.ports: expect(m.find_child("Port_"+port.id,true,false)!=null,"Marker "+port.id)
	# Pallets stand on the plot, under the roof, and no two in one place.
	var seen:={}
	for at:Transform3D in Pallets.slots():
		var p:=at.origin; seen[p.snappedf(.01)]=true; expect(absf(p.x)+.47<=5. and absf(p.z)+.47<=3. and p.y+.85<8.2,"A pallet at %s"%p)
	expect(seen.size()==74 and Pallets.slots().size()==74,"74 places: %d"%seen.size())
	for share in [1.,.5,.25,0.]:
		Pallets.stack(m,Pallets.plan({"box":3.,"plate":1.},share))
		for level in ["near","medium","far"]: expect(batches(m,level)==roundi(74*share),"%.0f%% full shows %d pallets %s"%[share*100,batches(m,level),level])
	var half:=Pallets.plan({"box":3.,"plate":1.},1.); expect(absi(half.count("plate")-18)<=2,"A quarter of the weight is plates: %d of 74"%half.count("plate"))
	expect(Pallets.plan({"box":3.,"plate":1.},.5)==half.slice(0,37),"What stands there stays when more arrives")
	expect(Pallets.plan({"box":.1},.0001).size()==1,"A little shows as one pallet"); m.free()
	# One settlement's store must not change another's.
	var a:=Factory.create(KIND); var b:=Factory.create(KIND); Pallets.stack(a,[]); expect(batches(a,"near")==0 and batches(b,"near")>60,"Two stores are drawn apart"); a.free(); b.free()
func takes() -> void:
	for id in ["steel","sheet","iron","brick","piping","moving_parts","fastener","tool","rebar","copper_plates","medicine","tinned_goods","eggs","concrete_block","sawn_lumber","clothing"]: expect(Definitions.GOODS.has(id) and Pallets.takes(id),"It takes "+id)
	for id in ["coal","slag","sand","cement","hematite","scrap","water","diesel","oxygen","molten_steel","hot_cast_steel","molten_copper","hot_cast_iron","molten_hematite","wood_ash","motor","truck","frozen_meat","wood","electricity","nothing"]: expect(not Pallets.takes(id),"It refuses "+id)
	for id in Definitions.GOODS: expect(not (Pallets.takes(id) and Loose.loose(id)),"%s belongs in one kind of store"%id)
	for port in Definitions.BUILDING_TYPES[KIND].ports:
		expect(port.carries==Definitions.BUILDING_TYPES[KIND].ports[0].carries,"Both ports carry the same")
		for id in port.carries: expect(Pallets.takes(id),"A port carries what the store takes: "+id)
	for id in Definitions.GOODS: expect(not Pallets.takes(id) or id in Definitions.BUILDING_TYPES[KIND].ports[0].carries,"and all of it: "+id)
	for shape in Pallets.SHAPES:
		expect(shape in Pallets.LOOKS,shape)
		for id in Pallets.SHAPES[shape]: expect(Definitions.GOODS.has(id) and Pallets.takes(id) and Pallets.look(id)==shape,"%s looks like %s"%[id,shape])
func site(w:WorldState,kind:String,from:Vector2i) -> BuildingData:
	for y in range(from.y,from.y+30,3):
		for x in range(from.x,from.x+30,3):
			if w.placement_error(kind,Vector2i(x,y),0,-1,true)=="": return w.place_building(kind,Vector2i(x,y),0,true)
	return null
func run() -> void:
	model(); takes()
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	var racks:=site(w,KIND,Vector2i(40,30)); var bay:=site(w,"loose_store_g1",Vector2i(60,30)); expect(racks!=null and bay!=null,"The stores stand on the map")
	w.stock.clear(); w.stock.coal=400.; expect(Pallets.total(Pallets.held(w))==0. and Pallets.report(w,racks)=="Racks empty","Coal leaves the racks empty: "+Pallets.report(w,racks))
	w.stock.steel=100.; w.stock.rebar=25.; var kg:=100.*Definitions.unit_weight("steel")+25.*Definitions.unit_weight("rebar"); var mix:=Pallets.held(w)
	expect(mix.has("plate") and mix.has("pipe") and is_equal_approx(Pallets.total(mix),kg) and is_equal_approx(Pallets.level(w,mix),minf(1.,kg/500.)),"Steel and Rebar count by weight: %s"%mix)
	w.stock.steel=90000.; expect(Pallets.level(w,Pallets.held(w))==1.,"More than it is drawn for still counts")
	var s:=SettlerData.new(); s.id=1; w.settlers.append(s); s.position=Definitions.tile_center(racks.entrance_tile()); s.carried_good="steel"; s.carried_grade=1; s.carried_amount=2
	var target:=w._delivery_target(s,true); expect(target.get("building")==racks.id and target.get("mode")=="storage","Steel in hand goes to the racks beside them: "+str(target))
	expect(w._delivery_target(s).get("building")!=racks.id,"Meals and vehicles still look for Storage")
	s.carried_good="coal"; expect(w._delivery_target(s,true).get("building")!=racks.id and not (w.assign(s,"Haul",racks.id) and s.workplace_id==racks.id),"Coal does not go there, nor when ordered")
	s.carried_good="steel"; expect(w.assign(s,"Haul",racks.id) or s.job=="Haul","A settler with Steel can be sent there")
	var before:=0.
	for token in w.stock:
		if Pallets.Inventory.good(token)=="steel": before+=DataSchema.number(w.stock[token])
	for i in 40:
		if s.carried_amount==0: break
		w.advance(5)
	expect(s.carried_amount==0 and Pallets.Inventory.quantity(w.stock,"steel")>=before+2.,"The Steel is delivered")
	w.industry.rebuild(w); w.advance(60); expect("kg of stacked goods" in racks.status,"Status: "+racks.status)
	var m:=Factory.create(KIND); Pallets.sync(m,w,racks); expect(batches(m,"near")==74,"Full racks: %d"%batches(m,"near"))
	racks.enabled=false; m.set_meta("due",0); Pallets.sync(m,w,racks); expect(w.usable_building(racks) or batches(m,"near")==0,"A closed store shows nothing"); m.free()
	print("PALLET_STORE_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
