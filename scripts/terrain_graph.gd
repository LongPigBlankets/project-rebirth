extends AStar2D
## Explicit edges exclude cliffs; dynamic filtering prevents solid corner cuts.
var width:=1
var elevations:=PackedFloat32Array()
func _compute_cost(from_id: int,to_id: int) -> float:
	return get_point_position(from_id).distance_to(get_point_position(to_id))*(2.0 if elevations[to_id]>elevations[from_id]+0.00001 else 1.0)
func _filter_neighbor(from_id: int,to_id: int) -> bool:
	var ax:=from_id%width
	var bx:=to_id%width
	var az:=from_id/width
	var bz:=to_id/width
	if ax==bx or az==bz: return false
	return is_point_disabled(az*width+bx) or is_point_disabled(bz*width+ax)
