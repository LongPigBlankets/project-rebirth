extends Node3D
## The Injection Lance at work: a crank wheel rocks a beam, whose ends pull two leather bellows in turn, and the carriage
## eases the lance in and out of the chamber. The pose follows one clock, which only runs while carbon is blown.
## Lengths come from tools/blender/salvage_steelworks_builder.py; X points east, Y up and Z south.
const ARM:=.42
const THROW:=.19
const HANDLE:=2.34
const LEAN:=14.5*PI/180.
const TURN:=TAU/3.2
const STROKE:=.20
var clock:=0.
var parts:={}
var rest:={}
func fit() -> void:
	for id in ["BellowsBoardA","BellowsBoardB","BellowsLeatherA","BellowsLeatherB","BellowsRodA","BellowsRodB","BellowsBeam","BellowsFlywheel","BellowsCrankRod","LanceCarriage","LanceWheel"]:
		parts[id]=find_child(id,true,false); rest[id]=parts[id].position
	pose(0.)
func sync_blow(delta:float,blowing:bool) -> void:
	if not blowing or delta<=0: return
	clock=fposmod(clock+delta,3.2*14.)
	pose(clock)
func pose(at:float) -> void:
	var turn:=at*TURN+PI*.5
	parts.BellowsFlywheel.rotation.x=fposmod(turn,TAU)
	var lift:=THROW*cos(turn); var tilt:=asin(lift/ARM)
	parts.BellowsBeam.rotation.x=tilt
	# The rod between the crank pin and the beam's north end.
	var pin:Vector3=rest.BellowsFlywheel+Vector3(rest.BellowsCrankRod.x-rest.BellowsFlywheel.x,THROW*cos(turn),THROW*sin(turn))
	var end:Vector3=rest.BellowsBeam+Vector3(0,lift,-ARM*cos(tilt)); var reach:=Vector2(end.y-pin.y,end.z-pin.z)
	parts.BellowsCrankRod.position=pin; parts.BellowsCrankRod.rotation.x=atan2(reach.y,reach.x)
	parts.BellowsCrankRod.scale.y=reach.length()/(rest.BellowsBeam.y-rest.BellowsFlywheel.y)
	for side in [["A",-1.],["B",1.]]:
		var angle:=asin(clampf(sin(LEAN)+side[1]*lift/HANDLE,-1.,1.))
		parts["BellowsBoard"+side[0]].rotation.z=-angle
		parts["BellowsLeather"+side[0]].scale.y=tan(angle)/tan(LEAN)
		parts["BellowsRod"+side[0]].position=rest["BellowsRod"+side[0]]+Vector3(0,side[1]*lift,0)
	var back:=STROKE*(.5-.5*cos(at*TURN/14.))
	parts.LanceCarriage.position=rest.LanceCarriage+Vector3(back,0,0); parts.LanceWheel.rotation.z=-back/.05
