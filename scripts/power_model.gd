extends Node3D
## Articulation uses the simulation's saved phase, never wall-clock simulation.
var parts:Dictionary={}
# Water wheels turn so their bottom paddles move with the current; set from the river.
var spin:=1.0
func part(id:String) -> Node3D:
	if not parts.has(id): parts[id]=find_child(id,true,false)
	return parts[id]
static func river_downstream(quarter_turns:int,flow:Vector2) -> float:
	# Compares the model's +Z, after the building's quarter turns, with the river's direction.
	var angle:=-quarter_turns*PI*.5
	return -1.0 if Vector2(sin(angle),cos(angle)).dot(flow)<-.001 else 1.0
func set_river(surface_y:float,downstream:float) -> void:
	# Turning about +X moves the bottom paddles toward -Z, so the spin follows the current.
	spin=-downstream
	for id in ["WheelFroth","WheelSpray"]:
		var sheet=part(id)
		if sheet==null: continue
		sheet.material_override.set_shader_parameter("downstream",downstream)
		if id=="WheelFroth": sheet.position.y=surface_y+.02
		else: sheet.position=Vector3(sheet.position.x,surface_y+.7,2.71*downstream)
func sync_power(phase:float,running:bool=true) -> void:
	for id in ["WheelRotor","DriveRotor","GeneratorRotor"]:
		var p:=part(id)
		# Wheel and generator are direct, coaxial shaft drives; no fictitious gearboxes.
		if p!=null: p.rotation.x=phase*(spin if id=="WheelRotor" else 1.0)
	# Hydro G2: 38-tooth vertical wheel drives the 32-tooth horizontal pinion.
	# At the shared pitch cone, opposite angular signs give equal contact velocity.
	var turbine:=part("TurbineRotor")
	if turbine!=null: turbine.rotation.y=-phase*(32.0/38.0)
	# Bevel branches turn about Z: the south gear meshes beside the drive gear and follows it,
	# while the north gear meshes on the far side and turns the other way.
	for id in ["BranchSouthRotor","BranchNorthRotor"]:
		var branch:=part(id)
		if branch!=null: branch.rotation.z=phase*(-1 if id=="BranchNorthRotor" else 1)
	for id in ["WheelFroth","WheelSpray"]:
		var sheet=part(id)
		if sheet!=null:
			sheet.material_override.set_shader_parameter("phase",phase)
			sheet.material_override.set_shader_parameter("churn",1.0 if running else 0.0)
