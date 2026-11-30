extends RefCounted
## Direct dam-mounted turbines; future pipes can supply the same delivery contract.
const TURBINES=["hydro_turbine","kaplan_turbine"]
const Dams=preload("res://scripts/water/river_dams.gd")
const Connections=preload("res://scripts/hydro_connections.gd")
const EFFICIENCY={"hydro_turbine":0.72,"kaplan_turbine":0.84}
const CAPACITY={"hydro_turbine":2.0,"kaplan_turbine":3.0} # m³/s, provisional equipment ratings.
static func cells(b) -> Array:
	var Rotate=preload("res://scripts/industrial_modules.gd")
	var size:=Vector2i(3,3)
	return [b.tile+Rotate.rotate(Vector2i(-1,1),b.quarter_turns,size),b.tile+Rotate.rotate(Vector2i(0,1),b.quarter_turns,size)]
static func mount(world,b) -> Dictionary:
	var sim=world.surface_water
	if sim==null: return {}
	var pair:=cells(b)
	var up:Vector2i=pair[0]-world.GameWater.ORIGIN; var down:Vector2i=pair[1]-world.GameWater.ORIGIN
	if not sim.valid_cell(up.x,up.y) or not sim.valid_cell(down.x,down.y): return {}
	var a:int=sim.index(up.x,up.y); var c:int=sim.index(down.x,down.y)
	var east:=up.x!=down.x; var lower:=mini(a,c)
	var key:=str(lower)+":"+str(int(east))
	for d in sim.dams:
		if d.condition<=0: continue
		var coverage:=Dams.keys(sim,d); var n:=0
		for part in coverage:
			if part[0]==key: n+=1
		if n==2: return {"dam":int(d.id),"a":a,"b":c,"key":key,"datum":float(d.datum),"crest":float(d.datum)+float(d.height)}
	return {}
static func outlet_tile(b) -> Vector2i:
	return b.tile+preload("res://scripts/industrial_modules.gd").rotate(Vector2i(0,3),b.quarter_turns,Vector2i(3,3))
static func defaults(world,b) -> void:
	if not b.hydro_connections.is_empty(): return
	var m:=mount(world,b)
	if m.is_empty(): return
	# Both ports share the preserved dam datum. No change to terrain or crest.
	var foundation:float=world.Elevation.level(world.terrain_heights,b.tile+world.Industry.rotate(Vector2i(1,1),b.quarter_turns,Vector2i(3,3)))
	b.set_hydro_heights(1.5,1.0,m.datum-foundation)
static func connection_error(world,b) -> String:
	var m:=mount(world,b)
	if m.is_empty(): return "Mount the west inlet directly against a complete dam outlet face."
	if b.hydro_connections.is_empty(): return "Set intake and outlet heights."
	var problem:=Connections.error(b.kind,b.hydro_connections)
	if not problem.is_empty(): return problem
	if float(b.hydro_connections.input)>=m.crest-m.datum: return "Intake must be below the dam crest."
	var tail:Vector2i=outlet_tile(b)-world.GameWater.ORIGIN
	if not world.surface_water.valid_cell(tail.x,tail.y): return "Outlet must remain inside the simulated river."
	var index:int=world.surface_water.index(tail.x,tail.y)
	if m.datum+float(b.hydro_connections.output)<=world.surface_water.bed[index]+.1: return "Outlet is buried; lower the tailwater bed or raise the outlet."
	return ""
static func prepare(world) -> void:
	var sim=world.surface_water
	if sim==null: return
	sim.turbine_routes.clear()
	for b in world.buildings:
		if b.kind not in TURBINES: continue
		defaults(world,b)
		if not world.usable_building(b) or b.mode!="production" or not world.recipe_unlocked(b.current_recipe): continue
		if not connection_error(world,b).is_empty(): continue
		var m:=mount(world,b)
		var inlet:float=m.datum+float(b.hydro_connections.input)
		var outlet:float=m.datum+float(b.hydro_connections.output)
		sim.turbine_routes.append({"id":b.id,"a":m.a,"b":sim.index(outlet_tile(b).x-world.GameWater.ORIGIN.x,outlet_tile(b).y-world.GameWater.ORIGIN.y),"face_b":m.b,"inlet":inlet,"outlet":outlet,"capacity":CAPACITY[b.kind],"efficiency":EFFICIENCY[b.kind]*b.condition})
static func kw(flow:float,up:float,down:float,efficiency:float,loss:float=0.0) -> float:
	return 9.81*maxf(flow,0)*maxf(up-down-loss,0)*clampf(efficiency,0,1)
static func wheel_kw(world,b) -> float:
	var sim=world.surface_water
	if sim==null: return 0.0 # Legacy river cannot justify a hydraulic output.
	var pair:=cells(b); var tile:Vector2i=pair[1]-world.GameWater.ORIGIN
	if not sim.valid_cell(tile.x,tile.y): return 0
	var i:int=sim.index(tile.x,tile.y)
	var v:Vector2=sim.velocity(i)
	# Current wheel extracts kinetic energy. Its 6m sweep samples one stream,
	# rather than adding the same longitudinal flow three times.
	var swept:=1.5*minf(sim.depth[i],1.8)
	var power:float=0.5*swept*pow(v.length(),3)*0.35*b.condition
	b.stats.hydro_flow_m3s=swept*v.length(); b.stats.hydro_head_m=0.0
	return minf(10,power)
static func upgrade(world,b) -> String:
	if b==null or b.kind!="hydro_turbine": return "Select a G2 water turbine."
	if not world.usable_building(b): return "Repair and finish the turbine first."
	var problem:=connection_error(world,b)
	if not problem.is_empty(): return problem
	if not world.recipe_unlocked("kaplan_power"): return "Kaplan research required."
	var candidate:=BuildingData.from_dict(b.to_dict())
	candidate.kind="kaplan_turbine"; candidate.current_recipe="kaplan_power"
	problem=Connections.error(candidate.kind,candidate.hydro_connections)
	if not problem.is_empty(): return problem
	if EFFICIENCY[candidate.kind]<EFFICIENCY[b.kind] or CAPACITY[candidate.kind]<CAPACITY[b.kind]: return "Upgrade would reduce site output."
	if not Dams.spend(world,{"steel":20,"parts":10}): return "Needs 20 Steel and 10 Parts."
	b.kind=candidate.kind; b.current_recipe=candidate.current_recipe; b.display_name="Water Turbine G3 · Kaplan"
	world.industry.dirty=true; world.rebuild_navigation()
	return ""
