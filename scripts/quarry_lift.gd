extends RefCounted
## One cut block belongs to its face until a staffed derrick takes it.
const Cut=preload("res://scripts/quarry_excavation.gd")
const Collection=preload("res://scripts/quarry_collection.gd")
const QUARRY := "quarry_development_g1"
const DERRICK := "block_handling_g1"
const FACE_CENTRE := Vector3(2.17,0,.075)
const HOOK_RADIUS := 4.017
const START_ANGLE := 43.
const FACE_ORIENTATION := Basis.FLIP_X * Basis(Vector3.UP, deg_to_rad(90.-START_ANGLE))
# The quarry centre is one tile west and seven metres north of the derrick.
const PICK := Vector3(-2,0,-7) + FACE_CENTRE

static func tick(world, network, b) -> void:
	var receiver=world.get_building(int(network.links.get(b.id,{}).get("cradle_out",-1)))
	b.stats.processing_bed=receiver!=null and receiver.kind=="block_processing_station_g1"
	var step := int(b.stats.get("lift_step",0))
	if int(b.stats.get("trolley_return",0))>0:
		b.stats.trolley_return-=1
	var carrying: bool = b.stats.has("face_source_id")
	var face = world.get_building(int(network.links.get(b.id,{}).get("face_in",-1)))
	if b.stats.get("returning",false):
		b.stats.face_rig=true
		b.status="Returning empty slings"
		if world.usable_building(b) and b.mode=="production" and b.stats.workers_present>0:
			network.operate(world,b,"mechanical")
			b.stats.lift_step=maxi(0,step-4)
			if b.stats.lift_step==0: b.stats.returning=false
		return
	# A previously installed derrick can already have completed its standalone
	# load. Leave that block on its original cradle when rigging the quarry.
	if step >= 100 and not carrying and world.usable_building(face) and Cut.ready(face) and face.mode == "production" and not face.stats.get("block_taken",false) and world.usable_building(b) and b.mode == "production" and b.stats.workers_present > 0:
		b.stats.staged_block_parked = true
		step = 0
	var ready_to_rig: bool = step == 0 and face != null
	b.stats.face_rig = carrying or int(b.stats.get("blocks_cleared",0))>0 or (ready_to_rig and Cut.ready(face))
	b.stats.awaiting_face = ready_to_rig and not Cut.ready(face)
	if ready_to_rig:
		var index:=int(face.stats.get("cut_index",0))+int(face.stats.get("block_taken",false))
		b.stats.pick_index=index
		b.stats.pick_depth_m=Cut.depth(face,index)
	if not world.usable_building(b) or b.mode != "production":
		b.status = "Derrick stopped"
	elif step >= 100:
		b.status = "Block seated on cradle"
	elif ready_to_rig and (not world.usable_building(face) or face.mode != "production"):
		b.status = "Waiting for working quarry face"
	elif step==0 and face==null and int(b.stats.get("blocks_cleared",0))>0:
		b.status="Waiting for a connected quarry face"
	elif b.stats.awaiting_face:
		b.status = "Waiting for quarry excavation"
	elif ready_to_rig and face.stats.get("block_taken",false):
		b.status = "Quarry face already cleared"
	elif b.stats.workers_present == 0:
		b.status = "Waiting for winch operator"
	else:
		if ready_to_rig:
			b.stats.face_source_id = face.id
			b.stats.block_contents=preload("res://scripts/module_routes.gd").row(face.kind).block_contents_kg.duplicate()
			face.stats.block_taken = true
			face.status = "Cut block lifted from face"
			carrying = true
		step = mini(100,step+4)
		b.stats.lift_step = step
		network.operate(world,b,"mechanical")
		if step < 24: b.status = "Lifting block from quarry face" if carrying else "Lifting block from pick bed"
		elif step < 74: b.status = "Swinging block to cradle"
		elif step < 100: b.status = "Lowering block onto cradle"
		else: b.status = "Block seated on cradle"

static func face_pose(model: Node3D, b) -> void:
	var present: bool = not b.stats.get("block_taken",false)
	var index:=int(b.stats.get("cut_index",0))
	var shift:=Cut.offset(index) - Vector3.UP*Cut.depth(b,index)
	model.get_node("FaceStone").position = FACE_CENTRE+shift
	model.get_node("SplitTools").position = shift
	model.get_node("FaceStone").visible = present and Cut.stage(b)>0
	model.get_node("SplitTools").visible = present and Cut.ready(b)

