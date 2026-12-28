extends RefCounted
## Direct-dock fittings on existing models. Keep routed pipe banks independent.
const Contract = preload("res://scripts/asset_contract.gd")

static func fit(model:Node3D, kind:String) -> void:
	var site:Dictionary=Definitions.BUILDING_TYPES[kind]
	for port in site.ports:
		if not port.get("process_adapter",false): continue
		var anchor:=Node3D.new()
		anchor.name="Port_"+port.id
		model.add_child(anchor)
		anchor.position=Contract.position(port,site.footprint)
		# Local +X points into the building. The flange ends flush with its plot.
		if port.direction=="east": anchor.rotation.y=PI
		var steel:=Color("58656a")
		var collar:=Color("cf903f") if port.transport_class=="gas" else Color("40868c")
		if port.transport_class=="hot_water": collar=Color("ce783c")
		if port.transport_class=="palletized":
			_piece(anchor,Vector3(1.35,-.09,0),Vector3(2.7,.18,1.36),steel)
			for sign_z in [-1,1]:
				_piece(anchor,Vector3(1.35,.04,sign_z*.68),Vector3(2.7,.14,.08),Color("c18b42"))
		else:
			_piece(anchor,Vector3(1.38,0,0),Vector3(2.64,.24,.24),steel,true)
			_piece(anchor,Vector3(.06,0,0),Vector3(.12,.42,.42),steel,true)
			_piece(anchor,Vector3(.27,0,0),Vector3(.19,.29,.29),collar,true)
			if port.low_height>=0: # A second flange for the Water Pipe.
				var drop:float=port.low_height-port.height
				_piece(anchor,Vector3(.06,drop,0),Vector3(.12,.24,.24),collar,true)
				_piece(anchor,Vector3(.2,drop,0),Vector3(.3,.14,.14),steel,true)
				_piece(anchor,Vector3(.32,drop/2,0),Vector3(.14,absf(drop),.14),steel)
		_piece(anchor,Vector3(.68,-port.height/2,0),Vector3(.18,port.height-.1,.23),steel)

static func _piece(parent:Node3D, center:Vector3, size:Vector3, color:Color, round_pipe:=false) -> void:
	var part:=MeshInstance3D.new()
	if round_pipe:
		var pipe:=CylinderMesh.new()
		pipe.radial_segments=12
		pipe.rings=1
		pipe.height=size.x
		pipe.top_radius=size.y/2
		pipe.bottom_radius=size.y/2
		part.mesh=pipe
		part.rotation.z=PI/2
	else:
		var box:=BoxMesh.new()
		box.size=size
		part.mesh=box
	var mat:=StandardMaterial3D.new()
	mat.albedo_color=color
	mat.metallic=.52
	mat.roughness=.68
	part.material_override=mat
	part.position=center
	parent.add_child(part)
