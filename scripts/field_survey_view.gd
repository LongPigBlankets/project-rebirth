extends RefCounted
## Placement overlay only. Rings mark the acceptable centre of the footprint.
const Fields=preload("res://scripts/underground_fields.gd")

static func draw(world,parent:Node3D,kind:String) -> void:
	for field in Fields.Catalog.rows("underground_fields"):
		if not Fields.accepts(kind,field.type): continue
		var center:=Fields.center(field)
		var color:=Color("f4c272") if field.type.begins_with("crude") else Color("76e7ce")
		if field.type=="brine": color=Color("95d8ff")
		var amount:=Fields.left(world,field)
		if amount==0: color=Color("b5aeac")
		var mat:=StandardMaterial3D.new()
		mat.albedo_color=color
		mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.no_depth_test=true
		mat.cull_mode=BaseMaterial3D.CULL_DISABLED
		var ring:=ImmediateMesh.new()
		ring.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP,mat)
		for i in 65:
			var angle:=TAU*i/64.
			var radial:=Vector3(cos(angle),0,sin(angle))
			for radius in [field.radius_m-.14,field.radius_m+.14]:
				var point:Vector3=center+radial*radius
				point.y=world.walking_surface_height(point)+.1
				ring.surface_add_vertex(point-parent.position)
		ring.surface_end()
		var marker:=MeshInstance3D.new()
		marker.mesh=ring
		marker.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(marker)
		var label:=Label3D.new()
		label.name=field.id
		label.text=Fields.summary(world,field)
		label.font_size=24
		label.outline_size=7
		label.pixel_size=.036
		label.modulate=color
		label.no_depth_test=true
		label.billboard=BaseMaterial3D.BILLBOARD_ENABLED
		center.y=world.walking_surface_height(center)+2.
		label.position=center-parent.position
		parent.add_child(label)
