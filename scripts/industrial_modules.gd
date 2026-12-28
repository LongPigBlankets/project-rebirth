extends RefCounted
## Value-only industrial network. Geometry is rebuilt only when placement changes.
const Contract=preload("res://scripts/asset_contract.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const Channel=preload("res://scripts/molten_channel.gd")
const Coolant=preload("res://scripts/coolant.gd")
const Loose=preload("res://scripts/loose_store.gd")
const Pallets=preload("res://scripts/pallet_store.gd")
const Mixed=preload("res://scripts/mixed_store.gd")
const Gas=preload("res://scripts/gas_pipes.gd")
const Cables=preload("res://scripts/power_lines.gd")
const SnapPipes=preload("res://scripts/snap_pipes.gd")
const Slide=preload("res://scripts/port_slide.gd")
const Lines=preload("res://scripts/goods_lines.gd")
const Exhaust=preload("res://scripts/exhaust_network.gd")
const Heat=preload("res://scripts/furnace_heat.gd")
const DIRECTIONS={"north":Vector2i.UP,"east":Vector2i.RIGHT,"south":Vector2i.DOWN,"west":Vector2i.LEFT}
const VENTILATION_GRADES := ["rudimentary_ventilation", "ventilation_g2", "ventilation_g3"]
const LANCES := ["injection_lance", "electric_injection_lance"]
## Carbon a Process Chamber takes in an hour (owner, 2026-12-24): shovelled in by its worker, down a trough (a Carbon
## Source at its inlet, or at the other end of a conveyor), or blown in by an Injection Lance.
const CARBON_FEED := {"hand":1.,"starter":2.,"trough":2.,"lance":4.}
const FEED_TEXT := {"hand":"by hand","starter":"by the small lance","trough":"by trough","lance":"by lance"}
## The chamber found in the world has a small lance and a small flue of its own (b.stats.starter: "lance", "flue"). The
## lance blows in Carbon that its worker brings from Storage. The flue draws enough air for half speed and takes the
## smoke away, so the chamber runs without Ventilation. Each is taken down for good once the real modules do its work.
const FLUE_AIR := .5
static func starter(b,part: String) -> bool: return b!=null and part in b.stats.get("starter",[])
## These burn or melt, so they give off Toxic Exhaust of their own. The reheating furnace of a Rolling Mill gives a little Smoke.
const FUME_SOURCES := ["furnace", "heat_source", "rolling_mill_g2", "rolling_mill_g3"]
const VENTILATION_HOSTS := ["furnace", "furnace_g2", "furnace_g3", "furnace_g4", "exhaust_tower", "exhaust_chimneys"]
var dirty:=true
var links: Dictionary={}
var channels: Dictionary={"ends":{},"pieces":{}} # Molten outlets and inlets joined at a distance (molten_channel.gd).
var gases: Dictionary={"ends":{},"pieces":{},"docks":[]} # Gas and fumes joined by Gas Pipes (gas_pipes.gd).
var flues: Array=[] # Fumes passed from module to module (port_slide.gd).
var moved_ports: Array=[] # Joints made by moving a port to a shared edge (port_slide.gd).
var goods: Dictionary={"lines":[],"pieces":{}} # Goods outlets and inlets joined by belts (goods_lines.gd).
var cables: Dictionary={} # Which poles and machines a cable joins (power_lines.gd).
var credit: Dictionary={} # What each belt and channel may still move now; never serialized, like what it last moved.
var moved: Dictionary={}
var gas_used: Dictionary={} # Gas an hour through each pipe this tick, and what it is for (process_lines.gd).
var direct: Dictionary={} # Opposing port IDs for flush, face-to-face joints and the pipes of snap_pipes.gd.
var reservations: Variant=null # Per scheduler pass, never serialized.
var flowing_water:Dictionary={} # Rebuilt with topology, not every simulation minute.
static func is_module(b) -> bool: return b!=null and Definitions.BUILDING_TYPES.get(b.kind,{}).get("module",false)
static func is_connectable(b) -> bool: return b!=null and (is_module(b) or not Contract.ports(Definitions.BUILDING_TYPES.get(b.kind,{})).is_empty())
## Two ports that meet face to face on one tile, at the same height.
static func ports_match(p: Dictionary,q: Dictionary) -> bool:
	# Coolant and storage ports have a second flange lower down (low_height), for the Water Pipe.
	return p.has("cell") and q.has("cell") and p.cell+p.direction==q.cell and p.direction==-q.direction and p.transport==q.transport and heights(p).any(func(a): return heights(q).any(func(b): return absf(a-b)<.02)) and ports_suit(p,q)
## Whether one can feed the other at all, wherever they stand.
static func ports_suit(p: Dictionary,q: Dictionary) -> bool:
	# Banked stubs require an individually routed connection; touching a neighbour cannot join the bank.
	if p.get("connection_mode")=="routed" or q.get("connection_mode")=="routed": return false
	# Only industrial ventilation blows air into a furnace. An exhaust stack also takes the fumes of furnaces and Heat Sources.
	if p.transport in ["air","exhaust"]:
		var givers:=VENTILATION_GRADES if p.transport=="air" else VENTILATION_GRADES+FUME_SOURCES
		if p.get("owner_kind") in VENTILATION_HOSTS and q.get("owner_kind") not in givers and p.kind=="in": return false
		if q.get("owner_kind") in VENTILATION_HOSTS and p.get("owner_kind") not in givers and q.kind=="in": return false
	# What a Cooling Station passes on is only for another station, never back to a tank.
	if (p.id=="coolant_on" and q.kind=="in" and q.id!="coolant_in") or (q.id=="coolant_on" and p.kind=="in" and p.id!="coolant_in"): return false
	# Two-way ports (shafts now, pipes and cables later) carry a flow either way, so they pair
	# with inlets, outlets and each other.
	var polarity: bool=(p.kind=="in" and q.kind=="out") or (p.kind=="out" and q.kind=="in") or (p.kind=="two_way" and q.kind in ["in","out","two_way"]) or (q.kind=="two_way" and p.kind in ["in","out"])
	return p.transport==q.transport and polarity
static func heights(p: Dictionary) -> Array:
	var low:=float(p.get("low_height",-1.0))
	return [float(p.get("height",-1.0))]+([low] if low>=0. else [])
static func port_matches(world,b) -> Dictionary:
	var result: Dictionary={}
	for other in world.buildings:
		if other.id==b.id or not is_connectable(other): continue
		for p in ports(b):
			for q in ports(other):
				if ports_match(p,q): result[p.id]={"building":other.id,"port":q}
		for pair in SnapPipes.pairs(b,other): result[pair[0].id]={"building":other.id,"port":pair[1]}
		if Channel.is_channel(other.kind):
			for p in ports(b):
				for out in Channel.openings(other):
					var mouth:=Channel.mouth(other,out)
					if Channel.takes(p) and mouth==p.cell+p.direction and out==-p.direction: result[p.id]={"building":other.id,"port":{"cell":mouth,"direction":out}}
		if Gas.is_pipe(other.kind):
			for p in ports(b):
				for out in Channel.openings(other):
					var mouth:=Channel.mouth(other,out)
					if Gas.takes(p) and mouth==p.cell+p.direction and out==-p.direction: result[p.id]={"building":other.id,"port":{"cell":mouth,"direction":out}}
	# The view's copy of the world has no network and does not need these.
	if "industry" in world and moves_any(b):
		for joint in (world.industry.moved_ports if not world.industry.dirty else Slide.joints(world.buildings)): _match_moved(result,b,joint)
	return result
static func moves_any(b) -> bool: return Contract.ports(Definitions.BUILDING_TYPES[b.kind]).any(func(p): return p.transport_class in Slide.PIPED+Slide.GOODS+Slide.LAID)
static func _match_moved(result: Dictionary,b,joint: Dictionary) -> void:
	if joint.from==b.id and not result.has(joint.out): result[joint.out]={"building":joint.to,"port":{"cell":joint.cell+joint.way,"direction":-joint.way},"moved":joint}
	elif joint.to==b.id and not result.has(joint["in"]): result[joint["in"]]={"building":joint.from,"port":{"cell":joint.cell,"direction":joint.way},"moved":joint}
static func workers(world,b) -> Array:
	return world.workplace_candidates(b.id).filter(func(s): return s.job=="Work" and s.workplace_id==b.id and s.need_task.is_empty() and not s.eating and not s.combat.engaged and world.at_building(s,b))
static func staffed(world,b) -> bool:
	return b!=null and world.usable_building(b) and b.mode=="production" and (b.kind=="rudimentary_ventilation" or workers(world,b).size()>=1)
static func input_pool(world,b) -> Dictionary:
	var pool: Dictionary=world.stock.duplicate()
	var feeds: Dictionary=DataSchema.dictionary(b.stats.get("feeds")) if b!=null and b.kind=="process_chamber" else {}
	# With nothing at its carbon inlet, a chamber's worker brings Carbon from Storage.
	var by_hand: bool=b==null or b.kind!="process_chamber" or (by_storage(feeds) if not feeds.is_empty() else starter(b,"lance") or not port_matches(world,b).has("carbon"))
	for token in pool.keys():
		var good_id:=Inventory.good(token)
		if Definitions.building_only(good_id) or (good_id=="carbon" and not by_hand):
			pool.erase(token)
	# Never accept remote stock or unrelated buffers for these local utilities.
	pool.heat=0.0
	if b==null or b.kind!="process_chamber": return pool
	if not by_hand: pool.carbon=0.0
	var matches:=port_matches(world,b)
	# Iron and carbon may come from several modules at the far ends of a channel or a belt: the network's last tick says which.
	var suppliers:={"heat":[int(matches.heat.building)] if matches.has("heat") else [],"carbon":feeds.get("carbon",[]),"molten_hematite":feeds.get("iron",[])}
	for good in suppliers:
		for id in suppliers[good]:
			var source=world.get_building(int(id))
			if source==null or not world.usable_building(source) or source.mode!="production": continue
			for token in source.inventory_buffers:
				if Inventory.good(token)==good: pool[token]=float(pool.get(token,0.))+float(source.inventory_buffers[token])
	return pool
static func by_storage(feeds: Dictionary) -> bool:
	return feeds.get("by")=="hand" or (feeds.get("by")=="starter" and feeds.get("carbon",[]).is_empty())
static func connected_input(recipe:Dictionary,good:String,b=null) -> bool:
	if good=="carbon" and b!=null and by_storage(DataSchema.dictionary(b.stats.get("feeds"))): return false # Its worker brings it from Storage.
	return Definitions.building_only(good) or recipe.get("route_inputs",{}).get(good,"self")!="self"

static func input_feedback(world,b) -> String:
	var recipe:=Definitions.recipe_for(b.kind,b.current_recipe)
	var lines:=PackedStringArray()
	var batch:=DataSchema.dictionary(b.stats.get("industrial_batch"))
	var pool:=input_pool(world,b)
	for e in recipe.consumes:
		var available:=Inventory.quantity(pool,e.good,int(e.get("min_grade",1)),int(e.get("max_grade",0)))
		var reserved:=Inventory.quantity(DataSchema.dictionary(batch.get("inputs")),e.good,int(e.get("min_grade",1)),int(e.get("max_grade",0)))
		lines.append("%s G%d+: %.0f / %.0f in %s · %.0f reserved"%[Definitions.GOODS[e.good].name,e.get("min_grade",1),available,e.qty,"connected module" if connected_input(recipe,e.good,b) else "storage",reserved])
	return "\n".join(lines)
static func missing_inputs(world,recipe: Dictionary,b=null) -> String:
	var missing:=PackedStringArray()
	var pool:=input_pool(world,b)
	for e in recipe.consumes:
		var amount:=Inventory.quantity(pool,e.good,int(e.get("min_grade",1)),int(e.get("max_grade",0)))
		if amount<e.qty: missing.append("%s G%d (%.0f/%.0f)"%[Definitions.GOODS[e.good].name,e.get("min_grade",1),amount,e.qty])
	return ", ".join(missing)
static func rotate(point: Vector2i, turns: int, size: Vector2i=Vector2i.ZERO) -> Vector2i:
	for i in range(posmod(turns,4)):
		point=Vector2i(size.y-1-point.y,point.x) if size!=Vector2i.ZERO else Vector2i(-point.y,point.x)
		size=Vector2i(size.y,size.x)
	return point
static func ports(b) -> Array:
	var result: Array=[]
	var type: Dictionary=Definitions.BUILDING_TYPES[b.kind]
	var base_size:Vector2i=DataSchema.vector2i_value(type.footprint)
	for p in Contract.ports(type):
		var offset:Vector2i=DataSchema.vector2i_value(p.offset)
		var endpoint:Dictionary=p.duplicate(true)
		endpoint.merge({"id":p.id,"cell":b.tile+rotate(offset,b.quarter_turns,base_size),"direction":rotate(DIRECTIONS[p.direction],b.quarter_turns),"kind":p.kind,"transport":p.transport_class,"height":float(p.height),"owner_kind":b.kind},true)
		var direction:Vector2i=endpoint.direction
		var reach:=1.0-float(p.get("inset_m",0))
		var sideways:=Vector3(-direction.y,0,direction.x)*float(p.get("lateral_m",0))
		endpoint["position"]=Definitions.tile_center(endpoint.cell)+Vector3(direction.x*reach,float(p.height),direction.y*reach)+sideways
		result.append(endpoint)
	return result
## The furnace keeps its molten iron until a chamber draws it, and stops when it can hold no more.
static func furnace_full(b,recipe: Dictionary) -> bool:
	var room:=float(Definitions.BUILDING_TYPES[b.kind].storage_capacity)-Inventory.quantity(b.inventory_buffers,"molten_hematite")
	return recipe.produces.any(func(e): return e.good=="molten_hematite" and e.qty>room)
static func outlet(b, id: String) -> Vector2i:
	for p in ports(b):
		if p.id==id: return p.cell+p.direction
	return b.entrance_tile()
## The tiles workers need clear. A furnace is reached from any side, like the modules.
static func doorways(b) -> Array[Vector2i]: return b.entry_tiles()
## A belt or a store may stand at the steel outlet and take the steel away.
static func takes_steel(b) -> bool: return Lines.belt(b.kind) or Pallets.is_store(b.kind) or Mixed.hall(b.kind)
static func placement_error(world,b,ignore_id: int) -> String:
	var needed: Array[Vector2i]=[]
	if b.kind=="pump" or b.kind in Definitions.IRRIGATED_SITES: needed.append_array(doorways(b))
	if b.kind=="cooling": needed.append(outlet(b,"steel"))
	for tile in needed:
		if not Definitions.Extent.usable(tile) or world.navigation.apron.has(tile) or world.water_tiles.has(tile): return "Keep worker access and the steel outlet clear."
		for r in world.resources:
			if r.cell==tile and r.quantity>=1: return "Clear resources from module access."
		for other in world.buildings:
			if other.id!=ignore_id and Rect2i(other.tile,other.footprint()).has_point(tile) and not (b.kind=="cooling" and takes_steel(other)): return "A building blocks module access."
	# Existing worker stands/outlets may not be swallowed by a new module.
	var footprint:=Rect2i(b.tile,b.footprint())
	for other in world.buildings:
		if other.id==ignore_id or not is_connectable(other): continue
		var keep: Array=doorways(other) if other.kind=="pump" or other.kind in Definitions.IRRIGATED_SITES else []
		if other.kind=="cooling" and not takes_steel(b): keep.append(outlet(other,"steel"))
		for tile in keep:
			if footprint.has_point(tile): return "Keep worker access and outlets clear."
	# Reserve enough alternative perimeter access, not every candidate stand:
	# adjacent modules must still be able to connect at their ports.
	var modules: Array=[b]
	for other in world.buildings:
		if other.id!=ignore_id and is_connectable(other): modules.append(other)
	for module in modules:
		var free:=0
		for tile in module.work_tiles():
			if not Definitions.Extent.usable(tile) or world.navigation.apron.has(tile) or world.water_tiles.has(tile): continue
			var blocked:=false
			for other in world.buildings+[b]:
				if other!=b and other.id==ignore_id: continue
				if Rect2i(other.tile,other.footprint()).has_point(tile): blocked=true; break
			for r in world.resources:
				if r.cell==tile and r.quantity>=1: blocked=true; break
			if not blocked: free+=1
		if module.worker_capacity()>0 and Definitions.keeper_slots(module.kind)==0 and free<2: return "Keep two worker stands accessible at %s."%("this module" if module==b else module.display_name)
	return ""
var heat_near:={} # Which heat makers stand against each building (scripts/furnace_heat.gd).
func rebuild(world) -> void:
	heat_near.clear()
	links.clear()
	direct.clear()
	flowing_water=preload("res://scripts/power_network.gd").flowing_cells(world) if world.buildings.any(func(b): return b.kind=="water_wheel") else {}
	var at_cell:Dictionary={}
	var every:Array=[]
	for b in world.buildings:
		if not is_connectable(b): continue
		links[b.id]={}
		direct[b.id]={}
		for p in ports(b):
			p.site_id=b.id
			every.append(p)
			for q in at_cell.get(p.cell+p.direction,[]):
				if q.site_id==b.id or not ports_match(p,q): continue
				links[b.id][p.id]=q.site_id
				links[q.site_id][q.id]=b.id
				if p.position.distance_to(q.position)<.001:
					direct[b.id][p.id]=q.id
					direct[q.site_id][q.id]=p.id
			if not at_cell.has(p.cell): at_cell[p.cell]=[]
			at_cell[p.cell].append(p)
	for sides in SnapPipes.neighbours(world.buildings):
		for pair in SnapPipes.pairs(sides[0],sides[1]):
			links[sides[0].id][pair[0].id]=sides[1].id
			links[sides[1].id][pair[1].id]=sides[0].id
			direct[sides[0].id][pair[0].id]=pair[1].id
			direct[sides[1].id][pair[1].id]=pair[0].id
	cables=Cables.joined(Cables.survey(world.buildings,world.terrain_heights,world.frontier.omitted_houses)) if world.buildings.any(func(b): return Cables.part_of(b.kind)) else {}
	channels=Channel.survey(world.buildings,every)
	var troughs:=Channel.survey(world.buildings,every,true)
	channels.pieces.merge(troughs.pieces)
	for site in troughs.ends:
		if not channels.ends.has(site): channels.ends[site]={}
		channels.ends[site].merge(troughs.ends[site])
	gases=Gas.survey(world.buildings)
	for site in gases.ends:
		if not channels.ends.has(site): channels.ends[site]={}
		channels.ends[site].merge(gases.ends[site])
	goods=Lines.survey(world.buildings,every,links)
	var sites:=Slide.sites(world.buildings); var touch:=Slide.touching(sites)
	moved_ports=Slide.joints(world.buildings,sites,touch)
	flues=Slide.flues(world.buildings.filter(is_connectable),moved_ports)
	for joint in moved_ports:
		if joint.transport in Slide.GOODS: goods.lines.append({"from":joint.from,"out":joint.out,"to":joint.to,"in":joint["in"],"via":[],"ways":{},"through":[]})
		if links[joint.to].has(joint["in"]) or links[joint.from].has(joint.out):
			_join(joint,[])
			continue
		links[joint.from][joint.out]=joint.to; links[joint.to][joint["in"]]=joint.from
		direct[joint.from][joint.out]=joint["in"]; direct[joint.to][joint["in"]]=joint.out
	var fed:Dictionary={}
	for site in links:
		for port in links[site]: fed[[site,port]]=true
	for site in channels.ends:
		for port in channels.ends[site]: fed[[site,port]]=true
	for line in goods.lines: fed[[line.to,line["in"]]]=true
	for line in Slide.passes(sites,touch,fed,_behind.bind(world,every)):
		if line.transport not in Slide.GOODS: _join(line,line.via); continue
		var belt:Array=goods.lines.filter(func(l): return l.from==line.from and l.out==line.out and l.to in line.via and not l.via.is_empty())
		goods.lines.append({"from":line.from,"out":line.out,"to":line.to,"in":line["in"],"via":belt[0].via if not belt.is_empty() else [],"ways":belt[0].ways if not belt.is_empty() else {},"through":line.via})
	dirty=false
func _join(line: Dictionary,via: Array) -> void:
	Channel._join(channels.ends,{"site_id":line.from,"id":line.out},{"site_id":line.to,"id":line["in"]},via)
	Channel._join(channels.ends,{"site_id":line.to,"id":line["in"]},{"site_id":line.from,"id":line.out},via)
## What a belt or a Water Pipe on this module's inlet comes from: [the outlet's port, the pipes on the way], or [].
func _behind(site: int,port: Dictionary,world,every: Array) -> Array:
	for line in goods.lines:
		if line.to==site and line["in"]==port.id and not line.via.is_empty():
			for p in every:
				if p.site_id==line.from and p.id==line.out: return [p,[]]
	var pipes: Array=[]; var last:=site; var at:int=links.get(site,{}).get(port.id,-1)
	while at>=0 and at not in pipes:
		var b=world.get_building(at)
		if b.kind not in Definitions.WATER_PIPES:
			if pipes.is_empty(): return []
			for p in every:
				if p.site_id==at and links[at].get(p.id,-1)==last and p.kind=="out": return [p,pipes]
			return []
		pipes.append(at)
		var next:int=links[at].get("b" if links[at].get("a")==last else "a",-1)
		last=at; at=next
	return []
## How carbon gets into this chamber: {by, sources}. The sources touch its carbon inlet or a lance that does, or stand
## at the other end of a conveyor.
func carbon_feed(world,b) -> Dictionary:
	if starter(b,"lance"): # A Carbon Source at the inlet fills its hopper too, once it has some.
		return {"by":"starter","sources":reached(world,b,"carbon","carbon_feeder").filter(func(s): return Inventory.quantity(s.inventory_buffers,"carbon")>=2.)}
	for lance in reached(world,b,"carbon"):
		if lance.kind in LANCES: return {"by":"lance","sources":reached(world,lance,"carbon_in","carbon_feeder")}
	var sources:=reached(world,b,"carbon","carbon_feeder")
	# A source that is attached but paused leaves no room at the inlet for a shovel.
	return {"by":"trough" if connections(b).has("carbon") else "hand","sources":sources}
func carbon_source(world,b):
	var sources: Array=carbon_feed(world,b).sources
	return null if sources.is_empty() else sources[0]
## The real modules take over from a found chamber's own small ones as soon as they work: Ventilation that turns and has an
## Exhaust to send the smoke to, and an Injection Lance with Carbon behind it.
func hand_over(world,b) -> void:
	if b.stats.get("starter",[]).is_empty(): return
	var kept: Array=b.stats.starter.duplicate()
	if "flue" in kept:
		var vent=connected(world,b,"air","rudimentary_ventilation")
		if vent!=null and DataSchema.number(vent.stats.get("airflow"))>0. and reached(world,vent,"exhaust").any(func(e): return e.kind in ["exhaust_tower","exhaust_chimneys"]): kept.erase("flue")
	if "lance" in kept:
		for lance in reached(world,b,"carbon"):
			if lance.kind in LANCES and reached(world,lance,"carbon_in","carbon_feeder").any(func(s): return Inventory.quantity(s.inventory_buffers,"carbon")>=2.): kept.erase("lance")
	if kept==b.stats.starter: return
	DebugLog.write("INFO","starter_part_removed",{"building":b.id,"left":kept},world.elapsed)
	b.stats.starter=kept
static func starter_text(b) -> String:
	var parts: Array=b.stats.get("starter",[])
	if parts.is_empty(): return ""
	var text:="\nOutput: up to %d of 12 Molten Steel an hour"%[3 if parts.size()==2 else 6]
	if "flue" in parts: text+="\nSmall flue: half speed. Ventilation with an Exhaust replaces it"
	if "lance" in parts: text+="\nSmall lance: 2 Carbon an hour. An Injection Lance with a Carbon Source replaces it. That gives 12 Molten Steel an hour, from the iron of two furnaces"
	return text
## Of the modules a port reaches, the one that holds most of a good, so that none is left waiting behind another.
static func fullest(sources: Array,good: String):
	var best=null
	for source in sources:
		if best==null or Inventory.quantity(source.inventory_buffers,good)>Inventory.quantity(best.inventory_buffers,good): best=source
	return best
func lance_report(world,b) -> String:
	var chamber=connected(world,b,"lance_out")
	if chamber==null: return "Connect the lance to a Process Chamber's carbon inlet"
	if connected(world,b,"carbon_in","carbon_feeder")==null: return "Connect a Carbon Source to the lance"
	return "Blowing Carbon into the %s · up to %.0f an hour"%[chamber.display_name,CARBON_FEED.lance] if chamber.status.begins_with("Processing") else "Ready · waiting for the %s"%chamber.display_name
func connected(world,b,id: String,kind: String=""):
	var all:=reached(world,b,id,kind)
	return null if all.is_empty() else all[0]
# Every working module a port reaches: the one it touches, or those at the other ends of a molten channel.
func reached(world,b,id: String,kind: String="") -> Array:
	var ends:Array=channels.ends.get(b.id,{}).get(id,[]).filter(func(end): return open(world,end)).map(func(end): return end.site)
	if links.get(b.id,{}).has(id): ends.push_front(links[b.id][id]) # And any others that share the outlet or stand behind it.
	return ends.map(func(site): return world.get_building(int(site))).filter(func(other):
		return world.usable_building(other) and other.mode=="production" and (kind.is_empty() or other.kind==kind))
# A channel carries metal only while every piece on the way stands.
static func open(world,end: Dictionary) -> bool:
	return end.via.all(func(id): return world.usable_building(world.get_building(id))) and Lines.Splitter.lets_through(world,end.via,world.industry.channels.pieces)
func connections(b) -> Dictionary:
	var result: Dictionary=links.get(b.id,{}).duplicate()
	for port in channels.ends.get(b.id,{}):
		if not result.has(port): result[port]=channels.ends[b.id][port][0].site
	return result
# What stands at the far end of the Water Pipe on this port, or touches it. Each pipe has two reversible ends.
func piped(world,from,port: String):
	if dirty: rebuild(world)
	var previous = from
	var next = connected(world,from,port)
	var visited := {}
	while next!=null and next.kind in Definitions.COLD_WATER_PIPES:
		if visited.has(next.id): return null
		visited[next.id]=true
		var away := "b" if links[next.id].get("a")==previous.id else "a"
		previous=next
		next=connected(world,previous,away)
	return next
# The inlet holds one harvest. Return overflow to the pump's normal haul pile.
func irrigate(world,pump,amount: float) -> float:
	var next = piped(world,pump,"water_out")
	Lines.wet(world,self,Lines.pipes(world,self,pump,"water_out"),"water")
	if next!=null and Coolant.vessel(next.kind): return amount-Coolant.fill(next,amount)
	if next!=null and Mixed.is_store(next.kind) and world.usable_building(next): # It joins the drinking water there.
		next.inventory_buffers.water=DataSchema.number(next.inventory_buffers.get("water"))+amount
		Inventory.add(world.stock,"water",amount)
		return 0.
	if next==null: return amount
	var capacity: float=Definitions.BUILDING_TYPES[next.kind].ports[0].storage_capacity if next.kind==Definitions.HEAT_RECOVERY else Coolant.basin(next.kind)
	if capacity<=0.: return amount
	var stored:=DataSchema.number(next.inventory_buffers.get("water"))
	var delivered:=minf(amount,maxf(0,capacity-stored))
	next.inventory_buffers.water=stored+delivered
	return amount-delivered

const Thermal=preload("res://scripts/thermal_pipes.gd")

## What the blower's motor draws in one tick, in MWh. An Engine on the bed takes over from the motor.
static func fan_draw(b) -> float:
	return Definitions.BUILDING_TYPES[b.kind].motor_kw/1000.*Definitions.TICK/3600.

static func engine_installed(b) -> bool:
	return Inventory.quantity(b.inventory_buffers,"engine")>=1

static func install_engine(world,b,install: bool) -> bool:
	if b==null or b.kind!="rudimentary_ventilation": return false
	if install==engine_installed(b): return false
	var source:Dictionary=world.stock if install else b.inventory_buffers
	var target:Dictionary=b.inventory_buffers if install else world.stock
	var selected:=Inventory.plan(source,[{"good":"engine","qty":1}])
	if not selected.ok: return false
	Inventory.take(source,selected.items)
	for token in selected.items:
		Inventory.add(target,"engine",selected.items[token],Inventory.grade(token))
	return true

func tick(world) -> void:
	if dirty: rebuild(world)
	Lines.refill(world,self)
	Coolant.tick(world,self)
	var previous: Dictionary={}
	for b in world.buildings:
		if b.kind in Definitions.THERMAL_PIPES:
			b.stats.erase("pipe_metres")
			b.stats.erase("pipe_range")
	for b in world.buildings:
		if b.kind in Thermal.SOURCES:
			if b.kind!=Definitions.STEAM_BLOCK: Thermal.route(world,self,b,true)
			Thermal.route(world,self,b,false)
	for b in world.buildings:
		if b.kind=="furnace":
			b.stats.connections=connections(b)
			b.stats.ventilation_airflow=0.0
			continue # Normal recipe production owns furnace status, progress and skills.
		if not is_module(b) or b.under_construction or b.stats.has("derelict"): continue
		if b.kind.begins_with("flat_conveyor_"):
			b.stats.connections=links.get(b.id,{}).duplicate()
			b.status="Unavailable" if not world.usable_building(b) else ("Connected" if b.stats.connections.has("in1") or b.stats.connections.has("in2") else "Connect a conveyor inlet")
			continue
		if b.stats.has("process_owner") or b.current_recipe.begins_with("order_"):
			b.stats.connections=connections(b)
			b.stats.workers_present=workers(world,b).size()
			continue
		previous[b.id]=b.status
		b.stats.connections=connections(b)
		b.status="Unavailable" if not world.usable_building(b) else "Waiting for connected production"
		b.stats.workers_present=workers(world,b).size()
		if b.kind=="process_chamber":
			var feed:=carbon_feed(world,b)
			b.stats.feeds={"by":feed.by,"touching":links.get(b.id,{}).has("carbon"),"carbon":feed.sources.map(func(s): return s.id),"iron":reached(world,b,"molten_iron","furnace").map(func(s): return s.id)}
		if world.usable_building(b) and not staffed(world,b): b.status="This building doesn't need workers" if b.worker_capacity()==0 else "Needs 1 worker present"
		if b.kind in Definitions.WATER_PIPES:
			if world.usable_building(b): b.status=Lines.pipe_status(world,self,b)
			continue
		if Channel.is_channel(b.kind): continue # Channel.tick says what it carries.
		if Gas.is_pipe(b.kind):
			if world.usable_building(b): b.status=Gas.status(world,self,b)
			continue
		if Coolant.vessel(b.kind): b.status=Coolant.report(world,b); continue
		if Loose.is_store(b.kind): b.status=Loose.report(world,b); continue
		if Mixed.is_store(b.kind): b.status=Mixed.report(world,b); continue
		if Pallets.is_store(b.kind): b.status=Pallets.report(world,b); continue
		if b.kind in preload("res://scripts/retort_factory.gd").RETORTS or b.kind in preload("res://scripts/power_factory.gd").PROTOTYPES or preload("res://scripts/module_routes.gd").prototype(b.kind):
			if world.usable_building(b): b.status="Processing not configured · %s prototype"%Definitions.BUILDINGS[b.kind].name
			continue
		if b.kind in ["condenser", "coolant_valve"]:
			if world.usable_building(b):
				if b.kind=="condenser" and connected(world,b,"gas_in")==null:
					b.status="Connect gas inlet to Retort · processing not configured"
				elif b.kind=="condenser" and connected(world,b,"coolant_in")==null:
					b.status="Connect coolant inlet to Coolant Valve · processing not configured"
				elif b.kind=="coolant_valve" and connected(world,b,"coolant_out")==null:
					b.status="Connect coolant outlet to Condenser · processing not configured"
				else:
					b.status="Ports connected · processing not configured"
			continue
		if b.kind!="rudimentary_ventilation": continue
		b.stats.airflow=0.0; b.stats.fan_draw=0.0
		if not world.usable_building(b) or b.mode!="production": continue
		var chamber=connected(world,b,"air")
		if chamber!=null and chamber.kind not in ["process_chamber","furnace"]: chamber=null
		if chamber==null: b.status="Connect air outlet to Process Chamber or Basic Furnace"; continue
		var power:=0.0
		if engine_installed(b):
			power=6.0
		else:
			# A cable from a Magnetic Generator turns the motor. Short of power, it turns slower.
			b.stats.fan_draw=fan_draw(b)
			var taken:=minf(b.stats.fan_draw,DataSchema.number(b.stats.get("wired"))); b.stats.wired=0.
			if taken>0.: world.GoodsAccounting.record(world,"electricity",0,taken)
			power=6.0*taken/b.stats.fan_draw
			if power<.01: b.status=Cables.missing(world,self,b); continue
		b.stats.airflow=power*b.condition
		b.status="%s · airflow %.1f / 6"%["Engine running" if engine_installed(b) else "Motor running" if power>5.99 else "Short of electricity",b.stats.airflow]
	for b in world.buildings:
		if b.kind!="furnace" or not world.usable_building(b): continue
		var vent=connected(world,b,"air","rudimentary_ventilation")
		b.stats.ventilation_airflow=DataSchema.number(vent.stats.get("airflow")) if vent!=null else 0.0
	var ordered: Array=world.prioritized_buildings()
	for b in ordered:
		if b.kind in ["heat_source","carbon_feeder"] and world.usable_building(b) and b.mode=="production": supply(world,b)
	for b in ordered:
		if b.kind=="process_chamber" and world.usable_building(b): hand_over(world,b)
		if b.kind=="process_chamber" and not b.current_recipe.begins_with("order_") and world.usable_building(b) and b.mode=="production": smelt(world,b)
	for b in ordered:
		if b.kind in LANCES and world.usable_building(b): b.status=lance_report(world,b)
	# Casting and cooling choose the incoming grade automatically, not the inspector selection.
	for kind in ["casting_mould","cooling"]:
		for b in ordered:
			if b.kind==kind and not b.current_recipe.begins_with("order_") and world.usable_building(b) and b.mode=="production": finish_stage(world,b)
	Channel.tick(world,self)
	Lines.tick(world,self)
	preload("res://scripts/power_network.gd").tick(world,self)
	Cables.tick(world,self)
	Exhaust.tick(world,self)
	for b in world.buildings:
		if previous.has(b.id) and previous[b.id]!=b.status:
			DebugLog.write("INFO","building_status",{"building":b.id,"previous":previous[b.id],"status":b.status,"workers_present":b.stats.workers_present},world.elapsed)
func operate(world,b,domain: String) -> void:
	for s in workers(world,b):
		s.working=true; s.activity="Operating "+b.display_name
		world.Skills.record(world,s,domain,Definitions.TICK)
## Whether this Heat Source burns something that needs the water in its barrel.
static func boils(b) -> bool:
	return b.kind=="heat_source" and Definitions.recipe_for(b.kind,b.current_recipe).consumes.any(func(e): return e.good=="water")
## Two batches of steam and hot water wait in the Heat Source. What no pipe takes after that blows off, so heat never waits for it.
const STEAM_ROOM:=20.
func supply(world,b) -> void:
	if not staffed(world,b): return
	var recipe:=Definitions.recipe_for(b.kind,b.current_recipe)
	if recipe.placeholder or not world.recipe_unlocked(recipe.id): b.status="Research required"; return
	var output: Dictionary=recipe.produces[0]
	if b.kind=="carbon_feeder" and not connections(b).has("carbon") and Lines.leaving(world,self,b,"carbon",output.good).is_empty(): set_out(world,b,output.good)
	var steaming:=false # Somebody still wants its steam, so it burns on even when nobody takes the heat.
	for e in recipe.produces:
		if e.good=="steam" and links.get(b.id,{}).has("steam_out") and Inventory.quantity(b.inventory_buffers,e.good)+e.qty<=STEAM_ROOM: steaming=true
	if not steaming and Inventory.quantity(b.inventory_buffers,output.good)+output.qty>Definitions.BUILDING_TYPES[b.kind].storage_capacity:
		b.status="%s buffer full — waiting for connected chamber"%Definitions.GOODS[output.good].name; return
	var batch:=DataSchema.dictionary(b.stats.get("industrial_batch"))
	if batch.is_empty():
		# A Heat Source boils what is in its barrel, and the crew carry only what it lacks.
		var wanted:Array=recipe.consumes; var boiled:=0.
		if boils(b):
			wanted=[]
			for e in recipe.consumes:
				var short:=e.duplicate() as Dictionary
				if e.good=="water": boiled=float(e.qty); short.qty=ceilf(maxf(0.,boiled-Coolant.stored(b)))
				if short.qty>0.: wanted.append(short)
		var plan:=Inventory.plan(world.stock,wanted)
		if not plan.ok:
			b.status="Needs "+plan.missing+(" · pipe it to the barrel on the east side" if boiled>0. and plan.missing.begins_with("water ") else " — select an available fuel recipe"); return
		Inventory.take(world.stock,plan.items)
		for token in plan.items: Inventory.add(b.inventory_buffers,Inventory.good(token),plan.items[token],Inventory.grade(token))
		if boiled>0.: plan.items["water"]=boiled
		batch={"recipe":recipe.id,"inputs":plan.items}; b.stats.industrial_batch=batch
	var power: float=world.Skills.crew_speed(workers(world,b),"metallurgy")
	operate(world,b,"metallurgy")
	b.status="Producing "+Definitions.GOODS[output.good].name
	if recipe.produces.any(func(e): return e.good=="steam"):
		b.status+=" and Steam"
		if not links.get(b.id,{}).has("steam_out"): b.status+=" · the steam blows off: join a Steam Pipe to the east side"
	b.note_recipe_work()
	b.progress+=Definitions.TICK*power*b.condition
	if b.progress<recipe.duration: return
	Inventory.take(b.inventory_buffers,batch.inputs)
	for token in batch.inputs: world.GoodsAccounting.record(world,Inventory.good(token),0,batch.inputs[token],Inventory.grade(token))
	var kept:=minf(output.qty,maxf(0.,float(Definitions.BUILDING_TYPES[b.kind].storage_capacity)-Inventory.quantity(b.inventory_buffers,output.good)))
	Inventory.add(b.inventory_buffers,output.good,kept,output.grade)
	world.record_product(output.good,kept,output.grade)
	# The primary utility stays in the connected module. Steam and hot water wait there for their pipes, exhaust goes up the
	# stack or to a scrubber, and the rest is recovered in stock.
	for i in range(1,recipe.produces.size()):
		var residue:Dictionary=recipe.produces[i].duplicate()
		if residue.good in ["steam","hot_water"]:
			residue.qty=minf(residue.qty,maxf(0.,STEAM_ROOM-Inventory.quantity(b.inventory_buffers,residue.good)))
			Thermal.add(b,Inventory.key(residue.good,residue.grade),residue.qty,int(output.grade)*Thermal.STEP if residue.good=="steam" else 0)
		elif residue.good=="polluted_exhaust":
			if int(b.stats.get("exhaust_destination",-1))<0: Inventory.add(world.production_state,residue.good,residue.qty,residue.grade)
		else: Inventory.add(world.stock,residue.good,residue.qty,residue.grade)
		world.record_product(residue.good,residue.qty,residue.grade)
	b.progress=0; b.batches+=1; b.stats.industrial_batch={}
	DebugLog.write("INFO","production_batch",{"building":b.id,"kind":b.kind,"inputs":batch.inputs,"outputs":recipe.produces},world.elapsed)
## A Carbon Source joined to nothing leaves its carbon beside it, to be hauled to Storage. It stops at one bufferful.
static func set_out(world,b,good: String) -> void:
	var spot: Vector2i=b.entrance_tile()
	if world.ground_goods.any(func(pile): return pile.good==good and pile.cell==spot and pile.quantity>=Definitions.BUILDING_TYPES[b.kind].storage_capacity): return
	for token in b.inventory_buffers.keys():
		var amount:=floori(float(b.inventory_buffers[token]))
		if Inventory.good(token)!=good or amount<1: continue
		Inventory.take(b.inventory_buffers,{token:amount})
		world.drop_goods(good,amount,spot,false,Inventory.grade(token))
## Takes a batch's share of a good from the modules that supply it, the fullest first.
static func draw(sources: Array,token: String,amount: float) -> void:
	sources=sources.duplicate()
	sources.sort_custom(func(a,b): return float(a.inventory_buffers.get(token,0.))>float(b.inventory_buffers.get(token,0.)))
	for source in sources:
		var share:=minf(amount,float(source.inventory_buffers.get(token,0.)))
		if share<=0.: continue
		Inventory.take(source.inventory_buffers,{token:share}); amount-=share
func smelt(world,b) -> void:
	var recipe:=Definitions.recipe_for(b.kind,b.current_recipe)
	# Steel from molten iron brings its own heat. Only a cold charge needs a Heat Source.
	var hot:bool=recipe.route_inputs.has("molten_hematite")
	var heat=null if hot else connected(world,b,"heat","heat_source")
	var iron:=reached(world,b,"molten_iron","furnace") if hot else []
	var feed:=carbon_feed(world,b)
	var flue:=starter(b,"flue")
	var vent=null if flue else connected(world,b,"air","rudimentary_ventilation")
	var moulds:=reached(world,b,"molten","casting_mould")
	if hot and iron.is_empty(): b.status="Connect a Basic Furnace to the molten iron inlet, directly or with a Molten Metal Channel"; return
	if not hot and heat==null: b.status="Connect Heat Source to heat port"; return
	if feed.by not in ["hand","starter"] and feed.sources.is_empty(): b.status="Connect a Carbon Source to the Injection Lance" if feed.by=="lance" else "No Carbon Source is working at the carbon inlet"; return
	if vent==null and not flue: b.status="Connect Rudimentary Ventilation to air port"; return
	if not moulds.any(func(mould): return receiver(world,mould)!=null): b.status="Connect a Casting Mould, and Cooling or a Rolling Mill behind it"; return
	if not world.recipe_unlocked(recipe.id): b.status="Research required"; return
	var blockers:=PackedStringArray()
	# Source staff make utilities, but are not needed to use buffered outputs.
	for module in ([b] if flue else [b,vent]):
		if not staffed(world,module): blockers.append("%s: needs 1 worker present"%module.display_name)
	if DataSchema.dictionary(b.stats.get("industrial_batch")).is_empty():
		var missing:=missing_inputs(world,recipe,b)
		if not missing.is_empty(): blockers.append("Missing "+missing+(" · connect a Carbon Source, or keep Carbon in Storage to feed it by hand" if feed.by in ["hand","starter"] and "Carbon" in missing else ""))
	if not blockers.is_empty(): b.status="Blocked · "+"; ".join(blockers); return
	var airflow:=FLUE_AIR if flue else DataSchema.number(vent.stats.get("airflow"))
	if airflow<=0: b.status="Ventilation stands still · it needs electricity or an Engine"; return
	var stored:=Inventory.quantity(b.inventory_buffers,"molten_steel")
	var output_size:=0.0
	for entry in recipe.produces: output_size+=entry.qty
	if stored+output_size>Definitions.BUILDING_TYPES[b.kind].storage_capacity: b.status="Molten buffer full — clear the Casting Mould"; return
	var batch:=DataSchema.dictionary(b.stats.get("industrial_batch"))
	if batch.is_empty():
		var plan:=Inventory.plan(input_pool(world,b),recipe.consumes)
		if not plan.ok: b.status="Needs "+plan.missing; return
		for token in plan.items:
			if recipe.route_inputs.get(Inventory.good(token),"self")=="molten_iron" and Lines.pull(self,b,"molten_iron",iron,token,plan.items[token]).is_empty(): b.status=Lines.FULL; return
		var routes: Dictionary={}
		for token in plan.items:
			var id:=Inventory.good(token)
			var route: String=recipe.route_inputs.get(id,"self")
			var suppliers: Array={"self":[],"heat":[heat],"carbon":feed.sources,"molten_iron":iron}[route]
			routes[token]=b.id
			# Fuel was already consumed to make utilities. Reserve those actual
			# outputs locally, rather than burning the original fuel twice.
			if suppliers.is_empty(): Inventory.take(world.stock,{token:plan.items[token]})
			elif route=="molten_iron": Lines.spend(self,b,route,Lines.pull(self,b,route,iron,token,plan.items[token]),token)
			else: draw(suppliers,token,plan.items[token])
			Inventory.add(b.inventory_buffers,id,plan.items[token],Inventory.grade(token))
		batch={"recipe":recipe.id,"inputs":plan.items,"routes":routes,"heat":-1 if hot else heat.id}
		b.stats.industrial_batch=batch
	if not hot and int(batch.heat)!=heat.id: b.status="Reconnect the original batch's Heat Source"; return
	operate(world,b,"metallurgy")
	b.status="Processing · %s · Carbon %s, up to %.0f an hour"%["small flue, half speed" if flue else "airflow %.1f / 6"%airflow,FEED_TEXT[feed.by],CARBON_FEED[feed.by]]
	# Air supply limits chamber throughput; do not multiply staffing bonuses
	# across modules. A powered vent can cover the chamber's full crew rate.
	b.note_recipe_work()
	var pace:=minf(airflow,world.Skills.crew_speed(workers(world,b),"metallurgy"))
	if hot and feed.by=="lance": pace*=CARBON_FEED.lance/CARBON_FEED.trough # Oxygen and carbon reach the whole melt at once.
	b.progress+=Definitions.TICK*minf(pace,feed_limit(recipe,feed.by))*b.condition
	if b.progress<recipe.duration: return
	for token in batch.inputs:
		var owner=world.get_building(int(batch.routes[token]))
		Inventory.take(owner.inventory_buffers,{token:batch.inputs[token]})
		world.GoodsAccounting.record(world,Inventory.good(token),0,batch.inputs[token],Inventory.grade(token))
	for entry in recipe.produces:
		Inventory.add(b.inventory_buffers,entry.good,entry.qty,entry.grade)
		world.record_product(entry.good,entry.qty,entry.grade)
	b.progress=0; b.batches+=1; b.stats.industrial_batch={}
## How many times its listed speed a recipe can run on the carbon it is fed.
static func feed_limit(recipe: Dictionary,by: String) -> float:
	var carbon:=0.
	for e in recipe.consumes:
		if e.good=="carbon": carbon+=float(e.qty)*3600./float(recipe.duration)
	return INF if carbon<=0. else CARBON_FEED[by]/carbon
## What takes the glowing ingots from a Casting Mould: a Cooling Station, or a Rolling Mill that rolls them as they are.
func receiver(world,mould):
	for other in reached(world,mould,"casting"):
		if other.kind=="cooling" or other.kind in Definitions.ROLLING_MILLS: return other
	return null
func finish_stage(world,b) -> void:
	if not staffed(world,b): b.status="Needs 1 worker present"; return
	var casting: bool=b.kind=="casting_mould"
	var source=fullest(reached(world,b,"molten" if casting else "casting","process_chamber" if casting else "casting_mould"),"molten_steel" if casting else "hot_cast_steel")
	if source==null: b.status="Connect upstream "+("Process Chamber" if casting else "Casting Mould"); return
	if casting and receiver(world,b)==null: b.status="Connect Cooling or a Rolling Mill to the casting outlet"; return
	if not casting:
		var dry:=Coolant.issue(world,b)
		if not dry.is_empty(): b.status=dry; return
	var input_good: String="molten_steel" if casting else "hot_cast_steel"
	var batch:=DataSchema.dictionary(b.stats.get("industrial_batch"))
	if batch.is_empty():
		var selected: Dictionary={}
		for id in Definitions.BUILDING_TYPES[b.kind].allowed_recipes:
			if id.begins_with("order_"): continue
			var recipe: Dictionary=Definitions.RECIPES[id]
			var plan:=Inventory.plan(source.inventory_buffers,recipe.consumes)
			if not plan.ok: continue
			var output_size:=0.0
			for entry in recipe.produces: output_size+=entry.qty
			if casting and Inventory.quantity(b.inventory_buffers,"hot_cast_steel")+output_size>Definitions.BUILDING_TYPES[b.kind].storage_capacity:
				b.status="Cast buffer full — clear %s"%receiver(world,b).display_name; return
			var port:="molten" if casting else "casting"
			if plan.items.keys().any(func(token): return Lines.pull(self,b,port,[source],token,plan.items[token]).is_empty()): b.status=Lines.FULL; return
			for token in plan.items:
				Lines.spend(self,b,port,[[source,plan.items[token]]],token)
				Inventory.add(b.inventory_buffers,Inventory.good(token),plan.items[token],Inventory.grade(token))
			selected={"recipe":id,"inputs":plan.items}; break
		if selected.is_empty(): b.status="Waiting for "+input_good.replace("_"," "); return
		batch=selected; b.stats.industrial_batch=batch; b.current_recipe=batch.recipe
	var recipe: Dictionary=Definitions.RECIPES[batch.recipe]
	if not casting and Lines.leaving(world,self,b,"steel","steel").is_empty():
		if not world.walkable(outlet(b,"steel")): b.status="Clear the Steel outlet"; return
	elif not casting and Lines.jammed(b,"steel"): b.status="Steel waits for the conveyor"; return
	var flow:=1. if casting else Coolant.draw(world,b)
	if flow<=0.: b.status="Its Coolant Tank already gives all it can"; return
	b.status="Casting" if casting else "Cooling steel"
	operate(world,b,"metallurgy")
	b.note_recipe_work()
	b.progress+=Definitions.TICK*world.Skills.crew_speed(workers(world,b),"metallurgy")*b.condition*flow
	if b.progress<recipe.duration: return
	Inventory.take(b.inventory_buffers,batch.inputs)
	for token in batch.inputs: world.GoodsAccounting.record(world,Inventory.good(token),0,batch.inputs[token],Inventory.grade(token))
	for entry in recipe.produces:
		if casting: Inventory.add(b.inventory_buffers,entry.good,entry.qty,entry.grade)
		elif not Lines.hand_over(world,self,b,"steel",entry.good,entry.qty,entry.grade): world.drop_goods(entry.good,int(entry.qty),outlet(b,"steel"),false,entry.grade)
		world.record_product(entry.good,entry.qty,entry.grade)
	b.progress=0; b.batches+=1; b.stats.industrial_batch={}
