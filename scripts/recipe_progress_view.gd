extends Node3D
## The bar over a building that shows how far its present batch is: a dark strip that fills from the left, with a picture of
## what is being made. Three camera-facing quads; no per-building SubViewport textures. It stands above the roof, is never
## hidden behind anything, and keeps its size on the screen as the camera pulls back, up to the building's own width.
const WIDE:=2.8
const HIGH:=.30
const RUNNING:=Color("a9cdb8") # The mint of the selection plates.
const HELD:=Color("f0ad4e") # Begun, but waiting for something.
const ON_SCREEN:=.055 # Metres of width for each metre to the camera, about 90 pixels.
var fill:=MeshInstance3D.new()
var picture:=MeshInstance3D.new()
var widest:=8. # Metres; world_view.gd sets the building's own width.
var last_progress: float=-1
var shown_good:="-"
func _ready() -> void:
	var edge:=_quad(Vector2(WIDE+.10,HIGH+.10),Color("f1ebe0"),0)
	var background:=_quad(Vector2(WIDE,HIGH),Color("231a18"),1)
	add_child(edge); add_child(background)
	fill=_quad(Vector2(0.01,HIGH-.06),RUNNING,2); add_child(fill)
	picture=_quad(Vector2(.95,.95),Color.WHITE,3); picture.position.x=-WIDE*.5-.60; picture.visible=false
	picture.material_override.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	add_child(picture)
func _quad(size: Vector2,color: Color,order: int) -> MeshInstance3D:
	var node:=MeshInstance3D.new(); node.mesh=QuadMesh.new(); node.mesh.size=size
	node.material_override=_material(color); node.material_override.render_priority=100+order
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return node
func _material(color: Color) -> StandardMaterial3D:
	var material:=StandardMaterial3D.new()
	material.albedo_color=color
	material.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	material.cull_mode=BaseMaterial3D.CULL_DISABLED
	material.no_depth_test=true; material.disable_fog=true
	material.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA # Drawn after the solid world, in the order given.
	return material
## `running` is false for a batch that has begun but stands still. `good` is what the recipe makes.
func update_progress(progress: float,camera: Camera3D,running: bool=true,good: String="") -> void:
	var value:=clampf(progress,0,1)
	if value!=last_progress:
		last_progress=value
		fill.visible=value>0
		fill.mesh.size=Vector2(maxf(0.001,(WIDE-.06)*value),HIGH-.06)
		fill.position.x=-(WIDE-.06)*(1-value)/2
	fill.material_override.albedo_color=RUNNING if running else HELD
	if good!=shown_good:
		shown_good=good
		var art:Texture2D=preload("res://scripts/good_icons.gd").installed(good) if not good.is_empty() else null
		picture.visible=art!=null; picture.material_override.albedo_texture=art
	if camera==null: return
	scale=Vector3.ONE*clampf(global_position.distance_to(camera.global_position)*ON_SCREEN,WIDE,maxf(WIDE,widest))/WIDE
	global_basis=camera.global_basis.orthonormalized().scaled(scale)
