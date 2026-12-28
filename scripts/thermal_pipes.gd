extends RefCounted
## A parcel's remaining range follows the fluid, even if a line is extended.
## Positive range is metres of steam left, 0 down to (but excluding) -HOT is hot water.
const Inventory=preload("res://scripts/graded_inventory.gd")
const BOILERS=["boiler","boiler_g2"]
const SOURCES=["boiler","boiler_g2","heat_source","heat_recovery","steam_turbine_block"]
const STEP:=1000
const HOT:=5000
const LABELS=["","Low","Medium","High","Superhigh"]

static func state_at(heat:int,distance:int) -> Dictionary:
	return advance_range(clampi(heat,0,4)*STEP,distance)

static func advance_range(previous:int,distance:int) -> Dictionary:
	var remaining:=maxi(-HOT,previous-maxi(0,distance))
	var grade:=ceili(maxi(remaining,0)/float(STEP))
	var fluid:="steam" if grade>0 else ("water" if remaining<=-HOT else "hot_water")
	return {"fluid":fluid,"heat":grade,"range":remaining}

static func describe(remaining:int) -> String:
	if remaining<=-HOT: return "Water"
	if remaining<=0: return "Hot water · %d m to water"%(HOT+remaining)
	var heat:=ceili(remaining/float(STEP))
	return "Steam + G%d %s Heat · %d m to %s"%[heat,LABELS[heat],remaining-(heat-1)*STEP,"G%d"%(heat-1) if heat>1 else "hot water"]

static func volume(b) -> float:
	var total:=0.
	for token in b.inventory_buffers:
		if Inventory.good(token) in ["steam","hot_water","water"]:
			total+=DataSchema.number(b.inventory_buffers[token])
	return total

# Inventory remains the single quantity ledger. Parcels describe its heat
# distribution without creating a second, independently spendable Heat good.
static func batches(b,token:String) -> Array:
	var qty:=DataSchema.number(b.inventory_buffers.get(token))
	var result:Array=[]
	for batch in b.stats.get("thermal",{}).get(token,[]):
		var amount:=minf(qty,batch.qty)
		if amount>0: result.append({"qty":amount,"range":int(batch.range)})
		qty-=amount
	if qty>0:
		# Traditional boiler batches use low heat. Hot water starts at zero.
		var remaining:=STEP if Inventory.good(token)=="steam" else (0 if token=="hot_water" else -HOT)
		result.append({"qty":qty,"range":remaining})
	return result

static func add(b,token:String,amount:float,remaining:int) -> void:
	if amount<=0: return
	var lots:=batches(b,token)
	if not lots.is_empty() and lots.back().range==remaining:
		lots.back().qty+=amount
	else:
		lots.append({"qty":amount,"range":remaining})
	if not b.stats.has("thermal"): b.stats.thermal={}
	b.stats.thermal[token]=lots
	Inventory.add(b.inventory_buffers,Inventory.good(token),amount,Inventory.grade(token))

static func take(b,token:String,amount:float) -> void:
	var lots:=batches(b,token)
	var need:=amount
	while need>.000001 and not lots.is_empty():
		var used:=minf(need,lots[0].qty)
		need-=used
		lots[0].qty-=used
		if lots[0].qty<.000001: lots.pop_front()
	if b.stats.has("thermal"): b.stats.thermal[token]=lots
	Inventory.take(b.inventory_buffers,{token:amount})

static func heat_used(items:Dictionary) -> int:
	for token in items:
		if Inventory.good(token)=="heat": return Inventory.grade(token)
	return 1

static func steam_demand(b) -> Dictionary:
	return inlet_demand(b,"steam")

static func inlet_demand(b,fluid:String) -> Dictionary:
	if fluid=="steam" and b.kind==Definitions.STEAM_BLOCK: return {"good":"steam","min_grade":1}
	for id in [b.current_recipe,b.stats.get("second_recipe","")]:
		for item in Definitions.RECIPES.get(id,{}).get("consumes",[]):
			if item.good==fluid: return item
	if fluid=="steam":
		# Steam also brings plain heat to a machine that asks for heat alone.
		for item in Definitions.RECIPES.get(b.current_recipe,{}).get("consumes",[]):
			if item.good=="heat" and b.kind not in SOURCES: return {"good":"steam","min_grade":1,"heat":int(item.get("min_grade",1))}
	return {}
## Steam at hand by the grade of heat it still carries.
static func hot_steam(b) -> Dictionary:
	var out:={}
	for token in b.inventory_buffers:
		if Inventory.good(token)!="steam": continue
		for batch in batches(b,token):
			var grade:=ceili(batch.range/float(STEP))
			if grade>0: out[grade]=float(out.get(grade,0.))+float(batch.qty)
	return out
