extends Node3D
## Lets a Compressor of grade 2 to 4 work. Made for tools/blender/compressor_plant_builder.py; nothing in the game calls it yet.
## The great wheel turns; at grade 2 the small pulley on the motor's shaft turns with it, faster by as much as it is smaller. At grades 2 and 3 the piston rods slide in and out with the wheel's
## crank: the rods of one row move apart and together, the second row a quarter turn behind the first. The four fans turn slowly enough that one can follow their blades.
## At rest everything stands exactly as the model is drawn. The pose depends on the clock alone.
const SETTLE:=4.          # seconds to reach full speed, and to run down
const WHEEL:=1.5          # radians a second
const FAN:=2.4            # radians a second; seven blades, so one passes about every 0.4 seconds
const PULLEY:=2.45/.405   # how much smaller the motor's pulley is than the wheel
const THROW:=.20          # metres a rod slides to either side; THROW in the builder
var parts:={}
var speed:=0.
var clock:=0.
func fit() -> void:
	parts={}
	for found in find_children("Compressor*","Node3D",true,false):
		if not found is MeshInstance3D: parts[str(found.name)]=[found,found.transform]
	rest()
func rest() -> void:
	speed=0.; clock=0.; pose(0.)
func run(delta:float,working:bool) -> void:
	if delta<=0. or parts.is_empty() or (not working and speed<=0.): return
	speed=move_toward(speed,1. if working else 0.,delta/SETTLE)
	clock+=delta*speed; pose(clock)
func pose(at:float) -> void:
	for id:String in parts:
		var built:Transform3D=parts[id][1]; var node:Node3D=parts[id][0]
		if id=="CompressorWheel": node.transform=turned(built,-at*WHEEL)
		elif id=="CompressorPulley": node.transform=turned(built,-at*WHEEL*PULLEY)
		elif id.begins_with("CompressorFan"): node.transform=turned(built,-at*FAN)
		elif id.begins_with("CompressorRod"):       # CompressorRodWest1, CompressorRodEast2: the side it moves on and its row
			var row:=id.right(1).to_int()-1; var way:=-1. if "West" in id else 1.
			node.transform=Transform3D(built.basis,built.origin+Vector3.RIGHT*way*THROW*(sin(at*WHEEL+row*PI*.5)-sin(row*PI*.5)))
static func turned(built:Transform3D,angle:float) -> Transform3D:
	return Transform3D(built.basis*Basis(Vector3.UP,angle),built.origin)
