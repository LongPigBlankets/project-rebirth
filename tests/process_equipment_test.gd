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
		expect(endpoints.size()==(4 if family=="heat_exchanger_g1" else 3 if family in ["settling_tank_g1","flow_heater_g1"] else 2),"Port count "+kind)
		for p in endpoints:
			var local:Vector3=(p.position-center).rotated(Vector3.UP,turn*PI*.5)
			var marker:Node3D=n.find_child("Port_"+p.id,true,false)
			expect(marker!=null and marker.position.distance_to(local)<.001,"Flange "+kind+" "+p.id)
	b.operation_working=true
	View.sync(n,b,.42)
	for key in parts:
		var part:MeshInstance3D=parts[key]
		if key.begins_with("Glow"):
			expect(part.visible,"Fire visible")
		else:
			expect(part.rotation.length()>.01,"Motion "+key)
		if key.begins_with("Needle"):
			expect(part.mesh.get_aabb().size.length()<.4,"Only the needle moves "+key)
	b.operation_working=false
	for key in parts:
		var pose:Transform3D=parts[key].transform
		View.sync(n,b,.26)
		expect(parts[key].transform==pose,"Parked "+key)
	if parts.has("Glow"): expect(not parts.Glow.visible,"Extinguish idle burner")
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

func check_order(kind:String,id:String,turn:int,mixed:=false) -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var large:=kind in Definitions.PROCESS_G2 or kind=="mixer_g3"
	var grade2_partner:=large!=mixed
	var primary_left:bool=(Definitions.process_base(kind)=="flow_heater_g1")!=(turn>=2)
	var shift:=Vector2i.ZERO
	if not primary_left:shift=Vector2i(13 if grade2_partner else 8,0)
	elif not large and grade2_partner:shift.y=1
	if turn%2==1:shift=Vector2i(shift.y,shift.x)
	var b:=fixture(w,kind,Vector2i(4,4)+shift,turn)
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
	var partner:BuildingData
	b.progress=r.duration-1
	if r.production.has("line"):
		var before:=w.stock.duplicate()
		w._production_tick(b)
		expect(b.status.begins_with("Connect ") and b.batches==0 and w.stock==before,"Missing partner "+id)
		var peer:String=r.production.line[0].kinds[int(grade2_partner)]
		var marker:=BuildingData.new()
		marker.kind=peer
		marker.quarter_turns=turn
		var peer_port:="gas_in" if peer.begins_with("heat_exchanger") else "mix_out"
		var offset:=Modules.outlet(b,r.production.line[0].port)
		for port in Modules.ports(marker):
			if port.id==peer_port:offset-=port.cell
		partner=fixture(w,peer,offset,turn)
		expect(partner!=null,"Place pair "+id+" turn "+str(turn))
		if partner==null:return
		partner.quarter_turns=(turn+2)%4
		w._production_tick(b)
		expect(b.status.begins_with("Connect ") and w.stock==before,"Wrong-facing partner "+id)
		partner.quarter_turns=turn
		w.industry.dirty=true
		partner.enabled=false
		w._production_tick(b)
		expect(b.status.begins_with("Connect ") and w.stock==before,"Disabled partner "+id)
		partner.enabled=true
		expect(Orders.line_owner(w,partner)==b,"Linked owner "+id)
		if turn%2==0:w._production_tick(partner)
	b.progress=0
	# Each grade doubles, and the slower machine of a pair sets the pace.
	var speed:float=r.production.paces.get(kind,1.)
	if partner!=null: speed=minf(speed,r.production.line[0].paces.get(partner.kind,speed)) if r.production.paces.has(kind) else float(r.production.line[0].paces.get(partner.kind,1.))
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
	if partner!=null:
		if turn%2==1:w._production_tick(partner)
		expect(partner.operation_working and partner.batches==0 and partner.status.begins_with("Running with "),"Shared clock "+id)
		if Definitions.process_base(kind)=="granulator_g1":
			for next in Definitions.BUILDING_TYPES[kind].allowed_recipes:
				if not Definitions.RECIPES[next].production.has("line"):
					w.set_recipe(b,next)
					expect(Orders.line_owner(w,partner)==null,"Drying frees mixer")
					break

