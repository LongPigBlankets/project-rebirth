extends RefCounted
## Conservative height-field water. Units: metres, seconds, cubic metres.
## Local face acceleration with Manning friction, conservative donor limiting
## and CFL substeps. Flux follows hydraulic slope; no full momentum/advection model.
const Quality = preload("res://scripts/water/water_quality.gd")
var quality
var withdrawn_volume := 0.0
var dams: Array = []
var turbine_routes:Array=[]
var deliveries:Dictionary={}
var _turbine_rates:Array=[]
var _turbine_heads:Array=[]
var half_barriers: Dictionary = {} # Face key -> two independent one-metre crests.
var face_x := PackedFloat64Array()
var face_z := PackedFloat64Array()
var dt := STEP
const STEP := 0.2
const MAX_CELLS := 65536
var width: int
var height: int
var cell_size: float
var bed := PackedFloat64Array()
var depth := PackedFloat64Array()
var flow_x := PackedFloat64Array()
var flow_z := PackedFloat64Array()
# Crest elevation per east/south face. -INF means no barrier.
var crest_x := PackedFloat64Array()
var crest_z := PackedFloat64Array()
var sources: Dictionary = {} # Cell index -> m³/s, explicit external watershed input.
var drains: Dictionary = {} # Boundary cell index -> outlet sill elevation.
var rain_mps := 0.0
var roughness := 0.055
# Additional sub-cell head from the regional channel survey. The stand-alone
# solver uses the actual surface slope, as before.
var grade_x:=PackedFloat64Array()
var grade_z:=PackedFloat64Array()
var elapsed := 0.0
var pending := 0.0
var initial_volume := 0.0
var source_volume := 0.0
var rain_volume := 0.0
var drained_volume := 0.0
var terrain_revision := 0
var last_step_usec := 0
var _flux_x := PackedFloat64Array()
var _flux_z := PackedFloat64Array()
var _demand := PackedFloat64Array()
var _scale := PackedFloat64Array()

func _init(w: int = 1, h: int = 1, spacing: float = 2.0) -> void:
	assert(w > 0 and h > 0 and w * h <= MAX_CELLS and is_finite(spacing) and spacing > 0)
	width = w; height = h; cell_size = spacing
	quality = Quality.new(w*h)
	bed.resize(w*h); depth.resize(w*h); flow_x.resize(w*h); flow_z.resize(w*h)
	crest_x.resize(w*h); crest_z.resize(w*h); crest_x.fill(-INF); crest_z.fill(-INF)
	face_x.resize(w*h); face_z.resize(w*h)
	_flux_x.resize(w*h); _flux_z.resize(w*h); _demand.resize(w*h); _scale.resize(w*h)

func index(x: int, z: int) -> int: return z * width + x
func valid_cell(x: int, z: int) -> bool: return x >= 0 and z >= 0 and x < width and z < height
func surface(i: int) -> float: return bed[i] + depth[i]
func volume() -> float:
	var total := 0.0
	for d in depth: total += d * cell_size * cell_size
	return total
func balance_error() -> float: return volume() - (initial_volume + source_volume + rain_volume - drained_volume - withdrawn_volume)
func seal_initial_state() -> void: initial_volume = volume()
func velocity(i: int) -> Vector2:
	return Vector2(flow_x[i], flow_z[i]) / (cell_size * maxf(depth[i], 0.02))
func wet_cells(threshold: float = 0.1) -> Dictionary:
	var result := {}
	for z in height:
		for x in width:
			if depth[index(x,z)] >= threshold: result[Vector2i(x,z)] = true
	return result

func set_bed(x: int, z: int, elevation: float) -> bool:
	if not valid_cell(x,z) or not is_finite(elevation): return false
	# Earthwork conserves water locally. Raising wet ground lifts the surface;
	# subsequent steps redistribute it. Excavation creates storage, never water.
	bed[index(x,z)] = elevation; terrain_revision += 1
	return true

