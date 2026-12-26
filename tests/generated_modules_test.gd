extends SceneTree
## Modules installed by tools/asset-promote --new are routed by their catalog entry (scripts/module_routes.gd),
## not by lists in the factories. Every such entry must build a model with the ports the catalog promises,
## place with a valid recipe or declare a prototype.
const Routes=preload("res://scripts/module_routes.gd")
const Catalog=preload("res://scripts/data/catalog.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func model_for(kind:String) -> Node3D:
	match Routes.factory(kind):
		"power": return preload("res://scripts/power_factory.gd").create(kind)
		"retort": return preload("res://scripts/retort_factory.gd").create(kind)
		"workshop": return preload("res://scripts/workshop_factory.gd").create(kind)
	return null
func run() -> void:
	# The routed branch itself, exercised with an installed model so it is covered before the first --new promotion.
	var direct:Node3D=preload("res://scripts/power_factory.gd").create_from("burner_g2","res://assets/buildings/power/burner_g2.glb")
	expect(direct!=null and direct.find_child("Port_heat_out",true,false)!=null,"the power factory builds a model from a catalog path")
	expect(preload("res://scripts/power_factory.gd").create_from("nothing","res://assets/buildings/power/no_such_model.glb")==null,"a missing model gives no node instead of an error")
	if direct!=null: direct.free()
	expect(Routes.factory("burner_g2").is_empty() or Routes.factory("burner_g2")=="power","kinds installed before data routes keep working")
	expect(Routes.port_summary("burner_g2").contains("heat out on the east edge at 1.05 m"),"the prototype inspector text is built from the catalog ports: "+Routes.port_summary("burner_g2"))
	var routed:Array=[]
	for row in Catalog.rows("buildings"):
		if str(row.get("factory",""))!="": routed.append(row)
	for row in routed:
		var kind:String=row.id
		expect(ResourceLoader.exists(str(row.get("asset",""))),kind+": the catalog names a model that exists")
		var passive:=bool(row.get("prototype",false))
		var vessel:bool=preload("res://scripts/coolant.gd").vessel(kind) # A tank works without a recipe or a crew.
		var pipe:bool=preload("res://scripts/gas_pipes.gd").is_pipe(kind) # So does a pipe, which like a Water Pipe needs no research (gas_pipes_test.gd).
		var channel:bool=preload("res://scripts/molten_channel.gd").is_channel(kind) # So does a trough, which comes with the steelworks' own research.
		var heap:bool=preload("res://scripts/loose_store.gd").is_store(kind) # And a store of loose goods.
		var racks:bool=preload("res://scripts/pallet_store.gd").is_store(kind) # And one of boxed goods.
		var bays:bool=preload("res://scripts/mixed_store.gd").is_store(kind) # And one of anything.
		var belt:bool=kind.begins_with("flat_conveyor_") # A belt works by itself, and its ends are its own (goods_lines_test.gd).
		var idle:=passive or belt or vessel or channel or heap or racks or bays or pipe or kind=="power_pole_g1" # A pole only carries cables (power_line_test.gd).
		expect(row.allowed_recipes.is_empty()==idle and (row.worker_slots==0)==idle,kind+": production and crew match status")
		var mine:bool=kind in preload("res://scripts/build_catalog.gd").grouped_buildings().mining
		expect(float(row.get("hit_height",0))>=1.0,kind+": click box height set")
		for field in row.get("provisional",[]): expect(row.has(field),kind+": provisional field present: "+str(field))
		if not mine and not channel and not pipe and kind not in ["hydro_turbine","kaplan_turbine","power_pole_g1"]: expect(row.has("unlock") and str(row.unlock.get("room","")).ends_with("_room"),kind+": unlock names the industry room")
		var model:=model_for(kind)
		expect(model!=null,kind+": its factory builds the model")
		if model==null: continue
		for port in preload("res://scripts/asset_contract.gd").ports(row):
			if mine and port.id in ["face_in","face_out","cradle_in","cradle_out","rough_reject_in","skip_out"]:
				expect(port.has("offset") and port.has("direction"),kind+": logical extraction connector")
				continue
			if belt: continue
			expect(model.find_child("Port_"+str(port.id),true,false)!=null,kind+": model has marker Port_"+str(port.id))
		var lods:=0
		for mesh in model.find_children("*","MeshInstance3D",true,false):
			if str(mesh.name).ends_with("_near"): lods+=1
		if mine: expect(not model.find_children("*","MeshInstance3D",true,false).is_empty(),kind+": mine assembly has geometry")
		else: expect(lods>0,kind+": model has near LOD meshes")
		if vessel:
			var last:=INF
			for level in ["near","medium","far"]:
				var mesh:MeshInstance3D=model.find_child(("Steel_" if preload("res://scripts/coolant.gd").view(kind)!=null else "Tank_")+level,true,false); var limits:Vector2=preload("res://scripts/tank_finish.gd").RANGES[level]
				expect(mesh!=null,kind+": has a "+level+" model")
				if mesh==null: continue
				var size:=mesh.mesh.get_faces().size()/3.
				expect(size<last*.8 and mesh.visibility_range_begin==limits.x and mesh.visibility_range_end==limits.y,"%s: the %s model is lighter and drawn at its distance: %d"%[kind,level,size]); last=size
		expect(model.scene_file_path==row.asset,kind+": reviewed model path")
		model.free()
		if not row.get("placeable",true): continue
		var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
		var placed:BuildingData=null
		for y in range(20,60,6):
			for x in range(30,90,8):
				if placed==null and w.placement_error(kind,Vector2i(x,y),0,-1,true)=="": placed=w.place_building(kind,Vector2i(x,y),0,true)
		expect(placed!=null,kind+": places on the map")
		if placed!=null:
			w.industry.rebuild(w); w.advance(60)
			var says:="Open at both ends" if pipe else "No cable" if kind=="power_pole_g1" else "Connect a goods outlet" if kind.begins_with("flat_conveyor_") else "not configured" if passive else "0 / %d Water"%row.storage_capacity if kind.begins_with("liquid_storage") else "Empty · connect" if vessel else " in the settlement" if heap else "Racks empty" if racks else "Settlement stock" if bays else "Connect a molten outlet" if channel else "Connect a Coolant Tank" if kind in preload("res://scripts/coolant.gd").STATIONS else "Requires a sea coast" if kind in ["pump_g2","pump_g3"] else "Waiting for workers" # The pumps are set down inland here.
			expect(placed.status.contains(says),kind+": correct idle state "+placed.status)
	print("GENERATED_MODULES_TEST: %d checks, %d failures (%d routed modules)"%[checks,failures,routed.size()])
	quit(1 if failures else 0)
