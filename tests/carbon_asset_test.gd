extends SceneTree
## The salvaged machines beside the Process Chamber: the Carbon Source's great drum and the silo Injection Lance on 12 x 20 m, and
## the Heat Source's fire tunnel on 20 x 14 m. They fill their plots, keep their ports, and move only while they work.
const Steel=preload("res://scripts/steel_factory.gd")
const Power=preload("res://scripts/power_factory.gd")
const RANGES:={"near":[0.,40.],"medium":[40.,100.],"far":[100.,0.]}
const MOVING:={"carbon_feeder":["CarbonLoaderCrank","CarbonGrinderCrank","CarbonGearWheel","CarbonDrum","CarbonRollerFront","CarbonRollerBack"],
	"injection_lance":["BellowsBoardA","BellowsBoardB","BellowsLeatherA","BellowsLeatherB","BellowsRodA","BellowsRodB","BellowsBeam","BellowsFlywheel","BellowsCrankRod","LanceCarriage","LanceWheel"],
	"heat_source":["HeatSkip","HeatLoad","HeatCable","HeatLever","HeatRatchet","HeatCrank","HeatFanA","HeatFanB","HeatGate","HeatWeight"]}
const HALF:={"carbon_feeder":Vector2(6,10),"injection_lance":Vector2(6,10),"heat_source":Vector2(10,7)}
const MOST:={"near":116000,"medium":44500,"far":13000}
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func within(node:Node3D,root_node:Node3D) -> Transform3D:
	var t:=node.transform; var parent:=node.get_parent()
	while parent!=null and parent!=root_node: t=(parent as Node3D).transform*t; parent=parent.get_parent()
	return t
func level_of(mesh:Node) -> String: return str(mesh.name).get_slice("_",str(mesh.name).get_slice_count("_")-1)
## Every corner of the machine at one distance, as it stands now.
func corners(model:Node3D,level:String) -> PackedVector3Array:
	var all:=PackedVector3Array()
	for mesh:MeshInstance3D in model.find_children("*_"+level,"MeshInstance3D",true,false): all.append_array(within(mesh,model)*mesh.mesh.get_faces())
	return all
func fits(model:Node3D,kind:String,label:String) -> float:
	var box:=AABB(Vector3.ZERO,Vector3.ZERO)
	for v in corners(model,"near"): box=box.expand(v)
	var half:Vector2=HALF[kind]; expect(box.position.x>=-half.x-.005 and box.end.x<=half.x+.005 and box.position.z>=-half.y-.005 and box.end.z<=half.y+.005 and box.position.y>=-.005,"%s stays on its plot: %s"%[label,box])
	expect(box.size.x>half.x*1.9 and box.size.z>half.y*1.9 and is_equal_approx(half.x,Definitions.BUILDINGS[kind].size.x) and is_equal_approx(half.y,Definitions.BUILDINGS[kind].size.y),"%s fills it"%label)
	return box.end.y
func look(kind:String,model:Node3D,twin:Node3D) -> void:
	for id in MOVING[kind]: expect(model.find_child(id,true,false)!=null,"%s has %s"%[kind,id])
	var height:=fits(model,kind,kind); expect(height>=8. and height<=preload("res://scripts/building_height.gd").of(kind)+.05,"%s stands as tall as the game thinks: %.2f"%[kind,height])
	var previous:=1000000
	for level in RANGES:
		var triangles:=0; var used:={}
		for mesh:MeshInstance3D in model.find_children("*_"+level,"MeshInstance3D",true,false):
			triangles+=mesh.mesh.get_faces().size()/3
			expect(is_equal_approx(mesh.visibility_range_begin,RANGES[level][0]) and is_equal_approx(mesh.visibility_range_end,RANGES[level][1]),"%s %s shows at its distance"%[kind,mesh.name])
			expect(mesh.mesh==twin.find_child(str(mesh.name),true,false).mesh,"Shared mesh "+str(mesh.name))
			for s in mesh.mesh.get_surface_count():
				var active:Material=mesh.get_active_material(s)
				if active is ShaderMaterial: expect(active.resource_name=="Coal_Fire","Only the fire has its own shader"); used[active.resource_name]=true; continue
				var mat:StandardMaterial3D=active; used[mat.resource_name]=true
				expect(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED and (mat.albedo_texture!=null or mat.resource_name in ["Salvage_Black","Furnace_Ember"]),"%s wears a picture, not a flat colour"%mat.resource_name)
				if mat.albedo_texture!=null: expect(mat.albedo_texture.get_image().has_mipmaps(),"Mipmaps on "+mat.resource_name)
		expect(triangles<previous and triangles<MOST[level],"%s %s has %d triangles"%[kind,level,triangles]); previous=triangles
		for name in ["Salvage_Paint","Salvage_Zinc","Salvage_Rust"]: expect(used.keys().any(func(m): return name in m),"%s %s wears %s"%[kind,level,name])
		if kind=="injection_lance": expect(used.keys().any(func(m): return "Salvage_Leather" in m),"The bellows are leather from "+level)
		print(kind," ",level,": ",triangles," triangles, ",used.size()," materials")
