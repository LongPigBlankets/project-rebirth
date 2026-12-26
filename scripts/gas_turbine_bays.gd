extends RefCounted
## Names are local to the plant before rotating the whole site.
const Byproducts=preload("res://scripts/power_byproducts.gd")
const LABELS={Definitions.TURBINE_BLOCK:"Turbine",Definitions.CONDITIONER:"Conditioning",
	Definitions.HEAT_RECOVERY:"Heat recovery",Definitions.STEAM_BLOCK:"Steam turbine",Definitions.EXHAUST_TREATMENT:"Exhaust treatment"}
const BAYS := {"ES":"Front right","WS":"Front left","EN":"Rear right","WN":"Rear left"}
const Inventory=preload("res://scripts/graded_inventory.gd")
const Industry=preload("res://scripts/industrial_modules.gd")

static func layout(core,bay:String) -> Dictionary:
	var west:=bay.begins_with("W")
	var start:=Vector2i(-20 if west else 20,0 if bay.ends_with("N") else 30)
	var a:=Industry.rotate(start,core.quarter_turns,Vector2i(20,60))
	var b:=Industry.rotate(start+Vector2i(19,29),core.quarter_turns,Vector2i(20,60))
	return {"tile":core.tile+a.min(b),"rotation":posmod(core.quarter_turns+(2 if west else 0),4)}

static func mount(world,tile:Vector2i,rotation:int) -> Dictionary:
	for core in world.buildings:
		if core.kind not in Definitions.GAS_POWER_PLANTS or core.under_construction or core.stats.has("derelict"): continue
		for bay in BAYS:
			var site:=layout(core,bay)
			if tile==site.tile and rotation==site.rotation:
				return {"power_core":core.id,"bay":bay}
	return {}

static func blocks(world,core) -> Dictionary:
	var result:={}
	for b in world.buildings:
		if b.kind in Definitions.POWER_ATTACHMENTS and int(b.stats.get("power_core",-1))==core.id:
			result[b.stats.bay]=b
	return result

static func available(fitted:Dictionary,kind:String) -> bool:
	var limit:int={Definitions.CONDITIONER:1,Definitions.HEAT_RECOVERY:2,Definitions.EXHAUST_TREATMENT:1}.get(kind,4)
	for b in fitted.values():
		if b.kind==kind: limit-=1
	return limit>0

static func reset(world,core) -> void:
	Byproducts.reset_link(world,core)
	core.stats.erase("exhaust_rate")
	core.stats.stack_generator=false
	var attached:=blocks(world,core).values()
	for b in attached:
		# A salvaged, pre-mounted scrubber stays physically connected during repair.
		if b.kind==Definitions.EXHAUST_TREATMENT and (not b.under_construction or b.stats.has("yard")) and b.hp>0:
			core.stats.stack_generator=true
	for b in attached:
		if b.stats.bay.ends_with("N"):
			b.stats.divert_exhaust=core.stats.stack_generator
			if core.stats.has("yard"): b.stats.core_wrecked=world.Restoration.broken(core)
		b.operation_working=false
		b.stats.power_running=false
		if b.kind==Definitions.CONDITIONER: b.stats.erase("fuel_blend")
		b.stats.electrical_kw=0.
		if not b.under_construction and not b.stats.has("derelict"):
			b.status="Waiting for the gas plant" if world.usable_building(b) else "Unavailable"

# Exact stock keys, in dispatch order within each efficiency band.
const PENALTY := {
	"methane":0,"hydrogen":0,"fuel_gas@3":0,
	"ethane":10,"fuel_gas@2":10,"fuel_gas":10,"diesel@2":10,"coal_gas@3":10,
	"naphtha@2":20,"coal_gas@2":20,"methanol":20,"ethanol":20,
	"coal_gas":30,"light_oil":30
}
const MEDIA := "filter_media@2"
const FILTER_LIFE := 1000.

static func conditioner(world,core):
	for b in blocks(world,core).values():
		if b.kind==Definitions.CONDITIONER: return b
	return null

static func penalty(items:Dictionary) -> float:
	var loss:=0.
	var total:=0.
	for token in items:
		total+=items[token]
		loss+=items[token]*PENALTY[token]
	return loss/total if total>0 else 0.

static func fuel_name(token:String) -> String:
	var good:=Inventory.good(token)
	var label:String=Definitions.GOODS[good].name
	if good in ["fuel_gas","coal_gas","diesel","naphtha"]:
		label+=" G%d"%Inventory.grade(token)
	return label

static func summary(items:Dictionary) -> String:
	var labels:=PackedStringArray()
	for token in items:
		labels.append("%s %s"%[str(items[token]),fuel_name(token)])
	return " + ".join(labels)+" · −%.2f%%"%penalty(items)

# Preview and payment use the same plan. Never spend a partial load or
# replace a cartridge until the whole hour can be funded.
static func plan(world,core,unit,qty:float) -> Dictionary:
	if unit.stats.has("gas_charge"):
		return {"ok":true,"items":unit.stats.gas_charge}
	var device=conditioner(world,core)
	var active:bool=device!=null and world.usable_building(device) and device.mode=="production"
	var credit:float=device.stats.get("filter_left",FILTER_LIFE) if active else 0.
	var capacity:=credit+floorf(world.stock.get(MEDIA,0))*FILTER_LIFE
	var wear:=0.
	var limited:=false
	var left:=qty
	var items:={}
	for token in PENALTY:
		if not active and token!="methane": continue
		if token in core.stats.get("disabled_fuels",[]): continue
		var take:=minf(left,maxf(0.,world.stock.get(token,0.)))
		if take<=0: continue
		if token!="methane":
			var rate:=2. if token=="light_oil" else 1.
			if take*rate>capacity-wear:
				limited=true
				take=maxf(0.,(capacity-wear)/rate)
			wear+=take*rate
		if take>0:
			items[token]=take
			left-=take
		if left<.000001: break
	if left>=.000001:
		var missing:="Filter Media G2 or more methane" if limited else "%.2f more fuel units"%left
		return {"ok":false,"items":{},"missing":missing}
	var filters:=ceili(maxf(0.,wear-credit)/FILTER_LIFE)
	return {"ok":true,"items":items,"filters":filters,"wear":wear,"device":device,
		"filter_left":credit+filters*FILTER_LIFE-wear}

