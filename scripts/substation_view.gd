extends Node3D
## Identical pivots let the crew replace individual sections in place.
const Station=preload("res://scripts/substation.gd")
const DAMAGED=preload("res://assets/buildings/power/substation_damaged.glb")
const RESTORED=preload("res://assets/buildings/power/substation_restored.glb")
const SUPPLIES:=[["wire",0],["wire",50],["wire",100],["electrical_components",0],["steel",0]]
var marker:Label3D
var damaged:Node3D
var restored:Node3D
var work_light:OmniLight3D
var phase:=-1
var truck:Node3D
var wreck_bodies:Array[StaticBody3D]=[]
var room_body:StaticBody3D

func select_lorry(view) -> void:
	var centre:=truck.to_global(Vector3(0,0,-4.36))
	var size:=Vector2(15,12) if view.state.frontier.station.large else Vector2(7,4.5)
	view.select_at(centre,size)

func build(layer) -> void:
	var view=layer.view
	var st:Dictionary=view.state.frontier.station
	position=Station.centre(st)
	position.y=view.state.walking_surface_height(position)
	var yard:=Node3D.new()
	add_child(yard)
	if not st.large: yard.scale=Vector3(20./44.,.42,10./28.)
	damaged=layer._mount(yard,DAMAGED)
	restored=layer._mount(yard,RESTORED)
	# The cab and trailer share one salvage inventory and never enter the fleet.
	var hitch:Node3D=damaged.get_node("CrashHitch")
	var nose:Node3D=damaged.get_node("CrashNose")
	truck=layer.FLATBED.instantiate()
	truck.name="CrashedLorry"
	preload("res://scripts/detail_levels.gd").join(truck)
	hitch.add_child(truck)
	var heading:=nose.position-hitch.position
	truck.rotation.y=atan2(heading.x,heading.z)
	preload("res://scripts/street_view.gd").weather_lorry(truck)
	wreck_bodies.append(view._collider(truck,Vector3(2.85,4.1,3.7),Vector3(0,2.05,1.82),"ruin",Station.LORRY_ID))
	wreck_bodies.append(view._collider(truck,Vector3(2.65,1.85,12.38),Vector3(0,.93,-6.19),"ruin",Station.LORRY_ID))
	yard.position.y=-.12 if st.large else -.02
	# Low apron collider leaves workers and vehicles selectable.
	view._collider(yard,Vector3(44,.24,28),Vector3(0,.12,0),"substation",0)
	room_body=view._collider(yard,Vector3(10.66,7.5,9),Vector3(-13.26,3.85,5.2),"substation",0)
	room_body.collision_layer=0
	# Keep the breach pickable. A single box over the room would mask the cab.
	view._collider(yard,Vector3(4.2,7.5,2),Vector3(-16.5,3.85,8.75),"substation",0)
	view._collider(yard,Vector3(10.6,7.5,.75),Vector3(-13.3,3.85,1.07),"substation",0)
	view._collider(yard,Vector3(.55,7.5,4.3),Vector3(-8.23,3.85,3.15),"substation",0)
	view._collider(yard,Vector3(41,5,6.7),Vector3(0,2.6,-3.35),"substation",0)
	view._collider(yard,Vector3(26,5,5.3),Vector3(7.5,2.6,2.65),"substation",0)
	view._collider(yard,Vector3(39,1.5,1.3),Vector3(0,13,-10.8),"substation",0)
	for x in [-19,-5.5,5.5,19]:
		view._collider(yard,Vector3(1.6,13,1.6),Vector3(x,6.6,-10.8),"substation",0)
	marker=layer.label(self,"",Vector3(0,16.6,-10.8) if st.large else Vector3(0,7.5,-4))
	marker.visibility_range_end=155
	marker.no_depth_test=true
	marker.font_size=41
	work_light=OmniLight3D.new()
	work_light.light_color=Color("ffd898")
	work_light.light_energy=.68
	work_light.omni_range=8
	work_light.position=Vector3(-11.84,4,11)
	yard.add_child(work_light)
	update_status(st)

func update_status(st:Dictionary) -> void:
	var complete:bool=st.seconds>=Station.DURATION
	var status:="REPAIR SUBSTATION"
	var wreck:=not Station.cleared(st)
	if complete: status="CLAIMED"
	elif wreck: status="SALVAGE LORRY" if Station.rubble_cleared(st) else "CLEAR DEBRIS"
	elif st.repair_started: status="REPAIRS %d%%"%int(100*st.seconds/Station.DURATION) if Station.ready(st) else "PARTS REQUIRED"
	damaged.get_node("FloorRubble").visible=not Station.rubble_cleared(st)
	if truck.visible!=wreck:
		truck.visible=wreck
		room_body.collision_layer=0 if wreck else 1
		damaged.get_node("LorryDebris").visible=wreck
		for body in wreck_bodies: body.collision_layer=1 if wreck else 0
	marker.text=Station.region_label(Station.REGION_ID).to_upper()+" SUBSTATION · "+status
	marker.modulate=Color("a4efbd") if complete else Color("ffe3a6")
	var next_phase:=int(st.seconds*3.0/Station.DURATION)
	if phase!=next_phase:
		phase=next_phase
		work_light.visible=complete
		damaged.visible=not complete
		restored.visible=phase>0
		for part in restored.get_children():
			var stage:=3
			if part.name in [&"Transformer0",&"Transformer1"]: stage=1
			elif part.name in [&"Tower2",&"Span1",&"Span2",&"Lines"]: stage=2
			part.visible=phase>=stage
			damaged.get_node(NodePath(part.name)).visible=phase<stage
	if complete: return
	for i in SUPPLIES.size():
		var spec:Array=SUPPLIES[i]
		damaged.get_node("Bay%d"%i).visible=st.delivered.get(spec[0],0)>spec[1]