func opening(model:Node3D,at:Vector3,out:Vector3) -> void:
	var all:=corners(model,"near"); var from:=at+out*.05+Vector3(.013,.017,.011)*(Vector3.ONE-out.abs()); var ends:=false
	for i in range(0,all.size(),3):
		var hit=Geometry3D.ray_intersects_triangle(from,-out,all[i],all[i+1],all[i+2])
		if hit!=null and from.distance_to(hit)<.12: expect(false,"The pipe at %s is plugged"%at); return
	for v in all:
		if absf((v-at).dot(out))<.01 and (v-at).length()<.35: ends=true
	expect(ends,"A pipe ends at the plot's edge at %s"%at)
func turned(model:Node3D,kind:String) -> Dictionary:
	var all:={}
	for id in MOVING[kind]: all[id]=model.find_child(id,true,false).transform
	return all
func grinder(model:Node3D) -> void:
	var duration:=float(Definitions.recipe_for("carbon_feeder","carbon_coal").duration); var start:=turned(model,"carbon_feeder")
	model.sync_work(100,0,duration,1,true); var now:=turned(model,"carbon_feeder")
	expect(now.CarbonLoaderCrank!=start.CarbonLoaderCrank and now.CarbonDrum==start.CarbonDrum and now.CarbonGrinderCrank==start.CarbonGrinderCrank,"One worker winds up the coal first")
	model.sync_work(duration*.5,0,duration,1,true); now=turned(model,"carbon_feeder")
	expect(now.CarbonDrum!=start.CarbonDrum and now.CarbonGrinderCrank!=start.CarbonGrinderCrank,"Then turns the drum")
	model.sync_work(400,0,duration,2,true)
	expect(model.find_child("CarbonDrum",true,false).rotation.x>0. and model.find_child("CarbonRollerFront",true,false).rotation.x<0.,"The rollers turn against the drum")
	now=turned(model,"carbon_feeder"); model.sync_work(duration*.6,0,duration,0,false)
	expect(turned(model,"carbon_feeder")==now,"Nothing turns without work")
	for step in 6: model.sync_work(step*170.,0,duration,2,true); fits(model,"carbon_feeder","The turning drum")
func bellows(model:Node3D) -> void:
	var rest:=turned(model,"injection_lance"); model.sync_blow(.5,false); model.sync_blow(0.,true)
	expect(turned(model,"injection_lance")==rest,"The bellows rest while no carbon is blown and while the game is paused")
	var parts:={}
	for id in MOVING.injection_lance: parts[id]=model.find_child(id,true,false)
	var low:=9.; var high:=0.; var slid:=0.; var home:float=rest.LanceCarriage.origin.x
	for step in 80:
		model.pose(step*.56)
		var a:float=-parts.BellowsBoardA.rotation.z; var b:float=-parts.BellowsBoardB.rotation.z
		low=minf(low,minf(a,b)); high=maxf(high,maxf(a,b)); slid=maxf(slid,parts.LanceCarriage.position.x-home)
		expect(absf(sin(a)+sin(b)-2.*sin(parts.BellowsBoardA.get_parent().LEAN if parts.BellowsBoardA.get_parent()==model else model.LEAN))<.001,"One bellows opens as the other shuts")
		for side in ["A","B"]: expect(absf(parts["BellowsLeather"+side].scale.y*tan(model.LEAN)-tan(-parts["BellowsBoard"+side].rotation.z))<.001,"The leather follows its board")
		# The crank rod stays joined to the end of the beam.
		var rod:Node3D=parts.BellowsCrankRod; var top:Vector3=rod.transform*Vector3(0,rest.BellowsBeam.origin.y-rest.BellowsFlywheel.origin.y,0)
		var end:Vector3=parts.BellowsBeam.transform*Vector3(0,0,-model.ARM); expect(Vector2(top.y-end.y,top.z-end.z).length()<.002,"The crank rod holds the beam")
	expect(low>deg_to_rad(7) and high<deg_to_rad(24) and high-low>deg_to_rad(8),"The bellows open and shut without touching: %.1f to %.1f degrees"%[rad_to_deg(low),rad_to_deg(high)])
	expect(slid>.15 and slid<.35,"The lance slides %.2f m"%slid)
	for at in [0.,.8,2.4,22.4]: model.pose(at); fits(model,"injection_lance","The working lance")
