extends RefCounted
const Water = preload("res://scripts/water/surface_water.gd")
const NAMES := ["Test river", "Branching river", "Rain lake"]

static func create(kind: int):
	var sim := Water.new(40,56,2.0)
	for z in sim.height:
		for x in sim.width:
			var i := sim.index(x,z)
			if kind == 2:
				var radius := Vector2((x-19.5)/14.0,(z-27.5)/19.0).length()
				sim.bed[i] = maxf(0,(radius-0.30)*5.0)
				# Existing small lake; rainfall and runoff expand it naturally.
				sim.depth[i] = maxf(0,1.2-sim.bed[i])
			else:
				var longitudinal := (sim.height-1-z)*2.0*tan(deg_to_rad(3.0))
				var centre := 16.0 + 1.5*sin(z*0.095)
				var distance := absf(x-centre)
				if kind == 1:
					var split := clampf((z-15)*0.40,0,10)
					distance = minf(absf(x-(19.5-split)),absf(x-(19.5+split)))
				# 12m river bottom and rocky banks 2–5.5m above the bed.
				var bank := 0.0 if distance <= 3 else minf(5.5,(distance-3)*2)
				if kind == 0 and x > centre+3:
					# Raised natural levee with a lower floodplain beyond it.
					bank = 2.5 if x <= centre+5 else 0.15
				sim.bed[i] = longitudinal + bank
				sim.depth[i] = 0.65 if distance <= 3 else 0
				if z == 0 and distance <= 3: sim.sources[i] = 1.5
				if z == sim.height-1: sim.drains[i] = sim.bed[i]
	if kind == 2: sim.rain_mps = 60.0/1000/3600 # 60 mm/hour over the whole catchment.
	sim.quality.seed_loose(0.6)
	for cell in sim.sources: sim.quality.source_concentration[cell] = 0.015
	sim.seal_initial_state()
	return sim

static func breach(sim, kind: int) -> void:
	if kind == 2:
		# Player removes an east-bank strip; outlet descends beyond the lake.
		for x in range(20,40):
			for z in range(26,30):
				sim.set_bed(x,z,maxf(0.05,0.85-(x-20)*0.04))
		for z in range(26,30): sim.drains[sim.index(39,z)] = sim.bed[sim.index(39,z)]
	elif kind == 1:
		# A breached island opens a new route between the branches.
		for x in range(10,30):
			for z in range(32,35): sim.set_bed(x,z,(55-z)*2*tan(deg_to_rad(3))+0.05)
	else:
		for x in range(18,23):
			for z in range(25,29): sim.set_bed(x,z,(55-z)*2*tan(deg_to_rad(3))+0.05)

static func dam(sim, kind: int, crest_height: float) -> void:
	if kind == 2: return
	var z := 35
	for x in range(sim.width):
		var i: int = sim.index(x,z)
		# Seal the low river bed; banks remain physically able to overtop.
		var centre := 16.0+1.5*sin(z*0.095)
		var distance := absf(x-centre)
		if kind == 1:
			var split := clampf((z-15)*0.40,0,10)
			distance = minf(absf(x-(19.5-split)),absf(x-(19.5+split)))
		if distance <= 3:
			sim.set_barrier(x,z,false,(55-z)*2*tan(deg_to_rad(3))+crest_height if crest_height > 0 else -INF)
