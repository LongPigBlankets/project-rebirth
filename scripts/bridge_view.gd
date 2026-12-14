extends RefCounted
const Layout = preload("res://scripts/bridge_layout.gd")
const RANGES := {"near":Vector2(0,65), "medium":Vector2(65,155), "far":Vector2(155,0)}

static func create(b) -> Node3D:
	var plan := Layout.spec(b.kind)
	var scene: PackedScene = load(plan.asset)
	var model := scene.instantiate() as Node3D
	model.position.y = -2.0
	var foot := Layout.ramp_foot(b)
	var run := Layout.ramp_run(b)
	var authored := float(plan.get("ramp_run_m",0))
	var drop := float(plan.get("ramp_rise_m",0))-Layout.ramp_rise(b)
	if authored > 0:
		for side in [-1,1]:
			var ramp := model.find_child("RampA" if side < 0 else "RampB",true,false) as Node3D
			ramp.position.x = side*foot
			# Lower each station in proportion to its distance from the foot.
			# This preserves post heights and keeps the rail and deck joined.
			ramp.basis = Basis(Vector3(run/authored,side*drop/authored,0),Vector3.UP,Vector3.BACK)
	var authored_landing := float(plan.bank_reach_m)*(1.0 if b.kind=="bridge" else 0.5)
	for side in [-1,1]:
		var landing := model.find_child("LandingA" if side<0 else "LandingB",true,false) as Node3D
		landing.position.x = side*foot
		landing.scale.x = (Layout.outer_edge(b)-foot)/authored_landing
	for mesh in model.find_children("*", "MeshInstance3D", true, false):
		var part := str(mesh.name)
		var limits: Vector2 = RANGES[part.get_slice("_",1)]
		mesh.visibility_range_begin = limits.x
		mesh.visibility_range_end = limits.y
		if not part.begins_with("Span_"): continue
		mesh.position.y -= drop
		# Repeat the G2 girder bay so posts and paint stay regularly spaced.
		var flat := 2.0*(foot-run)
		var reference: float = float(plan.reference_span_m)+2.0*(plan.bank_reach_m-authored_landing-authored)
		var bays := maxi(1,roundi(flat/reference)) if b.kind=="bridge_g2" else 1
		mesh.scale.x = flat/(reference*bays)
		for i in bays:
			var bay: MeshInstance3D = mesh if i==0 else mesh.duplicate()
			bay.position.x = (i+0.5)*flat/bays-flat*0.5
			if i>0: mesh.get_parent().add_child(bay)
	return model

# Five joined surfaces serve picking and the placement/selection outlines.
static func add_colliders(view, visual: Node3D, b) -> void:
	var edge := Layout.profile(b)
	var width: float = Definitions.BUILDINGS[b.kind].size.y*Definitions.TILE_SIZE
	for i in range(1,edge.size()):
		var delta := edge[i]-edge[i-1]
		var centre := (edge[i]+edge[i-1])*0.5
		var body: StaticBody3D = view._collider(visual,Vector3(delta.length(),0.22,width),Vector3(0,-0.11,0),"building",b.id)
		body.position = Vector3(centre.x,centre.y,0)
		body.rotation.z = delta.angle()
		body.set_meta("bridge_deck",true)

static func outline(view, parent: Node3D, b, color: Color, fill: bool) -> void:
	for child in parent.get_children():
		parent.remove_child(child)
		child.queue_free()
	var root := Node3D.new()
	parent.add_child(root)
	root.rotation.y = -b.quarter_turns*PI/2
	var edge := Layout.profile(b)
	var width: float = Definitions.BUILDINGS[b.kind].size.y*Definitions.TILE_SIZE
	for i in range(1,edge.size()):
		var delta := edge[i]-edge[i-1]
		var centre := (edge[i]+edge[i-1])*0.5
		for side in [-1,1]:
			var line := Vector3(centre.x,centre.y+0.14,side*width*0.5)
			view.box(root,Vector3(delta.length(),0.09,0.11),line,color).rotation.z = delta.angle()
		if fill:
			var panel: MeshInstance3D = view.box(root,Vector3(delta.length(),0.05,width),Vector3(centre.x,centre.y+0.05,0),color.darkened(0.15))
			panel.rotation.z = delta.angle()
			panel.transparency = 0.45
	for end in [edge[0],edge[-1]]:
		view.box(root,Vector3(0.09,0.08,width),Vector3(end.x,end.y+0.14,0),color)