static func take_hot(world,b,grade:int,amount:float) -> void:
	for token in b.inventory_buffers.keys():
		if Inventory.good(token)!="steam": continue
		var lots:=batches(b,token); var used:=0.
		for lot in lots:
			if ceili(lot.range/float(STEP))!=grade: continue
			var share:=minf(amount-used,float(lot.qty))
			lot.qty-=share; used+=share
		if used<=0.: continue
		if not b.stats.has("thermal"): b.stats.thermal={}
		b.stats.thermal[token]=lots.filter(func(lot): return lot.qty>.000001)
		Inventory.take(b.inventory_buffers,{token:used})
		world.GoodsAccounting.record(world,"steam",0,used,Inventory.grade(token))
		amount-=used
		if amount<=.000001: return

static func accepts(item:Dictionary,grade:int) -> bool:
	return not item.is_empty() and grade>=item.get("min_grade",1) and (item.get("max_grade",0)==0 or grade<=item.max_grade)

# Place the far end against a process building without a dedicated steam
# connector. Engines and turbines must still align their authored inlet.
static func receiver(world,pipe,away:String):
	var tile:Vector2i=world.Industry.outlet(pipe,away)
	for b in world.buildings:
		if not Rect2i(b.tile,b.footprint()).has_point(tile): continue
		if not world.usable_building(b) or b.mode!="production" or steam_demand(b).is_empty(): return null
		for port in world.Industry.ports(b):
			if port.transport=="steam" and port.kind=="in": return null
		return b
	return null

static func move(world,source,dest,token:String,amount:float,remaining:int,metres:int) -> void:
	var state:=advance_range(remaining,metres)
	var target:String=token if state.fluid=="steam" else state.fluid
	take(source,token,amount)
	add(dest,target,amount,state.range)
	if token!=target:
		world.GoodsAccounting.record(world,Inventory.good(token),0,amount,Inventory.grade(token))
		world.GoodsAccounting.record(world,target,amount,0)

static func send(world,source,line:Array,start:int,steam:bool,sink,last_open:int) -> int:
	var fluid:="steam" if steam else "hot_water"
	var demand:=inlet_demand(sink,fluid) if sink!=null else {}
	for token in source.inventory_buffers.keys():
		if start==0:
			if Inventory.good(token)!=("steam" if steam else "hot_water"): continue
		elif Inventory.good(token) not in ["steam","hot_water","water"]: continue
		for parcel in batches(source,token):
			var qty:float=parcel.qty
			var distance:=(line.size()-start)*int(Definitions.TILE_SIZE)
			if sink!=null and advance_range(parcel.range,distance).fluid==fluid and (fluid!="steam" or parcel.range>distance+(int(demand.get("heat",1))-1)*STEP) and accepts(demand,Inventory.grade(token)):
				var room:=maxf(0,8.-Inventory.quantity(sink.inventory_buffers,fluid))
				var sent:=minf(room,qty)
				if sent>0:
					move(world,source,sink,token,sent,parcel.range,distance)
					qty-=sent
			for j in range(last_open,start-1,-1):
				if qty<=.000001: break
				var pipe=line[j]
				var capacity:float=Definitions.BUILDING_TYPES[pipe.kind].ports[0].storage_capacity
				var free:=maxf(0,capacity-volume(pipe))
				var sent:=minf(qty,free)
				if sent<=0: continue
				move(world,source,pipe,token,sent,parcel.range,(j+1-start)*int(Definitions.TILE_SIZE))
				qty-=sent
				if sent>=free: last_open=j-1
			# Earlier parcels of this pressure grade must clear first.
			if qty>.000001: break
	return last_open

static func outlet_range(world,boiler,steam:bool) -> int:
	if not steam: return 0
	for token in boiler.inventory_buffers:
		if Inventory.good(token)=="steam":
			var lots:=batches(boiler,token)
			if not lots.is_empty(): return lots[0].range
	var recipe:Dictionary=Definitions.RECIPES.get(boiler.current_recipe,{})
	for entry in recipe.get("produces",[]): # A Heat Source on Diesel: its steam is as hot as its fire.
		if entry.good=="heat": return int(entry.grade)*STEP
	for entry in recipe.get("consumes",[]):
		if entry.good!="heat" or recipe.product_family!="steam": continue
		if boiler.stats.has("steam_heat"): return int(boiler.stats.steam_heat)*STEP
		var supply:=Inventory.plan(load("res://scripts/furnace_heat.gd").pool(world,boiler),[entry])
		if supply.ok: return heat_used(supply.items)*STEP
	return STEP

