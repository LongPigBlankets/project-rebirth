extends AStar2D
## Explicit edges exclude cliffs; dynamic filtering prevents solid corner cuts and
## crossing hall walls.
var width:=1
var straight:=2.0
var vertical:=2.0
var diagonal:=Vector2(2,2).length()
var elevations:=PackedFloat32Array()
## Hall walls (terrain_navigation.gd): Vector2i(lower id, higher id) of each walled edge.
var walls:={}
func _compute_cost(from_id: int,to_id: int) -> float:
	var gap:=absi(from_id-to_id)
	return (vertical if gap==width else straight if gap==1 and from_id/width==to_id/width else diagonal)*(2.0 if elevations[to_id]>elevations[from_id]+0.00001 else 1.0)
func _filter_neighbor(from_id: int,to_id: int) -> bool:
	var ax:=from_id%width
	var bx:=to_id%width
	var az:=from_id/width
	var bz:=to_id/width
	if ax==bx or az==bz: return not walls.is_empty() and _walled(from_id,to_id)
	var c1:=az*width+bx
	var c2:=bz*width+ax
	if is_point_disabled(c1) or is_point_disabled(c2): return true
	# A diagonal step passes the corner between four tiles: no wall may meet there.
	return not walls.is_empty() and (_walled(from_id,c1) or _walled(c1,to_id) or _walled(from_id,c2) or _walled(c2,to_id))
func _walled(a: int,b: int) -> bool:
	return walls.has(Vector2i(mini(a,b),maxi(a,b)))
