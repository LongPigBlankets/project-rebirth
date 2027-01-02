extends Node3D
## Lets a Drawing & Extrusion works run: the drums pull the wire, each a little faster than the one before, and the harp's two wheels turn with the last of them.
## Grade 1: the chain draws the carriage east and with it a rod through the die; the finished rod falls into the trough and rolls beside the others, the carriage comes back, a new end is pushed through.
## Grade 2: the ram presses a billet into the container while the loader sinks, backs away into the oven and brings the next one. Grade 3: a robot does the loader's work from a hatch; the cable reel and the roof fan turn.
## Made for tools/blender/drawing_plant_builder.py, whose sizes the constants repeat. The view calls run(). The pose depends on the clock alone; at 0 everything stands as the model is drawn.
const WIRE:={1:.8,2:1.2,3:1.5}                           # metres a second behind the last drum
const DRAW:=1.16                                         # so much faster runs the wire behind each die
const DRUM:={1:.81,2:.68,3:.61}                          # radius of the wound wire
const TOP:={1:1.279,2:1.424,3:1.576}                     # and of the strands on the harp's upper wheel
const LOW:={1:1.029,2:1.174,3:1.276}                     # and on its lower one
const SETTLE:=.4
# grade 1
const SPROCKET:=.40; const RATIO:=40./12.; const PITCH:=.42       # chain wheel, big gear over small one, two links of the chain
const WEST:=-2.1; const EAST:=1.9; const PULL:=14.; const BACK:=6.; const DROP:=1.6; const GRIP:=1.4
const ROD:=3.29; const TIP:=.08; const FALL:=.885; const ROLL:=.20; const EASE:=.6       # length of the drawn rod at rest; how it lies down
# grades 2 and 3
const GAP:=.10; const NOSE:=.42; const STROKE:={2:1.38,3:1.15}    # the ram meets the billet, holds it in the container's mouth, has pressed it in
const LOAD:=2.45; const SINK:=.17
const LIFT:=.48; const SHELF:=1.05; const BEHIND:=.92             # the hand over the billet; way of a billet from the hatch onto the shelf; so far behind the hatch's glow a new one waits
const REEL:=1.7; const FAN:=-9.
var parts:={}
var grade:=0
var speed:=0.
var clock:=0.
var glow:RefCounted
func fit() -> void:
	parts={}
	for n in find_children("Drawing*","Node3D",true,false):
		if not n is MeshInstance3D: parts[str(n.name)]=[n,n.transform]
	grade=1 if parts.has("DrawingCarriage") else 2 if parts.has("DrawingLoader") else 3 if parts.has("DrawingRobot") else 0
	if glow==null: glow=preload("res://scripts/cooling_glow.gd").new(self)
	rest()
func rest() -> void:
	speed=0.; clock=0.; pose(0.)
func run(delta:float,working:bool) -> void:
	glow.run(delta,working,clock==0.)
	speed=move_toward(speed,1. if working else 0.,delta*SETTLE); clock+=delta*speed; pose(clock)
func pose(at:float) -> void:
	if grade==0: return
	var drums:=0
	while parts.has("DrawingDrum%d"%(drums+1)): drums+=1
	for i in drums: turn("DrawingDrum%d"%(i+1),at*WIRE[grade]*pow(DRAW,i+1-drums)/DRUM[grade])
	turn("DrawingWheelTop",-at*WIRE[grade]/TOP[grade]); turn("DrawingWheelLow",-at*WIRE[grade]/LOW[grade])       # the wire comes in below: seen from the south both turn against the clock
	if grade==1: bench(at)
	elif grade==2: press(at)
	else: robot(at); turn("DrawingReel",at*REEL); turn("DrawingFan",at*FAN)
## How far a load has come after `t` of `all` seconds: it starts and stops gently and runs evenly between.
static func way(t:float,all:float) -> float:
	t=clampf(t,0.,all); var full:=all-EASE
	if t<EASE: return t*t/(2.*EASE)/full
	if t>all-EASE: return 1.-(all-t)*(all-t)/(2.*EASE)/full
	return (t-EASE/2.)/full
static func eased(t:float) -> float: return smoothstep(0.,1.,clampf(t,0.,1.))
func bench(at:float) -> void:
	var t:=fposmod(at-WEST/(EAST-WEST)*(PULL-EASE)+EASE/2.,PULL+DROP+BACK+GRIP); var x:=EAST; var long:=0.; var south:=0.; var down:=0.; var along:=0.; var shown:=true       # at 0 the carriage stands where it is drawn
	if t<PULL: x=lerpf(WEST,EAST,way(t,PULL)); long=ROD+x
	elif t<PULL+DROP:
		var u:=t-PULL; long=ROD+EAST; along=TIP*eased(u/.4); down=minf(FALL,4.9*maxf(0.,u-.4)*maxf(0.,u-.4)); south=ROLL*eased((u-.85)/.7)
	elif t<PULL+DROP+BACK: x=lerpf(EAST,WEST,way(t-PULL-DROP,BACK)); shown=false; long=ROD
	else: x=WEST; long=maxf(.02,(ROD+WEST)*eased((t-PULL-DROP-BACK)/GRIP))
	if absf(x)<1e-5: x=0.; long=ROD
	put("DrawingCarriage",Vector3(x,0.,0.)); turn("DrawingGear",-x/SPROCKET); turn("DrawingIdler",-x/SPROCKET); turn("DrawingPinion",x/SPROCKET*RATIO)
	put("DrawingChainLow",Vector3(wrapf(x,-PITCH/2.,PITCH/2.),0.,0.)); put("DrawingChainTop",Vector3(wrapf(-x,-PITCH/2.,PITCH/2.),0.,0.))
	if parts.has("DrawingRod"):
		var n:Node3D=parts.DrawingRod[0]; var r:Transform3D=parts.DrawingRod[1]; n.visible=shown
		n.transform=Transform3D(r.basis*Basis.from_scale(Vector3(1.,long/ROD,1.)),r.origin+Vector3(along,-down,south))
