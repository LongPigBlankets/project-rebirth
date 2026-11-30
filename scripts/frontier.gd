extends RefCounted
## Excavation and progression state, independent of scene/UI nodes.
const PATCH:=Rect2(Vector2(138,100),Vector2(10,10))
const PATCH_TILES:=Rect2i(69,50,5,5)
const RUIN:=Vector2i(-46,94)
const DAY:=86400.0
const HEMATITE_PER_BLOCK:=10
var depths: Array[int]=[]
var hematite_mined: Array[int]=[] # Units extracted from each current 1m ore block.
# A collapsed approach serves the easternmost ten plots of the frontier hematite deposit.
const EAST_WORKING := Rect2(147, 100, 1, 10)
const RECOVERY_RANGE_M := 30.0
const CLEARANCE_SECONDS := 3600.0
var east_working_blocked := true
var clearance_yard_id := -1
var clearance_seconds := -1.0 # -1 until the shoring supplies have been issued.
var iron_seams:=1 # Six accessible seams, first working by default.
var iron_cursor:=0
var iron_survey_grade := -1 # No report yet. Grade 0 is an unassisted geological survey.
var survey_reports := {}
var revision:=0
var focused_plots: Array[int]=[]
# Compatibility for older callers/saves that knew only one selected plot.
var focused_plot: int:
	get: return focused_plots[0] if not focused_plots.is_empty() else -1
var ruin_recovered:=false
var refugees_arrived:=false
var carts: Array[Dictionary]=[]

func _init() -> void:
	depths.resize(100)
	depths.fill(0)
	hematite_mined.resize(100)
	hematite_mined.fill(0)

func iron_identified() -> bool:
	return iron_survey_grade >= 0 or depths.max() >= 2

func focus_plot(index: int) -> bool:
	if index < -1 or index>=100: return false
	focused_plots.clear()
	if index>=0: focused_plots.append(index)
	revision+=1
	return true

func toggle_plot(index: int) -> bool:
	if index<0 or index>=100: return false
	if index in focused_plots: focused_plots.erase(index)
	else: focused_plots.append(index)
	focused_plots.sort()
	revision+=1
	return true

func ore_remaining(index: int) -> int:
	if index<0 or index>=100 or depths[index]<2: return 0
	return HEMATITE_PER_BLOCK-hematite_mined[index]

static func east_plot(index: int) -> bool:
	return index >= 0 and index < 100 and index % 10 == 9

static func within_recovery_range(yard) -> bool:
	var position: Vector3 = yard.world_position()
	var point := Vector2(position.x, position.z)
	return point.distance_to(point.clamp(EAST_WORKING.position, EAST_WORKING.end)) <= RECOVERY_RANGE_M

func assign_clearance(world, yard) -> String:
	if yard == null or yard.kind != "rehabilitation_yard_g1" or not world.usable_building(yard):
		return "Select a completed, enabled rehabilitation yard."
	if not east_working_blocked: return "The east hematite working is already open."
	if not within_recovery_range(yard): return "The east working is beyond the yard’s 30 m reach."
	clearance_yard_id = yard.id
	return ""

func clearance_tick(world, yard) -> void:
	if not east_working_blocked:
		yard.status = "East hematite working open"
		return
	if yard.id != clearance_yard_id or not within_recovery_range(yard):
		yard.status = "Awaiting clearance order" if within_recovery_range(yard) else "No blocked working within 30 m"
		return
	if not world.usable_building(yard) or yard.mode != "production" or yard.stats.workers_present == 0:
		yard.status = "Clearance paused · requires an operating yard and one worker"
		return
	if clearance_seconds < 0:
		var stock = preload("res://scripts/graded_inventory.gd")
		var materials: Dictionary = stock.plan(world.stock, [{"good":"wood", "qty":5}, {"good":"iron", "qty":5}])
		if not materials.ok:
			yard.status = "Waiting for 5 wood and 5 iron for shoring"
			return
		stock.take(world.stock, materials.items)
		for token in materials.items:
			world.GoodsAccounting.record(world, stock.good(token), 0, materials.items[token], stock.grade(token))
		clearance_seconds = 0
	world.industry.operate(world, yard, "mining")
	clearance_seconds += Definitions.TICK
	yard.status = "Clearing east hematite working · %d%%" % int(100 * clearance_seconds / CLEARANCE_SECONDS)
	if clearance_seconds >= CLEARANCE_SECONDS:
		east_working_blocked = false
		clearance_yard_id = -1
		clearance_seconds = -1
		yard.status = "East hematite working reopened"
		yard.batches += 1
		revision += 1

