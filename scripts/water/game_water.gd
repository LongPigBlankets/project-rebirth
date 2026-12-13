extends RefCounted
## First game integration: bounded 40×200 m corridor around the existing river.
const Water = preload("res://scripts/water/surface_water.gd")
const ORIGIN := Vector2i(16,0)
const SIZE := Vector2i(20,100)
const REGION := Rect2i(ORIGIN,SIZE)

static func enable(world) -> bool:
	if world.surface_water != null: return false
	var sim := Water.new(SIZE.x,SIZE.y,2)
	for z in SIZE.y:
		for x in SIZE.x:
			var tile := ORIGIN+Vector2i(x,z); var i := sim.index(x,z)
			var ground: float = world.Elevation.level(world.terrain_heights,tile)
			# Gentle existing-map fall avoids raising the camp or moving its bridge.
			# The separate western test reach retains its 3-degree slope.
			sim.bed[i] = ground
			if world.water_tiles.has(tile):
				sim.bed[i] = -0.95-z*0.001
				sim.depth[i] = 0.65
				if z == 0: sim.sources[i] = 0.35
			if z == SIZE.y-1: sim.drains[i] = sim.bed[i]
	sim.quality.seed_loose(0.5)
	for cell in sim.sources: sim.quality.source_concentration[cell] = 0.015
	sim.seal_initial_state(); world.surface_water = sim; world.water_revision += 1
	sync_bed(world); world.rebuild_navigation()
	return true

static func advance(world,calendar_seconds: float) -> void:
	if world.surface_water == null: return
	var sim = world.surface_water
	# Move legacy/deferred surface-water emissions into the authoritative field once.
	for tile in world.cells:
		if not REGION.has_point(tile): continue
		var cell:Dictionary=world.cells[tile]
		var kg:float=float(cell.get("pollution_fields",{}).get("surface_water",0))
		if kg>0 and world.WaterSupply.emit(world,tile,kg): cell.pollution_fields.surface_water=0.0
	preload("res://scripts/water/hydro_power.gd").prepare(world)
	sim.quality.agitators.clear()
	for b in world.buildings:
		if b.kind not in ["water_wheel","hydro_turbine","kaplan_turbine"] or not world.usable_building(b) or not b.enabled or b.mode!="production": continue
		# Only operating, wetted machines can agitate. No sediment source is minted.
		if not b.stats.get("power_running",false): continue
		var centre: Vector2i = b.tile+world.Industry.rotate(Vector2i(0,1 if b.kind=="water_wheel" else 3),b.quarter_turns,Vector2i(3,3))-ORIGIN
		for z in range(centre.y-2,centre.y+3):
			for x in range(centre.x-2,centre.x+3):
				if sim.valid_cell(x,z) and sim.depth[sim.index(x,z)]>0.025: sim.quality.agitators[sim.index(x,z)] = 0.9*exp(-Vector2(x-centre.x,z-centre.y).length_squared()/2.0)
	# Water runs on physical/display seconds at 1×; settlement calendar is accelerated.
	# Deterministic conversion, same pause/speed factor, no per-frame discarded time.
	if sim.advance(calendar_seconds/Definitions.GAME_SECONDS_PER_REAL_SECOND,64)>0:
		for b in world.buildings:
			if b.kind not in ["hydro_turbine","kaplan_turbine"]: continue
			var delivery:Dictionary=sim.deliveries.get(b.id,{"volume":0.0,"energy_kj":0.0,"head":0.0})
			b.stats.hydro_kw=delivery.energy_kj/sim.STEP
			b.stats.hydro_flow_m3s=delivery.volume/sim.STEP; b.stats.hydro_head_m=delivery.head
		world.water_revision += 1
		sync_wet(world)

static func sync_bed(world) -> void:
	for z in SIZE.y:
		for x in SIZE.x: world.terrain_heights[ORIGIN+Vector2i(x,z)] = world.surface_water.bed[z*SIZE.x+x]

