extends Node3D
## The Cokers at work. The view calls run(); lengths come from tools/blender/coker_builder.py.
## A winch lets the drill down into a drum and draws it up again. With two drums they take turns. The crane lifts coke out of the pit and
## drops it on the slide to the hopper. From grade 2 a small toothed wheel turns the kiln.
const SETTLE:=3. # Seconds to reach full speed, and to run down.
const DRILL:=46. # Seconds for one drill to go down and come up.
const KILN:=.3 # Radians a second.
const TEETH:=48./12. # The kiln's ring against the small wheel.
const CRANE:=34. # Seconds for one load.
## [low, high] of the drill's drive, and the drum of its winch, in metres above the ground: LOWEST, HIGH and TOP in the builder.
const REACH:={"coker_g1":[22.35,29.,31.58],"coker_g2":[24.15,33.,35.58],"coker_g3":[27.75,36.5,39.08]}
const HEAD:=1.46 # The rope is tied this high on the drive.
## The crane's round: when, the bridge's z, the trolley's x along the bridge, how far the grab hangs down, how wide it is open (1 as built).
## It bites in the heap, and lets go over the top of the slide.
const PICK:=-2.6
const DROP:=4.95
const ROUND:=[[0.,5.1,PICK,2.0,.2],[3.,5.6,PICK,2.0,1.],[8.,5.6,PICK,5.4,1.],[10.5,5.6,PICK,5.4,.1],[16.,5.6,PICK,.9,.1],[23.,7.,DROP,.9,.1],[25.,7.,DROP,.9,1.],[27.,7.,DROP,.9,1.],[34.,5.1,PICK,2.0,.2]]
var parts:={}
var kind:=""
var clock:=0.
var speed:=0.
func fit() -> void:
	kind=str(name).trim_prefix("DetailedPower_")
	for found in find_children("Coker*","Node3D",true,false):
		if not found is MeshInstance3D: parts[str(found.name).trim_prefix("Coker")]=[found,found.transform]
	rest()
func rest() -> void: speed=0.; clock=0.; pose(0.)
func node(id:String) -> Node3D: return parts[id][0]
func run(delta:float,working:bool) -> void:
	if delta<=0. or parts.is_empty() or (not working and speed<=0.): return
	speed=move_toward(speed,1. if working else 0.,delta/SETTLE)
	clock+=delta*speed
	pose(clock)
## Where the crane is at a moment of its round: bridge, trolley, how far down, how wide open.
static func crane(at:float) -> Array:
	var t:=fposmod(at,CRANE)
	for i in range(1,ROUND.size()):
		if t>ROUND[i][0]: continue
		var share:=smoothstep(0.,1.,inverse_lerp(ROUND[i-1][0],ROUND[i][0],t))
		return range(1,5).map(func(k): return lerpf(ROUND[i-1][k],ROUND[i][k],share))
	return ROUND[0].slice(1)
func pose(at:float) -> void:
	var reach:Array=REACH[kind]
	for i in 2:
		if not parts.has("Drill%d"%i): continue
		# The drill on the right starts low, the one on the left high.
		var high:=.5+.5*cos(TAU*(at/DRILL+(.5 if i==1 or not parts.has("Drill1") else 0.)))
		var y:=lerpf(reach[0],reach[1],smoothstep(0.,1.,high))
		node("Drill%d"%i).position.y=y
		node("Rope%d"%i).scale.y=reach[2]-y-HEAD
	var c:=crane(at)
	node("Bridge").position.z=c[0]
	node("Trolley").position.x=c[1]
	node("Cable").scale.y=c[2]+.3
	node("Grab").position.y=-c[2]-.12
	for i in 2:
		var built:Transform3D=parts["Jaw%d"%i][1]
		node("Jaw%d"%i).transform=Transform3D(Basis().slerp(built.basis,c[3]),built.origin)
	for turning in [["Kiln",1.],["Pinion",-TEETH]]:
		if not parts.has(turning[0]): continue
		var built:Transform3D=parts[turning[0]][1]
		node(turning[0]).transform=built*Transform3D(Basis(Vector3.UP,fposmod(at*KILN,TAU)*turning[1]),Vector3.ZERO)
