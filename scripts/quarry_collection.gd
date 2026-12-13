extends RefCounted
## A staffed loadout draws the block along the dispatch side of the yard.
const GOOD := "dimension_stone_block"
const TRANSFER := 12
const MARSHAL := 10
const Inventory = preload("res://scripts/graded_inventory.gd")

static func tick(world,network,yard) -> void:
	var rig=network.connected(world,yard,"cradle_in","block_handling_g1")
	var stored:=int(Inventory.quantity(yard.inventory_buffers,GOOD))
	if not world.usable_building(yard) or yard.mode!="production":
		yard.status="Loadout stopped"
	elif int(yard.stats.workers_present)==0:
		yard.status="Waiting for loadout operator"
	elif yard.stats.has("bulk_consignment"):
		network.operate(world,yard,"mechanical")
		yard.status="Dispatching sorted material"
		var age:=int(yard.stats.get("bulk_minutes",0))+1
		yard.stats.bulk_minutes=age
		if age>=MARSHAL:
			var cargo: Dictionary=yard.stats.bulk_consignment
			var token:=str(cargo.token)
			var amount:=int(cargo.kg)
			var vehicle:Dictionary=world.Carts.at_loadout(world,yard)
			if vehicle.is_empty():
				Inventory.add(world.stock,Inventory.good(token),amount,Inventory.grade(token))
			else:
				amount=world.Carts.load_cargo(vehicle,token,amount)
			Inventory.take(yard.inventory_buffers,{token:amount})
			world.record_product(Inventory.good(token),amount,Inventory.grade(token))
			cargo.kg-=amount
			if cargo.kg<=0:yard.stats.erase("bulk_consignment")
			yard.stats.erase("bulk_minutes")
	elif stored>0:
		network.operate(world,yard,"mechanical")
		var age:=int(yard.stats.get("dispatch_minutes",0))+1
		yard.stats.dispatch_minutes=age
		yard.status="Dispatching dimension stone block"
		if age>=MARSHAL:
			Inventory.take(yard.inventory_buffers,{GOOD:1})
			Inventory.add(world.stock,GOOD,1)
			world.record_product(GOOD,1)
			yard.stats.blocks_dispatched=int(yard.stats.get("blocks_dispatched",0))+1
			yard.stats.dispatch_minutes=0
	else:
		receive_from_cradle(world,network,yard,rig)

static func receive_from_cradle(world,network,receiver,rig) -> void:
	if rig==null or int(rig.stats.get("lift_step",0))!=100 or not rig.stats.has("face_source_id") or rig.stats.get("returning",false):
		receiver.status="Waiting for a block on the connected cradle"
		return
	network.operate(world,receiver,"mechanical")
	var advance:=int(rig.stats.get("collection_minutes",0))+1
	rig.stats.collection_minutes=advance
	receiver.status="Drawing stone from cradle · %d/%d" % [advance,TRANSFER]
	if advance<TRANSFER: return
	Inventory.add(receiver.inventory_buffers,GOOD,1)
	receiver.stats.blocks_received=int(receiver.stats.get("blocks_received",0))+1
	if receiver.kind=="block_processing_station_g1":
		receiver.stats.block_contents=rig.stats.get("block_contents",preload("res://scripts/module_routes.gd").row("quarry_development_g1").block_contents_kg).duplicate()
	rig.stats.erase("block_contents")
	rig.stats.erase("collection_minutes")
	rig.stats.erase("face_source_id")
	rig.stats.blocks_cleared=int(rig.stats.get("blocks_cleared",0))+1
	rig.stats.pick_index=int(rig.stats.get("pick_index",0))+1
	var face=world.get_building(int(network.links.get(rig.id,{}).get("face_in",-1)))
	if face!=null:
		rig.stats.pick_depth_m=preload("res://scripts/quarry_excavation.gd").depth(face,int(rig.stats.pick_index))
	rig.stats.returning=true
	rig.stats.trolley_return=TRANSFER
	rig.status="Returning empty slings"

static func mesh_box(parent: Node3D, size: Vector3, pos: Vector3, mat: Material) -> MeshInstance3D:
	var box:=BoxMesh.new()
	box.size=size
	var node:=MeshInstance3D.new()
	node.mesh=box
	node.position=pos
	node.material_override=mat
	parent.add_child(node)
	return node