func placement_error(world,kind: String,tile: Vector2i,rotation: int,ignore_id: int,wall_angle: int=0) -> String:
	var candidate:=BuildingData.new()
	candidate.kind=kind
	candidate.tile=tile
	candidate.quarter_turns=rotation
	if kind=="quarry_wall_support_g1": candidate.stats.wall_angle=wall_angle
	var rect:=Rect2i(tile,candidate.footprint())
	if rect.intersects(PATCH_TILES): return "Keep the excavation patch clear."
	if rect.grow(1).has_point(RUIN): return "The ruined building occupies this site."
	if kind=="digsite":
		var footprint:=Rect2(Vector2(tile)*2,Vector2(candidate.footprint())*2)
		var gap:=Vector2(maxf(maxf(PATCH.position.x-footprint.end.x,footprint.position.x-PATCH.end.x),0),maxf(maxf(PATCH.position.y-footprint.end.y,footprint.position.y-PATCH.end.y),0))
		if gap.length()>5: return "Place a Digsite within 5m of the excavation patch."
	if kind=="furnace":
		if not world.research.unlocked("basic_furnace"): return "Run kilns for 5 combined days to unlock Basic Furnace."
	if kind=="crucible" and not world.research.unlocked("crucible"): return "Build 2 furnaces to unlock Crucible."
	return ""

func skilled(s: SettlerData,recipe: String) -> bool:
	if recipe=="inspect_engine": return s.id==1 # Ada's stable identity, not editable name.
	if recipe in ["preheat_hematite","cast_hematite"]: return DataSchema.number(s.skills.get("metallurgy"))>=1
	return true

func dig_tick(world,b: BuildingData) -> void:
	b.status="Waiting for workers"
	if not world.usable_building(b) or b.mode!="production":
		b.status="Unavailable"
		return
	# Pool old per-person shifts once, including sleepers' suspended progress.
	if not b.stats.get("pooled_dig_progress",false):
		for s in world.settlers:
			if not world.assigned_to(s,b.id): continue
			if s.need_task.is_empty():
				b.progress+=s.task_progress; s.task_progress=0
			else:
				b.progress+=DataSchema.number(s.suspended_task.get("progress"))
				s.suspended_task.progress=0.0
		b.stats.pooled_dig_progress=true
	var mining: bool=b.current_recipe=="mine_hematite"
	var plot: int=-1
	var blocked_target := false
	var lowest:=2147483647
	for i in range(100):
		if not focused_plots.is_empty() and i not in focused_plots: continue
		if east_working_blocked and east_plot(i):
			blocked_target = true
			continue
		if (depths[i]>=2 if mining else depths[i]<2) and depths[i]<lowest:
			plot=i
			lowest=depths[i]
	if plot<0:
		if blocked_target and (not focused_plots.is_empty() or not mining):
			b.status = "East hematite working blocked · assign a Rehabilitation Yard G1"
			return
		b.status="Expose hematite at 2m in the selected plots first" if mining else ("Selected plots reached 2m — choose more plots or Mine Hematite" if not focused_plots.is_empty() else "Hematite exposed — select Mine Hematite")
		return
	var people: Array=[]
	for s in world.settlers:
		if s.job!="Work" or s.workplace_id!=b.id or not s.need_task.is_empty() or s.eating or s.combat.engaged or not world.at_building(s,b): continue
		if mining and not s.basic_tool:
			world.Needs.interrupt(world,s,"tool")
			continue
		people.append(s)
	if people.is_empty(): return
	var domain: String="mining" if mining else "digging"
	for s in people:
		s.working=true
		s.activity="Mining hematite" if mining else "Digging a 1m plot"
		world.Skills.record(world,s,domain,Definitions.TICK)
		b.status=s.activity
	b.progress+=Definitions.TICK*world.Skills.crew_speed(people,domain)*b.condition
	if b.progress<Definitions.WORK_CYCLE_SECONDS: return
	b.progress-=Definitions.WORK_CYCLE_SECONDS
	if mining:
		hematite_mined[plot]+=1
		if hematite_mined[plot]>=HEMATITE_PER_BLOCK:
			hematite_mined[plot]=0
			depths[plot]+=1
	else: depths[plot]+=1
	revision+=1
	b.batches+=1
	if mining:
		world.drop_goods("hematite",1,b.entrance_tile())
		world.GoodsAccounting.record(world,"hematite",1,0)
		world.research.record("hematite",1)

