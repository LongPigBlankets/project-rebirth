extends Node3D
## The Liquid Reactors at work. The view calls run(); the parts come from tools/blender/liquid_reactor_builder.py.
## Every kettle's stirrer turns slowly round its own shaft. At grade 1 a lorry's propeller shaft drives it through the lorry's axle and turns faster.
const SETTLE:=3. # Seconds to reach full speed, and to run down.
const STIR:=.55 # Radians a second.
## How fast each part turns against the main stirrer: the axle's gears make the shaft faster, and the second kettle turns the other way.
const SHARE:={"Stirrer0":1.,"Stirrer1":-1.4,"Shaft":4.}
var parts:={}
var clock:=0.
var speed:=0.
func fit() -> void:
	for found in find_children("Liquid*","Node3D",true,false):
		if not found is MeshInstance3D: parts[str(found.name).trim_prefix("Liquid")]=[found,found.transform]
	rest()
func rest() -> void: speed=0.; clock=0.; pose(0.)
func run(delta:float,working:bool) -> void:
	if delta<=0. or parts.is_empty() or (not working and speed<=0.): return
	speed=move_toward(speed,1. if working else 0.,delta/SETTLE)
	clock+=delta*speed
	pose(clock)
func pose(at:float) -> void:
	for id in parts:
		var built:Transform3D=parts[id][1]
		parts[id][0].transform=Transform3D(built.basis*Basis(Vector3.UP,at*STIR*SHARE[id]),built.origin)