# Exercise placement, assignment, production and the published snapshot together.
func check_line(primary:String,helper:String) -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var left:=primary.begins_with("flow_heater")
	var offset:=13 if primary in Definitions.PROCESS_G2 else 8
	var mixer:=helper in Definitions.MIXERS # Its liquid leaves on the row of its outlet, where the Granulator's inlet has to stand.
	var row:=func(kind:String,port:String) -> int: return int(Definitions.BUILDING_TYPES[kind].ports.filter(func(p): return p.id==port)[0].offset[1])
	var top:=12 if mixer else 4
	var b:=w.place_building(primary,Vector2i(4 if left else 4+offset,top),0,true)
	var beside:=Vector2i(4+offset if left else 4,top)
	if mixer: beside=Vector2i(4+offset-int(Definitions.BUILDING_TYPES[helper].footprint[0]),top+row.call(primary,"slurry_in")-row.call(helper,"mix_out"))
	var partner:=w.place_building(helper,beside,0,true)
	expect(b!=null and partner!=null,"Build line "+primary)
	if b==null or partner==null:return
	for id in Definitions.BUILDING_TYPES[primary].allowed_recipes:
		var r:Dictionary=Definitions.RECIPES[id]
		if r.production.get("line",[]).size()!=1 or helper not in r.production.line[0].kinds: continue
		expect(w.set_recipe(b,id),"Select paired order")
		var s:=SettlerData.new()
		s.id=w.next_id
		w.next_id+=1
		s.position=Definitions.tile_center(b.work_tiles()[0])
		w.settlers.append(s)
		expect(w.assign(s,"Work",b.id),"Worker assignment "+primary)
		s.position=Definitions.tile_center(s.work_tile)
		s.path.clear()
		w.stock={}
		for t in Orders.required(r,b):
			if t.good=="steam": Orders.Thermal.add(b,Inventory.key("steam",t.min_grade),t.qty,Orders.Thermal.STEP)
			else: Inventory.add(b.inventory_buffers if t.good=="heat" else w.production_state if t.good in Orders.FLOWS else w.stock,t.good,t.qty,t.min_grade)
		var speed:=2 if primary in Definitions.PROCESS_G2 else 1
		var minutes:=ceili(r.duration/(Definitions.TICK*speed))
		for tick in minutes-1:w.advance(Definitions.TICK)
		expect(b.batches==0 and b.progress>0,"No early delivery "+primary)
		w.advance(Definitions.TICK)
		print(primary," · ",r.name," · ",minutes," minutes · ",b.batches," batch")
		expect(b.batches==1 and partner.batches==0,"Real production tick "+primary+" "+b.status)
		var session:=SimulationSession.new(w)
		session.publish()
		var published=session.snapshot.get_building(partner.id)
		expect(published.stats.get("process_owner")==b.id and published.operation_working,"Live support "+helper)
		return
	expect(false,"No paired recipe "+primary)

func _init() -> void:
	check_line("granulator_g1","mixer_g2")
	check_line("flow_heater_g1","heat_exchanger_g1")
	check_line("granulator_g2","mixer_g3")
	check_line("flow_heater_g2","heat_exchanger_g2")
	for kind in Definitions.PROCESS_EQUIPMENT+["mixer_g2","mixer_g3"]:
		if kind in Definitions.PROCESS_EQUIPMENT: check_model(kind) # The Mixers have a test of their own (mixer_test.gd).
		for id in Definitions.BUILDING_TYPES[kind].allowed_recipes:
			# Longer lines and other grade ladders run in process_lines_test.
			var line:Array=Definitions.RECIPES[id].production.get("line",[])
			if not line.is_empty() and (line.size()!=1 or line[0].kinds[0] not in ["heat_exchanger_g1","mixer_g2"]): continue
			for turn in (4 if Definitions.RECIPES[id].production.has("line") else 1):
				check_order(kind,id,turn)
				if Definitions.RECIPES[id].production.has("line"):check_order(kind,id,turn,true)
	print("PROCESS_EQUIPMENT_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
