extends Node3D
## The Assemblies at work. The view calls run(); places and lengths come from the builders in tools/blender: assembly_bench, assembly_press,
## assembly_shell and assembly_robot.
## In every grade a rotor goes into a motor's housing and comes out again. Grade 1: the gantry's trolley carries it. Grade 2: a press pushes it, while
## bare gears turn an oil pump and a hoist brings the next one. Grade 3: a yoke on four rods. Grade 4: a robot that rides along a bridge.
## Each entry: the axis, then radians a second. The wheels of a pair of gears turn at speeds that fit their teeth, 16 and 38.
const SPINS:={"Coil":["x",2.4],"Drum":["z",1.1],"Quick":["x",5.],"Slow":["x",-5.*16./38.],"Fan0":["y",9.],"Fan1":["y",-8.4],"Fan2":["y",9.6],"Fan3":["y",7.6],"Fan4":["y",-8.],"Spool0":["x",1.6],"Spool1":["x",-1.3],"Spool2":["x",1.9]}
## How far each one carries the rotor to the west, in metres, and the seconds of a full turn of work.
const GOES:={"Crane":[1.40,24.],"Ram":[1.32,16.],"Yoke":[.95,14.],"Carry":[1.44,13.]}
const IDS:=["Crane","Ram","Yoke","Carry","Hoist","Arm","Coil","Drum","Quick","Slow","Fan0","Fan1","Fan2","Fan3","Fan4","Spool0","Spool1","Spool2"]
var parts:={}
var clock:=0.
var speed:=0.
func fit() -> void:
	for id in IDS:
		var found:=find_child("Work"+id,true,false)
		if found!=null: parts[id]=[found,found.position]
	rest()
func rest() -> void:
	speed=0.; clock=0.; pose(0.)
func has(id:String) -> bool: return parts.has(id)
func node(id:String) -> Node3D: return parts[id][0]
func run(delta:float,working:bool) -> void:
	if delta<=0. or (not working and speed<=0.): return
	speed=move_toward(speed,1. if working else 0.,delta/2.)
	clock+=delta*speed
	for id in parts:
		if SPINS.has(id): node(id).rotation["xyz".find(SPINS[id][0])]+=delta*speed*SPINS[id][1]
	pose(clock)
func slide(id:String,offset:Vector3) -> void: node(id).position=parts[id][1]+offset
## Slowly in, a pause while it is made fast, and back out for the next.
func pose(at:float) -> void:
	for id in GOES:
		if has(id): var t:float=fposmod(at,GOES[id][1])/GOES[id][1]; slide(id,Vector3(-GOES[id][0]*(smoothstep(.08,.45,t)-smoothstep(.66,.94,t)),0,0))
	# The hoist waits over the press; it runs west a little and back as if to line the next rotor up.
	if has("Hoist"): slide("Hoist",Vector3(.45*sin(at*.22),0,0))
	# The robot on the floor bolts the housing while the rotor is home, and swings aside to fetch bolts while it is not.
	if has("Arm"): var t:float=fposmod(at,GOES.Carry[1])/GOES.Carry[1]; node("Arm").rotation.y=.55*(1.-smoothstep(.36,.47,t)+smoothstep(.62,.73,t))
