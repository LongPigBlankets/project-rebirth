extends RefCounted
## Continuous per-tick accounting. All rates are game balance values per operating hour.
const Inventory=preload("res://scripts/graded_inventory.gd")
const Thermal=preload("res://scripts/thermal_pipes.gd")
const DIRTY=["fuel_gas","fuel_gas@2","coal_gas","coal_gas@2","diesel@2","naphtha@2","light_oil"]
const DIRTY_SHARE=.20
const CAPTURE=.60
const TREATED=.90
# Fractions of the treated component. The remaining 90% leaves as CO2.
const TRACES={"sulfur":.04,"carbon":.03,"nitrogen":.02,"mineral_salts":.01}
const FILTER="filter_media@2"
const CAPACITY=1000.
const HOUR=Definitions.TICK/3600.
const DRAW_KW=15.
const DRAW_MWH=DRAW_KW*HOUR/1000.

static func exhaust(blend:Dictionary,filtered:bool) -> Dictionary:
	var raw:=0.
	var toxic:=0.
	for token in blend:
		if token=="hydrogen": continue
		raw+=blend[token]
		if token in DIRTY: toxic+=blend[token]*DIRTY_SHARE
	return process(raw,toxic,filtered)

static func process(raw:float,toxic:float,filtered:bool) -> Dictionary:
	var capture:=raw*CAPTURE if filtered and toxic==0 else 0.
	var converted:=toxic*TREATED if filtered else 0.
	var vent:=raw-toxic-capture+converted
	var recovered:={}
	if capture>0: recovered.carbon_dioxide=capture
	if converted>0:
		for good in TRACES:
			recovered[good]=converted*TRACES[good]
			vent-=recovered[good]
	return {"raw":raw,"carbon_dioxide":vent,"polluted_exhaust":toxic-converted,"recovered":recovered}

static func media_available(world,unit,amount:float) -> bool:
	return unit.stats.get("scrubber_left",CAPACITY)+1e-7>=amount or world.stock.get(FILTER,0)>=1

static func filter_flow(world,unit,raw:float,toxic:float) -> Dictionary:
	var needed:=raw*HOUR
	if not media_available(world,unit,needed):
		unit.status="Bypassing exhaust · needs Filter Media G2"
		return process(raw,toxic,false)
	var left:float=unit.stats.get("scrubber_left",CAPACITY)
	if left+1e-7<needed:
		world.Production.spend(world,unit,{FILTER:1})
		left+=CAPACITY
	unit.stats.scrubber_left=maxf(0,left-needed)
	unit.note_recipe_work()
	unit.stats.power_running=true
	var flow:=process(raw,toxic,true)
	for good in flow.recovered:
		world._deliver_product(unit,{"good":good,"grade":1},flow.recovered[good]*HOUR)
	unit.status=("Capturing 60%% · %.2f CO₂/h"%flow.recovered.carbon_dioxide if flow.recovered.has("carbon_dioxide") else "Treating 90% · recovering sulphur, carbon, nitrogen and mineral salts")
	unit.status+=" · filter %.1f / 1000"%unit.stats.scrubber_left
	return flow

static func vent(world,core,flow:Dictionary) -> void:
	core.stats.exhaust_rate=flow
	if flow.raw<=0: return
	var pos:Vector2i=core.pollution_cell()
	var cell:Dictionary=world.get_cell(pos)
	for good in ["carbon_dioxide","polluted_exhaust"]:
		if flow[good]>0:
			cell.pollution_fields[good]=cell.pollution_fields.get(good,0.)+flow[good]*HOUR
	world.cells[pos]=cell

# A freestanding scrubber can take a direct duct or process the existing
# industrial Polluted Exhaust flow. A duct reserves the inlet exclusively.
static func duct(world,b,port:String):
	if world.industry.dirty: world.industry.rebuild(world)
	return world.get_building(int(world.industry.links.get(b.id,{}).get(port,-1)))

static func request_power(world,b) -> bool:
	if not world.usable_building(b) or b.mode!="production": return false
	var qty:=minf(100.*HOUR,world.production_state.get("polluted_exhaust",0.))
	return qty>0 and media_available(world,b,qty) and duct(world,b,"exhaust_in")==null

static func standalone(world,b) -> void:
	var source=duct(world,b,"exhaust_in")
	if source!=null and source.kind in Definitions.GAS_POWER_PLANTS:
		# The plant pays the direct load and processes this connection exactly once.
		return
	b.stats.draw_kw=0.
	b.stats.power_running=false
	b.operation_working=false
	b.stats.erase("exhaust_rate")
	if not world.usable_building(b) or b.mode!="production":
		b.status="Unavailable"
		return
	var qty:=minf(100.*HOUR,world.production_state.get("polluted_exhaust",0.))
	if qty<=0:
		b.status="Waiting for Polluted Exhaust"
		return
	if not media_available(world,b,qty):
		b.status="Needs Filter Media G2"
		return
	if world.production_state.get("electricity",0.)+1e-9<DRAW_MWH:
		b.status="Needs 15 kW"
		return
	world.Production.spend(world,b,{"electricity":DRAW_MWH,"polluted_exhaust":qty})
	b.stats.draw_kw=DRAW_KW
	vent(world,b,filter_flow(world,b,qty/HOUR,qty/HOUR))

