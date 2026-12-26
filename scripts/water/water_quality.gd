extends RefCounted
## Suspended sediment in kg, settled/loose sediment in kg, turbulence in [0,1].
## Turbulence is a local mixing indicator, not a resolved vorticity simulation.
var pollutant := PackedFloat64Array()
var pollutant_concentration := PackedFloat64Array()
var pollution_added := 0.0
var pollution_discharged := 0.0
var suspended := PackedFloat64Array()
var settled := PackedFloat64Array()
var mixing := PackedFloat64Array()
var concentration := PackedFloat64Array()
var source_pollution_concentration: Dictionary = {} # kg/m³, accounted external effluent.
var source_concentration: Dictionary = {} # kg/m³, external sediment input.
var agitators: Dictionary = {} # cell -> [0,1], powered rotor/outlet mixing.
var initial_mass := 0.0
var added_mass := 0.0
var discharged_mass := 0.0
var settling_speed := 0.004 # m/s; illustrative fine-sediment class.
var erosion_rate := 0.008 # kg/m²/s at full excess shear, limited by loose stock.
func _init(count: int = 1) -> void:
	for field in ["suspended","settled","mixing","concentration","pollutant","pollutant_concentration"]:
		var a := PackedFloat64Array(); a.resize(count); set(field,a)
func seed_loose(kg_per_cell: float) -> void:
	settled.fill(kg_per_cell); initial_mass = mass()
func mass() -> float:
	var total := 0.0
	for i in suspended.size(): total += suspended[i]+settled[i]
	return total
func balance_error() -> float: return mass()-(initial_mass+added_mass-discharged_mass)
func pollute(i: int,kg: float) -> bool:
	if i<0 or i>=pollutant.size() or not is_finite(kg) or kg<=0: return false
	pollutant[i]+=kg; pollution_added+=kg
	return true
func pollution_balance() -> float:
	var total := 0.0
	for kg in pollutant: total+=kg
	return total-(pollution_added-pollution_discharged)
func prepare(sim) -> void:
	var area: float = sim.cell_size*sim.cell_size
	for key in sim.sources:
		var amount: float = sim.sources[key]*sim.dt*float(source_concentration.get(key,0))
		suspended[int(key)] += amount; added_mass += amount
		var waste:float=sim.sources[key]*sim.dt*float(source_pollution_concentration.get(key,0))
		if waste>0: pollute(int(key),waste)
	for i in suspended.size():
		concentration[i] = suspended[i]/maxf(sim.depth[i]*area,1e-30)
		pollutant_concentration[i] = pollutant[i]/maxf(sim.depth[i]*area,1e-30)
func transfer(a: int,b: int,volume: float) -> void:
	# Concentrations are frozen before ANY face transfer. Water donor limiting
	# therefore also bounds the sum of sediment leaving a donor this step.
	var donor := a if volume >= 0 else b
	var moved := volume*concentration[donor]
	suspended[a] -= moved; suspended[b] += moved
	var dirt := volume*pollutant_concentration[donor]
	pollutant[a] -= dirt; pollutant[b] += dirt
func drain(i: int,volume: float,water_volume: float) -> void:
	var removed := minf(suspended[i],suspended[i]*volume/maxf(water_volume,1e-30))
	suspended[i] -= removed; discharged_mass += removed
	var dirt := minf(pollutant[i],pollutant[i]*volume/maxf(water_volume,1e-30))
	pollutant[i] -= dirt; pollution_discharged += dirt
func finish(sim) -> void:
	var area: float = sim.cell_size*sim.cell_size
	for z in sim.height:
		for x in sim.width:
			var i: int = sim.index(x,z)
			var velocity: Vector2 = sim.velocity(i)
			var shear := 0.0
			for offset in [Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP]:
				if sim.valid_cell(x+offset.x,z+offset.y):
					var j: int = sim.index(x+offset.x,z+offset.y)
					if sim.depth[j] > 0.02: shear = maxf(shear,(velocity-sim.velocity(j)).length()/sim.cell_size)
			var stirring := float(agitators.get(i,0)) if sim.depth[i]>0.025 else 0.0
			var target := clampf(shear*0.75+stirring,0,1) if sim.depth[i]>0.025 else 0.0
			mixing[i] = lerpf(mixing[i],target,1-exp(-sim.dt*1.5))
			var erosion := minf(settled[i],erosion_rate*area*sim.dt*maxf(0,velocity.length()-0.25+mixing[i]*2)) if sim.depth[i]>0.025 else 0.0
			settled[i] -= erosion; suspended[i] += erosion
			var fraction := 1.0 if sim.depth[i]<0.002 else clampf(settling_speed*sim.dt/maxf(sim.depth[i],0.002)*(1-mixing[i]*0.9),0,1)
			var deposit := maxf(0,suspended[i])*fraction
			suspended[i] -= deposit; settled[i] += deposit
func kg_per_m3(sim,i: int) -> float:
	return maxf(0,suspended[i])/maxf(sim.depth[i]*sim.cell_size*sim.cell_size,1e-30) if sim.depth[i]>0.002 else 0.0
func to_dict() -> Dictionary:
	return {"version":3,"source_pollution_concentration":source_pollution_concentration.duplicate(),"pollutant":Array(pollutant),"pollution_added":pollution_added,"pollution_discharged":pollution_discharged,"suspended":Array(suspended),"settled":Array(settled),"mixing":Array(mixing),"initial_mass":initial_mass,"added_mass":added_mass,"discharged_mass":discharged_mass,"source_concentration":source_concentration.duplicate(),"agitators":agitators.duplicate(),"settling_speed":settling_speed,"erosion_rate":erosion_rate}
static func restore(data: Dictionary,count: int):
	if data.get("version") != 1 and data.get("version") != 2 and data.get("version") != 3: return null
	var result = load("res://scripts/water/water_quality.gd").new(count)
	for key in ["suspended","settled","mixing"]:
		if not data.get(key) is Array or data[key].size()!=count: return null
		for value in data[key]:
			if not (value is int or value is float) or not is_finite(value) or value < -1e-10 or (key=="mixing" and value>1): return null
		result.set(key,PackedFloat64Array(data[key]))
	for key in ["initial_mass","added_mass","discharged_mass","settling_speed","erosion_rate"]:
		var value: Variant = data.get(key)
		if not (value is int or value is float) or not is_finite(value) or value<0: return null
		result.set(key,value)
	var dictionaries: Array=["source_concentration","agitators"]
	if data.version>=3: dictionaries.append("source_pollution_concentration")
	for key in dictionaries:
		if not data.get(key) is Dictionary: return null
		for cell in data[key]:
			if not str(cell).is_valid_int() or int(cell)<0 or int(cell)>=count: return null
			var v: Variant = data[key][cell]
			if not (v is int or v is float) or not is_finite(v) or v<0 or (key=="agitators" and v>1): return null
			result.get(key)[int(cell)] = float(v)
	if not is_finite(result.mass()) or absf(result.balance_error())>maxf(1e-7,result.mass()*1e-8): return null
	if data.version>=2:
		if not data.get("pollutant") is Array or data.pollutant.size()!=count: return null
		for v in data.pollutant:
			if not (v is int or v is float) or not is_finite(v) or v< -1e-10: return null
		result.pollutant = PackedFloat64Array(data.pollutant)
		for key in ["pollution_added","pollution_discharged"]:
			var v: Variant=data.get(key)
			if not (v is int or v is float) or not is_finite(v) or v<0: return null
			result.set(key,v)
		if absf(result.pollution_balance())>maxf(1e-7,result.pollution_added*1e-8): return null
	return result
