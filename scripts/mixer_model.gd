extends Node3D
## The Mixers at work. The view calls run(); lengths come from tools/blender/wheel_pan_builder.py and mixer_builder.py.
## Grade 1: a beam turns two tractor wheels round a pan. Grade 2: a pot is filled, stirred and tipped. Grade 3: a closed drum with a stirrer.
const PACE:=.55 # Radians a second, a slow walk at the poles.
const ROLL:=1.55/.84 # Turns of a wheel for one round of the pan.
# Grade 2. One batch on screen: load, stir, clear the lid, tip, pour, and back. Liquids leave by the drain, so then the pot stays upright.
const LOAD:=14.
const STIR:=12.
const CLEAR:=4.
const TIP:=7.
const POUR:=8.
const LEAN:=65.
const HOIST:=9.72 # How far the skip climbs before it tips.
const ROPE:=10.17 # From the winch down to a skip on the ground.
var parts:={}
var angle:=0.
var clock:=0.
var speed:=0.
func fit() -> void:
	for id in ["Rotor","WheelA","WheelB","Fresh","Pot","Gate","Fan","Arm","Chute","Skip","Bucket","Rope","Stream","Belt","Shaft"]:
		var node:=find_child("Mixer"+id,true,false)
		if node!=null: parts[id]=[node,node.position]
	rest()
func node(id:String) -> Node3D: return parts[id][0]
func period() -> float: return LOAD+STIR+CLEAR+TIP+POUR+TIP+CLEAR
func rest() -> void:
	speed=0.
	for id in ["Fresh","Stream","Belt"]:
		if parts.has(id): node(id).visible=false
	if parts.has("Pot"): pose(0.,false)
## `pours` says that this order makes something thick, which has to be tipped out.
func run(delta:float,working:bool,pours:=true) -> void:
	if delta<=0. or (not working and speed<=0.): return
	speed=move_toward(speed,1. if working else 0.,delta/(2. if working else 4.))
	angle=fposmod(angle+delta*speed,TAU*100.)
	if parts.has("Rotor"): turn(angle*PACE); node("Fresh").visible=true
	if parts.has("Shaft"): node("Shaft").rotation.x=angle*1.6; node("Fan").rotation.y=angle*9.; node("Belt").visible=pours and speed>0.
	if parts.has("Pot"):
		# A pot that is stopped finishes its swing first, so that it never hangs half tipped.
		if working or clock>LOAD+STIR: clock=fposmod(clock+delta,period()); pose(clock,pours)
		if not working and speed<=0. and clock>LOAD+STIR: speed=.01
## The beam and its wheels, which roll without slipping.
func turn(at:float) -> void:
	node("Rotor").rotation.y=at; node("WheelA").rotation.x=-at*ROLL; node("WheelB").rotation.x=at*ROLL
func pose(at:float,pours:=true) -> void:
	var t:=at
	node("Fan").rotation.y=angle*8.
	# Two skips a batch: up the frame, over the lip and down again.
	var trip:=fposmod(t,LOAD*.5)/(LOAD*.5) if t<LOAD else 0.
	var way:=smoothstep(.05,.45,trip)*(1.-smoothstep(.68,.98,trip)); var spill:=smoothstep(.45,.54,trip)*(1.-smoothstep(.60,.68,trip))
	node("Skip").position.y=parts.Skip[1].y+HOIST*way; node("Rope").scale.y=ROPE-HOIST*way; node("Bucket").rotation.x=deg_to_rad(74.)*spill
	var start:=LOAD+STIR; var tip:=start+CLEAR; var out:=tip+TIP; var back:=out+POUR; var home:=back+TIP
	var clear:=smoothstep(start,tip,t)*(1.-smoothstep(home,home+CLEAR,t)) if pours else 0.
	node("Arm").rotation.y=deg_to_rad(39.5)*clear; node("Chute").rotation.x=deg_to_rad(43.)*clear
	var lean:=smoothstep(tip,out,t)*(1.-smoothstep(back,home,t)) if pours else 0.
	node("Pot").rotation.x=deg_to_rad(LEAN)*lean
	var open:=smoothstep(out-1.5,out,t)*(1.-smoothstep(back-.5,back+1.5,t)) if pours else 0.
	node("Gate").position.x=parts.Gate[1].x+1.7*open
	node("Stream").visible=pours and t>out-.4 and t<back-.6; node("Belt").visible=pours and t>out+.4 and t<back+2.
