extends Node3D
## Draws the meadow's tufts near the camera (grass_field.gd). Farther out the ground is
## the same grass baked from above (tools/bake_meadow_ground.gd, ground.gdshader), so tufts are
## only needed where their shape shows: they sink into the baked ground between 44 and
## 56 m, so at the usual zooms (the focus view is 35 m out) the meadow under the camera is
## tufts. Tufts carry their variant id; the shader reads that variant's strips from the
## atlas (grass_library.gd), so one MultiMesh per 6 m cell draws every variant at once.
##
## Cells are grouped in 24 m blocks. A block's cells are made from the field's cached,
## world-space buffers when the block first comes near and released when it is far
## again, so only the grass around the camera is on the GPU. Instance buffers are never
## rebuilt; only visibility and the level-of-detail template change as the camera moves.
const Library=preload("res://scripts/grass_library.gd")
const DetailBatch=preload("res://scripts/detail_batch.gd")
const BLOCK_CELLS:=4
## A cell switches to level n once its nearest tuft is past the end of band n-1; by then
## the shader has shrunk away every strip that level drops, so the switch cannot pop.
const LOD_BANDS:=[Vector2(8.0,11.0),Vector2(16.0,20.0),Vector2(24.0,28.0)]
## Tufts sink into the baked ground across this band; cells past its end are not drawn.
const VANISH_BAND:=Vector2(44.0,56.0)
## As each level's dropped strips shrink away, the strips that stay widen by these factors
## (levels 1, 2, 3), so a tuft keeps most of its cover with fewer strips.
const WIDEN:=Vector3(1.4,1.8,2.0)
## Blocks nearer than OPEN_RANGE make their cells; blocks past RELEASE_RANGE free them.
## Both reach further when the vanish band does (a block opens 15 m before its tufts show).
const OPEN_RANGE:=45.0
const RELEASE_RANGE:=80.0
## Largest tuft scale the field makes (width, height), for culling bounds.
const MAX_SCALE:=Vector2(1.14,1.85)
## Only cells at this level or nearer cast shadows: past ~11 m the extra passes cost more
## than the blades' own shadows show. Grass still receives every shadow (trees, buildings).
var shadow_lod:=0
var lod_bands:Array=LOD_BANDS.duplicate()
var vanish_band:=VANISH_BAND
var widen:=WIDEN
var blocks:Array[Dictionary]=[]
var total_instances:int=0
var field
var material_override:ShaderMaterial
var cast_shadow:int=GeometryInstance3D.SHADOW_CASTING_SETTING_ON:
	set(value):
		cast_shadow=value
		for chunk in all_chunks(): chunk.node.cast_shadow=_shadow_for(chunk)

func _shadow_for(chunk:Dictionary) -> int:
	return cast_shadow if chunk.lod<=shadow_lod else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func level_for(distance:float) -> int:
	var level:=0
	for band in lod_bands:
		if distance>=band.y: level+=1
	return level

## Bounds of every tuft rooted between low and high, at any scale and in any wind.
static func bounds_for(low:Vector3,high:Vector3) -> AABB:
	var reach:=Library.bounds()
	var across:=maxf(maxf(-reach.position.x,reach.end.x),maxf(-reach.position.z,reach.end.z))*MAX_SCALE.x*WIDEN.x+0.35
	var up:=reach.end.y*MAX_SCALE.y+0.35
	return AABB(Vector3(low.x-across,low.y-0.1,low.z-across),Vector3(high.x-low.x+2.0*across,high.y-low.y+0.1+up,high.z-low.z+2.0*across))

## Changes level bands, the vanish band, widening or shadows (keys as the variables
## above) and passes them to the shader; the next update_visibility applies them.
func configure(settings:Dictionary) -> void:
	for key in settings:
		if key=="cast_shadow": cast_shadow=settings[key]
		else: set(key,settings[key])
	_sync_material()
	for chunk in all_chunks(): chunk.lod=-1