func set_barrier(x: int, z: int, east: bool, elevation: float) -> bool:
	if not valid_cell(x,z) or (east and x == width-1) or (not east and z == height-1): return false
	if not is_finite(elevation) and elevation != -INF: return false
	if east: crest_x[index(x,z)] = elevation
	else: crest_z[index(x,z)] = elevation
	terrain_revision += 1
	return true

func advance(seconds: float, max_steps: int = 64) -> int:
	if not is_finite(seconds) or seconds < 0: return 0
	pending += seconds
	var count := 0
	while pending + 1e-9 >= STEP and count < max_steps:
		_step(); pending = maxf(0, pending - STEP); count += 1
	return count

func _face_rate(a: int, b: int, crest: float, previous: float = 0.0, span: float = -1.0, grade: float = 0.0) -> float:
	return rate_between(surface(a),surface(b),maxf(bed[a],bed[b]),crest,previous,span,grade)

func rate_between(left:float,right:float,floor_level:float,crest:float,previous:float,span:float,grade:float) -> float:
	var difference:=left-right+grade
	if absf(difference) < 1e-12 and (grade_x.is_empty() or previous==0.): return 0.0
	var high:=left if difference>0 else right
	var sill:=maxf(floor_level,crest)
	var head:=maxf(0,high-sill)
	if head <= 0: return 0.0
	var width_m := cell_size if span < 0 else span
	# Local acceleration with semi-implicit Manning friction. Unlike the old
	# level-equalisation cap, steady discharge does not shrink with timestep.
	var rate := (previous + 9.81*width_m*head*dt*difference/cell_size)/(1+9.81*roughness*roughness*dt*absf(previous)/(width_m*pow(head,7.0/3.0)))
	# Surveyed low-gradient rivers need momentum through small opposing
	# ripples. Free overflow at a crest still follows the instantaneous head.
	if grade_x.is_empty() or crest>floor_level:
		rate = maxf(0,rate*signf(difference))*signf(difference)
	if crest > floor_level: rate = signf(rate)*minf(absf(rate),1.7*width_m*pow(head,1.5))
	return rate

func face_rate(a: int,b: int,east: bool) -> float:
	var crest: float = crest_x[a] if east else crest_z[a]
	var old: float = face_x[a] if east else face_z[a]
	var grade:=0.0 if grade_x.is_empty() else (grade_x[a] if east else grade_z[a])
	if half_barriers.is_empty(): return _face_rate(a,b,crest,old,-1.,grade)
	var halves: Array = half_barriers.get(str(a)+":"+str(int(east)),[])
	if halves.is_empty(): return _face_rate(a,b,crest,old,-1.,grade)
	var q := 0.0
	for value in halves:
		q += _face_rate(a,b,maxf(crest,float(value) if value!=null else -INF),old*0.5,cell_size*0.5,grade)
	return q

func withdraw(i: int,requested: float) -> Dictionary:
	if i<0 or i>=depth.size() or not is_finite(requested) or requested<=0: return {}
	var volume_before := depth[i]*cell_size*cell_size
	var taken := minf(requested,volume_before)
	if taken<=0: return {}
	var sediment: float = quality.suspended[i]*taken/volume_before
	var pollution: float = quality.pollutant[i]*taken/volume_before
	quality.drain(i,taken,volume_before)
	depth[i] -= taken/(cell_size*cell_size); withdrawn_volume += taken
	return {"volume":taken,"sediment":sediment,"pollutant":pollution}

func _step() -> void:
	var started := Time.get_ticks_usec()
	deliveries.clear()
	var remaining := STEP
	while remaining > 1e-10:
		var deepest := 0.05
		for level in depth: deepest=maxf(deepest,level)
		dt = minf(remaining,0.35*cell_size/sqrt(9.81*deepest))
		_substep()
		remaining -= dt
	last_step_usec = Time.get_ticks_usec()-started

func _substep() -> void:
	prepare_flux()
	commit_flux()
	finish_flux()

