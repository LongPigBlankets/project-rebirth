extends SceneTree
## Each grade makes twice as much as the one below (owner, 27 December 2026), counted from the lowest grade that makes
## a thing at full speed. Also: the big petrochemical plants are repainted purple when their models are imported.
const Definitions=preload("res://scripts/data/definitions.gd")
const Lines=preload("res://scripts/process_lines.gd")
const Orders=preload("res://scripts/production_orders.gd")
const Catalog=preload("res://scripts/data/catalog.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func paces() -> void:
	var lower:Dictionary=Catalog._lower(Catalog.index("buildings"))
	var w:=WorldState.new(false); w.research.cheat_unlock_all=true
	var families:={}
	for id in Definitions.RECIPES:
		var spec:Dictionary=Definitions.RECIPES[id].get("production",{})
		if spec.is_empty() or spec.has("line"): continue
		for kind in spec.get("paces",{}):
			var below:String=lower[kind]
			if below.is_empty() or not spec.paces.has(below): expect(spec.paces[kind]==1.,"%s starts at full speed with %s"%[id,kind]); continue
			var b:=BuildingData.new(); b.id=1; b.kind=kind; b.current_recipe=id
			var a:=BuildingData.new(); a.id=2; a.kind=below; a.current_recipe=id
			expect(is_equal_approx(Lines.rate(w,b,spec)*Orders.pace(kind,id),2.*Lines.rate(w,a,spec)*Orders.pace(below,id)),"%s makes %s twice as fast as %s"%[kind,id,below])
			families[kind.get_slice("_g",0)]=true
	for family in ["process_column","press","assembly","joining","machine_tool","mixer","compressor","gas_reactor","contactor","burner","crusher"]: expect(families.has(family),family+" gets faster with each grade")
	# One grade below the lowest takes twice as long, so the steps stay even all the way down.
	for kind in Definitions.BUILDING_TYPES:
		for id in Definitions.BUILDING_TYPES[kind].half_speed: expect(not Definitions.RECIPES[id].production.get("paces",{}).has(kind),"%s makes %s at half speed only"%[kind,id])
func purple() -> void:
	for path in ["petrochemical_plant/petrochemical_plant_g1","petrochemical_plant/petrochemical_plant_g2","petroleum_refinery/petroleum_refinery_g1","petroleum_refinery/petroleum_refinery_g2"]:
		var model:Node=load("res://assets/buildings/%s.glb"%path).instantiate(); var count:={}
		for part:MeshInstance3D in model.find_children("*","MeshInstance3D",true,false):
			var family:=""
			for start in ["Boxstripes","Furnace","Towerwalkways"]:
				if str(part.name).begins_with(start): family=start
			if family.is_empty(): continue
			for i in part.mesh.get_surface_count():
				for c:Color in part.mesh.surface_get_arrays(i)[Mesh.ARRAY_COLOR]:
					if c.r>c.g*3. and c.r>c.b*3. and c.r>.06: count[family+" red"]=count.get(family+" red",0)+1
					elif c.b>c.r and c.r>c.g*1.3: count[family+" purple"]=count.get(family+" purple",0)+1
		expect(count.get("Boxstripes purple",0)>0 and not count.has("Boxstripes red"),path+" has purple stripes on its boxes")
		if "plant" in path: expect(count.get("Furnace red",0)>500 and count.get("Furnace purple",0)==0,path+" keeps its red boxes and chimneys")
		else: expect(count.get("Towerwalkways purple",0)>500 and not count.has("Towerwalkways red"),path+" has purple gallery edges")
		model.free()
func _init() -> void:
	paces(); purple()
	print("GRADE_PACE_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
