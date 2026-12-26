extends SceneTree
## The grade 1 Process Chamber: a drum at least 12 m tall on a 40 m plot, whose lid swings up 90 degrees now and then.
const Factory=preload("res://scripts/steel_factory.gd")
const Model=preload("res://scripts/process_chamber_model.gd")
const LEVELS:={"near":60000,"medium":34000,"far":20000}
const HALF:=20.002
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func run() -> void:
	var model:=Factory.create("process_chamber"); var other:=Factory.create("process_chamber")
	root.add_child(model); root.add_child(other)
	expect(model.has_method("play") and model.weights!=null,"The drum with its lid gear is the default")
	size_and_cover(model); surfaces(model,other); ports(model); opening(model); clock(model); glow(model)
	expect(model.find_children("*","Light3D",true,false).is_empty(),"No extra dynamic lights")
	model.free(); other.free()
	print("PROCESS_CHAMBER_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)

func level_of(mesh:Node) -> String:
	for level in LEVELS: if str(mesh.name).ends_with("_"+level): return level
	return ""
func drawn(model:Node3D,level:String) -> Array:
	return model.find_children("*","MeshInstance3D",true,false).filter(func(m): return level_of(m)==level)
func placed(model:Node3D,mesh:Node3D) -> Transform3D: return model.global_transform.affine_inverse()*mesh.global_transform

func size_and_cover(model:Node3D) -> void:
	model.pose(Model.CLIP)
	for level in LEVELS:
		var steel:MeshInstance3D=model.find_child("Steel_"+level,true,false); var points:=steel.mesh.get_faces()
		var lid:MeshInstance3D=model.find_child("ChamberLid_"+level,true,false); var shut:=placed(model,lid)
		# Height of the drum itself: what stands within 10 m of the middle, without the lid.
		var rim:=0.; var tall:=0.; var covered:={}
		for v in points:
			tall=maxf(tall,v.y)
			if Vector2(v.x,v.z).length()<9.: rim=maxf(rim,v.y)
		expect(rim>=12. and rim<18.,"At least 12 m to the rim, %s: %.1f"%[level,rim])
		expect(tall<=21.5,"The stack ends where the smoke starts, %s: %.1f"%[level,tall])
		for v in lid.mesh.get_faces(): points.append(shut*v)
		for stock in model.find_children("Yard_*_"+level,"MeshInstance3D",true,false): points.append_array(stock.mesh.get_faces()) # Loose stock, in parts of its own.
		# Half-metre squares of the plot with something standing over 0.6 m on them.
		for i in range(0,points.size(),3):
			if maxf(points[i].y,maxf(points[i+1].y,points[i+2].y))<.6: continue
			var a:=points[i]; var b:=points[i+1]-a; var c:=points[i+2]-a; var n:=ceili(maxf(b.length(),maxf(c.length(),(b-c).length()))/.4)
			for u in n+1:
				for v in n+1-u:
					var p:=a+b*u/n+c*v/n
					if p.y>.6: covered[Vector2i(floori(p.x*2),floori(p.z*2))]=true
		var share:=covered.size()/6400.
		print("CHAMBER %s: rim %.1f m, stack %.1f m, %.0f%% of the plot"%[level,rim,tall,share*100])
		expect(share>.62,"It fills its plot, %s: %.0f%%"%[level,share*100])

func surfaces(model:Node3D,other:Node3D) -> void:
	for level in LEVELS:
		var total:=0
		for mesh in drawn(model,level):
			if not str(mesh.name).begins_with("Ruin_") and not str(mesh.name).begins_with("FumeDuct_"): total+=mesh.mesh.get_faces().size()/3 # A repaired found chamber, which shows the most.
			expect(mesh.mesh==other.get_node(model.get_path_to(mesh)).mesh,"Shared mesh "+mesh.name)
			expect(mesh.visibility_range_begin==Model.RANGES[level].x and mesh.visibility_range_end==Model.RANGES[level].y,"Drawn at its distance: "+mesh.name)
		expect(total<LEVELS[level],"Triangle budget %s: %d"%[level,total]); print("CHAMBER %s %d triangles"%[level,total])
		var steel:MeshInstance3D=model.find_child("Steel_"+level,true,false)
		for s in steel.mesh.get_surface_count():
			var material:=steel.get_active_material(s) as StandardMaterial3D
			expect(material!=null and material.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque surface")
			if material==null: continue
			expect(material.metallic<=.401 or material.metallic_texture!=null,"No bright metal: "+material.resource_name)
			for tex in [material.albedo_texture,material.normal_texture,material.roughness_texture]:
				if tex!=null: expect(tex.get_image().has_mipmaps(),"Retained mipmaps: "+tex.resource_path)
			# Blender's exporter once dropped every tint but the first material's.
			var tints:PackedColorArray=steel.mesh.surface_get_arrays(s)[Mesh.ARRAY_COLOR]; var white:=0
			for tint in tints: if tint.r>.999 and tint.g>.999 and tint.b>.999: white+=1
			expect(tints.size()>0 and white<tints.size()*.5,"Plates are tinted one by one: "+steel.mesh.surface_get_material(s).resource_name)

func ports(model:Node3D) -> void:
	var want:Array=Definitions.BUILDING_TYPES.process_chamber.ports
	expect(want.size()==6,"Six connections")
	for port in want:
		var mark:Node3D=model.find_child("Port_"+port.id,true,false); expect(mark!=null,"Marked "+port.id)
		if mark==null: continue
		var side:Vector2={"north":Vector2(0,-1),"south":Vector2(0,1),"west":Vector2(-1,0),"east":Vector2(1,0)}[port.direction]
		var at:=Vector3(-19+2*port.offset[0]+side.x,port.height,-19+2*port.offset[1]+side.y)
		expect(mark.position.distance_to(at)<.02,"The %s connection stands at its port: %s, wanted %s"%[port.id,mark.position,at])
	var exhaust:Node3D=model.find_child("ExhaustOutlet",true,false)
	expect(exhaust!=null and exhaust.position.y>20.,"Smoke leaves at the top of the stack")

func opening(model:Node3D) -> void:
	model.sync_state(true,true,true)
	model.pose(0.); expect(absf(model.lid.rotation_degrees.x)<.01,"The lid starts shut")
	model.pose(9.); expect(absf(model.lid.rotation_degrees.x+90.)<.01,"Half way it stands open at 90 degrees: %.1f"%model.lid.rotation_degrees.x)
	model.pose(Model.CLIP); expect(absf(model.lid.rotation_degrees.x)<.01,"And it ends shut")
	var before:=0.; var hinge:Vector3=model.lid.position; var fits:=true; var above:=true
	for i in 35:
		var t:=i*.5; model.pose(t)
		var angle:float=model.lid.rotation_degrees.x
		expect(angle<=.001 and angle>=-90.001 and absf(angle-before)<17.,"The lid moves smoothly at %.1f s"%t); before=angle
		# The blocks sink as far as the wheels take in cable, and the cables reach from one to the other.
		var sunk:float=-model.weights.position.y
		expect(absf(sunk+deg_to_rad(angle)*Model.WHEEL)<.01,"The weights balance the lid at %.1f s"%t)
		expect(absf((model.cables.position.y-model.cables.scale.y)-(13.5-sunk))<.02,"The cables end at the blocks at %.1f s"%t)
		expect(model.stream.visible==(t>Model.POUR.x and t<Model.POUR.y),"The pan pours only while tipped, %.1f s"%t)
		if model.stream.visible: expect(angle<-89.,"It pours only through the open mouth")
		for group in ["ChamberLid","LidWeights","HoistCar"]:
			var mesh:MeshInstance3D=model.find_child(group+"_near",true,false); var at:=placed(model,mesh); var points:=mesh.mesh.get_faces()
			for k in range(0,points.size(),7):
				var v:=at*points[k]
				fits=fits and absf(v.x)<=HALF and absf(v.z)<=HALF; above=above and v.y>-.01
	expect(fits,"Nothing swings over the edge of the plot"); expect(above,"Or into the ground")
	expect(hinge.y>14. and hinge.z<-8.,"It hinges at the back of the drum")

func clock(model:Node3D) -> void:
	expect(not model.is_processing(),"No per-frame script: the game's own clock plays it")
	model.clock=Model.CLIP+1.; model.pose(Model.CLIP); model.sync_state(true,true,true)
	var opened:=0; var up:=0.; var was:=true
	for i in 4*450: # Four rounds in tenths of a second.
		model.play(.1); var shut:bool=model.lid.rotation.x>-.001
		if was and not shut: opened+=1
		if not shut: up+=.1
		was=shut
	expect(opened==4,"Once every 45 seconds of play while it works: %d"%opened)
	expect(up<.4*180.,"Shut most of the time: open %.0f of 180 s"%up)
	while model.lid.rotation.x>-.5: model.play(.1)
	var held:float=model.lid.rotation.x; model.play(0.); expect(model.lid.rotation.x==held,"It stands still while the game is paused")
	model.sync_state(true,false,true)
	for i in 200: model.play(.1)
	expect(absf(model.lid.rotation.x)<.001,"Work stops half way: the lid still comes down")
	for i in 900: model.play(.1)
	expect(absf(model.lid.rotation.x)<.001,"And stays shut while nothing is made")

func glow(model:Node3D) -> void:
	model.sync_state(true,true,false); expect(model.hot.visible and not model.steel.any(func(m): return m.visible),"Hot while it works, the runner still empty")
	model.sync_state(true,false,true); expect(model.hot.visible and model.steel.size()>=3 and model.steel.all(func(m): return m.visible),"Steel in the runner once there is some")
	model.sync_state(true,false,false); expect(not model.hot.visible,"Cold and idle: no glow")
	model.sync_state(false,true,true); expect(not model.hot.visible and not model.steel.any(func(m): return m.visible),"An unavailable building does not glow")
