extends RefCounted
## Goods use litres in the catalogue; all hydraulic accounting uses m³.
const M3_PER_GOOD := 0.001
const DRINK_M3 := 0.002
const CLEAN_LIMIT := 0.001 # kg/m³: gameplay untreated-water cutoff, not a health standard.
const AQUIFER_M3 := 100.0 # Finite shared 20×20 m groundwater parcel; no automatic recharge yet.
static func parcel(tile:Vector2i) -> String:
	return "%d:%d"%[floori(tile.x/10.0),floori(tile.y/10.0)]
static func pollution(sim,i:int) -> float:
	return sim.quality.pollutant[i]/maxf(sim.depth[i]*sim.cell_size*sim.cell_size,1e-20)
static func river_cell(world,tile:Vector2i,radius:int,required:float,clean:bool=true) -> int:
	var sim=world.surface_water
	if sim==null: return -1
	var best:=-1; var distance:=INF
	for z in range(tile.y-radius,tile.y+radius+1):
		for x in range(tile.x-radius,tile.x+radius+1):
			var local:=Vector2i(x,z)-Vector2i(16,0)
			if not sim.valid_cell(local.x,local.y): continue
			var i:int=sim.index(local.x,local.y)
			if sim.depth[i]<0.025 or sim.depth[i]*sim.cell_size*sim.cell_size<required: continue
			if clean and pollution(sim,i)>CLEAN_LIMIT: continue
			var d:=Vector2(tile-Vector2i(x,z)).length_squared()
			if d<distance: best=i; distance=d
	return best
static func source(world,b,amount:float) -> Dictionary:
	var mode:String=str(b.stats.get("water_source","auto"))
	var centre:Vector2i=b.tile+b.footprint()/2
	if mode!="groundwater":
		var i:=river_cell(world,centre,3,amount)
		if i>=0: return {"kind":"river","cell":i}
		# Preserve explicit legacy water outside the simulated catchment.
		for tile in world.water_tiles:
			if Vector2(tile-centre).length()<=3 and (world.surface_water==null or not world.GameWater.REGION.has_point(tile)): return {"kind":"legacy"}
		if mode=="river": return {}
		# Auto does not silently switch away from a polluted/dry river pump.
		if river_cell(world,centre,3,0,false)>=0: return {}
	var key:=parcel(b.tile)
	if AQUIFER_M3-float(world.groundwater_used.get(key,0))>=amount: return {"kind":"groundwater","parcel":key}
	return {}
static func pump(world,b,goods:float,commit:bool) -> bool:
	var volume:=goods*M3_PER_GOOD
	var s:=source(world,b,volume)
	if s.is_empty(): return false
	if not commit: return true
	if s.kind=="river":
		var taken:Dictionary=world.surface_water.withdraw(s.cell,volume)
		if taken.is_empty(): return false
		world.water_revision+=1
		world.GameWater.sync_wet(world)
	elif s.kind=="groundwater": world.groundwater_used[s.parcel]=float(world.groundwater_used.get(s.parcel,0))+volume
	else: world.legacy_water_withdrawn+=volume
	b.stats.water_source_active=s.kind
	b.stats.water_extracted_m3=float(b.stats.get("water_extracted_m3",0))+volume
	return true
static func legacy_bank(world,tile:Vector2i) -> bool:
	for offset in [Vector2i.UP,Vector2i.DOWN,Vector2i.LEFT,Vector2i.RIGHT]:
		var cell:Vector2i=tile+offset
		if world.water_tiles.has(cell) and (world.surface_water==null or not world.GameWater.REGION.has_point(cell)): return true
	return false
static func can_drink(world,tile:Vector2i) -> bool:
	return river_cell(world,tile,1,DRINK_M3)>=0 or legacy_bank(world,tile)
static func drink(world,tile:Vector2i) -> bool:
	var i:=river_cell(world,tile,1,DRINK_M3)
	if i<0:
		if not legacy_bank(world,tile): return false
		world.legacy_water_withdrawn+=DRINK_M3; return true
	world.surface_water.withdraw(i,DRINK_M3); world.water_revision+=1; world.GameWater.sync_wet(world)
	return true
static func emit(world,tile:Vector2i,kg:float) -> bool:
	var sim=world.surface_water
	if sim==null or not world.GameWater.REGION.has_point(tile): return false
	# Pollution remains in the emitting cell even if dry; runoff later carries it.
	var local:Vector2i=tile-world.GameWater.ORIGIN
	if not sim.quality.pollute(sim.index(local.x,local.y),kg): return false
	world.water_revision+=1
	return true
