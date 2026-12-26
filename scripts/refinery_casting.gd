extends RefCounted
## Captive, one-way molten returns. These aren't public liquid pipe sockets.
const Contract=preload("res://scripts/asset_contract.gd")
const INPUTS={"WS":Vector3(-20,6.27,30),"ES":Vector3(20,6.27,30)}
const RETURN=Vector3(20,6.27,0)
const HOT_BAYS=["smelting","steelmaking"]
const STREAMS=["ReturnWS","ReturnES","ReturnOut","TapPour","SecondTapPour","ChamberFeed","LiftPour","LiftBath","IronFeed","CastHeader","PourWS","PourES"]
const OLD_WING=["Casterblank","Furnace","Crucibletap","Drybay","Extractionhood","Exhaustheader","Ventextraction","Moltenchannel","EAF"]

static func port(core,b) -> String:
	if core==null or core.kind not in Definitions.METAL_REFINERIES or b.kind not in HOT_BAYS: return ""
	if b.under_construction or b.hp<=0 or b.stats.get("refinery_core",-1)!=core.id: return ""
	var bay:String=b.stats.get("bay","")
	if not INPUTS.has(bay) or Definitions.Catalog.METAL_BAYS[bay]!=b.kind: return ""
	var inlet:Vector3=core.world_position()+Contract.rotate_position(INPUTS[bay],core.quarter_turns)
	var outlet:Vector3=b.world_position()+Contract.rotate_position(RETURN,b.quarter_turns)
	if not inlet.is_equal_approx(outlet): return ""
	if posmod(b.quarter_turns-core.quarter_turns,4)!=(0 if bay=="WS" else 2): return ""
	return bay

static func links(world,core) -> Dictionary:
	var fitted:={}
	if world!=null:
		for b in world.buildings:
			if b.kind not in HOT_BAYS: continue
			var bay:=port(core,b)
			if bay!="": fitted[bay]=b.id
	return fitted

static func fit(model:Node3D,core,world) -> void:
	var fitted:=links(world,core)
	if fitted.is_empty(): return
	for part in model.find_children("*","MeshInstance3D",true,false):
		for prefix in OLD_WING:
			if str(part.name).begins_with(prefix):
				part.free()
				break
	var grade:=int(Definitions.BUILDING_TYPES[core.kind].grade)
	var wing:Node3D=load("res://assets/buildings/refinery_casting/refinery_casting_g%d.glb"%grade).instantiate()
	model.add_child(wing)
	model.set_meta("casting",fitted)

static func note_work(b,recipe:Dictionary,secondary:bool) -> void:
	if b.kind in Definitions.METAL_REFINERIES:
		b.stats.casting_lanes=int(b.stats.get("casting_lanes",0)) | (2 if secondary else 1)
	elif b.kind in HOT_BAYS:
		if recipe.produces.any(func(t):return t.good.begins_with("molten_")): b.stats.returning_metal=true
		if recipe.consumes.any(func(t):return t.good=="molten_hematite"): b.stats.iron_feed=true

static func active(b,flag:String) -> bool:
	return b!=null and b.operation_working and b.enabled and b.hp>0 and b.condition>0 and b.mode=="production" and b.stats.get(flag,false)

# The two tap points share one guided ladle. Markers in the asset describe
# the full stroke and a single conveyor pitch in model-local coordinates.
static func animate_transfer(parts:Dictionary,time:float,working:bool) -> void:
	var phase:=fposmod(time,12.6)/12.6
	var rise:=smoothstep(.18,.49,phase)-smoothstep(.69,.98,phase)
	var stroke:Vector3=parts.Ladlecarriage.get_meta("travel")
	var step:Vector3=parts.Chargeload.get_meta("travel")
	parts.Ladlecarriage.position.y=stroke.y*(rise-1.)
	parts.LiftBath.position.y=parts.Ladlecarriage.position.y
	parts.Chargeload.position=step*fposmod(time/.9,1.)
	var second:bool=parts.has("SecondTapPour") and fposmod(time,25.2)>=12.6
	var filling:=working and phase<.18
	parts.TapPour.visible=filling and not second
	if parts.has("SecondTapPour"): parts.SecondTapPour.visible=filling and second
	parts.LiftBath.visible=working and phase<.69
	parts.LiftPour.visible=working and phase>=.49 and phase<.69
	if parts.has("ChamberFeed"): parts.ChamberFeed.visible=working and phase>=.49 and phase<.76

static func sync(parent,b,world,parts:Dictionary,working:bool) -> void:
	if b.kind in HOT_BAYS:
		parts.ReturnOut.visible=working and active(b,"returning_metal")
		if parts.has("IronFeed"): parts.IronFeed.visible=working and active(b,"iron_feed")
		return
	if not parent.has_meta("casting"): return
	parts.LiquidMetal.visible=false
	var fitted:Dictionary=parent.get_meta("casting")
	var flowing:=false
	for bay in INPUTS:
		var source=world.get_building(fitted[bay]) if world!=null and fitted.has(bay) else null
		var live:bool=b.enabled and b.hp>0 and b.condition>0 and b.mode=="production" and active(source,"returning_metal")
		parts["Return"+bay].visible=live
		flowing=flowing or live
		if bay=="ES": parts.IronFeed.visible=live and active(source,"iron_feed")
	var lanes:=int(b.stats.get("casting_lanes",0)) if working else 0
	parts.CastHeader.visible=flowing or lanes!=0
	parts.PourWS.visible=(lanes & 1)!=0
	parts.PourES.visible=(lanes & 2)!=0