func recover_ruin(world,s: SettlerData) -> bool:
	if ruin_recovered or DataSchema.number(s.skills.get("survival"))<1: return false
	if not world.assign(s,"ExploreRuin"): return false
	return world.command_move(s,RUIN+Vector2i(0,2),false)

func tick(world) -> void:
	for s in world.settlers:
		if s.job=="ExploreRuin" and s.need_task.is_empty() and s.path.is_empty() and s.position.distance_to(Definitions.tile_center(RUIN+Vector2i(0,2)))<1.5:
			if not ruin_recovered and DataSchema.number(s.skills.get("survival"))>=1:
				ruin_recovered=true
				world.drop_goods("car_engine",1,RUIN+Vector2i(0,2))
				world.drop_goods("fuels",10,RUIN+Vector2i(0,2))
				world.research.record("ruin_recovered",1)
			world.assign(s,"Idle")
	# Day 1 begins at elapsed=0; day 12 begins after eleven complete days.
	if not refugees_arrived and world.elapsed>=11*DAY:
		refugees_arrived=true
		for i in range(3):
			var s:=SettlerData.new()
			s.id=world.next_id
			world.next_id+=1
			s.display_name=["Sable","Anika","Bram"][i]
			s.skills[["survival","metallurgy","weaponry"][i]]=1
			s.home_cell=world.depot
			s.position=Definitions.tile_center(Vector2i(-48+i*2,51))
			world.settlers.append(s)
			world.command_move(s,world.depot+Vector2i(i-1,2))
		world.apply_research()
	for b in world.buildings:
		if b.kind!="crucible" or not world.usable_building(b): continue
		var source: BuildingData=world.get_building(int(b.stats.get("source",-1)))
		var destination: BuildingData=world.get_building(int(b.stats.get("destination",-1)))
		if not world.usable_building(source) or not world.usable_building(destination) or source==destination:
			b.status="Connect two furnaces"
			continue
		var amount:=minf(DataSchema.number(source.inventory_buffers.get("molten_hematite")),3.0/60.0)
		source.inventory_buffers.molten_hematite=DataSchema.number(source.inventory_buffers.get("molten_hematite"))-amount
		destination.inventory_buffers.molten_hematite=DataSchema.number(destination.inventory_buffers.get("molten_hematite"))+amount
		b.status="Flowing 3 molten hematite / hour" if amount>0 else "Waiting for molten hematite"

func connect_furnaces(world,crucible: BuildingData,source_id: int,destination_id: int) -> bool:
	var a: BuildingData=world.get_building(source_id)
	var b: BuildingData=world.get_building(destination_id)
	if crucible.kind!="crucible" or a==null or b==null or a==b or a.kind!="furnace" or b.kind!="furnace": return false
	# One outgoing/incoming connection per furnace prevents parallel-rate exploits.
	for other in world.buildings:
		if other==crucible or other.kind!="crucible": continue
		if int(other.stats.get("source",-1))==source_id or int(other.stats.get("destination",-1))==destination_id: return false
	crucible.stats.source=source_id
	crucible.stats.destination=destination_id
	return true

func to_dict() -> Dictionary:
	return {"survey_reports":survey_reports, "iron_survey_grade":iron_survey_grade, "iron_seams":iron_seams,"iron_cursor":iron_cursor,"east_working_blocked":east_working_blocked,"clearance_yard_id":clearance_yard_id,"clearance_seconds":clearance_seconds,"depths":depths,"hematite_mined":hematite_mined,"focused_plots":focused_plots,"focused_plot":focused_plot,"ruin_recovered":ruin_recovered,"refugees_arrived":refugees_arrived,"carts":carts}

