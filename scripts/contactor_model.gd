extends Node3D
## The Contactors at work. The view calls run(); the parts come from tools/blender/contactor_plant_builder.py.
## The rain behind the glass is two sheets of drops, one behind the other. Each sinks by exactly one length of its own pattern and starts again, so that it seems to fall without end;
## the lengths differ from each other and from the height of a pane, so no pane looks like its neighbour. When work stops, the drops slow down and fade away.
## What drives the gas turns round its own shaft: the belt's pulley at grade 1, the coupling at 2 and 3, the wheel behind its glass at 4.
const SETTLE:=3. # Seconds to reach full speed, and to run down.
const FALL:={"Rain":3.,"RainBehind":1.7,"Rain1":1.04,"Rain1Behind":.79} # The length of each sheet's pattern in metres, as in the builder.
const SPEED:=1.1 # How fast the drops fall, in metres a second.
## Radians a second. The engine's pulley at grade 1 is 2.4 times smaller than the blower's and turns that much faster.
const TURN:={"Blower":3.,"Engine":7.2}
var parts:={}
var drops:Array[Node]=[]
var clock:=0.
var speed:=0.
func fit() -> void:
	for found in find_children("Contactor*","Node3D",true,false):
		if found is MeshInstance3D: continue
		var id:=str(found.name).trim_prefix("Contactor")
		parts[id]=[found,found.transform]
		if FALL.has(id): drops.append_array(found.find_children("*","GeometryInstance3D",true,false))
	rest()
func rest() -> void: speed=0.; clock=0.; pose(0.)
func run(delta:float,working:bool) -> void:
	if delta<=0. or parts.is_empty() or (not working and speed<=0.): return
	speed=move_toward(speed,1. if working else 0.,delta/SETTLE)
	clock+=delta*speed
	pose(clock)
func pose(at:float) -> void:
	for sheet:GeometryInstance3D in drops: sheet.transparency=1.-speed
	for id in parts:
		var built:Transform3D=parts[id][1]
		if FALL.has(id): parts[id][0].transform=Transform3D(built.basis,built.origin+Vector3.DOWN*fposmod(at*SPEED,FALL[id]))
		else: parts[id][0].transform=Transform3D(built.basis*Basis(Vector3.UP,at*TURN[id]),built.origin)
