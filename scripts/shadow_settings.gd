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
const TreeLibrary = preload("res://scripts/tree_library.gd")
var lighting_look: String = Looks.DEFAULT
var water_quality: String = WaterLook.DEFAULT_QUALITY
## Anti-aliasing and 3D render scale. TAA and FSR 2 need Forward+; Compatibility keeps
## MSAA and scales bilinearly. Below native scale FSR 2 does the anti-aliasing itself.
const AA_MODES:=["msaa","taa","fxaa","off"]
const AA_LABELS:=["MSAA 2×","TAA","FXAA","Off"]
const RENDER_SCALES:=[1.0,0.77,0.67,0.5]
const SCALE_LABELS:=["Native","FSR 2, 77%","FSR 2, 67%","FSR 2, 50%"]
var anti_aliasing: String = "msaa"
var render_scale: float = 1.0

func _init() -> void:
	for option in OPTIONS: values[option[0]]=false
	values.contact_shading=true

func load_preferences() -> void:
	var config:=ConfigFile.new()
	if config.load(path)!=OK: return
	lighting_look = Looks.validated(str(config.get_value("lighting", "look", Looks.DEFAULT)))
	# Preferences saved before the default look last changed take the new default once;
	# a look chosen since (saved with the current version) stays.
	if int(config.get_value("lighting", "look_default", 1)) < Looks.DEFAULT_VERSION: lighting_look = Looks.DEFAULT
	water_quality = WaterLook.validated_quality(str(config.get_value("water", "quality", WaterLook.DEFAULT_QUALITY)))
	anti_aliasing = _aa(str(config.get_value("display", "anti_aliasing", "msaa")))
	render_scale = _scale(float(config.get_value("display", "render_scale", 1.0)))
	for key in values:
		values[key]=config.get_value("lighting" if key=="contact_shading" else "shadows",key,key=="contact_shading")==true

func commit(draft: Dictionary, look: String = "", water: String = "", aa: String = "", scale: float = 0.0) -> Error:
	var config:=ConfigFile.new()
	var next: Dictionary={}
	var next_look := lighting_look if look.is_empty() else Looks.validated(look)
	var next_water := water_quality if water.is_empty() else WaterLook.validated_quality(water)
	var next_aa := anti_aliasing if aa.is_empty() else _aa(aa)
	var next_scale := render_scale if scale<=0.0 else _scale(scale)
	config.set_value("lighting", "look", next_look)
	config.set_value("lighting", "look_default", Looks.DEFAULT_VERSION)
	config.set_value("water", "quality", next_water)
	config.set_value("display", "anti_aliasing", next_aa)
	config.set_value("display", "render_scale", next_scale)
	for key in values:
		next[key]=draft.get(key,values[key])==true
		config.set_value("lighting" if key=="contact_shading" else "shadows",key,next[key])
	var error:=config.save(path)
	if error==OK:
		values=next
		lighting_look=next_look
		water_quality=next_water
		anti_aliasing=next_aa
		render_scale=next_scale
	return error

static func _aa(id: String) -> String:
	return id if id in AA_MODES else "msaa"

static func _scale(value: float) -> float:
	for scale in RENDER_SCALES:
		if is_equal_approx(scale,value): return scale
	return 1.0

## Anti-aliasing and render scale on the game's viewport.
func apply_display(viewport: Viewport) -> void:
	var forward:=RenderingServer.get_current_rendering_method()!="gl_compatibility"
	var scaled:=render_scale<1.0
	viewport.scaling_3d_scale=render_scale
	viewport.scaling_3d_mode=Viewport.SCALING_3D_MODE_FSR2 if forward and scaled else Viewport.SCALING_3D_MODE_BILINEAR
	var fsr:=forward and scaled
	viewport.msaa_3d=Viewport.MSAA_2X if (anti_aliasing=="msaa" or (anti_aliasing=="taa" and not forward)) and not fsr else Viewport.MSAA_DISABLED
	viewport.use_taa=anti_aliasing=="taa" and forward and not fsr
	viewport.screen_space_aa=Viewport.SCREEN_SPACE_AA_FXAA if anti_aliasing=="fxaa" and not fsr else Viewport.SCREEN_SPACE_AA_DISABLED

func apply_to(view: WorldView, zoom: float) -> void:
	view.lighting.set_look(lighting_look)
	Looks.terrain(view, lighting_look)
	WaterLook.set_quality(view, water_quality)
	if view.is_inside_tree(): apply_display(view.get_viewport())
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
			var own:=TreeLibrary.proxy_for(tree.mesh)
			proxy.mesh=own if own!=null else _proxy()
			proxy.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			tree.add_child(proxy)
		# Trees from tree_factory.gd cast through their "Shade" child; older ones themselves.
		var shade:=tree.get_node_or_null("Shade") as MeshInstance3D
		if shade!=null: shade.visible=not values.tree_proxies
		else: tree.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if values.tree_proxies else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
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
