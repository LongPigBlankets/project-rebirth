extends Node3D
## Lets the salvage-built Granulator work: the old boiler shell turns about its sloping axis with its two tyres and its gear ring, the small toothed wheel turns against the ring together with
## its shaft and belt wheel, grains fall from the shell's lip onto the tray, the shredder's flywheel spins and two paddles push the plastic north through the bath.
## Made for tools/blender/granulator_salvage_builder.py, whose TEETH, PIN, DROP and FALL these numbers repeat. The view calls run().
## The pose depends on the clock alone; the clock begins with the model as it is drawn.
const TURN:=9.          # seconds for one turn of the drum, counter-clockwise seen from the east
const TEETH:=44         # teeth of the gear ring
const PIN:=9            # teeth of the small wheel
const DROP:=.30         # metres from one falling grain to the next in its line
const FALL:=Vector3(.24,-.97,0.)    # the way they fall, a little to the east
const SPEED:=1.5        # metres a second
const FLY:=1.4          # seconds for one turn of the flywheel
const PUSH:=7.          # seconds for one turn of a paddle
const SETTLE:=.35       # share of full speed gained or lost in a second
var parts:={}
var speed:=0.
var clock:=0.
var glow:RefCounted
func fit() -> void:
	for id in parts: if is_instance_valid(parts[id][0]): parts[id][0].transform=parts[id][1]       # called again while it runs: back to rest first
	parts={}
	for n in find_children("Granulator*","Node3D",true,false):
		if not n is MeshInstance3D: parts[str(n.name)]=[n,n.transform]
	if glow==null: glow=preload("res://scripts/cooling_glow.gd").new(self)
	rest()
func rest() -> void:
	speed=0.; clock=0.; pose(0.)
func run(delta:float,working:bool) -> void:
	glow.run(delta,working,clock==0.)
	speed=move_toward(speed,1. if working else 0.,delta*SETTLE); clock+=delta*speed; pose(clock)
func pose(at:float) -> void:
	var angle:=at*TAU/TURN
	turn("GranulatorDrum",angle); turn("GranulatorPinion",-angle*TEETH/PIN); turn("GranulatorFlywheel",at*TAU/FLY)
	turn("GranulatorPaddle1",at*TAU/PUSH); turn("GranulatorPaddle2",at*TAU/PUSH)
	if parts.has("GranulatorFall"):         # nothing hangs in the air when the drum stands
		var n:Node3D=parts.GranulatorFall[0]; n.position=parts.GranulatorFall[1].origin+FALL.normalized()*fposmod(at*SPEED,DROP); n.visible=speed>.02
		for m in n.find_children("*","GeometryInstance3D",true,false): m.transparency=1.-speed
func turn(id:String,angle:float) -> void:
	if parts.has(id): parts[id][0].transform=parts[id][1]*Transform3D(Basis(Vector3.UP,fposmod(angle,TAU)),Vector3.ZERO)