static func sync_wet(world) -> void:
	var sim = world.surface_water
	var changed := false
	for z in SIZE.y:
		for x in SIZE.x:
			var tile := ORIGIN+Vector2i(x,z)
			var wet: bool = sim.depth[sim.index(x,z)]>=0.1
			if wet == world.water_tiles.has(tile): continue
			changed = true
			if wet: world.water_tiles[tile] = true
			else: world.water_tiles.erase(tile)
	# Existing navigation preserves buildings/bridge occupancy and invalidates
	# snapshots; movement revalidates segments instead of walking into new water.
	if changed: world.rebuild_navigation()

static func edit(world,tile: Vector2i,delta: float) -> bool:
	if world.surface_water == null or not REGION.has_point(tile) or delta not in [-0.5,0.5]: return false
	# Terrain edits cannot move building foundations or occupied cells.
	for b in world.buildings:
		if Rect2i(b.tile-Vector2i.ONE,b.footprint()+Vector2i(2,2)).has_point(tile): return false
	for dam in world.surface_water.dams:
		for face in preload("res://scripts/water/river_dams.gd").keys(world.surface_water,dam):
			var i:=int(face[0].get_slice(":",0))
			var foundation:=ORIGIN+Vector2i(i%SIZE.x,i/SIZE.x)
			if tile==foundation or tile==foundation+(Vector2i.RIGHT if dam.east else Vector2i.DOWN): return false
	for person in world.settlers:
		if Definitions.world_tile(person.position) == tile: return false
	var local := tile-ORIGIN; var sim = world.surface_water
	var y: float = sim.bed[sim.index(local.x,local.y)]+delta
	if y < -10 or y > 10: return false
	sim.set_bed(local.x,local.y,y)
	world.terrain_heights[tile] = y
	world.water_revision += 1
	sync_wet(world); world.rebuild_navigation()
	return true

static func sample(sim,position: Vector3) -> Dictionary:
	if sim == null: return {}
	var tile := Vector2i(floori(position.x/2),floori(position.z/2))-ORIGIN
	if not sim.valid_cell(tile.x,tile.y): return {}
	var i: int = sim.index(tile.x,tile.y)
	return {"bed":sim.bed[i],"surface":sim.surface(i),"depth":sim.depth[i],"velocity":sim.velocity(i),"sediment_mg_l":sim.quality.kg_per_m3(sim,i)*1000}

static func frame(world) -> Dictionary:
	if world.surface_water == null: return {}
	var s = world.surface_water
	return {"revision":world.water_revision,"bed":s.bed.duplicate(),"depth":s.depth.duplicate(),"flow_x":s.flow_x.duplicate(),"flow_z":s.flow_z.duplicate(),"mixing":s.quality.mixing.duplicate(),"suspended":s.quality.suspended.duplicate(),"elapsed":s.elapsed,"terrain_revision":s.terrain_revision,"rain_mps":s.rain_mps,"volume":s.volume(),"balance":s.balance_error(),"sediment_balance":s.quality.balance_error(),"pollutant":s.quality.pollutant.duplicate(),"pollution_balance":s.quality.pollution_balance(),"dams":s.dams.duplicate(true),"turbine_routes":s.turbine_routes.duplicate(true)}

static func display_model(record: Dictionary):
	var sim := Water.new(SIZE.x,SIZE.y,2)
	for key in ["bed","depth","flow_x","flow_z","elapsed","terrain_revision"]: sim.set(key,record[key])
	sim.turbine_routes=record.get("turbine_routes",[]).duplicate(true)
	sim.dams = record.get("dams",[]).duplicate(true)
	preload("res://scripts/water/river_dams.gd").restore(sim)
	sim.quality.pollutant = record.get("pollutant",sim.quality.pollutant)
	sim.quality.mixing = record.mixing; sim.quality.suspended = record.suspended
	return sim
