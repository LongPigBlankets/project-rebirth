extends Node3D
## Draws the meadow's tufts near the camera (grass_field.gd). Farther out the ground is
## the same grass baked from above (tools/bake_meadow_ground.gd, ground.gdshader), so tufts are
## only needed where their shape shows. All of them are drawn to 44 m from the camera;
## beyond, they thin out one by one (the share drawn falls cubically to none at 110 m), so
## a low camera looking far ahead sees no line where the tufts end. Tufts carry their variant id; the shader reads that variant's strips from the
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
## Tufts thin out across this band (grass_field.gd kept_share); cells past its end are not
## drawn, and a cell draws only as many of its first (lowest-rank) tufts as are kept at
## its nearest point.
const VANISH_BAND:=Vector2(44.0,110.0)
## Up the hills past the map's edge, seen from a low camera, the band reaches this much
## further: a slope facing the camera shows the ground between its tufts, where flat
## meadow seen at a graze hides it, so it needs its tufts further out to read as grass.
## A camera high above sees the hills from above, where the baked ground serves.
const APRON_REACH:=1.6
## And up there far fewer thin out: the share kept falls as (1 - u)^HILL_THINNING across
## the band rather than cubically (at 120 m about 60% of tufts rather than 8%), so a
## hillside reads as sward, not a sprinkle.
const HILL_THINNING:=0.6
## Far tufts on a hillside facing the camera change width and height by these (x, y):
## 1.8 times as wide and 0.8 times as tall, so the many read as turf, not stubble.
const HILL_FILL:=Vector2(0.8,-0.2)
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
var apron_reach:=APRON_REACH
var hill_thinning:=HILL_THINNING
var hill_fill:=HILL_FILL
## This frame's thinning power over the hills (3, the meadow's, for a high camera).
var thinning_now:=3.0
## This frame's stretch of the band over the hills (1 for a high camera).
var reach_now:=1.0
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
	# Tufts on slopes lean their base with the ground: the downhill edge dips below the origin.
	return AABB(Vector3(low.x-across,low.y-0.45,low.z-across),Vector3(high.x-low.x+2.0*across,high.y-low.y+0.45+up,high.z-low.z+2.0*across))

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
	material_override.set_shader_parameter("apron",Vector2(field.APRON-field.APRON_FADE,field.APRON) if field!=null else Vector2(55.0,90.0))
	material_override.set_shader_parameter("apron_reach",reach_now)
	material_override.set_shader_parameter("hill_thinning",thinning_now)
	material_override.set_shader_parameter("hill_fill",hill_fill)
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
	# The apron's cells are built when first needed, and dropped again when the camera
	# leaves; until built, their bounds come from the ground.
	for key in field.apron_keys():
		var extent:Array[Vector3]=field.cell_extent(key)
		_add_to_block(grouped,key,extent[0],extent[1])
		apron_cells[key]=true
	for block in grouped.values():
		var bounds:=bounds_for(block.low,block.high)
		block.center=bounds.get_center()
		block.radius=bounds.size.length()*0.5
		# How far up the hills its furthest cell reaches: the block opens as far out as
		# that cell's tufts can be seen.
		var most:=0.0
		for key in block.cells: most=maxf(most,_uphill(key))
		block.uphill=most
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
## The apron's cells (grass_field.gd apron_keys).
var apron_cells:={}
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
		var chunk:={"node":node,"key":key,"center":bounds.get_center(),"radius":bounds.size.length()*0.5,"lod":0,"count":record.count,"uphill":_uphill(key)}
		node.cast_shadow=_shadow_for(chunk)
		block.chunks.append(chunk)
	return true

