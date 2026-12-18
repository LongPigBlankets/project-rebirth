extends SceneTree
## Installed meshes, live recipe switching, physical pipe joints and working poses.
const Garden=preload("res://scripts/garden_view.gd")
const Industry=preload("res://scripts/industrial_modules.gd")
const CROPS={
	"vegetables":["Greens","Carrots","Onions","Tomato"],
	"starch_roots":["Potato","SweetPotato"],
	"fruit":["Apple","Strawberries"]
}
const SAVE="res://test-results/garden-crops.json"
var checks:=0
var failures:=0

func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func irrigation(b:BuildingData,model:Node3D) -> void:
	var anchor:=model.get_node_or_null("Port_water_in") as Node3D
	check((anchor==null)==(b.kind=="garden_g1"),b.kind+" inlet by grade")
	if anchor==null: return
	var mesh:MeshInstance3D=model.get_node("Water/Water_near")
	var ring:=0
	var radius_error:=0.
	for point in mesh.mesh.get_faces():
		if absf(point.x-anchor.position.x)>.001: continue
		ring+=1
		radius_error=maxf(radius_error,absf(point.distance_to(anchor.position)-.095))
	check(ring>=8 and radius_error<.001,b.kind+" physical inlet face, radius and centre")
	var pipe:=BuildingData.new()
	pipe.kind="water_pipe"
	var view:=WorldView.new()
	var connection:=Node3D.new()
	Garden.pipe(view,connection,pipe.kind)
	for turn in 4:
		b.quarter_turns=turn
		var port:Dictionary=Industry.ports(b)[0]
		pipe.tile=port.cell+port.direction
		pipe.quarter_turns=turn
		var q:Dictionary=Industry.ports(pipe)[1]
		var rotation:=-turn*PI*.5
		var a:=b.world_position()+anchor.position.rotated(Vector3.UP,rotation)
		var stub:Node3D=connection.get_node("Port_b")
		var end:=pipe.world_position()+stub.position.rotated(Vector3.UP,rotation)
		check(Industry.ports_match(port,q),b.kind+" connected %d"%turn)
		check(a.distance_to(port.position)<.001 and a.distance_to(end)<.001,b.kind+" aligned %d"%turn)
	b.quarter_turns=0
	connection.free()
	view.operations.free()
	view.free()

func automation(b:BuildingData,model:Node3D) -> void:
	var rail:Node3D=model.get_node("Gantry")
	var machine:MeshInstance3D=rail.get_node("Gantry_near")
	var lamps:MeshInstance3D=model.get_node("Lights/Lights_near")
	var bounds:=machine.get_aabb()
	var trees:MultiMeshInstance3D=model.get_node("Crops/Apple_near")
	var tree_mesh:=trees.multimesh.mesh.get_aabb()
	var tallest:=0.
	for entry in Garden.planting_plan(model,b.id,"fruit").Apple:
		var pose:Transform3D=entry[0]
		var crown:=pose*tree_mesh
		tallest=maxf(tallest,crown.end.y)
	check(tallest<bounds.position.y,"All apple trees below tool heads")
	check(bounds.end.y<lamps.get_aabb().position.y,"Truss below grow lights")
	b.operation_working=true
	for i in 3:
		Garden.sync(model,SnapshotRecord.new(b),i*.05)
		check(absf(rail.position.z-[-14.,0.,14.][i])<.001,"Traverse %d"%i)
		check(absf(rail.position.z)+bounds.size.z*.5<14.84,"Inside glazing")
		check(model.get_node("Lights").visible,"Lights on while harvesting")
	b.operation_working=false
	Garden.sync(model,b,.15)
	check(rail.position.z>13.9 and not model.get_node("Lights").visible,"Idle holds gantry and disables lamps")
	b.operation_working=true
	b.enabled=false
	Garden.sync(model,b,.15)
	check(rail.position.z>13.9 and not model.get_node("GrowLight").visible,"Paused garden")
	b.enabled=true
	Garden.sync(model,b,.15)
	check(absf(rail.position.z)<.001 and model.get_node("GrowLight").visible,"Resume work")
	Garden.sync(model,b,.2,1./60.)
	check(rail.position.z<0. and rail.position.z>-14.,"Interpolate between simulation steps")