func restore(value: Variant) -> void:
	var d:=DataSchema.dictionary(value)
	survey_reports = DataSchema.dictionary(d.get("survey_reports")).duplicate(true)
	iron_survey_grade = clampi(int(d.get("iron_survey_grade", -1)), -1, 3)
	iron_seams=clampi(int(d.get("iron_seams",1)),0,63)
	iron_cursor=posmod(int(d.get("iron_cursor",0)),6)
	focused_plots.clear()
	if d.get("focused_plots") is Array:
		for value_index in d.focused_plots:
			if not (value_index is int or value_index is float): continue
			var index:=int(DataSchema.number(value_index,-1))
			if index>=0 and index<100 and float(value_index)==index and index not in focused_plots: focused_plots.append(index)
		focused_plots.sort()
	else:
		var legacy:=int(DataSchema.number(d.get("focused_plot"),-1))
		if legacy>=0 and legacy<100: focused_plots.append(legacy)
	depths.fill(0)
	hematite_mined.fill(0)
	var saved:=DataSchema.array(d.get("depths"))
	for i in range(mini(100,saved.size())): depths[i]=maxi(0,int(DataSchema.number(saved[i])))
	var mined:=DataSchema.array(d.get("hematite_mined"))
	for i in range(mini(100,mined.size())):
		if depths[i]>=2: hematite_mined[i]=clampi(int(DataSchema.number(mined[i])),0,HEMATITE_PER_BLOCK-1)
	# Preserve access in older saves where the player already dug this working.
	east_working_blocked = d.get("east_working_blocked", true) == true
	if not d.has("east_working_blocked"):
		for index in range(9, 100, 10):
			if depths[index] > 0: east_working_blocked = false
	clearance_yard_id = int(DataSchema.number(d.get("clearance_yard_id"), -1)) if east_working_blocked else -1
	clearance_seconds = clampf(DataSchema.number(d.get("clearance_seconds"), -1), -1, CLEARANCE_SECONDS) if east_working_blocked else -1
	ruin_recovered=d.get("ruin_recovered")==true
	refugees_arrived=d.get("refugees_arrived")==true
	carts.clear()
	for entry in DataSchema.array(d.get("carts")):
		if not entry is Dictionary: continue
		var id:=int(DataSchema.number(entry.get("id"),-1))
		if id<0: continue
		var duplicate:=false
		for cart in carts:
			if int(cart.id)==id: duplicate=true
		if duplicate: continue
		var p:=DataSchema.array(entry.get("position"))
		if p.size()!=3: p=[0,0,0]
		var site:=DataSchema.vector2i_value(entry.get("site"))
		var mode:=DataSchema.string_value(entry.get("mode"),"manual")
		if mode not in ["site","manual","unload"]: mode="manual"
		var cargo: Dictionary={}
		var capacity:=preload("res://scripts/cart_logistics.gd").capacity(entry)
		for good in DataSchema.dictionary(entry.get("cargo")):
			if not Definitions.GOODS.has(preload("res://scripts/graded_inventory.gd").good(good)): continue
			var amount:=clampi(int(DataSchema.number(entry.cargo[good])),0,capacity)
			cargo[good]=amount
			capacity-=amount
		carts.append({"id":id,"vehicle_kind":str(entry.vehicle_kind) if entry.get("vehicle_kind") in ["pickup","lorry"] else "cart","broken":entry.get("broken")==true,"driver":int(DataSchema.number(entry.get("driver"),-1)),"position":[clampf(DataSchema.number(p[0]),-99,249),0,clampf(DataSchema.number(p[2]),-49,199)],"site":[site.x,site.y],"mode":mode,"cargo":cargo,"fuel_metres":clampf(DataSchema.number(entry.get("fuel_metres")),0,1000),"distance_driven":maxf(0,DataSchema.number(entry.get("distance_driven")))})
		if entry.get("vehicle_kind") == "pickup" and entry.get("appearance") in preload("res://scripts/pickup_view.gd").APPEARANCES:
			carts.back()["appearance"] = entry.appearance
	revision+=1
