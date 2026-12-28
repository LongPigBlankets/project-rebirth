extends Node3D
## Lets a Granulator work: the drum turns about its sloping axis and drives its bed up the north wall, the pinion turns against it, buckets rise behind the lift's window,
## and grains fall from the lip onto the heap. Made for tools/blender/granulator_plant_builder.py, whose TEETH, PIN, STEP, DROP and FALL these numbers repeat.
## Nothing in the game calls it yet. The pose depends on the clock alone; the clock begins with the model as it is drawn.
const TURN:=7.          # seconds for one turn of the drum
const PIN:=13           # teeth of the pinion; the ring has 80 at grade 1 and 88 at grade 2
const STEP:=.5          # metres from one bucket to the next
const LIFT:=.45         # metres a second: how fast the buckets rise
const DROP:=.36         # metres from one falling grain to the next in its line
const FALL:=Vector3(.42,-1.,0.)     # the way they fall, a little to the east
const SPEED:=1.9        # metres a second
const SETTLE:=.35       # share of full speed gained or lost in a second
var parts:={}
var teeth:=80
var speed:=0.
var clock:=0.
func fit() -> void:
	for id in parts: if is_instance_valid(parts[id][0]): parts[id][0].transform=parts[id][1]       # called again while it runs: back to rest first
	parts={}
	for n in find_children("Granulator*","Node3D",true,false):
		if not n is MeshInstance3D: parts[str(n.name)]=[n,n.transform]
	teeth=88 if parts.has("GranulatorDrum") and parts.GranulatorDrum[1].origin.y>4.9 else 80      # the high end lies at 4.80 m at grade 1, at 5.05 m at grade 2
	rest()
func rest() -> void:
	speed=0.; clock=0.; pose(0.)
func run(delta:float,working:bool) -> void:
	speed=move_toward(speed,1. if working else 0.,delta*SETTLE); clock+=delta*speed; pose(clock)
func pose(at:float) -> void:
	var angle:=at*TAU/TURN
	turn("GranulatorDrum",angle); turn("GranulatorPinion",-angle*teeth/PIN)
	put("GranulatorBuckets",Vector3.UP*fposmod(at*LIFT,STEP)); put("GranulatorFall",FALL.normalized()*fposmod(at*SPEED,DROP))
	if parts.has("GranulatorFall"):         # nothing hangs in the air when the drum stands
		var n:Node3D=parts.GranulatorFall[0]; n.visible=speed>.02
		for m in n.find_children("*","GeometryInstance3D",true,false): m.transparency=1.-speed
func turn(id:String,angle:float) -> void:
	if parts.has(id): parts[id][0].transform=parts[id][1]*Transform3D(Basis(Vector3.UP,fposmod(angle,TAU)),Vector3.ZERO)
func put(id:String,by:Vector3) -> void:
	if parts.has(id): parts[id][0].position=parts[id][1].origin+by