func _release(block:Dictionary) -> void:
	if block.chunks.is_empty() and block.opened.is_empty(): return
	for chunk in block.chunks: chunk.node.queue_free()
	block.chunks.clear()
	block.opened.clear()
	# The apron's built cells are dropped too (rebuilt if the camera returns), so wandering
	# along the edges does not pile up tufts.
	for key in block.cells:
		if not apron_cells.has(key) or not field.cells.has(key): continue
		var record:Dictionary=field.cells[key]
		field.instance_count-=record.count
		for i in range(record.count): field.variant_counts[int(record.buffer[i*field.STRIDE+15])]-=1
		total_instances-=record.count
		field.cells.erase(key)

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
					instances.visible_instance_count=-1
					chunk.drawn=record.count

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
	# The band stretches over the hills only for a camera low over the ground.
	var height:float=camera_position.y-(float(field.terrain.surface_height(camera_position.x,camera_position.z)) if field!=null and field.terrain!=null else 0.0)
	var low:=1.0-smoothstep(15.0,40.0,height)
	var reach:=lerpf(1.0,apron_reach,low)
	var thinning:=lerpf(3.0,hill_thinning,low)
	if not is_equal_approx(reach,reach_now) or not is_equal_approx(thinning,thinning_now):
		reach_now=reach
		thinning_now=thinning
		material_override.set_shader_parameter("apron_reach",reach_now)
		material_override.set_shader_parameter("hill_thinning",thinning_now)
		# The far meadow's mottling, which stands in for tufts too far off to draw.
		if field!=null and field.terrain!=null and field.terrain.get("ground_material")!=null:
			field.terrain.ground_material.set_shader_parameter("low_camera",low)
	_builds_left=BUILDS_PER_FRAME
	building=false
	# Nearest blocks first, so cells still to be built appear from the camera outward.
	var near_blocks:=[]
	for block in blocks:
		var nearest:float=maxf(0,camera_position.distance_to(block.center)-block.radius)
		# Blocks up the hills open further out for a low camera, as their tufts reach.
		var stretch:=lerpf(1.0,reach_now,float(block.get("uphill",0.0)))
		if nearest>release_range*stretch: _release(block)
		if nearest>=open_range*stretch:
			for chunk in block.chunks: _show(chunk,false)
			continue
		near_blocks.append([nearest,block])
	near_blocks.sort_custom(func(a,b): return a[0]<b[0])
	for entry in near_blocks:
		var block:Dictionary=entry[1]
		if not _open(block): building=true
		for chunk in block.chunks:
			var near:float=maxf(0,camera_position.distance_to(chunk.center)-chunk.radius)
			var far:=far_reach(chunk)
			var enabled:=near<far and DetailBatch.sphere_in_view(inverse*chunk.center,chunk.radius,projection,camera.near,camera.far)
			_show(chunk,enabled)
			if not enabled: continue
			var lod:=level_for(near)
			if lod!=chunk.lod:
				chunk.node.multimesh.mesh=Library.template(lod)
				chunk.lod=lod
				chunk.node.cast_shadow=_shadow_for(chunk)
			# Only the tufts still kept at the cell's nearest point are submitted.
			var share:float=field.kept_share((near-vanish_band.x)/(far-vanish_band.x),lerpf(3.0,thinning_now,float(chunk.get("uphill",0.0))))
			var drawn:int=chunk.count if share>=1.0 else mini(chunk.count,ceili(chunk.count*share)+4)
			if drawn!=chunk.get("drawn",chunk.count):
				chunk.node.multimesh.visible_instance_count=drawn
				chunk.drawn=drawn

## Where a cell's tufts are all gone: the vanish band's end, stretched over the hills.
func far_reach(chunk:Dictionary) -> float:
	return vanish_band.y*lerpf(1.0,reach_now,float(chunk.get("uphill",0.0)))

## How far up the hills past the map's edge a cell reaches, 0 to 1 (its outermost corner,
## so the stretch is never less than any of its tufts take in meadow.gdshader).
func _uphill(key:Vector2i) -> float:
	var most:=-INF
	for corner in [Vector2(0,0),Vector2(1,0),Vector2(0,1),Vector2(1,1)]:
		var at:Vector2=(Vector2(key)+corner)*field.CELL
		most=maxf(most,field.outside_map(at.x,at.y))
	return smoothstep(0.0,20.0,most)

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
		# Drawn tufts: far cells draw only the ranks still in reach.
		var drawn:int=chunk.get("drawn",chunk.count)
		result.active_instances+=drawn
		result.triangles+=drawn*Library.triangles(chunk.lod)
		result.levels[chunk.lod]+=drawn
		if node.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF: result.shadow_chunks+=1
	return result