func _sync_material() -> void:
	material_override.set_shader_parameter("lod1_band",lod_bands[0])
	material_override.set_shader_parameter("lod2_band",lod_bands[1])
	material_override.set_shader_parameter("lod3_band",lod_bands[2])
	material_override.set_shader_parameter("vanish_band",vanish_band)
	material_override.set_shader_parameter("widen",widen)
	material_override.set_shader_parameter("apron",Vector2(field.APRON-field.APRON_FADE,field.APRON) if field!=null else Vector2(28.0,40.0))
	# The ground's far flowers take over where the tufts sink.
	if field!=null and field.terrain!=null and field.terrain.get("ground_material")!=null:
		field.terrain.ground_material.set_shader_parameter("tuft_vanish",vanish_band)

func build(grass_field,material:ShaderMaterial) -> void:
	field=grass_field
	material_override=material
	material.set_shader_parameter("grass_atlas",Library.atlas())
	material.set_shader_parameter("variant_first",Library.first_vertices())
	_sync_material()
	var grouped:Dictionary={}
	total_instances=0
	for key in field.cell_keys():
		var record:Dictionary=field.cell(key)
		if record.count==0: continue
		total_instances+=record.count
		_add_to_block(grouped,key,record.low,record.high)
	# The apron's cells are built when first needed; their bounds come from the ground.
	for key in field.apron_keys():
		var extent:Array[Vector3]=field.cell_extent(key)
		_add_to_block(grouped,key,extent[0],extent[1])
	for block in grouped.values():
		var bounds:=bounds_for(block.low,block.high)
		block.center=bounds.get_center()
		block.radius=bounds.size.length()*0.5
		blocks.append(block)

func _add_to_block(grouped:Dictionary,key:Vector2i,low:Vector3,high:Vector3) -> void:
	var block_key:=Vector2i(floori(float(key.x)/BLOCK_CELLS),floori(float(key.y)/BLOCK_CELLS))
	if not grouped.has(block_key): grouped[block_key]={"key":block_key,"cells":[],"chunks":[],"opened":{},"low":Vector3(INF,INF,INF),"high":Vector3(-INF,-INF,-INF)}
	var block:Dictionary=grouped[block_key]
	block.cells.append(key)
	block.low=block.low.min(low)
	block.high=block.high.max(high)

func _node(label:String,record:Dictionary) -> MultiMeshInstance3D:
	var instances:=MultiMesh.new()
	instances.transform_format=MultiMesh.TRANSFORM_3D
	instances.use_custom_data=true
	instances.mesh=Library.template(0)
	instances.instance_count=record.count
	instances.buffer=record.buffer
	instances.custom_aabb=bounds_for(record.low,record.high)
	var node:=MultiMeshInstance3D.new()
	node.name=label
	node.multimesh=instances
	node.material_override=material_override
	node.visible=false
	add_child(node)
	return node

## Apron cells built per frame at most (each takes a millisecond or two), so coming near
## the map's edge spreads the work instead of stalling one frame.
const BUILDS_PER_FRAME:=2
var _builds_left:=BUILDS_PER_FRAME
## True while cells near the camera still wait to be built.
var building:=false

## The cells of a block that has come near, made once from the field's buffers (an apron
## cell is built first, within this frame's allowance). False while cells remain.
func _open(block:Dictionary) -> bool:
	if block.opened.size()==block.cells.size(): return true
	for key in block.cells:
		if block.opened.has(key): continue
		if not field.cells.has(key):
			if _builds_left<=0: return false
			_builds_left-=1
			total_instances+=field.cell(key).count
		var record:Dictionary=field.cell(key)
		block.opened[key]=true
		if record.count==0: continue
		var node:=_node("Cell_%d_%d"%[key.x,key.y],record)
		var bounds:=node.multimesh.custom_aabb
		var chunk:={"node":node,"key":key,"center":bounds.get_center(),"radius":bounds.size.length()*0.5,"lod":0,"count":record.count}
		node.cast_shadow=_shadow_for(chunk)
		block.chunks.append(chunk)
	return true

