extends Node3D
## Presentation-only drive phases; no timers or simulation work in the scene tree.
var loader: Node3D
var grinder: Node3D
var pinion: Node3D
var coal_flow:Node3D
const Flow=preload("res://scripts/carbon_flow_visual.gd")
func sync_work(progress:float, batches:int, duration:float, workers:int, active:bool) -> void:
	if not active or workers<1:
		if coal_flow!=null:coal_flow.visible=false
		return
	if loader==null:
		loader=find_child("CarbonLoaderCrank",true,false)
		grinder=find_child("CarbonGrinderCrank",true,false)
		pinion=find_child("CarbonMillPinion",true,false)
	if loader==null or grinder==null or pinion==null: return
	var cycle:=maxf(duration,1.0)
	var done:=clampf(progress,0,cycle)
	# A solo operator alternates between hopper loading and grinding. Two may
	# assist concurrently. This never changes staffing, recipes or production rate.
	var loading:=float(batches)*cycle*.2+minf(done,cycle*.2)
	var milling:=float(batches)*cycle*.8+maxf(0,done-cycle*.2)
	if workers>1:
		loading=float(batches)*cycle+done
		milling=loading
	loader.rotation.x=fposmod(loading*.025,TAU)
	grinder.rotation.x=fposmod(milling*.025,TAU)
	pinion.rotation.x=-grinder.rotation.x

	# Only revised assets expose these markers; installed predecessors keep their old behaviour.
	if coal_flow==null:
		var surface:=find_child("CoalFlowSurface",true,false) as Node3D
		var drop:=find_child("CoalDrop",true,false) as Node3D
		if surface!=null and drop!=null:
			coal_flow=Flow.new();coal_flow.name="CarbonFlow";add_child(coal_flow)
			coal_flow.setup(surface.position,drop.position)
	if coal_flow!=null:
		coal_flow.sample((float(batches)*cycle+done)*.025,workers>1 or done<cycle*.2,workers>1 or done>=cycle*.2)
