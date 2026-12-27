extends RefCounted
## Coolant for the Cooling Stations. A Pump fills a Liquid Storage or a Coolant Tank through Water Pipe. A Coolant
## Tank tops itself up from its storage and lets out so much an hour, by grade. A station draws what it needs from its
## tank and passes the rest on to the next station beside it, so one tank can serve several. All of them connect by touching or through Water Pipe. Any grade of tank serves any
## station (owner, 2026-12-24). It is Water throughout; the nitrogen and helium tanks only let it out faster.
const Inventory=preload("res://scripts/graded_inventory.gd")
const TANKS:=["coolant_tank_g1","coolant_tank_g2","coolant_tank_g3","coolant_tank_g4"]
const STORES:=["liquid_storage_g1","liquid_storage_g2","liquid_storage_g3","liquid_storage_g4"]
const STATIONS:=["cooling","cooling_g2"]
## Units an hour, by grade (owner, 2026-12-24). Cooling Stations exist at grades 1 and 2 so far.
const GIVES:=[5.,10.,20.,40.]
const NEEDS:=[5.,5.,10.,20.]
const HOUR:=3600.
const NONE:=1e-6

static func grade(kind:String) -> int: return int(Definitions.BUILDING_TYPES[kind].get("grade",1))
static func vessel(kind:String) -> bool: return kind in TANKS or kind in STORES
## The rebuilt grade 1 vessels show their water level; the others are still tank_builder.py's.
static func view(kind:String):
	if kind=="coolant_tank_g1": return load("res://scripts/coolant_tank_view.gd")
	return load("res://scripts/liquid_store_view.gd") if kind=="liquid_storage_g1" else null
static func gives(kind:String) -> float: return GIVES[grade(kind)-1]
static func needs(kind:String) -> float: return NEEDS[grade(kind)-1]
static func capacity(kind:String) -> float: return float(Definitions.BUILDING_TYPES[kind].storage_capacity)
## What the water inlet of a garden, an industrial farm or a Heat Source's barrel holds. 0 for everything else.
static func basin(kind:String) -> float:
	if kind not in Definitions.IRRIGATED_SITES and kind!="heat_source": return 0.
	for port in Definitions.BUILDING_TYPES[kind].ports:
		if float(port.get("storage_capacity",0.))>0.: return float(port.storage_capacity)
	return 0.
static func stored(b) -> float: return DataSchema.number(b.inventory_buffers.get("water"))

## Takes in what fits and returns that amount.
static func fill(b,amount:float) -> float:
	var taken:=clampf(amount,0.,maxf(0.,capacity(b.kind)-stored(b)))
	if taken>0.: b.inventory_buffers.water=stored(b)+taken
	return taken

## Once a minute: tanks refill from their storage, and each may let out another minute's coolant.
static func tick(world,network) -> void:
	for b in world.buildings:
		if b.kind in STATIONS:
			var feeds=source(world,b)
			b.stats.coolant_tank=-1 if feeds==null else feeds.id
		if b.kind not in TANKS: continue
		b.stats.coolant_left=gives(b.kind)*Definitions.TICK/HOUR if world.usable_building(b) else 0.
		if not world.usable_building(b): continue
		var store=network.piped(world,b,"liquid_in")
		if store!=null and store.kind in STORES: _run(world,network,b,"liquid_in",store,b)
	# A store also waters whatever its outlet is piped to: a garden, or the barrel of a Heat Source.
	for store in world.buildings:
		if store.kind not in STORES or not world.usable_building(store): continue
		var site=network.piped(world,store,"liquid_out")
		if site!=null and basin(site.kind)>0.: _run(world,network,store,"liquid_out",store,site)
## One minute's flow through the pipe on this port, from a store to a tank or a garden.
static func _run(world,network,at,port:String,store,to) -> void:
	var Lines:=preload("res://scripts/goods_lines.gd")
	var through:Array=Lines.pipes(world,network,at,port)
	var amount:=minf(stored(store),Lines.flow(store,to,through))
	if vessel(to.kind): amount=fill(to,amount)
	else:
		amount=clampf(basin(to.kind)-stored(to),0.,amount)
		to.inventory_buffers.water=stored(to)+amount
	if amount<=0.: return
	store.inventory_buffers.water=stored(store)-amount
	Lines.wet(world,network,through,"water")

## The tank that feeds this station, through any stations between them. The view and the inspector hold a copy of the world
## without its pipe links, so they read what the last tick noted.
static func source(world,b):
	if not "industry" in world: return world.get_building(int(b.stats.get("coolant_tank",-1)))
	var seen:Dictionary={}
	var at=b
	while at!=null and at.kind in STATIONS and not seen.has(at.id) and world.usable_building(at):
		seen[at.id]=true
		at=world.industry.piped(world,at,"coolant_in")
	return at if at!=null and at.kind in TANKS and world.usable_building(at) else null

## Why this station cannot cool now, or "".
static func issue(world,b) -> String:
	var tank=source(world,b)
	if tank==null: return "Connect a Coolant Tank to the coolant inlet"
	if stored(tank)<=NONE: return "Coolant Tank is empty · connect Liquid Storage, or a Pump through Water Pipe"
	return ""

## One minute of cooling. Returns how much of its need the station got, 0 to 1; it works that much slower.
static func draw(world,b) -> float:
	var tank=source(world,b)
	if tank==null: b.stats.coolant=0.; return 0.
	var need:=needs(b.kind)*Definitions.TICK/HOUR
	var left:=DataSchema.number(tank.stats.get("coolant_left",gives(tank.kind)*Definitions.TICK/HOUR))
	var taken:=minf(need,minf(left,stored(tank)))
	if taken<=NONE: b.stats.coolant=0.; return 0.
	tank.stats.coolant_left=left-taken
	tank.inventory_buffers.water=stored(tank)-taken
	world.GoodsAccounting.record(world,"water",0,taken)
	b.stats.coolant=1. if need-taken<=NONE else taken/need
	return b.stats.coolant

## The stations one tank feeds.
static func served(world,tank) -> Array:
	return world.buildings.filter(func(b): return b.kind in STATIONS and source(world,b)==tank)

static func report(world,b) -> String:
	if not world.usable_building(b): return "Unavailable"
	var held:="%.0f / %.0f Water"%[stored(b),capacity(b.kind)]
	if b.kind in STORES: return held
	if stored(b)<=NONE: return "Empty · connect Liquid Storage, or a Pump through Water Pipe"
	return held+" · gives up to %.0f an hour"%gives(b.kind)

## What the building's description does not say: who feeds whom right now.
static func hint(world,b) -> String:
	if b.kind in STORES: return ""
	if b.kind in TANKS:
		var used:=0.
		for station in served(world,b): used+=needs(station.kind)
		return "Feeds no Cooling Station yet." if used==0. else "The Cooling Stations it feeds need %.0f coolant an hour; it gives up to %.0f."%[used,gives(b.kind)]
	var tank=source(world,b)
	if tank==null: return "Any grade of Coolant Tank will do."
	var share:=DataSchema.number(b.stats.get("coolant",1.))
	return "%s holds %.0f / %.0f."%[tank.display_name,stored(tank),capacity(tank.kind)]+(" This station is short of coolant and works at %.0f%% speed."%(share*100.) if share>0. and share<1. else "")