static func parked_cradle(model: Node3D) -> void:
	if model.get_node_or_null("ParkedCradle") != null: return
	var parked := Node3D.new()
	parked.name = "ParkedCradle"
	model.add_child(parked)
	# Cancel the face-rig transform; the original cradle stays on its old pad.
	parked.transform = model.transform.affine_inverse()
	for part in ["CradleBed","Bearers"]:
		parked.add_child(model.get_node(part).duplicate())
	var stone: MeshInstance3D = model.get_node("Jib/HookBlock/Stone").duplicate()
	parked.add_child(stone)
	var end := Basis(Vector3.UP,deg_to_rad(-32))
	stone.transform = Transform3D(end,end*Vector3(HOOK_RADIUS,2.665,0))
	stone.show()

static func pose(model: Node3D, b) -> void:
	var step := int(b.stats.get("lift_step",0))
	var rigged: bool = b.stats.get("face_rig",false) or b.stats.has("face_source_id")
	var lift: AnimationPlayer = model.get_node("AnimationPlayer")
	lift.assigned_animation = &"QuarryLift"
	lift.seek(lift.current_animation_length*step/100.,true)
	var hook: Node3D = model.get_node("Jib/HookBlock")
	var load_mesh: Node3D = hook.get_node_or_null("QuarryStone")
	var transfer:=int(b.stats.get("collection_minutes",0))
	var aboard: bool=b.stats.has("face_source_id") and transfer==0
	model.get_node("PickBed").visible = not rigged
	hook.get_node("Stone").visible = not rigged and not b.stats.get("awaiting_face",false)
	hook.get_node("Strops").visible = not rigged
	hook.get_node("FaceSlings").visible = rigged and transfer==0
	if load_mesh != null: load_mesh.visible = rigged and aboard
	if not rigged:
		model.transform = Transform3D.IDENTITY
		return
	model.transform = Transform3D(FACE_ORIENTATION,PICK + Vector3.BACK*HOOK_RADIUS)
	if b.stats.get("staged_block_parked",false): parked_cradle(model)
	if load_mesh == null:
		# Use the exact quarry mesh and finish, including after a mid-lift reload.
		var quarry: Node3D = preload("res://scripts/power_factory.gd").create(QUARRY)
		load_mesh = quarry.get_node("FaceStone")
		quarry.remove_child(load_mesh)
		quarry.free()
		hook.add_child(load_mesh)
		load_mesh.name = "QuarryStone"
		var starting_basis := FACE_ORIENTATION * Basis(Vector3.UP,deg_to_rad(START_ANGLE))
		load_mesh.transform = Transform3D(starting_basis.inverse(),Vector3.DOWN*2.46)
		load_mesh.visible = aboard
	# The second seat lies 45 degrees along the same jib arc. The swivel keeps
	# the stone square at pickup and aligns it with the same fixed bearers.
	var jib: Node3D=model.get_node("Jib")
	var fraction:=clampf((rad_to_deg(jib.rotation.y)+32.)/75.,0.,1.)
	var swivel:=Cut.SECOND_SWING*fraction if Cut.left_cut(int(b.stats.get("pick_index",0))) else 0.
	jib.rotation.y-=swivel
	hook.get_node("FaceSlings").rotation.y=swivel
	load_mesh.basis=Basis(Vector3.UP,swivel)*(FACE_ORIENTATION*Basis(Vector3.UP,deg_to_rad(START_ANGLE))).inverse()
	Collection.carriage(model,transfer,int(b.stats.get("trolley_return",0)),b.stats.get("connections",{}).has("cradle_out"),b.stats.get("processing_bed",false))
	# Initial pickup is at floor level. Recover the original 20 cm pick-bed
	# difference during the vertical lift so the base lands on the same bearers.
	var rise := smoothstep(0.,24.,step)
	var extra := .20*rise-float(b.stats.get("pick_depth_m",0.))*(1.-rise)
	hook.position.y += extra
	for name in ["LiveFall","DeadFall"]:
		var fall: Node3D = model.get_node("Jib/"+name)
		fall.scale.y = fall.position.y-hook.position.y
