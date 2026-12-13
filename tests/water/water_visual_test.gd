extends SceneTree
const W=preload("res://scripts/water/surface_water.gd")
const V=preload("res://scripts/water/water_visual_scenarios.gd")
const G=preload("res://scripts/water/water_surface_geometry.gd")
var checks:=0
var failures:=0
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1;push_error(label)
func _init() -> void: run.call_deferred()
func run() -> void:
	var sim:=W.new(5,10,1);sim.depth.fill(1);sim.sources[2]=.15;sim.drains[47]=0
	sim.quality.source_pollution_concentration[2]=.22;sim.seal_initial_state();sim.advance(8,50)
	check(absf(sim.quality.pollution_added-.15*.22*8)<1e-10,"effluent mass uses actual CFL elapsed time")
	check(absf(sim.source_volume-.15*8)<1e-10,"outlet water accounted")
	check(sim.quality.pollutant[7]>0,"plume advects away from source")
	check(absf(sim.balance_error())<1e-8 and absf(sim.quality.pollution_balance())<1e-8,"source/transport/drain budgets")
	var loaded=W.from_dict(JSON.parse_string(sim.to_json()))
	check(loaded!=null,"effluent source survives save/load")
	if loaded!=null:
		sim.advance(2,20);loaded.advance(2,20)
		for i in sim.depth.size(): check(absf(sim.quality.pollutant[i]-loaded.quality.pollutant[i])<1e-12,"deterministic tracer resume")
	var bad:Dictionary=sim.to_dict();bad.quality.source_pollution_concentration={"2":-1};check(W.from_dict(bad)==null,"reject negative outlet concentration")
	bad=sim.to_dict();bad.quality.source_pollution_concentration={"100":1};check(W.from_dict(bad)==null,"reject out-of-grid outlet")
	var old:Dictionary=sim.to_dict();old.quality.version=2;old.quality.erase("source_pollution_concentration")
	loaded=W.from_dict(old);check(loaded!=null and loaded.quality.source_pollution_concentration.is_empty(),"old quality saves remain supported")
	var before:float=sim.quality.pollution_added;sim.quality.source_pollution_concentration.clear();sim.advance(2,20)
	check(sim.quality.pollution_added==before,"stopped pollution source adds no mass while water flushes")
	var record:=V.create(0);sim=record.sim
	var before_bed:PackedFloat64Array=sim.bed.duplicate();var before_depth:PackedFloat64Array=sim.depth.duplicate()
	for z in sim.height+1:
		for x in sim.width+1:
			var p:=G.node(sim,x,z,{})
			check(absf(p.x-x)<.15 and absf(p.z-z)<.15,"shore reconstruction stays in bounded cell neighbourhood")
	check(sim.bed==before_bed and sim.depth==before_depth,"presentation never changes physical terrain or water")
	var clipped:=G.clip([Vector3(0,-1,0),Vector3(1,1,0),Vector3(0,-1,1)],[0.0,0.0,0.0])
	check(clipped.size()==4,"shore triangle clips into wet quadrilateral")
	for p in clipped: check(p[0].x<.5 and absf(p[0].y-.012)<1e-8,"clipped shoreline stays at level and above bed")
	sim.advance(24,150)
	var lateral:=0.0;var mixing:=0.0
	for z in range(20,46):
		for x in range(13,25):
			var i:int=sim.index(x,z);lateral=maxf(lateral,absf(sim.velocity(i).x));mixing=maxf(mixing,sim.quality.mixing[i])
	var unobstructed=V.create(0,false).sim;unobstructed.advance(24,150)
	var obstruction_effect:=0.0
	for z in range(20,46):
		for x in range(13,25):
			var i:int=sim.index(x,z)
			obstruction_effect+=(sim.velocity(i)-unobstructed.velocity(i)).length()
	check(obstruction_effect>1.0,"obstacles change flow compared with identical unobstructed meander")
	check(lateral>.05,"rock / log obstacles generate measured lateral diversion")
	check(mixing>.1,"obstacle shear produces froth-driving mixing")
	check(absf(sim.balance_error())<1e-7,"obstacle routing conserves water")
	for kind in [1,2]:
		sim=V.create(kind).sim;sim.advance(3,20)
		var centre:int=sim.index(18,31)
		check(sim.velocity(centre).length()<.1,"lake / reservoir centre remains calm")
	for kind in [3,4,5]:
		sim=V.create(kind).sim;sim.advance(4,25)
		check(absf(sim.quality.pollution_added-.15*[.10,.22,.65][kind-3]*4)<1e-10,"each outlet class has declared load")
		check(absf(sim.quality.pollution_balance())<1e-8,"comparison outlet conserves pollutant")
	print("WATER_VISUAL_TEST: %d checks, %d failures; lateral %.3f m/s, mixing %.3f"%[checks,failures,lateral,mixing]);quit(1 if failures else 0)
