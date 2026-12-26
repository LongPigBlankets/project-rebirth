extends Node3D
## The grade 1 Compressor at work: the crank shaft rocks the girder, whose ends lift one bellows while they squeeze the other.
## Every pose follows from the shaft's angle, so nothing stretches. The view calls run(); nothing here runs by itself.
## Lengths come from tools/blender/beam_compressor_builder.py; X points east, Y up and Z south. Below, "n" counts north.
const THROW:=.31
const ROD:=5.23 # Crank rods.
const ARM:=Vector2(2.,-.62) # Where they hold the girder, from its pivot: north, up.
const REACH:=5.6 # From the pivot to each bellows' rod, which hangs a little under the middle of the girder.
const HANG:=-.12
const LINK:=3.40
const SEAT:=.28 # The rod stands this far above its plate.
const BELTS:=2.5 # The great belt wheel over the motor's.
const PACE:=1.35 # Radians a second.
var parts:={}
var rest:={}
var angle:=0.
var speed:=0.
var air:=0.
func fit() -> void:
	for id in ["Beam","Crank","Pitman","MotorWheel","Fan","LeatherFront","LeatherBack","PlateFront","PlateBack","RodFront","RodBack"]:
		parts[id]=find_child("Compressor"+id,true,false); rest[id]=parts[id].position
	pose(0.)
## The heavy shaft takes a few seconds to gather speed, and longer to stop.
func run(delta:float,working:bool) -> void:
	if delta<=0.: return
	var wanted:=PACE if working else 0.
	speed=move_toward(speed,wanted,PACE*delta/(3. if working else 6.))
	if speed<=0.: return
	air=fposmod(air+speed*4.*delta,TAU); pose(angle+speed*delta)
func pose(at:float) -> void:
	angle=fposmod(at,TAU*2.) # Two turns of the shaft are five of the motor's wheel.
	parts.Crank.rotation.x=angle; parts.MotorWheel.rotation.x=angle*BELTS; parts.Fan.rotation.y=air
	var shaft:=Vector2(-rest.Crank.z,rest.Crank.y); var pivot:=Vector2(-rest.Beam.z,rest.Beam.y); var pin:=shaft+THROW*Vector2(-sin(angle),cos(angle))
	var to:=pin-pivot; var lever:=ARM.length(); var far:=to.length()
	var tilt:=to.angle()+acos((lever*lever+far*far-ROD*ROD)/(2.*lever*far))-ARM.angle()
	parts.Beam.rotation.x=tilt
	var held:=pivot+ARM.rotated(tilt)
	parts.Pitman.position=Vector3(rest.Pitman.x,pin.y,-pin.x); parts.Pitman.rotation.x=-atan2(held.x-pin.x,held.y-pin.y)
	for end in [["Front",-1.],["Back",1.]]:
		var top:=pivot+Vector2(end[1]*REACH,HANG).rotated(tilt); var seat:Vector3=rest["Plate"+end[0]]; var foot:Vector3=rest["Leather"+end[0]]
		var lean:=top.x+seat.z; var height:=top.y-sqrt(LINK*LINK-lean*lean)-SEAT
		parts["Plate"+end[0]].position.y=height; parts["Rod"+end[0]].position.y=height+SEAT; parts["Rod"+end[0]].rotation.x=-asin(lean/LINK)
		parts["Leather"+end[0]].scale.y=(height-foot.y)/(seat.y-foot.y)
