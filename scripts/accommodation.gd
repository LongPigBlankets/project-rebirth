extends RefCounted
## How well people sleep (owner's rules, 22 December 2026):
## hours slept x quality of the accommodation x heating = hours of rest,
## times a bonus that fades while people get used to something better.
## A settler needs eight hours of rest a day, or a quarter more after working.
## Fuel, power and insulation amounts are provisional.
const Inventory:=preload("res://scripts/graded_inventory.gd")
const DAY:=86400.0
const NEEDED:=28800.0
const AFTER_WORK:=1.25
## Every quality and heating number below counts 40% more than written, so
## that heated G1 housing nearly replaces the hours slept and better housing
## gives more (owner, 22 December 2026).
const SCALE:=1.4
## That extra is stored above a full reserve and drains before it. While any
## is left the settler is Well Rested and works faster.
const WELL_RESTED_SPEED:=1.05
## Waking with more than six hours of it gives this instead, for a full shift.
const RIGHT_SIDE:="Woke up on the right side of the bed"
const RIGHT_SIDE_SPEED:=1.10
const RIGHT_SIDE_EXTRA:=21600.0
const RIGHT_SIDE_SECONDS:=28800.0
const TENT:=0.4
const HOUSING:={1:0.5,2:0.7,3:0.9,4:1.0}
## Out in the open there is no building to grade, only this.
const OUTSIDE:=0.1
const TENT_HEAT:=0.5
const BARE:=0.6
const INSULATED:=0.7
const HEATED:=1.0
## A tent feels like luxury after the open ground, and a house after a tent.
const TENT_BONUS:=5.0
const HOUSING_BONUS:=3.0
const ADJUSTMENT_DAYS:=120.0
const INSULATION:=40
## What one hour of heat for a block takes. Electricity is in MWh.
const SOURCES:={"wood":4,"charcoal":2,"fuel_coal":2,"coal":2,"electricity":0.005}
const HOUR:=3600.0

## Buildings that can be insulated and heated. Tents cannot.
static func housing(b) -> bool:
	return b!=null and b.kind!="tent" and Definitions.BUILDING_TYPES.get(b.kind,{}).get("sleep_capacity",0)>0

static func quality(b) -> float:
	if b==null: return 1.0
	return SCALE*(TENT if b.kind=="tent" else HOUSING[clampi(int(Definitions.BUILDING_TYPES[b.kind].get("grade",1)),1,4)])

static func shelter(b) -> float:
	if b==null: return SCALE*OUTSIDE
	if b.kind=="tent": return SCALE*TENT_HEAT
	return SCALE*(INSULATED if b.stats.get("insulated",false) else BARE)

static func heating(world,b) -> float:
	return SCALE*HEATED if heated(world,b) else shelter(b)

static func heated(world,b) -> bool:
	return housing(b) and world.elapsed<=float(b.stats.get("heat_until",-1.0))

## Any duty in the past day counts. The history is in time order.
static func worked(world,s) -> bool:
	return not s.work_history.is_empty() and float(s.work_history[-1][1])>world.elapsed-DAY

static func needed(world,s) -> float:
	return NEEDED*(AFTER_WORK if worked(world,s) else 1.0)

## What this settler makes of a bed here: 1 once they are used to it.
static func bonus(s,b) -> float:
	if b==null: return 1.0
	return lerpf(1.0,TENT_BONUS,s.tent_novelty) if b.kind=="tent" else lerpf(1.0,HOUSING_BONUS,s.housing_novelty)

## Call when sleep ends, or each minute outdoors, before moving slept_at.
## Living somewhere wears its novelty off in 120 days. Living somewhere worse
## brings it back at the same pace, so one rough night does not reset it.
static func adjust(world,s,b) -> void:
	var step:=clampf((world.elapsed-s.slept_at)/DAY,0,1)/ADJUSTMENT_DAYS
	s.tent_novelty=clampf(s.tent_novelty+(step if b==null else -step),0,1)
	s.housing_novelty=clampf(s.housing_novelty+(-step if housing(b) else step),0,1)

