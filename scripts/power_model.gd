extends Node3D
## Articulation uses the simulation's saved phase, never wall-clock simulation.
var parts:Dictionary={}
func part(id:String) -> Node3D:
	if not parts.has(id): parts[id]=find_child(id,true,false)
	return parts[id]
func sync_power(phase:float) -> void:
	for id in ["WheelRotor","DriveRotor","GeneratorRotor","GearRotor268","GearRotor191","GearRotor105"]:
		var p:=part(id)
		# Generator is a direct, coaxial shaft drive; no fictitious internal 4:1 gearbox.
		if p!=null: p.rotation.x=phase*(-2 if id=="GearRotor191" else 1)
	# Bevel branches turn about Z: the south gear meshes beside the drive gear and follows it,
	# while the north gear meshes on the far side and turns the other way.
	for id in ["BranchSouthRotor","BranchNorthRotor"]:
		var branch:=part(id)
		if branch!=null: branch.rotation.z=phase*(-1 if id=="BranchNorthRotor" else 1)
