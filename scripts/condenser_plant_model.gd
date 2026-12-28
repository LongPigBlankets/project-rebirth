extends Node3D
## Lets a Condenser of grade 2 or 3 work. Made for tools/blender/condenser_plant_builder.py; nothing in the game calls it yet.
## The large fans in the front gable turn slowly enough that one can follow their blades. Behind the glass of the lying drum the two liquids rise and
## fall together by 3 cm, as slowly as a full drum does. At rest everything stands exactly as the model is drawn. The pose depends on the clock alone.
const SETTLE:=4.          # seconds to reach full speed, and to run down
const FAN:=2.2            # radians a second; eight blades at grade 2 and seven at grade 3, so one passes about every 0.4 seconds
const SWAY:=.03           # metres the liquids rise and fall; the picture behind the glass is that much taller than the window
const WAVE:=.9            # radians a second of that swell
var parts:={}
var speed:=0.
var clock:=0.
func fit() -> void:
	parts={}
	for found in find_children("Condenser*","Node3D",true,false):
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
		if id.begins_with("CondenserFan"): node.transform=turned(built,at*FAN)
		elif id=="CondenserLevel": node.transform=Transform3D(built.basis,built.origin+Vector3.UP*SWAY*sin(at*WAVE))
static func turned(built:Transform3D,angle:float) -> Transform3D:
	return Transform3D(built.basis*Basis(Vector3.UP,angle),built.origin)