static func preview(world,pipe,matches:Dictionary) -> String:
	for match_data in matches.values():
		var upstream=world.get_building(match_data.building)
		if upstream==null: continue
		var metres:=int(Definitions.TILE_SIZE)
		var remaining:int
		if upstream.kind in SOURCES:
			remaining=outlet_range(world,upstream,pipe.kind in Definitions.STEAM_PIPES)
		elif upstream.kind in Definitions.THERMAL_PIPES and upstream.stats.has("pipe_metres"):
			metres+=int(upstream.stats.pipe_metres)
			remaining=int(upstream.stats.pipe_range)
		else: continue
		return "%d m · %s"%[metres,describe(advance_range(remaining,int(Definitions.TILE_SIZE)).range)]
	return ""

static func route(world,network,boiler,steam:bool) -> void:
	if not world.usable_building(boiler) or boiler.mode!="production": return
	var family:=Definitions.STEAM_PIPES if steam else Definitions.HOT_WATER_PIPES
	var previous=boiler
	var port:="steam_out" if steam else "hot_water_out"
	var next=network.connected(world,boiler,port)
	if next==null: return
	var line:=[]
	var seen:={}
	while next!=null and next.kind in family:
		if seen.has(next.id): return
		seen[next.id]=true
		line.append(next)
		port="b" if network.links[next.id].get("a")==previous.id else "a"
		previous=next
		next=network.connected(world,next,port)
	# A pipe cannot connect two outlets and shuttle the same batch back and forth.
	if next!=null and next.kind in SOURCES and not (steam and next.kind==Definitions.STEAM_BLOCK): return
	var sink=null
	if steam:
		if next!=null and network.direct.get(previous.id,{}).get(port,"") in ["steam_in","main_steam_in"]:
			sink=next
		elif next==null and not line.is_empty() and not network.links[previous.id].has(port):
			sink=receiver(world,previous,port)
	elif next!=null and network.direct.get(previous.id,{}).get(port,"")=="hot_water_in":
		if world.usable_building(next) and next.mode=="production": sink=next
	# Empty downstream buffers first. A parcel in pipe i has already crossed
	# that tile. Charge only additional distance when it moves again.
	var initial:=outlet_range(world,boiler,steam)
	var last_open:=-1
	for j in range(line.size()-1,-1,-1):
		var segment=line[j]
		segment.stats.pipe_metres=(j+1)*int(Definitions.TILE_SIZE)
		segment.stats.pipe_range=advance_range(initial,segment.stats.pipe_metres).range
		if (sink!=null or last_open>=0) and volume(segment)>0:
			last_open=send(world,segment,line,j+1,steam,sink,last_open)
		if last_open<0 and volume(segment)<Definitions.BUILDING_TYPES[segment.kind].ports[0].storage_capacity:
			last_open=j
	if sink!=null or last_open>=0: send(world,boiler,line,0,steam,sink,last_open)

static func summary(b) -> String:
	var labels:=PackedStringArray()
	for token in b.inventory_buffers:
		if Inventory.good(token) not in ["steam","hot_water","water"]: continue
		for parcel in batches(b,token):
			labels.append("%s × %s"%[str(parcel.qty),describe(parcel.range)])
	return " · ".join(labels)


# Use only heat carried by the steam units this job will actually spend.
static func carried_heat(b,entries:Array) -> float:
	var steam:Dictionary={}
	var heat:Dictionary={}
	for entry in entries:
		if entry.good=="steam": steam=entry
		if entry.good=="heat": heat=entry
	if steam.is_empty() or heat.is_empty(): return 0.
	var choice:=Inventory.plan(b.inventory_buffers,[steam])
	if not choice.ok: return 0.
	var credit:=0.
	for token in choice.items:
		var needed:float=choice.items[token]
		for batch in batches(b,token):
			var used:=minf(needed,batch.qty)
			if accepts(heat,ceili(batch.range/float(STEP))): credit+=used
			needed-=used
			if needed<=0: break
	return minf(heat.qty,credit)

static func adjust_inputs(b,entries:Array) -> Array:
	var adjusted:=entries.duplicate()
	var credit:=carried_heat(b,entries)
	for i in adjusted.size():
		if adjusted[i].good!="heat": continue
		var entry:Dictionary=adjusted[i].duplicate()
		if b.kind in BOILERS and b.stats.has("steam_heat"):
			entry.min_grade=int(b.stats.steam_heat)
			entry.max_grade=entry.min_grade
		entry.qty-=credit
		if entry.qty<=0:
			adjusted.remove_at(i)
		else:
			adjusted[i]=entry
		break
	return adjusted