func fire(model:Node3D) -> void:
	expect(not model.parts.HeatFire.visible and model.parts.HeatGate.position.y<2.,"Cold: no glow, and the gate is down")
	var rest:=turned(model,"heat_source"); model.burn(.5,false); model.burn(0.,true); expect(turned(model,"heat_source")==rest,"It rests while nothing burns and while the game is paused")
	expect(model.parts.HeatFire.visible,"It glows as soon as it burns")
	for i in 70: model.burn(.1,true)
	expect(model.gate==1. and absf(model.parts.HeatGate.position.y-3.42)<.01,"The gate opens in six seconds")
	var high:=0.; var foot:float=(model.parts.HeatTrack.transform*Vector3.ZERO).y
	for step in 129:
		var t:=step*.5; model.pose(t,1.); fits(model,"heat_source","The skip at %.1f s"%t)
		var skip:Transform3D=model.parts.HeatTrack.transform*model.parts.HeatSkip.transform; high=maxf(high,skip.origin.y)
		# The cable always ends at the skip.
		var end:Vector3=model.parts.HeatCable.transform*Vector3(model.rest.length,0,0); expect(end.distance_to(model.parts.HeatTrack.transform*(Vector3(model.parts.HeatSkip.position.x,0,0)+model.HITCH))<.01,"The cable holds the skip at %.1f s"%t)
		expect(model.parts.HeatLoad.visible==(t>model.FILL.x+.4 and t<model.TIP.y-.6),"It comes down empty")
	# The people pump it up: cable wound by the strokes of the lever is what the skip climbs, never backwards, and nothing else lifts it.
	expect(absf(model.wound(model.CLIMB.y)-model.TRAVEL)<.02,"24 double strokes lift it all the way: %.3f m"%model.wound(model.CLIMB.y))
	var before:=0.; var turned_by:=0.; var angle:=0.
	for step in 3400:
		var t:float=model.CLIMB.x+step*.01; model.pose(t,1.); var x:float=model.parts.HeatSkip.position.x; turned_by+=absf(model.parts.HeatLever.rotation.z-angle); angle=model.parts.HeatLever.rotation.z
		expect(x>=before-.0001,"The pawl holds the skip at %.2f s"%t); expect(absf(x-model.BARREL*turned_by)<.03 ,"The skip follows the lever at %.2f s"%t); before=x
	for s in 129:
		model.clock=s*.5; model.pose(model.clock,1.)
		for i in 2:
			var post:Dictionary=model.post(i); var end:Vector3=model.parts.HeatLever.transform*Vector3(1.9 if i==0 else -1.9,0,0)
			if post.hands>=0.: expect(absf(post.hands-end.y)<.05 and absf(absf(post.at.x-end.x)-model.REACH)<.12 and absf(post.at.z-end.z)<.01,"Person %d holds the handle at %.1f s"%[i,s*.5])
	model.clock=model.CLIMB.x+1.; model.burn(1.,true,1); expect(absf(model.clock-model.CLIMB.x-1.5)<.001,"One person pumps at half the pace")
	model.clock=0.; model.pose(0.,1.); expect(not model.parts.HeatLoad.visible,"The skip starts empty at the bay")
	expect(high>7.2 and foot<.7,"The skip climbs from the ground to over the hopper: %.2f to %.2f"%[foot,high])
func _init() -> void:
	create_timer(70).timeout.connect(func(): push_error("Timed out"); quit(1))
	var source:=Steel.create("carbon_feeder"); var second:=Steel.create("carbon_feeder"); look("carbon_feeder",source,second)
	var lance:=Power.create("injection_lance"); var other:=Power.create("injection_lance"); look("injection_lance",lance,other); var tunnel:=Steel.create("heat_source"); var fourth:=Steel.create("heat_source"); look("heat_source",tunnel,fourth)
	for entry in [[source,"Port_carbon",Vector3(-6,1.2,-1),Vector3.LEFT],[lance,"Port_lance_out",Vector3(-5,1.2,10),Vector3.BACK],[lance,"Port_air_in",Vector3(-1,1.05,-10),Vector3.FORWARD],[lance,"Port_carbon_in",Vector3(6,1.2,-1),Vector3.RIGHT]]:
		expect(entry[0].find_child(entry[1],true,false).position.is_equal_approx(entry[2]),entry[1]+" keeps its place"); opening(entry[0],entry[2],entry[3])
	expect(tunnel.find_child("Port_heat_w",true,false).position.is_equal_approx(Vector3(-10,1.05,0)),"The heat main ends at its port")
	grinder(source); bellows(lance); fire(tunnel)
	expect(not source.is_processing() and not lance.is_processing() and not tunnel.is_processing(),"No per-frame model polling")
	var chamber:=Steel.create("process_chamber")
	expect(chamber.find_child("Port_carbon",true,false).position.is_equal_approx(Vector3(9,1.2,-20)),"The chamber's round inlet stands at its port")
	var cost:Dictionary=Definitions.BUILDING_TYPES.injection_lance.construction_cost; expect(int(cost.get("compressor",0))==2,"The lance is built with the two Compressors that it shows")
	for model in [source,second,lance,other,chamber,tunnel,fourth]: model.free()
	print("CARBON_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