# Connected reaches first collect all demands, including shared faces,
# then commit transfers against the same donor-limited concentrations.
func prepare_flux() -> void:
	var area := cell_size * cell_size
	var rain_depth := maxf(0, rain_mps) * dt
	for i in depth.size(): depth[i] += rain_depth
	rain_volume += rain_depth * area * depth.size()
	for key in sources:
		var amount := float(sources[key]) * dt
		depth[int(key)] += amount / area; source_volume += amount
	quality.prepare(self)
	_demand.fill(0); _flux_x.fill(0); _flux_z.fill(0)
	for z in height:
		for x in width:
			var i := index(x,z)
			if x+1 < width and (depth[i]>0 or depth[i+1]>0):
				var q := face_rate(i,i+1,true); _flux_x[i] = q
				_demand[i if q >= 0 else i+1] += absf(q) * dt
			if z+1 < height and (depth[i]>0 or depth[i+width]>0):
				var q := face_rate(i,i+width,false); _flux_z[i] = q
				_demand[i if q >= 0 else i+width] += absf(q) * dt
	_turbine_rates.clear(); _turbine_heads.clear()
	for route in turbine_routes:
		var a:int=route.a; var b:int=route.b
		var tail:=maxf(surface(b),route.outlet)
		var head:=maxf(0,surface(a)-tail)
		var rate:=minf(route.capacity,0.62*PI*0.62*0.62*sqrt(2*9.81*head)) if surface(a)>route.inlet+0.1 else 0.0
		rate=minf(rate,maxf(0,surface(a)-route.inlet-.1)*area/dt)
		_turbine_rates.append(rate); _turbine_heads.append(head)
		_demand[a]+=rate*dt


func commit_flux() -> void:
	var area:=cell_size*cell_size
	for i in depth.size(): _scale[i] = minf(1, depth[i]*area / maxf(_demand[i],1e-30))
	flow_x.fill(0); flow_z.fill(0)
	# Rates and limiter use the same old state; face order cannot bias routing.
	for z in height:
		for x in width:
			var i := index(x,z)
			if x+1 < width: _transfer(i,i+1,_flux_x[i],true)
			if z+1 < height: _transfer(i,i+width,_flux_z[i],false)
	# Turbine withdrawals compete with every surface face for donor water.
	for r in turbine_routes.size():
		var route:Dictionary=turbine_routes[r]
		var a:int=route.a; var b:int=route.b
		var volume:float=_turbine_rates[r]*_scale[a]*dt
		var head:float=_turbine_heads[r]
		quality.transfer(a,b,volume)
		depth[a]-=volume/area; depth[b]+=volume/area
		var row:Dictionary=deliveries.get(int(route.id),{"volume":0.0,"energy_kj":0.0,"head":0.0})
		row.volume+=volume; row.energy_kj+=9.81*volume*head*route.efficiency; row.head=head
		deliveries[int(route.id)]=row

func finish_flux() -> void:
	var area:=cell_size*cell_size
	# Closed boundaries except explicitly declared one-way downstream exits.
	for key in drains:
		var i := int(key)
		var head := maxf(0, surface(i)-float(drains[key]))
		var amount := minf(depth[i]*area, 1.7*cell_size*pow(head,1.5)*dt)
		quality.drain(i,amount,depth[i]*area)
		depth[i] -= amount/area; drained_volume += amount
	quality.finish(self)
	elapsed += dt

func _transfer(a: int, b: int, raw: float, east: bool) -> void:
	var q := raw * _scale[a if raw >= 0 else b]
	var amount := q * dt / (cell_size*cell_size)
	if q!=0.: quality.transfer(a,b,q*dt)
	if east: face_x[a] = q
	else: face_z[a] = q
	depth[a] -= amount; depth[b] += amount
	if east: flow_x[a] += q*0.5; flow_x[b] += q*0.5
	else: flow_z[a] += q*0.5; flow_z[b] += q*0.5

func to_json() -> String:
	# Full-precision export for laboratory reports. Game saves use binary records.
	return JSON.stringify(to_dict(), "", true, true)