## Where the ram is, in metres from rest: it takes hold, waits until the billet is free, presses, goes back.
func ram(t:float,hold:float,from:float,to:float,home:float) -> float:
	if t<hold: return NOSE*eased(t/hold)
	if t<from: return NOSE
	if t<to: return lerpf(NOSE,STROKE[grade],way(t-from,to-from))
	return STROKE[grade]*(1.-eased((t-to)/(home-to)))
func press(at:float) -> void:
	var t:=fposmod(at,21.); var d:=ram(t,1.6,2.8,12.,14.4); var fresh:=t>12.; var north:=LOAD*(eased((t-2.4)/2.4) if t<14.6 else 1.-eased((t-15.4)/3.2)); var sunk:=SINK*(eased((t-1.6)/.7) if t<14.6 else 1.-eased((t-14.6)/.7))
	var loader:=Vector3(0.,-sunk,-north); put("DrawingRam",Vector3(-d,0.,0.)); put("DrawingLoader",loader)
	if parts.has("DrawingBillet"):       # the last one is inside the container by now, the next lies on the loader in the oven
		put("DrawingBillet",loader if fresh else Vector3(-maxf(0.,d-GAP),0.,0.)); parts.DrawingBillet[0].visible=not fresh or t>14.6
func robot(at:float) -> void:
	var t:=fposmod(at,18.5); var d:=ram(t,1.6,3.8,12.,14.); put("DrawingRam",Vector3(-d,0.,0.)); put("DrawingBillet",Vector3(-maxf(0.,d-GAP),0.,0.))
	if parts.has("DrawingBillet"): parts.DrawingBillet[0].visible=t<12.
	if not (parts.has("DrawingRobot") and parts.has("DrawingRobotArm") and parts.has("DrawingRobotHand") and parts.has("DrawingBilletNext")): return
	var shoulder:Vector3=parts.DrawingRobot[1].origin; var elbow:Vector3=parts.DrawingRobotArm[1].origin; var hand:Vector3=parts.DrawingRobotHand[1].origin; var next:Vector3=parts.DrawingBilletNext[1].origin
	var far_:=hand.z-(next.z+SHELF)       # so far north lies the billet on its shelf
	var north:=0.; var up:=0.
	if t<14.: up=LIFT*(eased((t-1.6)/1.)-eased((t-5.)/1.)); north=far_*eased((t-2.7)/2.2)
	else: up=.05*(eased((t-14.)/.5)-eased((t-17.2)/.6)); north=far_*(1.-eased((t-14.4)/2.8))
	var at_:=hand+Vector3(0.,up,-north); var bend:=knee(shoulder,at_,shoulder.distance_to(elbow),elbow.distance_to(hand))
	put("DrawingRobotHand",at_-hand); swing("DrawingRobot",Vector3.ZERO,elbow-shoulder,bend-shoulder); swing("DrawingRobotArm",bend-elbow,hand-elbow,at_-bend)
	if t>14. and parts.has("DrawingBillet"):       # pressed in and out of sight, the first billet comes through the glow as the next one; as the turn ends the two, now alike, change places
		parts.DrawingBillet[0].visible=true; put("DrawingBillet",next-parts.DrawingBillet[1].origin-Vector3(0.,0.,BEHIND*(1.-eased((t-15.)/2.6))))
	put("DrawingBilletNext",Vector3(0.,0.,SHELF*eased((t-.2)/1.6)) if t<14. else Vector3(0.,at_.y-hand.y,at_.z-hand.z+(hand.z-next.z)))
## The elbow between shoulder and hand, towards the front.
static func knee(a:Vector3,b:Vector3,one:float,two:float) -> Vector3:
	var u:=b-a; var d:=u.length(); u/=d; var k:=(one*one-two*two+d*d)/(2.*d); var h:=sqrt(maxf(0.,one*one-k*k)); return a+u*k+Vector3(0.,u.z,-u.y)*h
func swing(id:String,by:Vector3,from:Vector3,to:Vector3) -> void:
	parts[id][0].transform=Transform3D(Basis(Vector3.RIGHT,Vector3.RIGHT.dot(from.cross(to).normalized())*from.angle_to(to) if from.cross(to).length()>1e-7 else 0.)*parts[id][1].basis,parts[id][1].origin+by)
func turn(id:String,by:float) -> void:
	if parts.has(id): var t:Transform3D=parts[id][1]; parts[id][0].transform=Transform3D(t.basis*Basis(Vector3.UP,fposmod(by,TAU)),t.origin)
func put(id:String,by:Vector3) -> void:
	if parts.has(id): parts[id][0].position=parts[id][1].origin+by
