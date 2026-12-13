extends SceneTree
const Water=preload("res://scripts/water/surface_water.gd")
const Motion=preload("res://scripts/water/water_surface_motion.gd")
var checks:=0
var failures:=0
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok:failures+=1;push_error(label)
func _init() -> void:run.call_deferred()
func run() -> void:
	var sim:=Water.new(12,16,1.0);sim.depth.fill(1);sim.seal_initial_state()
	var motion:=Motion.new();motion.configure(sim);motion.forcing_scale=0
	var centre:int=motion.width*16+12
	motion.elevation[centre]=.04;motion.advance(.5)
	check(absf(motion.elevation[centre+1])>.0001,"wave pulse propagates into adjacent water")
	var first:=0.0
	for h in motion.elevation:first+=absf(h)
	motion.advance(8)
	var later:=0.0
	for h in motion.elevation:later+=absf(h);check(is_finite(h) and absf(h)<=.091,"waves remain finite and bounded")
	check(later<first,"unforced wave dissipates")
	check(sim.volume()==192 and sim.balance_error()==0,"surface detail cannot alter hydraulic volume")
	# Compare transport against still foam, at the same decay rate.
	motion=Motion.new();sim.flow_z.fill(1);motion.configure(sim);motion.forcing_scale=0
	motion.foam[centre]=.5;motion.advance(1)
	var sum:=0.0;var moment:=0.0
	for i in motion.foam.size():sum+=motion.foam[i];moment+=motion.foam[i]*float(i/motion.width)*motion.spacing
	check(sum>0 and sum<.5,"foam persists while decaying")
	check(moment/sum>8.7,"foam travels downstream with measured current")
	# An impermeable bank reflects waves and prevents transfer to the next basin.
	sim.flow_z.fill(0)
	for x in sim.width:sim.set_barrier(x,7,false,3)
	motion=Motion.new();motion.configure(sim);motion.forcing_scale=0
	motion.elevation[motion.width*15+12]=.04;motion.advance(1)
	var leak:=0.0
	for z in range(16,motion.height):
		for x in motion.width:leak+=absf(motion.elevation[z*motion.width+x])
	check(leak<1e-9,"wave cannot cross closed dam face")
	sim.depth.fill(0);motion.configure(sim)
	for h in motion.elevation:check(h==0,"dry cells clear residual waves")
	# Still water has low-amplitude wind ripples and no spontaneous whitewater.
	sim=Water.new(12,16,1);sim.depth.fill(1);motion=Motion.new();motion.configure(sim);motion.advance(2)
	var peak:=0.0
	for h in motion.elevation:peak=maxf(peak,absf(h))
	check(peak<.005,"calm lake retains millimetric ripples")
	for f in motion.foam:check(f==0,"calm water does not invent froth")
	var queued:=Motion.new();queued.configure(sim);queued.advance(1,2)
	check(queued.steps==2 and queued.pending>.9,"surface-step budget preserves queued time")
	queued.advance(0)
	check(queued.steps==30 and absf(queued.pending)<1e-7,"surface backlog completes without discarding time")
	var paused:PackedFloat32Array=queued.elevation.duplicate();queued.advance(0)
	check(queued.elevation==paused,"surface simulation pauses with its clock")
	print("WATER_SURFACE_MOTION_TEST: %d checks, %d failures; lake peak %.5f m"%[checks,failures,peak]);quit(1 if failures else 0)
