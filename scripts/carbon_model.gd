extends Node3D
## The Carbon Source at work, posed from the saved progress of its recipe; no timers in the scene tree.
const MOVING:=["CarbonLoaderCrank","CarbonGrinderCrank","CarbonGearWheel","CarbonDrum","CarbonRollerFront","CarbonRollerBack"]
var parts:={}
func sync_work(progress:float, batches:int, duration:float, workers:int, active:bool) -> void:
	if not active or workers<1: return
	if parts.is_empty():
		for id in MOVING: parts[id]=find_child(id,true,false)
	if parts.values().has(null): return
	var cycle:=maxf(duration,1.0)
	var done:=clampf(progress,0,cycle)
	# A lone worker first winds the coal up to the hopper, then turns the drum. Two do both at once.
	# This never changes staffing, recipes or production rate.
	var loading:=float(batches)*cycle*.2+minf(done,cycle*.2)
	var milling:=float(batches)*cycle*.8+maxf(0,done-cycle*.2)
	if workers>1:
		loading=float(batches)*cycle+done
		milling=loading
	parts.CarbonLoaderCrank.rotation.x=fposmod(loading*.025,TAU)
	parts.CarbonGrinderCrank.rotation.x=fposmod(milling*.025,TAU)
	parts.CarbonGearWheel.rotation.x=fposmod(milling*.025*.62,TAU)
	# The gearbox turns the drum once for eight turns of the crank; the rollers run on its steel ring.
	parts.CarbonDrum.rotation.x=fposmod(milling*.025/8.,TAU)
	for id in ["CarbonRollerFront","CarbonRollerBack"]: parts[id].rotation.x=-fposmod(milling*.025/8.*5.,TAU)
