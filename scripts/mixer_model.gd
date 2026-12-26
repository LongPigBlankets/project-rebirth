extends Node3D
## The Mixers at work. The view calls run(); lengths come from tools/blender/wheel_pan_builder.py and mixer_builder.py.
## Grade 1: a beam turns two tractor wheels round a pan. Grade 2: an open pot is filled, stirred and emptied. Grade 3: a closed drum with a
## stirrer for thick goods, and an open vat with arms for liquids.
const PACE:=.30 # Radians a second, a walk at the poles.
const ROLL:=2.45/1.05 # Turns of a wheel for one round of the pan.
# Grade 2. One batch on screen: load, stir, swing chute and arm away, empty, lean to clear the cone, and back. The pot is open, so it only leans
# once its mix has run out of the low mouth. Liquids leave by the drain, and then the pot stays upright.
const LOAD:=14.
const STIR:=12.
const CLEAR:=4.
const POUR:=8.
const TIP:=6.
const HOLD:=3.
const LEAN:=30.
const BIG:=1.4 # The pot and its lift are drawn for 7 m and built 1.4 times as large; lengths below are the drawing's.
const FULL:=.95*BIG # Height of the mix in a full pot, from its axis.
const LOW:=-1.5*BIG # At the foot of the mouth.
const LIP:=Vector3(0,-1.45,3.97)*BIG # Where the mix leaves the mouth.
const HOIST:=9.72*BIG # How far the skip climbs before it tips.
const ROPE:=10.17*BIG # From the winch down to a skip on the ground.
var parts:={}
var angle:=0.
var clock:=0.
var speed:=0.
func fit() -> void:
	for id in ["Rotor","WheelA","WheelB","Fresh","Pot","Gate","Blades","Mix","Fall","Fan","Arm","Chute","Skip","Bucket","Rope","Stream","Belt","Shaft","Arms"]:
		var node:=find_child("Mixer"+id,true,false)
		if node!=null: parts[id]=[node,node.position]
	rest()
func node(id:String) -> Node3D: return parts[id][0]
func period() -> float: return LOAD+STIR+CLEAR+POUR+TIP+HOLD+TIP+CLEAR
func rest() -> void:
	speed=0.
	for id in ["Fresh","Stream","Belt"]:
		if parts.has(id): node(id).visible=false
	# A pot that stands still is full, so that anyone can see what it is for.
	if parts.has("Pot"): clock=LOAD; pose(clock,false)
## `pours` says that this order makes something thick, which has to be tipped out.
func run(delta:float,working:bool,pours:=true) -> void:
	if delta<=0. or (not working and speed<=0.): return
	speed=move_toward(speed,1. if working else 0.,delta/(2. if working else 4.))
	angle=fposmod(angle+delta*speed,TAU*100.)
	if parts.has("Rotor"): turn(angle*PACE); node("Fresh").visible=true
	if parts.has("Shaft"):
		node("Fan").rotation.y+=delta*speed*9.; node("Belt").visible=pours and speed>0.
		if pours: node("Shaft").rotation.x+=delta*speed*1.6
		else: node("Arms").rotation.y+=delta*speed*.7
	if parts.has("Pot"):
		# A pot that is stopped finishes its swing first, so that it never hangs half tipped.
		if working or clock>LOAD+STIR+.01: clock=fposmod(clock+delta,period()); pose(clock,pours)
		if not working and speed<=0. and clock>LOAD+STIR: speed=.01
## The beam and its wheels, which roll without slipping.
func turn(at:float) -> void:
	node("Rotor").rotation.y=at; node("WheelA").rotation.x=-at*ROLL; node("WheelB").rotation.x=at*ROLL
func pose(at:float,pours:=true) -> void:
	var t:=at
	node("Blades").rotation.y=angle*.9
	# Two skips a batch: up the frame, over the lip and down again.
	var trip:=fposmod(t,LOAD*.5)/(LOAD*.5) if t<LOAD else 0.
	var way:=smoothstep(.05,.45,trip)*(1.-smoothstep(.68,.98,trip)); var spill:=smoothstep(.45,.54,trip)*(1.-smoothstep(.60,.68,trip))
	node("Skip").position.y=parts.Skip[1].y+HOIST*way; node("Rope").scale.y=ROPE-HOIST*way; node("Bucket").rotation.x=deg_to_rad(74.)*spill
	var start:=LOAD+STIR; var flow:=start+CLEAR; var tip:=flow+POUR; var hold:=tip+TIP; var back:=hold+HOLD; var home:=back+TIP
	var clear:=smoothstep(start,flow,t)*(1.-smoothstep(home,home+CLEAR,t)) if pours else 0.
	node("Arm").rotation.y=deg_to_rad(39.5)*clear; node("Chute").rotation.x=deg_to_rad(43.)*clear
	var lean:=smoothstep(tip,hold,t)*(1.-smoothstep(back,home,t)) if pours else 0.
	node("Pot").rotation.x=deg_to_rad(LEAN)*lean
	var open:=smoothstep(flow,flow+1.5,t)*(1.-smoothstep(home-1.5,home,t)) if pours else 0.
	node("Gate").position.x=parts.Gate[1].x+1.7*BIG*open
	# The mix rises with each load and sinks to the foot of the mouth; what is left in the cone runs out while the pot leans.
	var level:=lerpf(LOW,FULL,smoothstep(0.,LOAD,t))-(FULL-LOW)*clampf((t-flow-.8)/(POUR-.8),0.,1.)
	var rest_of_it:=1.-clampf((t-tip)/(TIP*.8),0.,1.)
	var mix:=node("Mix"); mix.visible=t<tip or rest_of_it>.02; mix.position.y=level-1.2*BIG*(1.-rest_of_it); mix.position.z=.45*BIG*(1.-rest_of_it); mix.rotation.x=-node("Pot").rotation.x
	mix.scale=Vector3(1.,1.,1.)*lerpf(.30,1.,rest_of_it)
	var runs:=pours and t>flow+.8 and t<back
	node("Stream").visible=runs; node("Fall").visible=runs; node("Belt").visible=pours and t>flow+1.8 and t<back+2.
	if runs:
		var from:Vector3=node("Pot").transform*LIP; node("Fall").position=from; node("Fall").scale=Vector3(1.,maxf(.1,from.y-slide(from.z)),1.)
## Height of the slide under the mouth.
static func slide(z:float) -> float: return 4.98-(7.25-z)*(1.65/2.65)
