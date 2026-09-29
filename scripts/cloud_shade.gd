extends RefCounted
## Cloud shadows for what Godot's standard materials draw: buildings, settlers, carts and
## goods. The land's own shaders take the clouds' shadows in their light
## (sunlight.gdshaderinc); these take them from a pass drawn over them, their
## material_overlay (shaders/cloud_shade.gdshader), so a tent under a cloud darkens with
## the meadow round it. world_view.gd gives it to each mesh as it enters the world.
const SHADER:=preload("res://shaders/cloud_shade.gdshader")
static var overlay:ShaderMaterial
## Whether the overlay is drawn. While no cloud shades anything (by night, or under a look
## without clouds) it is taken off, so nothing is drawn twice for nothing.
static var enabled:=true
## False keeps it off whatever the sky does (captures and timings).
static var allowed:=true
## The meshes given it, pruned of freed ones as the list doubles.
static var covered:Array[WeakRef]=[]
static var prune_at:=64

## Gives the overlay to every mesh under a node that can take it.
static func cover(node:Node) -> void:
	if node is MeshInstance3D: cover_mesh(node)
	for child in node.get_children(): cover(child)

## A mesh takes it when each of its surfaces is drawn by a lit, opaque standard material
## (see takes()) and nothing else is drawn over it.
static func cover_mesh(mesh:MeshInstance3D) -> void:
	if not is_instance_valid(mesh) or mesh.has_meta("cloud_shade") or mesh.material_overlay!=null or mesh.mesh==null: return
	if mesh.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY: return
	for surface in range(mesh.mesh.get_surface_count()):
		if not takes(mesh.get_active_material(surface)): return
	if overlay==null:
		overlay=ShaderMaterial.new()
		overlay.shader=SHADER
	mesh.set_meta("cloud_shade",true)
	if enabled: mesh.material_overlay=overlay
	if covered.size()>=prune_at:
		_prune()
		prune_at=maxi(64,covered.size()*2)
	covered.append(weakref(mesh))

## Puts the overlay on the covered meshes, or takes it off.
static func set_enabled(on:bool) -> void:
	on=on and allowed
	if on==enabled: return
	enabled=on
	_prune()
	for ref in covered:
		var mesh:MeshInstance3D=ref.get_ref()
		mesh.material_overlay=overlay if on else null

static func _prune() -> void:
	var kept:Array[WeakRef]=[]
	for ref in covered:
		if is_instance_valid(ref.get_ref()): kept.append(ref)
	covered=kept

## Whether the pass can follow a material: standard (or none, Godot's default), lit,
## opaque, blended normally, drawn where its mesh is, and not glowing (a lamp or a fire
## keeps its light under a cloud).
static func takes(material:Material) -> bool:
	if material==null: return true
	var standard:=material as BaseMaterial3D
	if standard==null: return false
	return standard.shading_mode!=BaseMaterial3D.SHADING_MODE_UNSHADED \
		and standard.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED \
		and standard.blend_mode==BaseMaterial3D.BLEND_MODE_MIX \
		and standard.billboard_mode==BaseMaterial3D.BILLBOARD_DISABLED \
		and not standard.grow and not standard.no_depth_test \
		and not standard.emission_enabled
