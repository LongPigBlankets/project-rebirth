extends RefCounted
## Each site chooses its own route. All attached sites share the core's physical outlets.
const CORE="manufacturing_core_g2"
const BELTS=["belt_out_1","belt_out_2","belt_out_3","belt_out_4"]
const BAYS={"pickup":13,"lorry":16}
const ROUTES={"auto":"Automatic","stock":"Settlement stock","pickup":"Pickup bay","lorry":"Lorry bay",
	"belt_out_1":"Conveyor 1","belt_out_2":"Conveyor 2","belt_out_3":"Conveyor 3","belt_out_4":"Conveyor 4"}

static func owner(world,b):
	if b.kind in Definitions.MANUFACTURING_CORES or b.kind in Definitions.METAL_REFINERIES: return b
	if b.kind in Definitions.METAL_ATTACHMENTS: return world.get_building(int(b.stats.get("refinery_core",-1)))
	return world.get_building(int(b.stats.get("manufacturing_core",-1)))

# Columns on the nearest walkable row beyond the dock, in core-local tiles.
const CAST_DOCKS={"metal_refinery_g1":{"loading":6},"metal_refinery_g2":{"pickup":8,"lorry":11}}

static func choices(world,b) -> Dictionary:
	if b==null: return {}
	if b.kind in CAST_DOCKS:
		var routes:={"stock":"Settlement stock"}
		for key in CAST_DOCKS[b.kind]:
			routes[key]="Loading bay" if key=="loading" else ROUTES[key]
		return routes
	if b.kind not in Definitions.MANUFACTURING_SITES: return {}
	var core=owner(world,b)
	return ROUTES if core!=null and core.kind==CORE else {}

static func select(world,b,route:String) -> bool:
	if not choices(world,b).has(route): return false
	b.stats.dispatch=route
	return true

# Follow flush joints lane by lane, including when a double section is rotated.
static func belt_end(world,site,port:String) -> Vector2i:
	var seen:={}
	var network=world.industry
	while network.links.get(site.id,{}).has(port):
		if seen.has(site.id): return Vector2i.MAX
		seen[site.id]=true
		var inlet:String=network.direct[site.id].get(port,"")
		site=network.connected(world,site,port)
		if site==null or not site.kind.begins_with("flat_conveyor_") or inlet not in ["in1","in2"]:
			return Vector2i.MAX
		port="out"+inlet.trim_prefix("in")
	return world.Industry.outlet(site,port)

## Where a belt that leaves this outlet brings the goods: {"line"} if it runs into a store or a module that takes
## them, {"cell"} if it ends in the open, {"blocked"} if it can do neither, {} without a belt.
static func along(world,core,port:String,goods:Array) -> Dictionary:
	var network=world.industry; var Lines=world.Industry.Lines; var first=null
	var tile:Vector2i=world.Industry.outlet(core,port)
	for b in world.buildings:
		if Lines.belt(b.kind) and not b.under_construction and Rect2i(b.tile,b.footprint()).has_point(tile): first=b
	if first==null: return {}
	if not world.usable_building(first): return {"blocked":ROUTES[port]}
	for line in network.goods.lines:
		if line.from==core.id and line.out==port and Lines.works(world,line) and goods.all(func(good): return Lines.accepts(world.get_building(line.to),good,line["in"])): return {"line":line}
	var end:=belt_end(world,core,port)
	if end!=Vector2i.MAX and end!=tile and world.walkable(end): return {"cell":end}
	# Round corners and past merges: the first end in the open.
	var run:=[first.id]
	for id in run:
		var b=world.get_building(id); var meets:Array=network.goods.pieces[id].meets; var ways:Array=Lines.Channel.openings(b)
		for i in meets.size():
			if meets[i]>=0 and meets[i] not in run: run.append(meets[i])
			elif meets[i]==Lines.OPEN:
				for from in Lines._edge(b,ways[i]):
					if world.walkable(from+ways[i]): return {"cell":from+ways[i]}
	return {"blocked":ROUTES[port]}
static func _made(b) -> Array: return Definitions.RECIPES.get(b.current_recipe,{}).get("produces",[]).map(func(e): return e.good)

# Empty result keeps stock delivery. A chosen route must stay clear before inputs are spent.
static func target(world,b,core,goods:Array=[]) -> Dictionary:
	var route:String=b.stats.get("dispatch","auto")
	if b.kind in CAST_DOCKS:
		var column:int=CAST_DOCKS[b.kind].get(route,-1)
		if column<0: return {}
		var dock:Vector2i=b.local_tile(column,-1)
		return {"cell":dock} if world.walkable(dock) else {"blocked":choices(world,b)[route]}
	if core.kind!=CORE: return {}
	if route=="stock": return {}
	if route in BAYS:
		var bay:Vector2i=core.local_tile(BAYS[route],-1)
		return {"cell":bay} if world.walkable(bay) else {"blocked":ROUTES[route]}
	if world.industry.dirty: world.industry.rebuild(world)
	if route in BELTS:
		var way:=along(world,core,route,_made(b) if goods.is_empty() else goods)
		if not way.is_empty(): return way
		var end:Vector2i=world.Industry.outlet(core,route) # No belt yet: set down at the outlet.
		return {"cell":end} if world.walkable(end) else {"blocked":ROUTES[route]}
	var blocked:=false
	for i in BELTS.size():
		var lane:=(int(core.stats.get("next_belt",0))+i)%BELTS.size()
		var way:=along(world,core,BELTS[lane],_made(b) if goods.is_empty() else goods)
		if way.has("blocked"): blocked=true
		elif not way.is_empty(): return way.merged({"next":(lane+1)%BELTS.size()})
	return {"blocked":"All connected conveyors"} if blocked else {}

static func deliver(world,b,entry:Dictionary,amount:float) -> bool:
	if Definitions.GOODS[entry.good].transport_class in ["liquid","gas"] or amount!=roundf(amount): return false
	var core=owner(world,b)
	if core==null: return false
	var destination:=target(world,b,core,[entry.good])
	if destination.has("line"): # It reaches the settlement's stock by belt.
		world.Industry.Lines._show(world,world.industry,destination.line,entry.good)
		if destination.has("next"): core.stats.next_belt=destination.next
		return false
	if not destination.has("cell"): return false
	if not world.drop_goods(entry.good,roundi(amount),destination.cell,false,entry.grade): return false
	if destination.has("next"): core.stats.next_belt=destination.next
	return true

static func panel(ui,b) -> void:
	var routes:=choices(ui.state,b)
	if routes.is_empty(): return
	ui._label(ui.inspector,"REAR DISPATCH  ·  BOTH JOBS",13,ui.GOLD)
	var picker:=OptionButton.new()
	picker.name="ManufacturingDispatch"
	ui.inspector.add_child(picker)
	for route in routes:
		picker.add_item(routes[route])
		picker.set_item_metadata(picker.item_count-1,route)
		if route==b.stats.get("dispatch","auto"): picker.select(picker.item_count-1)
	picker.item_selected.connect(func(i:int):
		if not ui._command("manufacturing_dispatch",{"building":b.id,"route":picker.get_item_metadata(i)}).ok:
			ui.message("Dispatch route unavailable.")
		ui._show_building.call_deferred(ui.state.get_building(b.id)))
	if b.kind in CAST_DOCKS:
		ui._hint(ui.inspector,"Finished metal goes to stock or waits at the selected rear bay for collection. Liquid metal stays in the refinery.")
		return
	ui._hint(ui.inspector,"Automatic rotates across connected conveyors and uses stock if none are connected. Choose a bay for vehicle loading. Conveyors run from 1 nearest the bays to 4 at the outer wall.")