static func charge(world,core,unit,qty:float) -> bool:
	if unit.stats.has("gas_charge"): return true
	var batch:=plan(world,core,unit,qty)
	if not batch.ok:
		unit.status="Needs "+batch.missing
		return false
	world.Production.spend(world,unit,batch.items)
	if batch.wear>0:
		if batch.filters>0: world.Production.spend(world,batch.device,{MEDIA:batch.filters})
		batch.device.stats.filter_left=batch.filter_left
	unit.stats.gas_charge=batch.items
	return true

static func run(world,core,base_kw:float,qty:float) -> float:
	var blend:Dictionary=core.stats.gas_charge.duplicate()
	var turbines:=[]
	var device=null
	var fitted:=blocks(world,core)
	for key in BAYS:
		if not fitted.has(key): continue
		var b=fitted[key]
		if not world.usable_building(b) or b.mode!="production": continue
		if b.kind==Definitions.CONDITIONER:
			device=b
			continue
		if b.kind!=Definitions.TURBINE_BLOCK: continue
		if not charge(world,core,b,qty*.5): continue
		turbines.append(b)
		for token in b.stats.gas_charge:
			blend[token]=blend.get(token,0.)+b.stats.gas_charge[token]
		b.stats.fuel_seconds=float(b.stats.get("fuel_seconds",3600.))-Definitions.TICK
		if b.stats.fuel_seconds<=0:
			b.stats.erase("gas_charge")
			b.stats.erase("fuel_seconds")
		b.stats.power_running=true
		b.note_recipe_work()
	if device!=null:
		device.stats.fuel_blend=blend.duplicate()
		device.status="Filter capacity · %.0f / 1000"%device.stats.get("filter_left",FILTER_LIFE)
		if blend.size()>1 or not blend.has("methane"): device.note_recipe_work()
	core.stats.fuel_blend=blend
	var derated:=base_kw*(1.-penalty(blend)/100.)
	var total:=derated
	for b in turbines:
		var kw:=derated*.5*clampf(b.condition,0.,1.)
		b.stats.electrical_kw=kw
		b.status="Supplying %.0f kW through the plant"%kw
		total+=kw
	return total+Byproducts.dispatch(world,core,blend,fitted,BAYS,qty,total)

static func panel(ui,core) -> void:
	var fitted:=blocks(ui.state,core)
	var grade:=int(Definitions.BUILDING_TYPES[core.kind].grade)
	var device=conditioner(ui.state,core)
	ui._label(ui.inspector,"Power attachments  ·  %d / 4"%fitted.size(),15,ui.GOLD)
	ui._paragraph(ui.inspector,"40 × 60 m each  ·  Turbine +%d kW for %d units/h"%[2500*grade,50*grade])
	var costs=preload("res://scripts/construction.gd")
	ui._paragraph(ui.inspector,"Heat recovery supplies %d steam/h. A steam turbine turns that into %d kW. Exhaust treatment serves all running trains."%[4*grade,1250*grade])
	if fitted.size()<4:
		for kind in LABELS:
			if available(fitted,kind): ui._goods_line(LABELS[kind],costs.cost(kind))
	for key in BAYS:
		var label:String=BAYS[key]
		if fitted.has(key):
			var block=fitted[key]
			ui._button(ui.inspector,label+" · "+LABELS[block.kind]+(" (building)" if block.under_construction else ""),ui._select.bind("building",block.id))
		else:
			for kind in LABELS:
				if available(fitted,kind):
					ui._button(ui.inspector,LABELS[kind]+" · "+label,install.bind(ui,core.id,key,kind))
	if device==null or device.under_construction: return
	ui._label(ui.inspector,"Automatic fuel blend",15,ui.GOLD)
	ui._paragraph(ui.inspector,"Uses enabled fuels from top to bottom for the next hour. Methane bypasses filtration. One G2 filter covers 1,000 alternative units or 500 Light Oil.")
	for token in PENALTY:
		var option:=CheckBox.new()
		option.text="%s · %d%% output"%[fuel_name(token),100-PENALTY[token]]
		option.button_pressed=token not in core.stats.get("disabled_fuels",[])
		option.toggled.connect(toggle.bind(ui,core.id,token))
		ui.inspector.add_child(option)

static func toggle(enabled:bool,ui,id:int,token:String) -> void:
	ui._command("power_fuel",{"building":id,"token":token,"enabled":enabled})


static func install(ui,id:int,key:String,kind:String) -> void:
	var core=ui.state.get_building(id)
	if core==null: return
	var site:=layout(core,key)
	var error:String=ui.state.placement_error(kind,site.tile,site.rotation)
	if not error.is_empty():
		ui.message(error)
		return
	site.kind=kind
	var result:Dictionary=ui._command("place_building",site)
	if result.ok:
		ui.view.refresh_buildings()
		ui._select("building",result.id)
	else:
		ui.message("Cannot build an attachment here.")
