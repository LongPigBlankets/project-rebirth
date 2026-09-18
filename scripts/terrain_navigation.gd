extends RefCounted
## Grid-compatible facade. Flat fixtures keep native grid speed and tie-breaking.
const Elevation=preload("res://scripts/terrain_elevation.gd")
const Graph=preload("res://scripts/terrain_graph.gd")
var grid:=AStarGrid2D.new()
var graph
var heights: Dictionary={}
var region: Rect2i:
	get: return grid.region
	set(value): grid.region=value
var cell_size: Vector2:
	get: return grid.cell_size
	set(value): grid.cell_size=value
var diagonal_mode: int:
	get: return grid.diagonal_mode
	set(value): grid.diagonal_mode=value
var default_compute_heuristic: int:
	get: return grid.default_compute_heuristic
	set(value): grid.default_compute_heuristic=value
var default_estimate_heuristic: int:
	get: return grid.default_estimate_heuristic
	set(value): grid.default_estimate_heuristic=value
var built_region:=Rect2i()
func update() -> void:
	grid.update()
	if graph!=null and built_region!=region: configure(heights,true)
func configure(value: Dictionary,force: bool=false) -> void:
	if not force and heights==value and built_region==region: return
	heights=value.duplicate()
	built_region=region
	graph=null
	if heights.is_empty(): return
	graph=Graph.new()
	graph.width=region.size.x
	graph.neighbor_filter_enabled=true
	graph.reserve_space(region.size.x*region.size.y)
	graph.elevations.resize(region.size.x*region.size.y)
	for z in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x):
			var tile:=Vector2i(x,z)
			var id:=_id(tile)
			graph.add_point(id,Vector2(tile)*cell_size)
			graph.elevations[id]=Elevation.level(heights,tile)
			graph.set_point_disabled(id,grid.is_point_solid(tile))
	for z in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x):
			var tile:=Vector2i(x,z)
			for delta in [Vector2i.RIGHT,Vector2i.DOWN,Vector2i(1,1),Vector2i(-1,1)]:
				var next: Vector2i=tile+delta
				if region.has_point(next) and Elevation.edge_allowed(heights,tile,next): graph.connect_points(_id(tile),_id(next))
func _id(tile: Vector2i) -> int: return (tile.y-region.position.y)*region.size.x+tile.x-region.position.x
func is_in_boundsv(tile: Vector2i) -> bool: return region.has_point(tile)
func is_point_solid(tile: Vector2i) -> bool: return not region.has_point(tile) or grid.is_point_solid(tile)
func set_point_solid(tile: Vector2i,solid: bool=true) -> void:
	grid.set_point_solid(tile,solid)
	if graph!=null: graph.set_point_disabled(_id(tile),solid)
func fill_solid_region(rect: Rect2i,solid: bool=true) -> void:
	grid.fill_solid_region(rect,solid)
	if graph==null: return
	var clipped:=rect.intersection(region)
	for z in range(clipped.position.y,clipped.end.y):
		for x in range(clipped.position.x,clipped.end.x): graph.set_point_disabled(_id(Vector2i(x,z)),solid)
func get_id_path(from: Vector2i,to: Vector2i,allow_partial: bool=false) -> Array[Vector2i]:
	if graph==null: return grid.get_id_path(from,to,allow_partial)
	var result: Array[Vector2i]=[]
	if not region.has_point(from) or not region.has_point(to) or is_point_solid(from) or is_point_solid(to): return result
	for id in graph.get_id_path(_id(from),_id(to),allow_partial): result.append(region.position+Vector2i(id%region.size.x,id/region.size.x))
	return result
