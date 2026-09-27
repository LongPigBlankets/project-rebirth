extends SceneTree
const Factory=preload("res://scripts/retort_factory.gd")
const Menu=preload("res://scripts/build_catalog.gd")
const Cheats=preload("res://scripts/cheats.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	expect(Definitions.GOODS.has("copper_plates"),"Copper Plates registered")
	expect(Cheats.resolve_good("copper plates")=="copper_plates" and Cheats.resolve_good("copper_plates")=="copper_plates","Cheat resolves ID and display name")
	var s:=SettlerData.new()
	expect(s.carry_capacity("copper_plates")==5,"Copper Plates haulable by settlers")
	expect(w.place_building("tent",Vector2i(30,42),0,true)!=null,"Tent for cheat spawn fixture")
	expect(Cheats.execute(w,"add copper plates 10").contains("Added 10"),"Copper Plates cheat produces pickup")
	expect(w.Construction.cost("retort")=={"copper_plates":10},"Retort costs exactly 10 plates")
	for kind in ["condenser","coolant_valve"]:
		expect(kind in Menu.grouped_buildings().production,"Production menu: "+kind)
		for rotation in range(4):
			var b:=BuildingData.new(); b.kind=kind; b.tile=Vector2i(40,30); b.quarter_turns=rotation
			var model:=Factory.create(kind); model.rotation.y=-rotation*PI*.5
			for p in w.Industry.ports(b):
				var anchor:Node3D=model.find_child("Port_"+p.id,true,false)
				expect(anchor!=null,"Authored marker: "+p.id)
				if anchor!=null:
					var height:float=.45 if p.transport=="gas" else .65
					var expected:Vector3=Definitions.tile_center(p.cell)-b.world_position()+Vector3(p.direction.x,height,p.direction.y)
					expect((model.transform*anchor.position).distance_to(expected)<.002,"Physical port alignment "+kind+str(rotation)+p.id)
			model.free()
		var model:=Factory.create(kind); var previous:=24000
		for lod in ["near","medium","far"]:
			var mesh:MeshInstance3D=model.find_child("Steel_"+lod,true,false)
			var triangles:int=mesh.mesh.get_faces().size()/3
			# Condenser curve samples prevent coarse coolant coils cutting into the process pipe.
			var limits:Dictionary={"near":20000,"medium":10000,"far":5000} if kind=="condenser" else {"near":16000,"medium":8000,"far":4000}
			expect(triangles<previous and triangles<limits[lod],"Bounded, decreasing LOD "+kind+lod); previous=triangles
			var bounds:AABB=mesh.transform*mesh.get_aabb()
			expect(bounds.position.x>=-3.04 and bounds.end.x<=3.04 and bounds.position.z>=-3.04 and bounds.end.z<=3.04,"6m footprint")
			expect(bounds.position.y>=-.005 and bounds.end.y<4,"Grounded model")
			for i in range(mesh.mesh.get_surface_count()):
				var material:StandardMaterial3D=mesh.get_active_material(i)
				var token:=preload("res://scripts/style_tokens.gd").token_for(material.resource_name)
				var shared_finish:bool=bool(preload("res://scripts/style_tokens.gd").material(token).get("preserve_finish",false))
				expect(not material.resource_name.begins_with("Retort_") or shared_finish,"Cooling uses own or shared finishes, never legacy retort copper/brick maps")
				expect(material.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque material")
				if material.albedo_texture!=null: expect(material.albedo_texture.get_image().has_mipmaps(),"Mipmaps preserved")
		model.free()
		var construction:=WorldState.new(); construction.needs_enabled=false; construction.research.cheat_unlock_all=true
		construction.stock.brick=100; construction.stock.copper_plates=100
		expect(construction.placement_error(kind,Vector2i(40,42),0).contains("Iron"),"Missing iron blocks construction")
		construction.stock.iron=100
		var site:=construction.place_building(kind,Vector2i(40,42),0)
		expect(site!=null and site.under_construction and site.worker_capacity()==2,"Two construction slots")
		if site!=null:
			var cost:Dictionary=Definitions.BUILDING_TYPES[kind].construction_cost
			expect(construction.stock.copper_plates==100 and construction.stock.iron==100-cost.iron and construction.stock.brick==100,"Iron cost paid; no copper needed for cooling modules")
			for i in range(2):
				var worker:=SettlerData.new(); worker.id=construction.next_id; construction.next_id+=1; construction.settlers.append(worker)
				worker.position=Definitions.tile_center(Vector2i(38,40+i))
				expect(construction.assign(worker,"Work",site.id),"Builder assigned")
				worker.path.clear(); worker.position=Definitions.tile_center(worker.work_tile)
				if i==0:
					construction.Construction.tick(construction,site,3600)
					expect(site.construction_progress==0,"One builder insufficient")
			construction.Construction.tick(construction,site,48*3600)
			expect(not site.under_construction and site.worker_capacity()==0,"48h completed; no operators required")
			expect(construction.settlers.all(func(worker): return worker.job=="Idle"),"Builders released")
	var retort:=w.place_building("retort",Vector2i(40,30),0,true)
	var condenser:=w.place_building("condenser",Vector2i(44,30),0,true)
	var valve:=w.place_building("coolant_valve",Vector2i(44,33),0,true)
	expect(retort!=null and condenser!=null and valve!=null,"Adjacent compound placed")
	if retort==null or condenser==null or valve==null: quit(1); return
	w.industry.tick(w)
	expect(w.industry.connected(w,retort,"gas_out")==condenser,"Retort gas joins condenser")
	expect(w.industry.connected(w,condenser,"coolant_in")==valve,"Coolant tank joins condenser")
	expect(w.Industry.port_matches(w,condenser).size()==2,"Both ports get green matching feedback")
	var gas:Dictionary=w.Industry.ports(retort)[0]
	var wrong:Dictionary=gas.duplicate(); wrong.cell=gas.cell+gas.direction; wrong.direction=-gas.direction; wrong.kind="in"; wrong.transport="liquid"
	expect(not w.Industry.ports_match(gas,wrong),"Gas never connects to coolant")
	var stock:Dictionary=w.stock.duplicate(true)
	for i in range(10): w.industry.tick(w)
	expect(w.stock==stock and condenser.batches==0 and valve.batches==0,"Prototype cannot create or consume fake goods")
	expect(condenser.status=="Ports connected · processing not configured","Connected status honest")
	valve.enabled=false; w.industry.tick(w)
	expect(valve.status=="Unavailable" and condenser.status.contains("Connect coolant inlet"),"Disabled coolant source unavailable")
	valve.enabled=true; condenser.stats={}; condenser.inventory_buffers={}; w.industry.tick(w)
	expect(condenser.status.contains("Ports connected"),"Null/default state safe")
	var path:="/private/tmp/rebirth-condenser-modules.json"
	expect(w.save_to(path)==OK,"Save succeeds")
	var loaded:=WorldState.load_from(path)
	expect(loaded!=null and loaded.get_building(valve.id).kind=="coolant_valve","New module loads")
	if loaded!=null:
		loaded.industry.tick(loaded)
		expect(loaded.get_building(condenser.id).status.contains("Ports connected"),"Connections restored")
	print("CONDENSER_MODULES_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
