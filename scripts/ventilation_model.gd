extends Node3D
## Snapshot-driven animation only. No process callback, lights or distance polling.
var pinion:Node3D
var coupling:Node3D
func sync_drive(phase:float) -> void:
	if pinion==null: pinion=find_child("VentilationPinion",true,false)
	if coupling==null: coupling=find_child("VentilationCoupling",true,false)
	if pinion!=null: pinion.rotation.x=-phase*1.5
	if coupling!=null: coupling.rotation.x=phase
