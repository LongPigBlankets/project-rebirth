extends SceneTree
const Fixture=preload("res://tests/process_fixture.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const Orders=preload("res://scripts/production_orders.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
var checks:=0
var failures:=0
var layouts:=0
var slid:=0
var sockets:={}
var exercised:={}

func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		if failures<=15: push_error(label)

# Read actual marker positions, including any transforms on imported GLB children.
func position(b,port:String) -> Vector3:
	if not sockets.has(b.kind):
		var model:Node3D
		if b.kind in Definitions.CRAFT_WORKS:
			model=Node3D.new()
			preload("res://scripts/craft_works_view.gd").build(model,b)
		elif preload("res://scripts/power_factory.gd").supports(b.kind):
			model=preload("res://scripts/power_factory.gd").create(b.kind)
		else:
			model=preload("res://scripts/workshop_factory.gd").create(b.kind)
		var points:={}
		for marker in model.find_children("Port_*","Node3D",true,false):
			var p:Vector3=marker.position
			var node=marker.get_parent()
			while node!=model:
				if node is Node3D: p=node.transform*p
				node=node.get_parent()
			points[str(marker.name).trim_prefix("Port_")]=p
		sockets[b.kind]=points
		model.free()
	var center:=Definitions.tile_center(b.tile)+Vector3(b.footprint().x-1,0,b.footprint().y-1)
	expect(sockets[b.kind].has(port),"Missing model socket "+b.kind+"."+port)
	return center+Contract.rotate_position(sockets[b.kind].get(port,Vector3.ZERO),b.quarter_turns)

var ground:=Vector2i(4,-56) # Where the last line stood; the next one looks there first.
# Moves a whole line to the nearest place where all of it can stand, whatever the map.
func settle(w:WorldState,nodes:Array) -> void:
	for ring in range(0,60,2):
		for y in range(-ring,ring+1,2):
			for x in range(-ring,ring+1,2):
				if maxi(absi(x),absi(y))!=ring: continue
				var at:=ground+Vector2i(x,y)
				if nodes.all(func(node): return w.placement_error(node.kind,node.tile+at,node.quarter_turns,node.id,true).is_empty()):
					ground=at
					for node in nodes: node.tile+=at
					return
	for node in nodes: node.tile+=ground

func exercise(r:Dictionary,kind:String,choices:Array,turn:int) -> void:
	var w:=WorldState.new(false)
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var b:=BuildingData.new()
	b.id=1
	b.kind=kind
	b.quarter_turns=turn
	w.buildings.append(b)
	var tag:=str(r.id," ",kind," ",choices," turn ",turn)
	expect(w.set_recipe(b,r.id),"Select "+tag)
	var nodes:=Fixture.assemble(w,b,r.production,choices)
	var corner:=Vector2i.ZERO
	for node in nodes: corner=corner.min(node.tile)
	for node in nodes: node.tile-=corner
	settle(w,nodes)
	for node in nodes:
		var error:=w.placement_error(node.kind,node.tile,node.quarter_turns,node.id,true)
		expect(error.is_empty(),str(tag," ",node.kind," ",error))
	var worker:=SettlerData.new()
	worker.id=50
	worker.workplace_id=b.id
	worker.inside_building=b.id
	worker.job="Work"
	w.settlers.append(worker)
	w.stock={}
	for term in Orders.required(r,b)+([r.production.catalyst] if r.production.has("catalyst") else []):
		if term.good=="steam": Orders.Thermal.add(b,Inventory.key("steam",term.min_grade),term.qty,Orders.Thermal.STEP)
		else: Inventory.add(b.inventory_buffers if term.good=="heat" else w.production_state if term.good in Orders.FLOWS else w.stock,term.good,term.qty,term.min_grade)
	var before:=w.stock.duplicate()
	var flows:=w.production_state.duplicate()
	b.progress=r.duration-1
	var edges:Array=Orders.Lines.edges(kind,r.production)
	for i in edges.size():
		var edge:Dictionary=edges[i]
		var source=nodes[int(edge.source)]
		var helper=nodes[i+1]
		if edge.get("beside",false):
			var home:Vector2i=helper.tile
			for away in [Vector2i(1,0),Vector2i(0,helper.footprint().y),Vector2i.ZERO]: # A gap, then only a corner, then its side.
				helper.tile=home-away; w.industry.dirty=true; w.industry.rebuild(w)
				var stands:=Orders.Lines.choices(w,source,edge).any(func(one): return one[0]==helper)
				expect(stands==(away==Vector2i.ZERO),"Only a machine that touches helps %s: %s"%[away,tag])
			continue
		var p:=Fixture.socket(source,edge.port)
		var q:=Fixture.socket(helper,edge.peer)
		expect(Modules.ports_match(p,q) and p.position.distance_to(q.position)<.001,"Dock "+tag)
		for pair in [[source,p],[helper,q]]:
			var point:=position(pair[0],pair[1].id)
			expect(point.distance_to(pair[1].position)<.001,str("Model ",pair[0].kind,".",pair[1].id," offset ",point-pair[1].position))
		helper.enabled=false
		w._production_tick(b)
		expect(b.status.begins_with("Connect ") and b.progress==r.duration-1 and b.batches==0 and before==w.stock and flows==w.production_state,"Disabled "+tag)
		helper.enabled=true
		helper.quarter_turns=(helper.quarter_turns+2)%4
		w.industry.dirty=true
		w.industry.rebuild(w)
		# Turned round it joins only where the inlet can slide to the edge they still share (port_slide.gd).
		if w.industry.moved_ports.any(func(j): return j.from==source.id and j.out==edge.port and j.to==helper.id and j["in"]==edge.peer):
			slid+=1
		else:
			w._production_tick(b)
			expect(b.status.begins_with("Connect ") and b.batches==0 and before==w.stock,"Wrong direction "+tag)
		helper.quarter_turns=(helper.quarter_turns+2)%4
		w.industry.dirty=true
	# Try both visit orders. The crew is only at the first building.
	w.industry.reservations=Orders.Lines.plan(w,w.prioritized_buildings())
	var visits:=nodes.duplicate()
	if turn%2: visits.reverse()
	b.progress=0
	for node in visits: w._production_tick(node)
	# Each grade doubles, and the slowest machine that comes in grades sets the pace.
	var paces:=[]
	for i in nodes.size():
		if i>0 and edges[i-1].get("optional",false): continue # It only brings the other to full speed.
		var among:Dictionary=r.production.paces if i==0 else edges[i-1].paces
		if among.has(nodes[i].kind): paces.append(among[nodes[i].kind])
	var pace:float=paces.min() if not paces.is_empty() else 1.
	var step:=Definitions.TICK*preload("res://scripts/skill_progression.gd").crew_speed([worker],r.knowledge_domain)
	expect((is_equal_approx(b.progress,step*pace) or "Gas Pipe full" in b.status and b.progress>0. and b.progress<step*pace) and w.stock==before,"Speed "+tag+" "+b.status)
	b.progress=r.duration-1
	w.elapsed+=Definitions.TICK # The gas pipe has carried its share for the last tick.
	for node in visits: w._production_tick(node)
	w.industry.reservations=null
	w.industry.tick(w)
	expect(b.batches==1,"Complete "+tag+" "+b.status)
	for helper in nodes.slice(1):
		expect(helper.batches==0 and helper.stats.get("process_owner")==b.id and helper.operation_working and helper.status.begins_with("Running with "),"Support "+helper.kind+" "+tag)
	for product in r.produces:
		var pool:=w.production_state if product.good in Orders.FLOWS else w.stock
		expect(Inventory.quantity(pool,product.good,product.grade)>=product.qty,"Output "+product.good+" "+tag)
	b.enabled=false
	expect(nodes.slice(1).all(func(node): return Orders.line_owner(w,node)==null),"Release "+tag)
	layouts+=1
	exercised[r.id]=true

func variants(r,kind,choices:Array) -> void:
	var needs:Array=Orders.Lines.edges(kind,r.production)
	if choices.size()==needs.size():
		for turn in 4: exercise(r,kind,choices,turn)
		return
	for peer in needs[choices.size()].kinds:
		variants(r,kind,choices+[peer])

func live_line() -> void:
	# Exercise a real placement, assignment, interruption and restart through
	# the game's production scheduler, not just isolated recipe ticks.
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var r:Dictionary=Definitions.RECIPES["order_olefins_2_6289d6061530"]
	# Lay the line out in a spare world, then place each machine as a player would.
	var plan:=WorldState.new(false)
	var first:=BuildingData.new()
	first.kind="flow_heater_g1"
	first.id=1
	plan.buildings.append(first)
	var drawn:=Fixture.assemble(plan,first,r.production,["condenser_g3","process_column_g1"])
	settle(w,drawn)
	var nodes:=[]
	for part in drawn:
		var machine:=w.place_building(part.kind,part.tile,part.quarter_turns,true)
		expect(machine!=null,"Place live machine "+part.kind)
		if machine==null: return
		nodes.append(machine)
	var b=nodes[0]
	expect(w.set_recipe(b,r.id),"Select G2 olefins")
	var worker:=SettlerData.new()
	worker.id=w.next_id
	w.next_id+=1
	worker.position=Definitions.tile_center(b.work_tiles()[0])
	w.settlers.append(worker)
	expect(w.assign(worker,"Work",b.id),"Staff live line")
	worker.position=Definitions.tile_center(worker.work_tile)
	worker.path.clear()
	for term in Orders.required(r,b):
		if term.good=="steam": Orders.Thermal.add(b,Inventory.key("steam",term.min_grade),term.qty,Orders.Thermal.STEP)
		else: Inventory.add(b.inventory_buffers if term.good=="heat" else w.production_state if term.good in Orders.FLOWS else w.stock,term.good,term.qty,term.min_grade)
	w.advance(Definitions.TICK)
	expect(b.progress>0 and b.batches==0,"Line starts "+b.status)
	var done:float=b.progress
	nodes[-1].enabled=false
	w.advance(Definitions.TICK)
	expect(b.progress==done and w.stock.ethane==1 and b.status.contains("Process Tower"),"Disconnected column pauses batch "+b.status)
	for node in nodes.slice(1):
		expect(not node.stats.has("process_owner") and not node.operation_working,"Release "+node.kind)
	nodes[-1].enabled=true
	b.progress=r.duration-1
	w.advance(Definitions.TICK)
	expect(b.batches==1 and w.stock.ethane==0 and w.stock["olefins@2"]==1 and w.stock.hydrogen==1,"One batch on restart "+b.status)
	var session:=SimulationSession.new(w)
	session.publish()
	for node in nodes.slice(1):
		var published=session.snapshot.get_building(node.id)
		expect(published.stats.get("process_owner")==b.id and published.operation_working,"Published state "+node.kind)

func contention() -> void:
	# The same mixer can be the middle of a coal-tar resin line or start a resin line of its own.
	var w:=WorldState.new(false)
	w.research.cheat_unlock_all=true
	var column:=BuildingData.new()
	column.kind="process_column_g1"
	column.id=1
	w.buildings.append(column)
	expect(w.set_recipe(column,"order_thermoset_plastic_1_3b686a9f6e30"),"Select coal-tar resin")
	var line=Fixture.assemble(w,column,Definitions.RECIPES[column.current_recipe].production)
	var mixer=line[1]
	expect(w.set_recipe(mixer,"order_thermoset_plastic_1_4f2cbe9ed8cb"),"Select resin")
	var reactor=line[2]
	for node in [column,mixer]:
		var s:=SettlerData.new()
		s.id=node.id+10
		s.workplace_id=node.id
		w.settlers.append(s)
	expect(Orders.line_owner(w,mixer)==column and Orders.line_owner(w,reactor)==column,"Primary has first claim")
	mixer.priority=column.priority-1
	expect(Orders.line_owner(w,mixer)==null and Orders.line_owner(w,reactor)==mixer,"Higher priority wins")
	expect(Orders.Lines.reservation(w,column).get("reason","").begins_with("Already in use"),"Report contention")
	w.settlers.clear()
	expect(Orders.line_owner(w,mixer)==null and Orders.line_owner(w,reactor)==null,"No unstaffed reservation")
	# An order that needs no second machine lets go of the one the order before it held.
	var dryer:=BuildingData.new()
	dryer.kind="granulator_g2"
	dryer.id=40
	w.buildings.append(dryer)
	var wet:Array=Definitions.BUILDING_TYPES.granulator_g2.allowed_recipes.filter(func(id): return Definitions.RECIPES[id].production.has("line"))
	var dry:Array=Definitions.BUILDING_TYPES.granulator_g2.allowed_recipes.filter(func(id): return not Definitions.RECIPES[id].production.has("line"))
	expect(w.set_recipe(dryer,wet[0]),"Select fertiliser")
	var feeder=Fixture.assemble(w,dryer,Definitions.RECIPES[wet[0]].production)[1]
	var hand:=SettlerData.new()
	hand.id=90
	hand.workplace_id=dryer.id
	w.settlers.append(hand)
	expect(Orders.line_owner(w,feeder)==dryer,"The dryer holds its mixer")
	expect(w.set_recipe(dryer,dry[0]) and Orders.line_owner(w,feeder)==null,"Drying salt frees the mixer")

func _init() -> void:
	live_line()
	contention()
	var available:={}
	for group in preload("res://scripts/build_catalog.gd").grouped_buildings().values():
		for kind in group: available[kind]=true
	for entry in Orders.Catalog.document("production").recipes:
		var r:Dictionary=Definitions.RECIPES[entry.id]
		if not r.production.has("line"): continue
		for edge in r.production.line:
			for kind in edge.kinds: expect(available.has(kind),"Build menu "+kind)
		for host in entry.hosts: variants(r,host,[])
	expect(exercised.size()>20 and exercised.size()==Definitions.RECIPES.values().filter(func(r): return r.get("production",{}).has("line")).size(),"Every line was laid out: %d"%exercised.size())
	expect(slid<layouts/4,"Few turned machines still join by a moved port: %d"%slid) # What moves, and when, is in port_slide_test.
	print("PROCESS_LINES_TEST: %d orders, %d layouts, %d checks, %d failures"%[exercised.size(),layouts,checks,failures])
	quit(1 if failures else 0)
