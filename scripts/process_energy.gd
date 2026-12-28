extends RefCounted
## Metering at a production site. Never change the shared catalogue recipe.
const Bays=preload("res://scripts/manufacturing_bays.gd")
const SAVING:=.25

static func recovery(world,b):
	if b.kind not in Definitions.POLYMER_WORKS and b.kind not in Definitions.POLYMER_LINES: return null
	var core=Bays.Dispatch.owner(world,b)
	if core==null or not world.usable_building(core) or core.mode!="production" or core.stats.has("derelict"): return null
	var device=Bays.recovery(world,core)
	if device==null or not world.usable_building(device) or device.mode!="production": return null
	var bay:String=device.stats.get("bay","")
	if bay not in Bays.Bays.BAYS: return null
	var site:=Bays.layout(core,bay)
	if device.tile!=site.tile or device.quarter_turns!=site.rotation: return null
	return device

static func arc_furnace(world,b) -> bool:
	if b.kind=="furnace_g3": return true
	if b.kind not in ["steelmaking","smelting"]: return false
	var core=Bays.Dispatch.owner(world,b)
	return core!=null and core.kind=="metal_refinery_g2"

static func inputs(world,b,r:Dictionary) -> Array:
	var base:Array=r.consumes
	if r.get("production",{}).is_empty(): return base
	if recovery(world,b)!=null:
		var adjusted:=base.duplicate(true)
		for t in adjusted:
			if t.good in ["heat","electricity"]: t.qty*=1.-SAVING
		return adjusted
	# The same metal order can run in a fuel-fired furnace or an electric
	# one. Only substitute for an actual melt, never roasting or casting.
	if arc_furnace(world,b) and r.produces.any(func(t): return t.good.begins_with("molten_")):
		var grade:=0
		for t in base:
			if t.good=="heat": grade=maxi(grade,t.min_grade)
		if grade>0:
			var kw:=800 if grade>=4 else 750 if grade==3 else 700
			var melt:=base.filter(func(t): return t.good not in ["heat","electricity"])
			melt.append({"good":"electricity","qty":kw*r.duration/3600000.,"min_grade":1})
			return melt
	return base
