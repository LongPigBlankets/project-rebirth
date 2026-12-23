extends RefCounted
## Places the valley's trees (tree_library.gd grows them). A tree's species follows its
## site (poplars and birches by water, spruce and fir on the uplands, oaks, maples and
## elms on the meadow and in the woods, one species leading each grove), its form whether
## it stands alone or among others, and its variant, turn and size its id. Near trees
## show every twig and card; past FAR_RANGE a lighter mesh takes over. Shadows always
## come from the lighter mesh (a child casting shadows only): leaf cards drawn into every
## shadow cascade are most of a wood's cost, and the lighter crown's shadow looks the same.
const Library=preload("res://scripts/tree_library.gd")
## Metres from the camera where the far mesh takes over, at exactly the same distance for both
## (detail_levels.gd says why there is no margin). The switch is not dithered: a dithered crossfade
## shaded every leaf layer and cost a wood five times as much.
const FAR_RANGE:=45.0
static var collision_cache: Dictionary = {}
static var _woods: Dictionary = {}
static var _woods_source: int = 0

static func create(seed_id: int, species: int = -1, form: int = Library.OPEN) -> MeshInstance3D:
	if species<0: species=posmod(seed_id,Library.VALLEY_COUNT)
	var variant:=posmod(seed_id*7+3,Library.VARIANTS)
	var tree:=MeshInstance3D.new()
	tree.name="%s_%d"%[str(Library.NAMES[species]).capitalize(),variant]
	tree.mesh=Library.tree(species,variant,form,0)
	tree.rotation.y=float(seed_id)*2.39996
	var size:=0.88+float(posmod(seed_id*7,13))*0.022
	tree.scale=Vector3(size,size,size)
	tree.visibility_range_end=FAR_RANGE
	tree.visibility_range_fade_mode=GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	tree.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var far:=MeshInstance3D.new()
	far.name="Far"
	far.mesh=Library.tree(species,variant,form,1)
	far.visibility_range_begin=FAR_RANGE
	far.visibility_range_fade_mode=GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	far.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	tree.custom_aabb=tree.mesh.get_aabb().merge(far.mesh.get_aabb())
	far.custom_aabb=tree.custom_aabb
	tree.add_child(far)
	var shade:=MeshInstance3D.new()
	shade.name="Shade"
	shade.mesh=far.mesh
	shade.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	tree.add_child(shade)
	return tree

## Picking follows the tree's trunk and crown (tree_library.gd's proxy).
static func collision_for(mesh: Mesh) -> Shape3D:
	if not collision_cache.has(mesh):
		var proxy:=Library.proxy_for(mesh)
		var shape:=(proxy if proxy!=null else mesh).create_trimesh_shape()
		shape.backface_collision = true
		collision_cache[mesh] = shape
	return collision_cache[mesh]

## Species and form for a wood resource: Vector2i(species, form).
static func site(state, resource: Dictionary) -> Vector2i:
	var woods:=_wood_cells(state)
	var cell:=DataSchema.vector2i_value(resource.cell)
	var id:=int(resource.id)
	var neighbours:=0
	for dz in range(-2,3):
		for dx in range(-2,3):
			if (dx!=0 or dz!=0) and Vector2(dx,dz).length()<=2.5 and woods.has(cell+Vector2i(dx,dz)): neighbours+=1
	var form:=Library.STAND if neighbours>=2 else Library.OPEN
	var near_water:=false
	for dz in range(-4,5):
		for dx in range(-4,5):
			if Vector2(dx,dz).length()<=4.5 and state.water_tiles.has(cell+Vector2i(dx,dz)):
				near_water=true
				break
		if near_water: break
	var elevation:float=state.walking_surface_height(Definitions.tile_center(cell))
	var weights:Array
	if near_water: weights=[0.5,1.0,3.0,2.0,3.0,0.0,0.0]
	elif elevation>=2.5: weights=[1.0,0.0,2.0,0.0,0.0,3.0,3.0]
	elif form==Library.STAND: weights=[3.0,2.5,1.5,1.5,0.0,1.5,1.0]
	else: weights=[4.0,3.0,1.5,2.0,0.5,0.0,0.0]
	# Groves: one species leads each patch of about 12 m.
	var patch:=Vector2i(floori(cell.x/6.0),floori(cell.y/6.0))
	var lead:=_pick(weights,hash(patch)%1000/1000.0)
	weights[lead]=float(weights[lead])*4.0
	return Vector2i(_pick(weights,hash(id*7919+13)%1000/1000.0),form)

static func _pick(weights:Array,roll:float) -> int:
	var total:=0.0
	for w in weights: total+=float(w)
	var at:=roll*total
	for i in range(weights.size()):
		at-=float(weights[i])
		if at<0.0: return i
	return weights.size()-1

static func _wood_cells(state) -> Dictionary:
	if _woods_source!=state.get_instance_id() or _woods.is_empty():
		_woods.clear()
		for r in state.resources:
			if r.good=="wood": _woods[DataSchema.vector2i_value(r.cell)]=true
		_woods_source=state.get_instance_id()
	return _woods
