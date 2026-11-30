extends SceneTree
## Modules installed by tools/asset-promote --new are routed by their catalog entry (scripts/module_routes.gd),
## not by lists in the factories. Every entry builds its declared model and ports.
## New prototypes have no recipes/workers; reviewed replacements preserve existing gameplay.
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
		"steel": return preload("res://scripts/steel_factory.gd").create(kind)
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
		if row.get("prototype",false):
			expect((row.get("allowed_recipes",[]) as Array).is_empty() and int(row.get("worker_slots",0))==0,kind+": prototype has no recipes or workers")
		expect(float(row.get("hit_height",0))>=1.0,kind+": click box height set")
		for field in row.get("provisional",[]): expect(row.has(field),kind+": provisional field present: "+str(field))
		if row.get("prototype",false):
			expect(row.has("unlock") and str(row.unlock.get("room","")).ends_with("_room"),kind+": prototype unlock names the industry room")
		var model:=model_for(kind)
		expect(model!=null,kind+": its factory builds the model")
		if model==null: continue
		expect(model.scene_file_path==row.asset,kind+": factory uses the reviewed catalogue path")
		for port in preload("res://scripts/asset_contract.gd").ports(row):
			expect(model.find_child("Port_"+str(port.id),true,false)!=null,kind+": model has marker Port_"+str(port.id))
		var lods:=0
		for mesh in model.find_children("*","MeshInstance3D",true,false):
			if str(mesh.name).ends_with("_near"): lods+=1
		expect(lods>0,kind+": model has near LOD meshes")
		model.free()
		if not row.get("placeable",true): continue
		var w:=WorldState.new(); w.create_map(); w.research.cheat_unlock_all=true
		var placed:BuildingData=null
		if kind=="water_wheel":
			w=WorldState.new(); w.research.cheat_unlock_all=true
			for z in range(-25,100):w.water_tiles[Vector2i(30,z)]=true
			w.rebuild_navigation();placed=w.place_building(kind,Vector2i(30,30),0,true)
		elif kind in ["hydro_turbine","kaplan_turbine"]:
			w=preload("res://tests/water/water_gameplay_test.gd").fixture()
			var dam_error:=preload("res://scripts/water/river_dams.gd").place(w,{"tile":Vector2i(23,21),"east":true,"widths":[1,1,2,2],"grade":2,"height":4})
			expect(dam_error.is_empty(),"Hydro test dam placed")
			placed=w.place_building(kind,Vector2i(24,21),0,true)
		for y in range(20,60,6):
			for x in range(30,90,8):
				if placed==null and w.placement_error(kind,Vector2i(x,y),0,-1,true)=="": placed=w.place_building(kind,Vector2i(x,y),0,true)
		expect(placed!=null,kind+": places on the map")
		if placed!=null:
			w.industry.rebuild(w); w.advance(60)
			if row.get("prototype",false):
				expect(str(placed.status).contains("not configured"),kind+": status says processing is not configured: "+str(placed.status))
	print("GENERATED_MODULES_TEST: %d checks, %d failures (%d routed modules)"%[checks,failures,routed.size()])
	quit(1 if failures else 0)