## Hours of rest per hour slept, before habituation. Heat can fail during the
## night, so only the heated part counts as heated.
static func rate(b,slept:float,warm:float) -> float:
	return quality(b)*lerpf(shelter(b),SCALE*HEATED,clampf(warm/slept,0,1))

## Rest reserve gained, in seconds. A full day's rest refills all of it.
static func gain(world,s,b,slept:float,warm:float=0.0) -> float:
	return slept*rate(b,slept,warm)*bonus(s,b)*DAY/needed(world,s) if slept>0 else 0.0

## Reserve after sleeping. It only passes a full day by what the place itself
## gives beyond the hours slept. Habituation fills it sooner, no further.
static func refill(world,s,b,slept:float,warm:float=0.0) -> float:
	var extra:=maxf(0,rate(b,slept,warm)-1)*slept*DAY/NEEDED if slept>0 else 0.0
	return minf(maxf(s.sleep_seconds,DAY+extra),s.sleep_seconds+gain(world,s,b,slept,warm))

static func well_rested(s) -> bool:
	return s.sleep_seconds>DAY

static func right_side(s) -> bool:
	return s.right_side_until>=0

## Work speed from sleep. The two bonuses do not add up.
static func speed(s) -> float:
	if right_side(s): return RIGHT_SIDE_SPEED
	return WELL_RESTED_SPEED if well_rested(s) else 1.0

## Call on waking, once the reserve is refilled.
static func rise(world,s) -> void:
	if s.sleep_seconds-DAY>RIGHT_SIDE_EXTRA: s.right_side_until=world.elapsed+RIGHT_SIDE_SECONDS

## Share of a day's rest from eight hours here, before the extra after work.
static func night_share(world,b) -> float:
	return quality(b)*heating(world,b)

static func result(ok:bool,message:String) -> Dictionary:
	return {"ok":ok,"id":-1,"message":message}

static func set_heating(world,b,source:String) -> Dictionary:
	if not housing(b) or not world.usable_building(b): return result(false,"Repair the building first.")
	if not source.is_empty() and not SOURCES.has(source): return result(false,"Choose a heat source.")
	b.stats.heating=source
	b.stats.erase("heat_short")
	return result(true,"Heating is off." if source.is_empty() else "Heated with %s while anyone sleeps here."%Definitions.GOODS[source].name.to_lower())

static func insulate(world,b) -> Dictionary:
	if not housing(b) or not world.usable_building(b): return result(false,"Repair the building first.")
	if b.stats.get("insulated",false): return result(false,"Already insulated.")
	var plan:=Inventory.plan(world.stock,[{"good":"insulation","qty":INSULATION,"min_grade":1}])
	if not plan.ok: return result(false,"Storage needs %d insulation."%INSULATION)
	world.Production.spend(world,b,plan.items)
	b.stats.insulated=true
	return result(true,"Insulation fitted.")

static func _buy_hour(world,b) -> bool:
	var source:String=b.stats.heating
	var line:=[{"good":source,"qty":SOURCES[source],"min_grade":1}]
	var plan:=Inventory.plan(world.production_state if source=="electricity" else world.stock,line)
	if not plan.ok: return false
	world.Production.spend(world,b,plan.items)
	b.stats.heat_until=world.elapsed+HOUR
	return true

## Generators only make what someone wants. Ask for the next hour of heat.
static func power_demand(b) -> float:
	return SOURCES.electricity if b.stats.get("heating","")=="electricity" and b.enabled and not b.under_construction and b.condition>0 else 0.0

## Each minute. Fuel burns only while somebody sleeps inside.
static func tick(world) -> void:
	for s in world.settlers:
		if right_side(s) and world.elapsed>=s.right_side_until: s.right_side_until=-1.0
	for b in world.buildings:
		if b.stats.get("heating","")=="": continue
		if not world.usable_building(b): continue
		var sleepers:Array=world.settlers.filter(func(s): return s.inside_building==b.id and s.need_task=="sleep")
		if sleepers.is_empty(): continue
		if not heated(world,b):
			b.stats.heat_short=not _buy_hour(world,b)
			if b.stats.heat_short: continue
		for s in sleepers: s.heated_seconds+=Definitions.TICK