# Coordinates are in the unmirrored derrick plot. The east dock is on its west.
const PICK := Vector3(-3.7101,.405,-3.9477)
const DOCK := Vector3(-3.87,.86,.35)

# Same-grade tracks cross the east receiving port on the way to the splitting bed.
const BREAKER_DOCK := Vector3(-8,.405,-.796)

static func stone_mesh() -> MeshInstance3D:
	var quarry=preload("res://scripts/power_factory.gd").create("quarry_development_g1")
	var stone: MeshInstance3D=quarry.get_node("FaceStone")
	quarry.remove_child(stone)
	quarry.free()
	stone.name="Consignment"
	stone.rotation.y=deg_to_rad(75.)
	return stone

static func carriage(model: Node3D,minutes: int,return_minutes: int,connected: bool,processing_bed: bool) -> void:
	var runner: Node3D=model.get_node_or_null("BlockTransfer")
	if runner!=null and runner.get_meta("processing_bed",false)!=processing_bed:
		model.remove_child(runner)
		runner.queue_free()
		runner=null
	var end:=BREAKER_DOCK if processing_bed else DOCK
	var travel:=Vector3(end.x-PICK.x,0,end.z-PICK.z).normalized()
	var across:=Vector3(travel.z,0,-travel.x)
	if runner==null and not connected and minutes==0: return
	if runner==null:
		runner=Node3D.new()
		runner.name="BlockTransfer"
		runner.set_meta("processing_bed",processing_bed)
		model.add_child(runner)
		var iron:=StandardMaterial3D.new()
		iron.albedo_color=Color("494843")
		iron.metallic=.58
		var timber:=StandardMaterial3D.new()
		timber.albedo_color=Color("856144")
		var a:=Vector3(PICK.x,PICK.y-.34,PICK.z)
		var b:=Vector3(end.x,end.y-.34,end.z)
		for x in [-.47,.47]:
			var rail:=mesh_box(runner,Vector3(.085,.10,(b-a).length()),(a+b)*.5+across*x,iron)
			rail.basis=Basis.looking_at((b-a).normalized(),Vector3.UP)
		for i in range(8):
			var foot:=a.lerp(b,float(i)/7.)
			var sleeper:=mesh_box(runner,Vector3(1.19,foot.y-.04,.13),Vector3(foot.x,(foot.y-.04)*.5,foot.z),timber)
			sleeper.rotation.y=atan2(travel.x,travel.z)
		var truck:=Node3D.new()
		truck.name="Trolley"
		runner.add_child(truck)
		for x in [-.47,.47]:
			mesh_box(truck,Vector3(.14,.13,1.53),Vector3(x,-.096,0),timber)
			for z in [-.53,.53]:
				var wheel:=CylinderMesh.new()
				wheel.top_radius=.12
				wheel.bottom_radius=.12
				wheel.height=.12
				var hub:=MeshInstance3D.new()
				hub.mesh=wheel
				hub.material_override=iron
				hub.rotation.z=PI*.5
				hub.position=Vector3(x,-.17,z)
				truck.add_child(hub)
		truck.rotation.y=atan2(travel.x,travel.z)
		var stone:=stone_mesh()
		stone.rotation.y-=truck.rotation.y
		truck.add_child(stone)
	runner.visible=connected or minutes>0
	runner.transform=model.transform.affine_inverse()
	var trolley: Node3D=runner.get_node("Trolley")
	var t:=smoothstep(2.,float(TRANSFER),float(minutes))
	if return_minutes>0: t=smoothstep(0.,float(TRANSFER),float(return_minutes))
	trolley.position=PICK.lerp(end,t)
	trolley.get_node("Consignment").position=Vector3.ZERO
	trolley.get_node("Consignment").visible=minutes>0

static func yard_pose(model: Node3D,b) -> void:
	var cargo: Node3D=model.get_node_or_null("Consignment")
	var loaded:=Inventory.quantity(b.inventory_buffers,GOOD)>0
	if loaded and cargo==null:
		cargo=stone_mesh()
		model.add_child(cargo)
		cargo.position=DOCK+Vector3(9,0,-2)
		var iron:=StandardMaterial3D.new()
		iron.albedo_color=Color("544f48")
		for side in [-1.,1.]:
			var pos:=cargo.position+Vector3(side*.74,-cargo.position.y*.5,0)
			mesh_box(model,Vector3(.17,cargo.position.y,1.42),pos,iron)
	if cargo!=null: cargo.visible=loaded
