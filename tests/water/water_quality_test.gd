extends SceneTree
const W=preload("res://scripts/water/surface_water.gd")
const S=preload("res://scripts/water/water_scenarios.gd")
var checks:=0
var failures:=0
func check(ok: bool,label: String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func step(sim,seconds: float) -> void: sim.advance(seconds,ceili(seconds/W.STEP)+1)
func audit(sim,label: String) -> void:
	check(absf(sim.balance_error())<1e-6,label+" water budget")
	check(absf(sim.quality.balance_error())<1e-6,label+" sediment budget")
	for i in sim.depth.size():
		check(sim.quality.suspended[i]>=-1e-10 and sim.quality.settled[i]>=-1e-10,label+" nonnegative sediment")
		check(sim.quality.mixing[i]>=0 and sim.quality.mixing[i]<=1,label+" bounded mixing")
func _init() -> void: run.call_deferred()
func run() -> void:
	var s:=W.new(4,1); s.bed=PackedFloat64Array([0.3,0.2,0.1,0]); s.depth.fill(1); s.quality.suspended[0]=1; s.quality.initial_mass=1; s.quality.settling_speed=0; s.seal_initial_state()
	step(s,5); check(s.quality.suspended[1]>0 and s.quality.suspended[0]<1,"sediment advects downstream"); audit(s,"advection")
	s=W.new(4,4); s.depth.fill(1); s.quality.suspended.fill(0.5); s.quality.initial_mass=8; s.seal_initial_state(); step(s,40)
	check(s.quality.suspended[0]<0.45 and s.quality.settled[0]>0.05,"still water settles sediment")
	check(s.quality.mixing[0]==0,"still lake has no invented turbulence"); audit(s,"settling")
	s=W.new(4,4); s.depth.fill(1); s.quality.seed_loose(1); s.seal_initial_state(); s.quality.agitators[5]=1; step(s,8)
	check(s.quality.suspended[5]>0.2 and s.quality.mixing[5]>0.8,"wetted rotor resuspends loose bed sediment")
	var mixed:float=s.quality.mixing[5]; s.quality.agitators.clear(); step(s,10)
	check(s.quality.mixing[5]<mixed*0.01,"stopped rotor wake decays"); audit(s,"rotor")
	s=W.new(3,3); s.depth.fill(1); s.quality.agitators[4]=1; s.seal_initial_state(); step(s,8)
	check(s.quality.mixing[4]>0.8 and s.quality.mass()==0,"clear turbulent water remains sediment free"); audit(s,"clean rotor")
	s=W.new(3,8); s.sources[1]=1; s.drains[22]=0; s.quality.source_concentration[1]=0.2; s.seal_initial_state(); step(s,30)
	check(absf(s.quality.added_mass-6)<1e-8 and s.quality.discharged_mass>0,"source and outlet carry accounted sediment"); audit(s,"open budget")
	var loaded=W.from_dict(JSON.parse_string(s.to_json())); check(loaded!=null,"quality state round trip")
	if loaded!=null:
		step(s,5); step(loaded,5)
		var error:=0.0
		for i in s.depth.size(): error=maxf(error,absf(s.quality.suspended[i]-loaded.quality.suspended[i]))
		check(error<1e-12,"sediment continuation after load")
	var bad:Dictionary=s.to_dict(); bad.quality.suspended[0]+=2; check(W.from_dict(bad)==null,"corrupt sediment budget rejected")
	bad=s.to_dict(); bad.quality.mixing[0]=2; check(W.from_dict(bad)==null,"unbounded mixing rejected")
	var old:Dictionary=s.to_dict(); old.version=1; old.erase("quality"); loaded=W.from_dict(old)
	check(loaded!=null and loaded.quality.mass()==0,"v1 water saves migrate as clear water")
	s=S.create(1); step(s,30)
	var peak:=0.0
	for z in range(14,35):
		for x in range(10,30): peak=maxf(peak,s.quality.mixing[s.index(x,z)])
	check(peak>0.05,"river split generates current-shear mixing"); audit(s,"split")
	print("WATER_QUALITY_TEST: %d checks, %d failures; split mixing %.3f"%[checks,failures,peak]); quit(1 if failures else 0)
