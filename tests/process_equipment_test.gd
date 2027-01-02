extends SceneTree
const View=preload("res://scripts/craft_works_view.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const Orders=preload("res://scripts/production_orders.gd")
var failures:=0
var checks:=0

func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func check_model(kind:String) -> void:
	var w:=WorldState.new()
	var b:=BuildingData.new()
	b.kind=kind
	b.tile=Vector2i(4,4)
	var family:=Definitions.process_base(kind)
	var large:=kind in Definitions.PROCESS_G2
	var site:Dictionary=Definitions.BUILDING_TYPES[kind]
	expect(site.allowed_recipes==Definitions.BUILDING_TYPES[family].allowed_recipes,"Shared recipe IDs "+kind)
	if large:expect(site.tech_level==Definitions.BUILDING_TYPES[family].tech_level+2,"Two tech levels "+kind)
	var n:=Node3D.new()
	View.build(n,b)
	var parts:Dictionary=n.get_meta("mechanisms")
	expect(not parts.is_empty(),"Animated mechanism "+kind)
	for turn in 4:
		b.quarter_turns=turn
		var size:=b.footprint()
		var base:=Vector2i(13,10) if large else Vector2i(8,8)
		expect(size==(base if turn%2==0 else Vector2i(base.y,base.x)),"Plot "+kind)
		expect(w.placement_error(kind,b.tile,turn,-1,true).is_empty(),"Placement "+kind)
		expect(b.entrance_tile() in b.entry_tiles(),"Access "+kind)
		var center:=Definitions.tile_center(b.tile)+Vector3(size.x-1,0,size.y-1)
		var endpoints:=Modules.ports(b)
		expect(endpoints.size()==4,"Port count "+kind)
		for p in endpoints:
			var local:Vector3=(p.position-center).rotated(Vector3.UP,turn*PI*.5)
			var marker:Node3D=n.find_child("Port_"+p.id,true,false)
			expect(marker!=null and marker.position.distance_to(local)<.001,"Flange "+kind+" "+p.id)
	b.operation_working=true
	View.sync(n,b,.42)
	for key in parts:
		var part:MeshInstance3D=parts[key]
		expect(part.rotation.length()>.01,"Motion "+key)
		if key.begins_with("Needle"):
			expect(part.mesh.get_aabb().size.length()<.4,"Only the needle moves "+key)
	b.operation_working=false
	for key in parts:
		var pose:Transform3D=parts[key].transform
		View.sync(n,b,.26)
		expect(parts[key].transform==pose,"Parked "+key)
	n.free()

# Validate placement, then skip rebuilding full-map navigation on every fixture.
func fixture(w:WorldState,kind:String,at:Vector2i,turn:int) -> BuildingData:
	var problem:=w.placement_error(kind,at,turn,-1,true)
	expect(problem.is_empty(),kind+" "+problem)
	var b:=BuildingData.new()
	b.kind=kind
	b.tile=at
	b.quarter_turns=turn
	b.id=w.next_id
	w.next_id+=1
	b.current_recipe=Definitions.recipe_for(kind).id
	w.buildings.append(b)
	w.industry.dirty=true
	return b

func check_order(kind:String,id:String) -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var b:=fixture(w,kind,Vector2i(4,4),0)
	expect(b!=null and w.set_recipe(b,id),"Select "+kind+" "+id)
	if b==null:return
	var r:Dictionary=Definitions.RECIPES[id]
	var s:=SettlerData.new()
	s.id=w.next_id
	w.next_id+=1
	s.job="Work"
	s.workplace_id=b.id
	s.inside_building=b.id
	s.position=Definitions.tile_center(b.work_tiles()[0])
	w.settlers.append(s)
	w.stock={}
	for t in Orders.required(r,b)+([r.production.catalyst] if r.production.has("catalyst") else []):
		if t.good=="steam": Orders.Thermal.add(b,Inventory.key("steam",t.min_grade),t.qty,Orders.Thermal.STEP)
		else: Inventory.add(b.inventory_buffers if t.good=="heat" else w.production_state if t.good in Orders.FLOWS else w.stock,t.good,t.qty,t.min_grade)
	# Each grade doubles.
	var speed:float=r.production.paces.get(kind,1.)
	if r.production.station=="Concrete mixer": speed=pow(2.,Definitions.MIXERS.find(kind)) # 12, 24 and 48 an hour.
	if id in Definitions.BUILDING_TYPES[kind].get("half_speed",[]): speed/=2. # A product one grade above the machine.
	var stock:=w.stock.duplicate()
	w._production_tick(b)
	var step:=Definitions.TICK*preload("res://scripts/skill_progression.gd").crew_speed([s],r.knowledge_domain)
	expect(is_equal_approx(b.progress,speed*step) and stock==w.stock,"Rate "+kind+" "+id)
	var ticks:=ceili(r.duration/(speed*step))
	for tick in range(1,ticks):
		w.elapsed+=Definitions.TICK
		w._production_tick(b)
		if tick<ticks-1 and b.batches!=0:
			expect(false,"Premature output "+id)
			break
	expect(b.batches==1 and b.progress<step*speed and b.operation_working,"Batch "+kind+" "+id+" "+b.status)

func _init() -> void:
	for kind in Definitions.PROCESS_EQUIPMENT+["mixer_g2","mixer_g3"]:
		if kind in Definitions.PROCESS_EQUIPMENT: check_model(kind) # The Mixers have a test of their own (mixer_test.gd).
		for id in Definitions.BUILDING_TYPES[kind].allowed_recipes: # Orders that need other machines run in process_lines_test.
			if not Definitions.RECIPES[id].production.has("line"): check_order(kind,id)
	print("PROCESS_EQUIPMENT_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
