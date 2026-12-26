extends RefCounted
## The grade 1 Liquid Storage (tools/blender/liquid_store_builder.py) shows what it holds: the water stands that high under
## the glass roof and in the level window on its front.
const Water:=preload("res://shaders/station_water.gdshader")
const Loose:=preload("res://scripts/loose_store.gd")
const KIND:="liquid_storage_g1"
## Heights of the builder: the tank's floor and the water when it is full, in metres. The window begins a little above the floor.
const FLOOR:=1.76
const FULL:=5.15
const SILL:=.10
static var surface:ShaderMaterial
static var glass:StandardMaterial3D

static func dress(model:Node3D) -> void:
	if surface==null:
		surface=ShaderMaterial.new(); surface.shader=Water; surface.resource_name="Liquid_Storage_Water"; surface.set_shader_parameter("kind",3)
		glass=StandardMaterial3D.new(); glass.resource_name="Liquid_Storage_Glass"; glass.albedo_color=Color(.50,.62,.62,.06); glass.roughness=.12; glass.metallic_specular=.7
		glass.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA; glass.render_priority=1 # Drawn over the water it covers.
	for part in [["Pool",surface],["Glass",glass]]:
		for mesh in model.find_child(part[0],true,false).find_children("*","MeshInstance3D",true,false):
			mesh.set_surface_override_material(0,part[1]); mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Painted panels and clean galvanised sheet are the Loose Stores' own.
	Loose.coat(model)
	sync(model,1.)
static func height(share:float) -> float: return lerpf(FLOOR,FULL,clampf(share,0.,1.))
static func sync(model:Node3D,share:float) -> void:
	share=snappedf(clampf(share,0.,1.),.002)
	if model.get_meta("water",-1.)==share: return
	model.set_meta("water",share)
	var pool:Node3D=model.find_child("Pool",true,false); var gauge:Node3D=model.find_child("Gauge",true,false); var column:=height(share)-FLOOR-SILL
	pool.visible=share>0.; pool.position.y=height(share)
	gauge.visible=column>.02; gauge.scale.y=maxf(column,.02)