# The headless renderer returns identity for MultiMesh transform reads.
# Check the placements passed to the batches, including scale-dependent depth.
func planting(model:Node3D,species:String,entries:Array) -> void:
	var close:MultiMeshInstance3D=model.get_node("Crops/"+species+"_near")
	var medium:MultiMeshInstance3D=model.get_node("Crops/"+species+"_medium")
	var far:MultiMeshInstance3D=model.get_node("Crops/"+species+"_far")
	check(close.material_override is ShaderMaterial and medium.material_override is StandardMaterial3D and far.material_override==medium.material_override,species+" leaf shading only up close")
	for node in [close,medium,far]:
		check(node.multimesh.instance_count==entries.size(),species+" plant count at "+str(node.name))
	if species not in ["Carrots","Onions","Potato","SweetPotato"]: return
	var soil:float=model.get_node("Bed00").position.y
	var buried:=true
	for entry in entries:
		var pose:Transform3D=entry[0]
		var depth:float=(soil-pose.origin.y)/pose.basis.y.length()
		if depth<.059 or depth>.072: buried=false
	check(buried,species+" crowns near soil level")

func grade(i:int) -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	for key in w.stock: w.stock[key]=0.
	var kind:String=Definitions.GARDENS[i]
	var b:=w.place_building(kind,Vector2i(10,10),0,true)
	check(b!=null,"Place "+kind)
	if b==null: return
	var model:=Node3D.new()
	Garden.new().build(model,b)
	irrigation(b,model)
	if i<3:
		var worker:=SettlerData.new()
		worker.id=w.next_id
		w.next_id+=1
		worker.health=6
		worker.position=Definitions.tile_center(b.work_tiles().filter(func(tile): return w.walkable(tile))[0])
		w.settlers.append(worker)
		check(w.assign(worker,"Work",b.id),"Worker assigned")
		worker.path.clear()
		worker.position=Definitions.tile_center(worker.work_tile)
	check(b.current_recipe=="grow_vegetables_g%d"%(i+1),"Default vegetables")
	for crop in CROPS:
		var id:="grow_%s_g%d"%[crop,i+1]
		check(w.set_recipe(b,id),"Select "+id)
		Garden.sync(model,SnapshotRecord.new(b),0.)
		check(model.get_meta("crop")==crop and model.get_node("Crops").get_child_count()==3*CROPS[crop].size(),"Replace planting "+id)
		var plan:=Garden.planting_plan(model,b.id,crop)
		for species in CROPS[crop]:
			for level in Garden.LOD:
				var plants:=model.get_node_or_null("Crops/"+species+"_"+level) as MultiMeshInstance3D
				check(plants!=null and plants.multimesh.instance_count>0,id+" "+species+" "+level)
			planting(model,species,plan[species])
		var water:int=[0,1,4,12][i]
		if water:
			b.progress=0
			w._production_tick(b)
			check(b.progress==0 and b.status.begins_with("Needs"),id+" needs irrigation")
			b.inventory_buffers.water=water-1
			w.stock.water=1
		b.progress=Definitions.DAY_SECONDS-1
		w._production_tick(b)
		check(b.operation_working and w.stock.get(crop,0)==[1,4,16,100][i],"Yield "+id)
		check(w.stock.agricultural_waste==[1,1,4,25][i],"Agricultural residue "+id)
		w.stock.agricultural_waste=0
		check(w.stock.water==0 and b.inventory_buffers.get("water",0)==0,"Water consumed "+id)
		w.stock[crop]=0
	if i==3:
		w.save_to(SAVE)
		var loaded:=WorldState.load_from(SAVE)
		check(loaded.get_building(b.id).current_recipe==b.current_recipe,"Save orchard selection")
		automation(b,model)
	model.free()

func _init() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results")
	for i in 4: grade(i)
	print("GARDEN_ASSETS_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