static func reset_link(world,core) -> void:
	var b=duct(world,core,"exhaust_out")
	if b==null or b.kind!=Definitions.SCRUBBER: return
	b.stats.draw_kw=0.
	b.stats.power_running=false
	b.operation_working=false
	b.status="Waiting for plant exhaust" if world.usable_building(b) else "Unavailable"

static func exhaust_tick(world,core,blend:Dictionary,unit,kw:float) -> float:
	var flow:=exhaust(blend,false)
	var draw:=0.
	var remote=duct(world,core,"exhaust_out")
	if remote!=null and remote.kind==Definitions.SCRUBBER and world.usable_building(remote) and remote.mode=="production":
		if unit!=null: remote.status="Bypassed · plant has its own treatment block"
		elif kw<DRAW_KW: remote.status="Needs 15 kW"
		else: unit=remote
	if unit!=null:
		if flow.raw<=0:
			unit.status="Hydrogen · bypassing treatment"
		else:
			flow=filter_flow(world,unit,flow.raw,flow.polluted_exhaust)
			if unit.kind==Definitions.SCRUBBER and not flow.recovered.is_empty():
				# Supplied behind the meter. Only the remaining output reaches the grid.
				draw=DRAW_KW
				unit.stats.draw_kw=draw
	vent(world,core,flow)
	return draw

static func recover(world,unit,budget:float,grade:int) -> float:
	var mode:String=unit.stats.get("recovery_mode","steam")
	var rate:float=(4. if mode=="steam" else 16.)*grade*HOUR
	var room:=maxf(0.,8.-Inventory.quantity(unit.inventory_buffers,mode))
	var available:float=unit.inventory_buffers.get("water",0.)+world.stock.get("water",0.)
	var qty:=minf(rate*minf(budget,clampf(unit.condition,0.,1.)),minf(room,available))
	if qty<=.000001:
		unit.status="Exhaust bypass · "+("no spare exhaust" if budget<=.000001 else ("outlet full" if room<.000001 else "needs water"))
		return 0.
	world.Production.spend(world,unit,{"water":qty})
	Thermal.add(unit,mode,qty,Thermal.STEP if mode=="steam" else 0)
	world.record_product(mode,qty)
	unit.note_recipe_work()
	unit.stats.power_running=true
	unit.status="Recovering %.2f/h · "%(qty/HOUR)+("Steam + Low Heat" if mode=="steam" else "Hot water")
	return qty/rate

static func bottoming_cycle(world,unit,sources:Array,grade:int) -> float:
	var rate:=4.*grade*HOUR
	var remaining:=rate
	# Consume piped steam first. Only draw local steam actually present in
	# the recovery buffers. Their surplus remains available at the pipe port.
	for source in [unit]+sources:
		if remaining<.000001: break
		for token in source.inventory_buffers.keys():
			if Inventory.good(token)!="steam": continue
			var used:=minf(remaining,source.inventory_buffers[token])
			if used<=0: continue
			world.Production.spend(world,source,{token:used})
			remaining-=used
	var qty:=rate-remaining
	if qty<.000001:
		unit.status="Needs steam · fit Heat Recovery or connect a steam pipe"
		return 0.
	# Uncollected condensate is lost through the cooling bank. No duplicate
	# water stock is produced on top of the hot water in the outlet buffer.
	var stored:=minf(qty,maxf(0,8.-unit.inventory_buffers.get("hot_water",0.)))
	if stored>0:
		Thermal.add(unit,"hot_water",stored,0)
		world.record_product("hot_water",stored)
	var kw:=1250.*grade*(qty/rate)*clampf(unit.condition,0.,1.)
	unit.stats.electrical_kw=kw
	unit.stats.power_running=true
	unit.note_recipe_work()
	unit.status="Steam %.2f/h · %.0f kW through the plant"%[qty/HOUR,kw]
	if stored+.000001<qty: unit.status+=" · discarding surplus condensate"
	return kw

static func dispatch(world,core,blend:Dictionary,fitted:Dictionary,order:Dictionary,fuel_qty:float,kw:float) -> float:
	var grade:=int(Definitions.BUILDING_TYPES[core.kind].grade)
	var recovery:=[]
	var steam:=[]
	var treatment=null
	for bay in order:
		if not fitted.has(bay): continue
		var b=fitted[bay]
		if not world.usable_building(b) or b.mode!="production": continue
		match b.kind:
			Definitions.HEAT_RECOVERY: recovery.append(b)
			Definitions.STEAM_BLOCK: steam.append(b)
			Definitions.EXHAUST_TREATMENT: treatment=b
	var draw:=exhaust_tick(world,core,blend,treatment,kw)
	# Heat is available even with hydrogen combustion. Scrubbing is independent.
	var budget:=0.
	for amount in blend.values(): budget+=float(amount)/fuel_qty
	for unit in recovery:
		budget=maxf(0,budget-recover(world,unit,budget,grade))
	var extra:=0.
	for unit in steam: extra+=bottoming_cycle(world,unit,recovery,grade)
	return extra-draw
