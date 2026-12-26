extends RefCounted
## The grade 1 Coolant Tank (tools/blender/coolant_tank_builder.py) shows what it holds: the water stands that high in the
## open part, and the red pointer on the front board with it.
const Water:=preload("res://shaders/station_water.gdshader")
const Loose:=preload("res://scripts/loose_store.gd")
const KIND:="coolant_tank_g1"
## Heights of the builder: the tank's floor and the water when it is full, in metres.
const FLOOR:=1.30
const FULL:=4.80
static var surface:ShaderMaterial

static func dress(model:Node3D) -> void:
	if surface==null:
		surface=ShaderMaterial.new(); surface.shader=Water; surface.resource_name="Coolant_Tank_Water"; surface.set_shader_parameter("kind",3)
	for mesh in model.find_child("Pool",true,false).find_children("*","MeshInstance3D",true,false):
		mesh.set_surface_override_material(0,surface); mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Clean galvanised sheet, painted beams and grey boards are the Loose Stores' own.
	Loose.coat(model)
	sync(model,1.)
static func height(share:float) -> float: return lerpf(FLOOR,FULL,clampf(share,0.,1.))
static func sync(model:Node3D,share:float) -> void:
	share=snappedf(clampf(share,0.,1.),.002)
	if model.get_meta("water",-1.)==share: return
	model.set_meta("water",share)
	var pool:Node3D=model.find_child("Pool",true,false)
	pool.visible=share>0.; pool.position.y=height(share)
	model.find_child("Float",true,false).position.y=lerpf(FLOOR+.18,FULL,share)