func _release(block:Dictionary) -> void:
	for chunk in block.chunks: chunk.node.queue_free()
	block.chunks.clear()
	block.opened.clear()

## Rebuilds the tufts over an area (metres) whose ground changed, e.g. a levelled site:
## the field regenerates those cells at the new heights and any drawn cell takes the new
## buffer.
func refresh_area(area:Rect2) -> void:
	var from:=Vector2i((area.position/field.CELL).floor())
	var to:=Vector2i((area.end/field.CELL).ceil())
	for cz in range(from.y,to.y):
		for cx in range(from.x,to.x):
			var key:=Vector2i(cx,cz)
			if not field.cells.has(key): continue
			var old:Dictionary=field.cells[key]
			field.instance_count-=old.count
			for i in range(old.count): field.variant_counts[int(old.buffer[i*field.STRIDE+15])]-=1
			field.cells.erase(key)
			var record:Dictionary=field.cell(key)
			total_instances+=record.count-old.count
			for block in blocks:
				for chunk in block.chunks:
					if chunk.key!=key: continue
					var instances:MultiMesh=chunk.node.multimesh
					instances.instance_count=record.count
					if record.count>0: instances.buffer=record.buffer
					instances.custom_aabb=bounds_for(record.low,record.high)
					chunk.count=record.count

func all_chunks() -> Array[Dictionary]:
	var out:Array[Dictionary]=[]
	for block in blocks: out.append_array(block.chunks)
	return out

func update_visibility(camera:Camera3D) -> void:
	var inverse:=camera.global_transform.affine_inverse()
	var camera_position:=camera.global_position
	var projection:=camera.get_camera_projection()
	# Shadow and colour passes must choose the same shapes: they share the main camera.
	material_override.set_shader_parameter("lod_camera_position",camera_position)
	var open_range:=maxf(OPEN_RANGE,vanish_band.y+15.0)
	var release_range:=maxf(RELEASE_RANGE,open_range+35.0)
	_builds_left=BUILDS_PER_FRAME
	building=false
	for block in blocks:
		var nearest:float=maxf(0,camera_position.distance_to(block.center)-block.radius)
		if nearest>release_range: _release(block)
		if nearest>=open_range:
			for chunk in block.chunks: _show(chunk,false)
			continue
		if not _open(block): building=true
		for chunk in block.chunks:
			var near:float=maxf(0,camera_position.distance_to(chunk.center)-chunk.radius)
			var enabled:=near<vanish_band.y and DetailBatch.sphere_in_view(inverse*chunk.center,chunk.radius,projection,camera.near,camera.far)
			_show(chunk,enabled)
			if not enabled: continue
			var lod:=level_for(near)
			if lod!=chunk.lod:
				chunk.node.multimesh.mesh=Library.template(lod)
				chunk.lod=lod
				chunk.node.cast_shadow=_shadow_for(chunk)

func _show(chunk:Dictionary,enabled:bool) -> void:
	var node:MultiMeshInstance3D=chunk.node
	if node.visible!=enabled: node.visible=enabled

func stats() -> Dictionary:
	var result:Dictionary={"blocks":blocks.size(),"instances":total_instances,"open_chunks":0,"active_chunks":0,"active_instances":0,"triangles":0,"shadow_chunks":0,"levels":[0,0,0,0]}
	for chunk in all_chunks():
		result.open_chunks+=1
		var node:MultiMeshInstance3D=chunk.node
		if not node.visible: continue
		result.active_chunks+=1
		result.active_instances+=chunk.count
		result.triangles+=chunk.count*Library.triangles(chunk.lod)
		result.levels[chunk.lod]+=chunk.count
		if node.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF: result.shadow_chunks+=1
	return result
