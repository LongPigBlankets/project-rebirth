extends Node3D
## Lets a Settling Tank work: the bridge turns slowly round the basin, its four wheels roll on the rim, the large pulley of its drive runs (grade 1), and the spiral carries sand up its trough.
## Made for tools/blender/settling_tank_plant_builder.py, whose places (the basin's middle, the wheels' radius) these numbers repeat. Nothing in the game calls it yet.
## The pose depends on the clock alone; the clock begins with the model as it is drawn, with the bridge's west end at the platform's gate.
const TURN:=80.         # seconds for one turn of the bridge, counter-clockwise seen from above: 0.6 m a second at the rim
const PIVOT:=Vector3(1.,0.,4.)      # the middle of the basin, metres from the middle of the plot
const ROLL:=7.409/.2    # turns of a wheel to one of the bridge: the rail's radius over the wheel's
const PULLEY:=90.       # turns of the pulley to one of the bridge
const SPIRAL:=6.        # seconds for one turn of the spiral
const SETTLE:=.25       # share of full speed gained or lost in a second
const CARRIED:=["SettlingWheel1","SettlingWheel2","SettlingWheel3","SettlingWheel4","SettlingPulley"]
var parts:={}
var speed:=0.
var clock:=0.
func fit() -> void:
	for id in parts: if is_instance_valid(parts[id][0]): parts[id][0].transform=parts[id][1]       # called again while it runs: back to rest first
	parts={}
	for n in find_children("Settling*","Node3D",true,false):
		if not n is MeshInstance3D: parts[str(n.name)]=[n,n.transform]
	rest()
func rest() -> void:
	speed=0.; clock=0.; pose(0.)
func run(delta:float,working:bool) -> void:
	speed=move_toward(speed,1. if working else 0.,delta*SETTLE); clock+=delta*speed; pose(clock)
func pose(at:float) -> void:
	var turns:=at/TURN; var round_:=Basis(Vector3.UP,fposmod(turns,1.)*TAU); var carry:=Transform3D(round_,PIVOT-round_*PIVOT)
	if parts.has("SettlingBridge"): parts.SettlingBridge[0].transform=carry*parts.SettlingBridge[1]
	for id in CARRIED:
		if parts.has(id): parts[id][0].transform=carry*parts[id][1]*spin(turns*(PULLEY if id=="SettlingPulley" else -ROLL))
	if parts.has("SettlingSpiral"): parts.SettlingSpiral[0].transform=parts.SettlingSpiral[1]*spin(at/SPIRAL)
func spin(turns:float) -> Transform3D:
	return Transform3D(Basis(Vector3.UP,fposmod(turns,1.)*TAU),Vector3.ZERO)