func to_dict() -> Dictionary:
	var barriers: Array = []
	for i in bed.size():
		if is_finite(crest_x[i]): barriers.append([i,0,crest_x[i]])
		if is_finite(crest_z[i]): barriers.append([i,1,crest_z[i]])
	return {"version":3,"withdrawn_volume":withdrawn_volume,"dams":dams.duplicate(true),"face_x":Array(face_x),"face_z":Array(face_z),"quality":quality.to_dict(),"width":width,"height":height,"cell_size":cell_size,
		"bed":Array(bed),"depth":Array(depth),"flow_x":Array(flow_x),"flow_z":Array(flow_z),"barriers":barriers,
		"sources":sources.duplicate(),"drains":drains.duplicate(),"rain_mps":rain_mps,"roughness":roughness,
		"elapsed":elapsed,"pending":pending,"initial_volume":initial_volume,"source_volume":source_volume,
		"rain_volume":rain_volume,"drained_volume":drained_volume,"terrain_revision":terrain_revision}

static func _number(value: Variant) -> bool:
	return (value is float or value is int) and is_finite(float(value))

static func from_dict(record: Dictionary):
	# Reject malformed saves atomically; never silently clamp away water.
	if record.get("version") != 1 and record.get("version") != 2 and record.get("version") != 3: return null
	for key in ["width","height","cell_size","elapsed","pending","initial_volume","source_volume","rain_volume","drained_volume","rain_mps","roughness","terrain_revision"]:
		if not _number(record.get(key)): return null
	var w := int(record.width); var h := int(record.height)
	if w != record.width or h != record.height or w <= 0 or h <= 0 or w*h > MAX_CELLS or record.cell_size <= 0: return null
	for key in ["elapsed","pending","initial_volume","source_volume","rain_volume","drained_volume","rain_mps","terrain_revision"]:
		if record[key] < 0: return null
	if record.roughness <= 0: return null
	for key in ["bed","depth"]:
		if not record.get(key) is Array or record[key].size() != w*h: return null
		for v in record[key]:
			if not _number(v) or (key == "depth" and v < -1e-10): return null
	var result = load("res://scripts/water/surface_water.gd").new(w,h,float(record.cell_size))
	result.bed = PackedFloat64Array(record.bed); result.depth = PackedFloat64Array(record.depth)
	for key in ["sources","drains"]:
		if not record.get(key) is Dictionary: return null
		for cell in record[key]:
			if not str(cell).is_valid_int(): return null
			var i := int(cell)
			if i < 0 or i >= w*h or not _number(record[key][cell]): return null
			if key == "sources" and record[key][cell] < 0: return null
			if key == "drains" and i%w != 0 and i%w != w-1 and i/w != 0 and i/w != h-1: return null
			result.get(key)[i] = float(record[key][cell])
	if not record.get("barriers") is Array: return null
	var seen := {}
	for row in record.barriers:
		if not row is Array or row.size()!=3: return null
		for v in row:
			if not _number(v): return null
		var i := int(row[0]); var axis := int(row[1])
		if i != row[0] or i < 0 or i >= w*h or (axis != row[1] or axis < 0 or axis > 1) or seen.has(str(i)+":"+str(axis)): return null
		if not result.set_barrier(i%w,i/w,axis==0,row[2]): return null
		seen[str(i)+":"+str(axis)] = true
	for key in ["elapsed","pending","initial_volume","source_volume","rain_volume","drained_volume","rain_mps","roughness","terrain_revision"]: result.set(key,record[key])
	for key in ["flow_x","flow_z","face_x","face_z"]:
		if record.has(key):
			if not record[key] is Array or record[key].size()!=w*h: return null
			for value in record[key]:
				if not _number(value): return null
			result.set(key,PackedFloat64Array(record[key]))
	if record.version >= 2:
		if not record.get("quality") is Dictionary: return null
		result.quality = Quality.restore(record.quality,w*h)
		if result.quality == null: return null
	if record.version>=3:
		if not _number(record.get("withdrawn_volume")) or record.withdrawn_volume<0: return null
		result.withdrawn_volume = record.withdrawn_volume
		if not record.get("dams") is Array: return null
		result.dams = record.dams.duplicate(true)
		if not preload("res://scripts/water/river_dams.gd").restore(result): return null
	if not is_finite(result.volume()): return null
	if absf(result.balance_error()) > maxf(0.0001,(result.initial_volume+result.source_volume+result.rain_volume)*1e-8): return null
	return result
