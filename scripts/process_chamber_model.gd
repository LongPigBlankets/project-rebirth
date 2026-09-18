extends Node3D
## Snapshot-only presentation. No timers, particles, lights or simulation logic.
var lid:Node3D
var hot:Node3D
func sync_state(usable:bool, processing:bool, molten:bool) -> void:
	if lid==null: lid=find_child("ChamberLid",true,false)
	if hot==null: hot=find_child("ChamberHot",true,false)
	# Keep heat enclosed during a batch. Lift only for cold maintenance/loading.
	var warm:=usable and (processing or molten)
	if lid!=null: lid.rotation.x=0.0 if warm or not usable else deg_to_rad(-17.0)
	if hot!=null: hot.visible=warm
