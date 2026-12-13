extends RefCounted
## The optional reject belt shares the jig feed head. The raised skip serves the loadout lip.
static func beam(parent,a:Vector3,b:Vector3,width:float,height:float,mat:Material) -> void:
	var m:=BoxMesh.new()
	m.size=Vector3(width,height,a.distance_to(b))
	var mesh:=MeshInstance3D.new()
	mesh.mesh=m
	mesh.material_override=mat
	mesh.position=(a+b)*.5
	var direction:=(b-a).normalized()
	mesh.basis=Basis.looking_at(direction,Vector3.RIGHT if absf(direction.y)>.99 else Vector3.UP)
	parent.add_child(mesh)

static func belt(parent,a:Vector3,b:Vector3) -> void:
	var iron:=StandardMaterial3D.new()
	iron.albedo_color=Color("5d5851");iron.metallic=.45
	var web:=StandardMaterial3D.new()
	web.albedo_color=Color("796751")
	beam(parent,a,b,.40,.065,web)
	var side:Vector3=(b-a).cross(Vector3.UP).normalized()
	for sign_value in [-1,1]:
		var edge:=side*.23*float(sign_value)+Vector3.UP*.055
		beam(parent,a+edge,b+edge,.055,.15,iron)
	for i in range(9):
		var p:=a.lerp(b,(i+.5)/9.)+Vector3.UP*.045
		beam(parent,p-side*.18,p+side*.18,.025,.044,iron)
	for t in [.20,.75]:
		var p:=a.lerp(b,t)
		if p.y>.14:beam(parent,Vector3(p.x,0,p.z),p-Vector3.UP*.07,.12,.12,iron)

static func install(model:Node3D) -> void:
	var row=preload("res://scripts/module_routes.gd").row("concentrate_beneficiation_g1")
	for p in row.ports:
		if p.id not in ["rough_reject_in","skip_out"]:continue
		var marker:=Node3D.new()
		marker.name="Port_"+p.id
		marker.position=preload("res://scripts/asset_contract.gd").position(p,row.footprint)
		model.add_child(marker)
		var machine:=Node3D.new()
		machine.name="RoughFeed" if p.id=="rough_reject_in" else "SkipLift"
		model.add_child(machine)
		if p.id=="rough_reject_in":
			belt(machine,marker.position,Vector3(-5.50,.82,.70))
			belt(machine,Vector3(-5.50,.82,.70),Vector3(-5.40,.84,-1))
		else:
			var start:Vector3=model.get_node("Port_concentrate_out").position+Vector3(0,.03,-.53)
			var crest:=marker.position+Vector3(0,.09,-.50)
			belt(machine,start,crest)
			belt(machine,crest,marker.position)
		machine.hide()

static func pose(model:Node3D,b) -> void:
	var links:Dictionary=b.stats.get("connections",{})
	model.get_node("RoughFeed").visible=links.has("rough_reject_in")
	model.get_node("SkipLift").visible=links.has("skip_out")
	var player:AnimationPlayer=model.get_node("AnimationPlayer")
	player.assigned_animation="JigStroke"
	player.seek(float(int(b.stats.get("jig_minutes",0))%8)/8.*player.current_animation_length,true)
