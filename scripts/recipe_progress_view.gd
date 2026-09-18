extends Node3D
## Two inexpensive, camera-facing quads; no per-building SubViewport textures.
var fill:=MeshInstance3D.new()
var last_progress: float=-1
func _ready() -> void:
	var background:=MeshInstance3D.new()
	background.mesh=QuadMesh.new()
	background.mesh.size=Vector2(2.8,0.20)
	background.material_override=_material(Color("182c28"))
	add_child(background)
	fill.mesh=QuadMesh.new()
	fill.mesh.size=Vector2(0.01,0.14)
	fill.position.z=0.01
	fill.material_override=_material(Color("d9bb77"))
	add_child(fill)
	for node in [background,fill]: node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func _material(color: Color) -> StandardMaterial3D:
	var material:=StandardMaterial3D.new()
	material.albedo_color=color
	material.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	material.cull_mode=BaseMaterial3D.CULL_DISABLED
	return material
func update_progress(progress: float,camera: Camera3D) -> void:
	var value:=clampf(progress,0,1)
	if value!=last_progress:
		last_progress=value
		fill.visible=value>0
		fill.mesh.size=Vector2(maxf(0.001,2.74*value),0.14)
		fill.position.x=-2.74*(1-value)/2
	if camera!=null: look_at(camera.global_position,Vector3.UP,true)
