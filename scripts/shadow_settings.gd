extends RefCounted
## Persistent graphics preferences, independent of saved settlements and UI drafts.
const OPTIONS=[
	["small_casters","Disable grass and pebble shadow casting","Enabled: small details still receive shadows, but no longer cast their own."],
	["tree_proxies","Simplified tree shadow meshes","Enabled: detailed trees remain visible; low-polygon canopies cast their shadows."],
	["two_cascades","Two shadow cascades","Enabled: two shadow regions instead of four. Keeps the selected shadow-map resolution."],
	["adaptive_distance","Zoom-dependent shadow distance","Enabled: shorter, smoothly fading shadow range when close; wider coverage when zoomed out."],
	["lower_resolution","2048px shadow map","Enabled: 2048px instead of 4096px. Faster, with softer or less detailed edges."]
]
const LIGHTING_OPTIONS=[
	["contact_shading","Contact shading (SSAO)","Enabled: subtle local shade where buildings, trees and people meet the ground."]
]
var values: Dictionary={}
var path: String="user://graphics.cfg"
var proxy_mesh: ArrayMesh
const Looks = preload("res://scripts/lighting_looks.gd")
const WaterLook = preload("res://scripts/water_look.gd")
var lighting_look: String = "baseline"
var water_quality: String = WaterLook.DEFAULT_QUALITY

func _init() -> void:
	for option in OPTIONS: values[option[0]]=false
	values.contact_shading=true

func load_preferences() -> void:
	var config:=ConfigFile.new()
	if config.load(path)!=OK: return
	lighting_look = Looks.validated(str(config.get_value("lighting", "look", "baseline")))
	water_quality = WaterLook.validated_quality(str(config.get_value("water", "quality", WaterLook.DEFAULT_QUALITY)))
	for key in values:
		values[key]=config.get_value("lighting" if key=="contact_shading" else "shadows",key,key=="contact_shading")==true

func commit(draft: Dictionary, look: String = "", water: String = "") -> Error:
	var config:=ConfigFile.new()
	var next: Dictionary={}
	var next_look := lighting_look if look.is_empty() else Looks.validated(look)
	var next_water := water_quality if water.is_empty() else WaterLook.validated_quality(water)
	config.set_value("lighting", "look", next_look)
	config.set_value("water", "quality", next_water)
	for key in values:
		next[key]=draft.get(key,values[key])==true
		config.set_value("lighting" if key=="contact_shading" else "shadows",key,next[key])
	var error:=config.save(path)
	if error==OK:
		values=next
		lighting_look=next_look
		water_quality=next_water
	return error

func apply_to(view: WorldView, zoom: float) -> void:
	view.lighting.set_look(lighting_look)
	Looks.terrain(view, lighting_look)
	WaterLook.set_quality(view, water_quality)
	view.environment_settings.ssao_enabled=values.contact_shading
	view.sunlight.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if values.two_cascades else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	RenderingServer.directional_shadow_atlas_set_size(2048 if values.lower_resolution else 4096,true)
	var terrain:=view.map_layer.get_node("Terrain")
	for label in ["MeadowTufts","BankPebbles"]:
		terrain.get_node(label).cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if values.small_casters else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	for resource in view.state.resources:
		if resource.good!="wood": continue
		var parent: Node3D=view.resource_nodes[resource.id]
		var tree:=parent.get_child(0) as MeshInstance3D
		var proxy:=tree.get_node_or_null("ShadowProxy") as MeshInstance3D
		if proxy==null and values.tree_proxies:
			proxy=MeshInstance3D.new()
			proxy.name="ShadowProxy"
			proxy.mesh=_proxy()
			proxy.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			tree.add_child(proxy)
		tree.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if values.tree_proxies else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		if proxy!=null: proxy.visible=values.tree_proxies
	update_distance(view,zoom)

func update_distance(view: WorldView,zoom: float) -> void:
	# Cover the target even at maximum zoom: range is measured from the camera.
	view.sunlight.directional_shadow_max_distance=clampf(zoom*1.35+30.0,65,400) if values.adaptive_distance else 230.0
	view.sunlight.directional_shadow_fade_start=0.75 if values.adaptive_distance else 0.8

func _proxy() -> ArrayMesh:
	if proxy_mesh!=null: return proxy_mesh
	var surface:=SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var canopy:=SphereMesh.new()
	canopy.radial_segments=8
	canopy.rings=3
	for part in [Vector4(0,5.4,0,1.9),Vector4(-1.0,4.1,0.4,1.4),Vector4(1.0,4.7,-0.6,1.5),Vector4(0.1,6.8,0.1,1.2)]:
		var basis:=Basis.IDENTITY.scaled(Vector3(part.w*2,part.w*1.5,part.w*2))
		surface.append_from(canopy,0,Transform3D(basis,Vector3(part.x,part.y,part.z)))
	var trunk:=CylinderMesh.new()
	trunk.top_radius=0.12
	trunk.bottom_radius=0.26
	trunk.height=5
	trunk.radial_segments=6
	surface.append_from(trunk,0,Transform3D(Basis.IDENTITY,Vector3(0,2.5,0)))
	proxy_mesh=surface.commit()
	return proxy_mesh
