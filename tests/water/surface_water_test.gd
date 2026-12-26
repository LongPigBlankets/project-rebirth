extends SceneTree
const Water = preload("res://scripts/water/surface_water.gd")
const Scenarios = preload("res://scripts/water/water_scenarios.gd")
var checks := 0
var failures := 0
var report := {}
func check(ok: bool, label: String) -> void:
	checks += 1
	if not ok: failures += 1; push_error(label)
func run_for(sim, seconds: float) -> void: sim.advance(seconds,ceili(seconds/Water.STEP)+1)
func conserved(sim, label: String) -> void:
	check(absf(sim.balance_error()) < 1e-6, label+" volume balance")
	for d in sim.depth: check(d >= -1e-12 and is_finite(d), label+" nonnegative finite water")
func _init() -> void: run.call_deferred()
func run() -> void:
	# A sloping bed with a horizontal water surface must be exactly at rest.
	var s := Water.new(8,8)
	for i in s.bed.size(): s.bed[i] = (i%8)*0.1; s.depth[i] = 2-s.bed[i]
	s.seal_initial_state(); var before := s.depth.duplicate(); run_for(s,10)
	check(s.depth == before,"lake at rest on sloping terrain")
	conserved(s,"rest")
	# Surface slope drives flow downhill in both axes; no uphill dry-cell climb.
	s = Water.new(3,1)
	s.bed = PackedFloat64Array([2,1,0]); s.depth = PackedFloat64Array([1,0,0]); s.seal_initial_state()
	run_for(s,4)
	check(s.depth[2] > 0 and s.depth[0] < 1,"water descends terrain steps")
	conserved(s,"downhill")
	s = Water.new(2,1); s.bed[1] = 3; s.depth[0] = 1; s.seal_initial_state(); run_for(s,2)
	check(s.depth[1] == 0,"water cannot climb a dry bank above its surface")
	# Overtopping raised terrain is legitimate when hydraulic head exceeds it.
	s.depth[0] = 4; s.seal_initial_state(); run_for(s,2)
	check(s.depth[1] > 0,"water crosses raised ground only with sufficient head")
	conserved(s,"overtopped ground")
	# Dam retention, controlled overtopping, removal and donor exhaustion.
	s = Water.new(2,1); s.depth[0] = 1; s.set_barrier(0,0,true,2); s.seal_initial_state(); run_for(s,2)
	check(s.depth[1] == 0,"sealed dam retains water below crest")
	s.depth[0] = 3; s.seal_initial_state(); run_for(s,2)
	check(s.depth[1] > 0 and s.depth[0] >= 2,"dam overtops only above crest")
	var with_dam = Water.from_dict(JSON.parse_string(s.to_json()))
	check(with_dam != null and with_dam.crest_x[0] == 2,"dam barrier survives JSON round trip")
	s.set_barrier(0,0,true,-INF); run_for(s,20)
	check(absf(s.surface(0)-s.surface(1)) < 0.01,"dam removal drains towards equilibrium")
	conserved(s,"dam removal")
	s = Water.new(9,9); s.depth[40] = 8; s.seal_initial_state(); run_for(s,20); conserved(s,"burst")
	check(absf(s.depth[39]-s.depth[41]) < 1e-12 and absf(s.depth[31]-s.depth[49]) < 1e-12,"simultaneous fluxes preserve symmetry")
	# Every supported crest retains sub-crest water and permits overtopping.
	for crest_height in range(1,11):
		s = Water.new(2,1); s.depth[0] = crest_height-0.25; s.set_barrier(0,0,true,crest_height); s.seal_initial_state()
		run_for(s,1); check(s.depth[1] == 0,"retention at crest %d"%crest_height)
		s.depth[0] = crest_height+0.25; s.seal_initial_state(); run_for(s,1)
		check(s.depth[1] > 0 and s.depth[0] >= crest_height,"overtopping at crest %d"%crest_height)
		conserved(s,"crest %d"%crest_height)
	# An incomplete barrier cannot implicitly seal its unbuilt side routes.
	s = Water.new(3,3); s.depth[1] = 1; s.set_barrier(1,0,false,3); s.seal_initial_state(); run_for(s,5)
	check(s.depth[4] > 0 and s.depth[0] > 0,"water bypasses open dam ends")
	conserved(s,"side bypass")
	# Flow follows surface head even when bed slope points the other way.
	s = Water.new(2,1); s.bed[0] = 1; s.depth[0] = 0.2; s.depth[1] = 2; s.seal_initial_state(); run_for(s,0.2)
	check(s.flow_x[0] < 0,"backwater follows descending hydraulic surface")
	conserved(s,"backwater")
	# Two tributaries share one downstream river rather than duplicating flow.
	s = Water.new(9,10); s.bed.fill(5)
	for z in range(10):
		for x in range(9):
			var wet: bool = (abs(x-2)<=1 or abs(x-6)<=1) if z<3 else abs(x-4)<=3 if z<5 else abs(x-4)<=1
			if wet: s.bed[s.index(x,z)] = (9-z)*0.1
	s.sources[s.index(2,0)] = 1; s.sources[s.index(6,0)] = 1; s.drains[s.index(4,9)] = 0
	s.seal_initial_state(); run_for(s,40)
	check(s.drained_volume > 0 and s.depth[s.index(4,6)] > 0,"tributaries merge and discharge downstream")
	conserved(s,"confluence")
	# Rain is added to the complete catchment, including initially dry slopes.
	s = Water.new(6,6); s.rain_mps = 0.001; s.seal_initial_state(); run_for(s,20)
	check(absf(s.volume()-2.88)<1e-9,"rainfall area/time conversion")
	conserved(s,"rain")
	# Boundary input and actual drained volume, never an unaccounted depth cap.
	s = Water.new(4,8); s.sources[1] = 2; s.drains[29] = 0; s.seal_initial_state(); run_for(s,30)
	check(s.drained_volume > 0 and absf(s.source_volume-60)<1e-8,"source/outlet budget")
	conserved(s,"open system")
	# Bed edits preserve the water present, raising or lowering its surface.
	var v := s.volume(); s.set_bed(1,3,5); s.set_bed(2,3,-2)
	check(absf(s.volume()-v)<1e-9,"terrain edits do not create or delete water")
	check(not s.set_bed(-1,2,0) and not s.set_bed(1,2,NAN),"bad terrain edits rejected")
	# Fixed-step backlog and round trip must agree with uninterrupted simulation.
	s.advance(0.33,1)
	var restored = Water.from_dict(JSON.parse_string(s.to_json()))
	check(restored != null,"save with fractional pending time restores")
	if restored != null:
		s.advance(10,100); restored.advance(10,100)
		var largest := 0.0
		for i in s.depth.size(): largest = maxf(largest,absf(s.depth[i]-restored.depth[i]))
		print("ROUNDTRIP maximum depth difference: ",largest,"; pending difference: ",s.pending-restored.pending)
		check(largest < 1e-12 and absf(s.pending-restored.pending)<1e-12,"equivalent continuation after JSON round trip")
	conserved(s,"roundtrip")
	var bad := s.to_dict(); bad.depth[0] = -1; check(Water.from_dict(bad) == null,"negative saved water rejected")
	bad = s.to_dict(); bad.width = 1e9; check(Water.from_dict(bad) == null,"oversized saved grid rejected")
	bad = s.to_dict(); bad.depth[0] += 1; check(Water.from_dict(bad) == null,"corrupt volume budget rejected")
	bad = s.to_dict(); bad.drains = {5:0}; check(Water.from_dict(bad) == null,"interior boundary drain rejected")
	bad = s.to_dict(); bad.barriers = [[3,0,2]]; check(Water.from_dict(bad) == null,"out-of-grid face rejected")
	var a := Water.new(6,6); a.depth[0] = 2; a.seal_initial_state()
	var b = Water.from_dict(a.to_dict())
	a.advance(10,2)
	while a.pending+1e-9 >= Water.STEP: a.advance(0,2)
	b.advance(10,100)
	check(a.depth == b.depth and absf(a.elapsed-10)<1e-9,"frame budget retains all pending time")
	# End-to-end scenario tests measure water off the original river mask.
	var started := Time.get_ticks_usec()
	s = Scenarios.create(0); run_for(s,50)
	var floodplain_before := zone_volume(s,23,39,20,48)
	check(floodplain_before < 0.001,"intact river bank keeps floodplain dry")
	var river_volume := s.volume(); Scenarios.breach(s,0)
	check(absf(s.volume()-river_volume)<1e-8,"bank breach preserves stored volume")
	run_for(s,80)
	var diverted := zone_volume(s,23,39,20,48)
	check(diverted > 1,"bank breach diverts flow into previously dry floodplain")
	check(s.drained_volume > 0,"sloping river reaches downstream boundary")
	conserved(s,"river breach")
	report.river = {"diverted_m3":diverted,"outflow_m3":s.drained_volume,"balance_m3":s.balance_error()}
	var clone = Water.from_dict(JSON.parse_string(s.to_json()))
	check(clone != null and equivalent_beds(clone,s),"breached terrain survives save/load")
	s = Scenarios.create(1); run_for(s,100)
	var left := zone_volume(s,0,19,40,56); var right := zone_volume(s,20,40,40,56)
	check(left > 1 and right > 1 and absf(left-right)<1e-6,"river feeds both symmetric downstream branches")
	# Block one arm. Its stored volume/head must increase independently.
	for x in range(0,20): s.set_barrier(x,35,false,10)
	run_for(s,60)
	check(zone_volume(s,0,20,28,36)>zone_volume(s,20,40,28,36),"obstructed branch backs up while other arm flows")
	conserved(s,"branches")
	report.branches = {"left_m3":left,"right_m3":right,"outflow_m3":s.drained_volume,"balance_m3":s.balance_error()}
	s = Scenarios.create(2); var start_volume := s.volume(); run_for(s,120)
	check(s.volume() > start_volume and s.rain_volume > 0 and s.source_volume == 0,"rain alone accumulates in closed lake catchment")
	check(s.drained_volume == 0,"closed lake has no invisible outlet")
	var catchment_gain := s.volume()-start_volume
	Scenarios.breach(s,2); run_for(s,140)
	check(s.drained_volume > 1,"breached lake bank creates downstream drainage")
	conserved(s,"lake breach")
	report.lake = {"rain_gain_m3":catchment_gain,"drained_m3":s.drained_volume,"balance_m3":s.balance_error()}
	report.scenario_test_wall_seconds = (Time.get_ticks_usec()-started)/1e6
	report.grid = [40,56]; report.step_seconds = Water.STEP; report.checks = checks; report.failures = failures
	var file := FileAccess.open("/tmp/rebirth-water-tests.json",FileAccess.WRITE); file.store_string(JSON.stringify(report,"  "))
	print("SURFACE_WATER_TEST: %d checks, %d failures\n%s" % [checks,failures,JSON.stringify(report)])
	quit(1 if failures else 0)
func zone_volume(sim, x0: int, x1: int, z0: int, z1: int) -> float:
	var total := 0.0
	for z in range(z0,z1):
		for x in range(x0,x1): total += sim.depth[sim.index(x,z)]*sim.cell_size*sim.cell_size
	return total

func equivalent_beds(a,b) -> bool:
	for i in a.bed.size():
		if absf(a.bed[i]-b.bed[i])>1e-12: return false
	return true
