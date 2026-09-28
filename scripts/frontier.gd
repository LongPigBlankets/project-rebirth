extends RefCounted
## Excavation and progression state, independent of scene/UI nodes.
const PATCH:=Rect2(Vector2(138,100),Vector2(10,10))
const PATCH_TILES:=Rect2i(69,50,5,5)
const RUIN:=Vector2i(-24,93)
const DAY:=86400.0
const HEMATITE_PER_BLOCK:=10
var depths: Array[int]=[]
var hematite_mined: Array[int]=[] # Units extracted from each current 1m ore block.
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

func placement_error(world,kind: String,tile: Vector2i,rotation: int,ignore_id: int) -> String:
	var candidate:=BuildingData.new()
	candidate.kind=kind
	candidate.tile=tile
	candidate.quarter_turns=rotation
	var rect:=Rect2i(tile,candidate.footprint())
	if rect.intersects(PATCH_TILES): return "Keep the excavation patch clear."
	# The ruin blocks a 3 x 3 area; no footprint, entrance or access ring may reach into it.
	if rect.grow(1).intersects(Rect2i(RUIN-Vector2i.ONE,Vector2i(3,3))): return "The ruined building occupies this site."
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
	var lowest:=2147483647
	for i in range(100):
		if not focused_plots.is_empty() and i not in focused_plots: continue
		if (depths[i]>=2 if mining else depths[i]<2) and depths[i]<lowest:
			plot=i
			lowest=depths[i]
	if plot<0:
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
			s.position=Definitions.tile_center(Vector2i(-24+i*2,51))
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
	return {"depths":depths,"hematite_mined":hematite_mined,"focused_plots":focused_plots,"focused_plot":focused_plot,"ruin_recovered":ruin_recovered,"refugees_arrived":refugees_arrived,"carts":carts}

func restore(value: Variant) -> void:
	var d:=DataSchema.dictionary(value)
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
		var capacity:=50
		for good in DataSchema.dictionary(entry.get("cargo")):
			if not Definitions.GOODS.has(preload("res://scripts/graded_inventory.gd").good(good)): continue
			var amount:=clampi(int(DataSchema.number(entry.cargo[good])),0,capacity)
			cargo[good]=amount
			capacity-=amount
		carts.append({"id":id,"vehicle_kind":"pickup" if entry.get("vehicle_kind")=="pickup" else "cart","broken":entry.get("broken")==true,"driver":int(DataSchema.number(entry.get("driver"),-1)),"position":[clampf(DataSchema.number(p[0]),-99,249),0,clampf(DataSchema.number(p[2]),-49,199)],"site":[site.x,site.y],"mode":mode,"cargo":cargo,"fuel_metres":clampf(DataSchema.number(entry.get("fuel_metres")),0,1000),"distance_driven":maxf(0,DataSchema.number(entry.get("distance_driven")))})
	revision+=1
