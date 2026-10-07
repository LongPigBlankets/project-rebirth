extends Node3D
## Falling rain (weather.gd), drawn on sheets hung in front of the camera at growing
## distances (shaders/rain.gdshader): from a few metres, for a camera at eye height, to most
## of the way to the ground below the opening camera. Shown only while it rains.
const SHADER:=preload("res://shaders/rain.gdshader")
## Metres from the camera to each sheet.
const DISTANCES:=[2.5,6.0,14.0,32.0,72.0]
## How hard it rains (0 to 1), and how bright the day is (0 to 1); world_view.gd sets both.
var amount:=0.0
var light:=1.0
var sheets:Array[MeshInstance3D]=[]

func _ready() -> void:
	for distance in DISTANCES:
		var sheet:=MeshInstance3D.new()
		sheet.name="RainSheet%d"%sheets.size()
		sheet.mesh=QuadMesh.new()
		sheet.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		sheet.gi_mode=GeometryInstance3D.GI_MODE_DISABLED
		sheet.extra_cull_margin=16384.0
		var material:=ShaderMaterial.new()
		material.shader=SHADER
		material.set_shader_parameter("near_drops",1.0 if distance<4.0 else 0.0)
		sheet.material_override=material
		add_child(sheet)
		sheets.append(sheet)
	visible=false

func _process(_delta:float) -> void:
	var camera:=get_viewport().get_camera_3d()
	visible=amount>0.001 and camera!=null
	if not visible: return
	var view:=get_viewport().get_visible_rect().size
	var aspect:=view.x/maxf(view.y,1.0)
	var frame:=camera.global_transform
	var spread:=2.0*tan(deg_to_rad(camera.fov)*0.5)
	var tint:=Color(0.5,0.53,0.56)*lerpf(0.12,1.0,light)
	for i in range(sheets.size()):
		var distance:float=DISTANCES[i]
		var height:=distance*spread*1.15
		var sheet:=sheets[i]
		sheet.global_transform=Transform3D(frame.basis,frame.origin-frame.basis.z*distance)
		sheet.scale=Vector3(height*aspect,height,1.0)
		var material:ShaderMaterial=sheet.material_override
		material.set_shader_parameter("amount",amount)
		material.set_shader_parameter("pixel",distance*spread/maxf(view.y,1.0))
		material.set_shader_parameter("tint",Vector3(tint.r,tint.g,tint.b))

## Captures: pins the rain's clock (seconds).
func freeze(time:float) -> void:
	for sheet in sheets: (sheet.material_override as ShaderMaterial).set_shader_parameter("motion_time",time)
