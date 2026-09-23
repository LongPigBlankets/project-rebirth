extends RefCounted
## Process Heat Recovery (owner design 2026-09-18, docs/design/buildings-and-modules.md; DECISIONS.md 1 and 14).
## A Recovery module gathers the heat its sources made and their own docked consumer did not take - up to six
## sources within 12 m, each through one buried run - and hands 90 % of it to the modules docked on its three heat
## outlets. Links live on the module (stats.heat_links, saved with it): the collar slot the run arrives at, the
## source, and the buried path's tiles. The model shows exactly the connected slots (module_switch_parts.gd).
## Heat is never hauled: the module keeps a small transit buffer that a docked Process Chamber draws from exactly
## as it draws from a Heat Source.
const Inventory=preload("res://scripts/graded_inventory.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
const Routes=preload("res://scripts/module_routes.gd")
const LADDER:="process_heat_recovery"
const MAX_LINKS:=6
const RANGE_M:=12.0
const LOSS:=0.10
## Per rung, from the catalog row's "gameplay" block (doubling ladder, provisional): G1 relays up to 6 heat per 8 hours
## into a 12-unit transit buffer, G2 12 into 24.
const DEFAULT_RELAY_PER_8H:=6.0
const DEFAULT_BUFFER:=12.0
const PHASE_STEP:=TAU/4.0                   # bleeder-cap flutter: one cycle per four simulation minutes of relay
## Collar slots, innermost first, and the local north-edge tile column each one sits in (the model's -x is column 0).
const SLOTS:=["W1","E1","W2","E2","W3","E3"]
const SLOT_COLUMN:={"W3":0,"W2":0,"W1":1,"E1":1,"E2":2,"E3":2}

static func is_recovery(b) -> bool:
	# The raw catalog row: Definitions.BUILDING_TYPES keeps only schema fields, not ladder or switch_parts.
	return b!=null and str(Routes.row(b.kind).get("ladder",""))==LADDER

## Anything with a heat outlet can feed a Recovery module (Burners, Heat Sources, later turbines and Heat
## Batteries), except another Recovery module: heat never takes a second hop.
static func is_source(b) -> bool:
	if b==null or is_recovery(b): return false
	for port in Contract.ports(Definitions.BUILDING_TYPES.get(b.kind,{})):
		if str(port.transport_class)=="heat" and str(port.kind)=="out": return true
	return false

static func links(b) -> Array:
	var value:Variant=b.stats.get("heat_links",[])
	return value if value is Array else []

static func enabled_slots(b) -> Array:
	var result:=[]
	for link in links(b): result.append(str(link.slot))
	return result

static func rect(b) -> Rect2i:
	return Rect2i(b.tile,b.footprint())

## Footprint edge to footprint edge, in metres (the owner's 12 m radius).
static func distance_m(a,b) -> float:
	var p:=rect(a); var q:=rect(b)
	var dx:=maxi(0,maxi(p.position.x-q.end.x,q.position.x-p.end.x))
	var dy:=maxi(0,maxi(p.position.y-q.end.y,q.position.y-p.end.y))
	return Vector2(dx,dy).length()*Definitions.TILE_SIZE

## The tile just outside the module's local north edge in a slot's column: where that slot's buried run arrives.
static func inlet_tile(b,slot:String) -> Vector2i:
	var base:=DataSchema.vector2i_value(Definitions.BUILDING_TYPES[b.kind].footprint)
	var cell:Vector2i=b.tile+Modules.rotate(Vector2i(int(SLOT_COLUMN[slot]),0),b.quarter_turns,base)
	return cell+Modules.rotate(Modules.DIRECTIONS.north,b.quarter_turns)

static func linked_elsewhere(world,source_id:int,ignore_id:int=-1) -> int:
	for other in world.buildings:
		if other.id==ignore_id or not is_recovery(other): continue
		for link in links(other):
			if int(link.source)==source_id: return other.id
	return -1

static func candidates(world,b) -> Array:
	var result:=[]
	for other in world.buildings:
		if other.id==b.id or not is_source(other) or other.hp<=0: continue
		if distance_m(b,other)>RANGE_M+.001: continue
		if linked_elsewhere(world,other.id)>=0: continue
		result.append(other)
	result.sort_custom(func(x,y): return distance_m(b,x)<distance_m(b,y))
	return result

static func nearest_tile(area:Rect2i,target:Vector2i) -> Vector2i:
	return Vector2i(clampi(target.x,area.position.x,area.end.x-1),clampi(target.y,area.position.y,area.end.y-1))

static func free_slot(world,b,source) -> String:
	var taken:=enabled_slots(b); var best:=""; var best_distance:=1<<30
	for slot in SLOTS:
		if slot in taken: continue
		var inlet:=inlet_tile(b,slot)
		var start:=nearest_tile(rect(source),inlet)
		var steps:=absi(inlet.x-start.x)+absi(inlet.y-start.y)
		if steps<best_distance: best=slot; best_distance=steps
	return best

## One unbroken orthogonal run from the source's footprint to the slot's inlet tile, avoiding water; buried, so it
## may pass under buildings. Tries x-then-y and y-then-x; returns [] when neither is clear.
static func route(world,b,source,slot:String) -> Array:
	var target:=inlet_tile(b,slot)
	var start:=nearest_tile(rect(source),target)
	for x_first in [true,false]:
		var path:=[start]; var at:=start
		for leg in ([0,1] if x_first else [1,0]):
			var goal:=target.x if leg==0 else target.y
			while (at.x if leg==0 else at.y)!=goal:
				var step:=signi(goal-(at.x if leg==0 else at.y))
				at=at+(Vector2i(step,0) if leg==0 else Vector2i(0,step)); path.append(at)
		if path.all(func(t): return Definitions.on_map(t) and not world.water_tiles.has(t)): return path
	return []

static func path_error(world,b,source,slot:String,path:Array) -> String:
	if path.is_empty(): return "No buried route clear of water"
	if not rect(source).has_point(path[0]): return "The buried run must start at the source"
	if path[-1]!=inlet_tile(b,slot): return "The buried run must end at collar "+slot
	for i in range(path.size()):
		var tile:Vector2i=path[i]
		if not Definitions.on_map(tile) or world.water_tiles.has(tile): return "A buried run cannot pass under water"
		if i>0 and absi(tile.x-path[i-1].x)+absi(tile.y-path[i-1].y)!=1: return "A buried run is one unbroken orthogonal line of tiles"
	return ""

static func link_error(world,b,source,slot:String,path:Array) -> String:
	if not is_recovery(b): return "Not a Process Heat Recovery module"
	if b.under_construction: return "Finish construction first"
	if source==null or source.hp<=0: return "No such heat source"
	if not is_source(source): return "%s has no heat outlet"%source.display_name if not is_recovery(source) else "A Recovery module never feeds another"
	if distance_m(b,source)>RANGE_M+.001: return "%s is %.0f m away; sources must be within 12 m"%[source.display_name,distance_m(b,source)]
	if links(b).size()>=MAX_LINKS: return "All six collars are in use"
	var elsewhere:=linked_elsewhere(world,source.id)
	if elsewhere>=0: return "%s already feeds %s"%[source.display_name,"this module" if elsewhere==b.id else "another Recovery module"]
	if slot.is_empty() or not slot in SLOTS or slot in enabled_slots(b): return "No free collar"
	return path_error(world,b,source,slot,path)

## Connect a source through its nearest free collar along an automatic buried route. Returns {ok, message}.
static func connect_source(world,b,source_id:int) -> Dictionary:
	var source=world.get_building(source_id)
	var slot:=free_slot(world,b,source) if is_recovery(b) and source!=null else ""
	var path:=route(world,b,source,slot) if not slot.is_empty() else []
	var error:=link_error(world,b,source,slot,path)
	if not error.is_empty(): return {"ok":false,"message":error}
	var stored:=[]
	for tile in path: stored.append([tile.x,tile.y])
	var list:=links(b).duplicate(true)
	list.append({"slot":slot,"source":source.id,"path":stored})
	b.stats.heat_links=list
	return {"ok":true,"message":"%s connected through collar %s · %d buried tiles"%[source.display_name,slot,path.size()]}

static func disconnect_source(world,b,source_id:int) -> Dictionary:
	var list:=links(b).filter(func(link): return int(link.source)!=source_id)
	if list.size()==links(b).size(): return {"ok":false,"message":"That source is not connected here"}
	b.stats.heat_links=list
	return {"ok":true,"message":"Buried run removed"}

static func source_alive(world,link) -> bool:
	var source=world.get_building(int(link.source))
	return source!=null and is_source(source)

static func gameplay(b) -> Dictionary:
	var value:Variant=Routes.row(b.kind).get("gameplay",{})
	return value if value is Dictionary else {}

static func relay_per_8h(b) -> float:
	return float(gameplay(b).get("heat_relay_per_8h",DEFAULT_RELAY_PER_8H))

static func buffer_size(b) -> float:
	return float(gameplay(b).get("heat_buffer",DEFAULT_BUFFER))

static func heat_held(b) -> float:
	return Inventory.quantity(b.inventory_buffers,"heat")

## Heat a source's own docked consumer will want next: a source serves its own heat port first.
static func own_reserve(world,industry,source) -> float:
	var reserve:=0.0
	var matches:Dictionary=Modules.port_matches(world,source)
	for port in Modules.ports(source):
		if str(port.transport)!="heat" or str(port.kind)!="out" or not matches.has(port.id): continue
		var consumer=world.get_building(int(matches[port.id].building))
		if consumer==null or is_recovery(consumer): continue
		for entry in Definitions.recipe_for(consumer.kind,consumer.current_recipe).consumes:
			if str(entry.good)=="heat": reserve+=float(entry.qty)
	return reserve

static func consumer_docked(world,industry,b) -> bool:
	var matches:Dictionary=Modules.port_matches(world,b)
	for port in Modules.ports(b):
		if str(port.transport)=="heat" and str(port.kind)=="out" and matches.has(port.id): return true
	return false

## Move up to `amount` heat from a source into the module, losing 10 % on the way. Returns what arrived.
static func draw(world,source,b,amount:float) -> float:
	var arrived:=0.0
	for token in source.inventory_buffers.keys():
		if amount<=0: break
		if Inventory.good(token)!="heat": continue
		var take:=minf(amount,DataSchema.number(source.inventory_buffers[token]))
		if take<=0: continue
		Inventory.take(source.inventory_buffers,{token:take})
		Inventory.add(b.inventory_buffers,"heat",take*(1.0-LOSS),Inventory.grade(token))
		world.GoodsAccounting.record(world,"heat",0,take*LOSS,Inventory.grade(token))
		arrived+=take*(1.0-LOSS); amount-=take
	return arrived

## Called by industrial_modules.tick after sources produce and before consumers draw.
static func tick(world,industry) -> void:
	for b in world.buildings:
		if not is_recovery(b) or b.under_construction: continue
		# A demolished source takes its buried run with it.
		b.stats.heat_links=links(b).filter(func(link): return source_alive(world,link))
		var relayed:=0.0
		var active_sources:=0
		if world.usable_building(b) and b.mode=="production":
			# What may arrive this simulation minute: the rung's relay rate, and the room left in its buffer.
			var allowance:=relay_per_8h(b)*Definitions.TICK/28800.0
			for link in links(b):
				var source=world.get_building(int(link.source))
				if source==null or not world.usable_building(source) or source.mode!="production": continue
				active_sources+=1
				var room:=minf(buffer_size(b)-heat_held(b),allowance-relayed)
				if room<=0: continue
				var spare:=Inventory.quantity(source.inventory_buffers,"heat")-own_reserve(world,industry,source)
				if spare>0: relayed+=draw(world,source,b,minf(spare,room/(1.0-LOSS)))
		var held:=heat_held(b)
		var docked:=consumer_docked(world,industry,b)
		b.stats.heat_relayed=relayed; b.stats.heat_sources=links(b).size()
		if held>0 and docked: b.stats.phase_state="active"
		elif held>0: b.stats.phase_state="blocked"
		else: b.stats.phase_state="idle"
		# The fan (G2) draws while relaying and, slowly, while venting through the bleeder; the blocked state holds
		# every keyed group, so only a looping group sees the half step.
		var step:float={"active":PHASE_STEP,"blocked":PHASE_STEP*.5}.get(b.stats.phase_state,0.0)
		if step>0: b.stats.power_phase=fmod(DataSchema.number(b.stats.get("power_phase"))+step,TAU*1000.0)
		if not world.usable_building(b): b.status="Unavailable"
		elif b.mode!="production": b.status="Disabled · buried runs kept"
		elif links(b).is_empty(): b.status="Connect up to six heat sources within 12 m"
		elif held>0 and docked: b.status="Relaying heat · %d / %d sources · %.1f held"%[active_sources,links(b).size(),held]
		elif held>0: b.status="Heat gathered, nothing docked on an outlet · venting through the bleeder"
		else: b.status="Waiting for spare heat · %d source%s connected"%[links(b).size(),"" if links(b).size()==1 else "s"]

## Inspector section: the links, and the sources in range that could be connected.
static func controls(ui,b) -> void:
	var world=ui.state
	ui._paragraph(ui.inspector,"Gathers the heat nearby sources made and their own docked consumer did not take, and hands 90 %% of it to modules docked on its west, south and east heat outlets: up to %.0f heat per 8 hours into a %.0f-unit buffer. Up to six sources within 12 m, each through one buried run to a collar on the north edge. This building doesn't need workers."%[relay_per_8h(b),buffer_size(b)])
	ui._label(ui.inspector,"BURIED RUNS  %d / %d"%[links(b).size(),MAX_LINKS],13,ui.GOLD)
	for link in links(b):
		var source=world.get_building(int(link.source))
		if source==null: continue
		ui._button(ui.inspector,"Collar %s · %s · %d tiles · disconnect"%[link.slot,source.display_name,DataSchema.array(link.path).size()],func():
			var result:Dictionary=ui._command("heat_link",{"building":b.id,"source":source.id,"connect":false})
			ui.message(result.message); ui._show_building.call_deferred(world.get_building(b.id)))
	if links(b).size()>=MAX_LINKS or b.under_construction: return
	var options:=candidates(world,b)
	if options.is_empty(): ui._paragraph(ui.inspector,"No unconnected heat source within 12 m.")
	for source in options:
		ui._button(ui.inspector,"Connect %s · %.0f m"%[source.display_name,distance_m(b,source)],func():
			var result:Dictionary=ui._command("heat_link",{"building":b.id,"source":source.id,"connect":true})
			ui.message(result.message); ui._show_building.call_deferred(world.get_building(b.id)))
