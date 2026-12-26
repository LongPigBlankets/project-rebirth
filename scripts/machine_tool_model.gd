extends Node3D
## The Machine Tools at work. The view calls run(); lengths come from tools/blender/round_saw_builder.py and cutter_builder.py.
## Grade 1: a carriage takes a log past a round saw, and one board at a time comes off. Grade 2 is the same with a lathe
## and a drill on a line shaft. Grade 3: a log passes under a band that runs between two wheels. Grade 4: a frame full of blades moves up and down and
## opens the whole log at once. Grade 5: a log is scanned, then sawn and cut by laser. In grades 3 to 5 one machine cuts sheet or plate, and another cuts
## metal parts: a milling machine, a grinder, a machining centre.
const SAW:=12. # Radians a second as shown; faster only flickers.
var parts:={}
var clock:=0.
var speed:=0.
func fit() -> void:
	for id in ["Blade","Engine","Carriage","Board","WheelA","WheelB","Sash","Crank","Log","Gantry","Torch","Spark","Shear","Scan","Arm","Grip","Shaft","Chuck","Saddle","Drill","Drive","Mill","Stone","Table"]:
		var node:=find_child("Cut"+id,true,false)
		if node!=null: parts[id]=[node,node.position]
	rest()
func rest() -> void:
	speed=0.; clock=0.; pose(0.)
	if parts.has("Spark"): node("Spark").visible=false
func node(id:String) -> Node3D: return parts[id][0]
func run(delta:float,working:bool) -> void:
	if delta<=0. or (not working and speed<=0.): return
	speed=move_toward(speed,1. if working else 0.,delta/2.)
	clock+=delta*speed
	var turn:=delta*speed
	if parts.has("Blade"): node("Blade").rotation.z-=turn*SAW
	if parts.has("Engine"): node("Engine").rotation.z-=turn*SAW*.7
	for id in ["WheelA","WheelB"]:
		if parts.has(id): node(id).rotation.x+=turn*SAW*.8
	# The line shaft, and what its belts turn.
	for spin in [["Shaft",4.],["Chuck",5.5],["Drive",6.]]:
		if parts.has(spin[0]): node(spin[0]).rotation.x+=turn*spin[1]
	if parts.has("Drill"): node("Drill").rotation.y+=turn*7.
	if parts.has("Mill"): node("Mill").rotation.y+=turn*9.
	if parts.has("Stone"): node("Stone").rotation.z-=turn*SAW
	if parts.has("Crank"): node("Crank").rotation.z-=turn*7.
	if parts.has("Spark"): node("Spark").visible=speed>.3 and fposmod(clock,.17)>.05
	pose(clock)
func slide(id:String,offset:Vector3) -> void: node(id).position=parts[id][1]+offset
func pose(at:float) -> void:
	if parts.has("Carriage"): carriage(at)
	elif parts.has("Log"): line(at)
	if parts.has("Gantry"):
		# The torch draws one row of tiles after another.
		var row:=fposmod(at/18.,1.); slide("Gantry",Vector3(3.9*row,0,0)); slide("Torch",Vector3(0,0,.75*sin(at*1.4)))
	# The lathe's tool creeps along the shaft and runs back; the drill goes down and comes up.
	if parts.has("Saddle"): var cut:=fposmod(at,16.); slide("Saddle",Vector3(1.15*(cut/13. if cut<13. else (16.-cut)/3.),0,0))
	if parts.has("Drill"): slide("Drill",Vector3(0,-.09*smoothstep(0.,1.,.5-.5*cos(at*.7)),0))
	if parts.has("Table"):
		if parts.has("Stone"): slide("Table",Vector3(.52*sin(at*1.3),0,0))
		elif parts.has("Mill") and parts.has("WheelA"): slide("Table",Vector3(.38*sin(at*.45),0,0))
		else: node("Table").rotation=Vector3(.35*sin(at*.5),at*.4 if at>0. else 0.,0) if parts.has("Mill") else Vector3.ZERO
	if parts.has("Shear"): slide("Shear",Vector3(0,-.30*pow(maxf(0.,sin(at*1.1)),6.),0))
## Grade 1: past the saw in 8 s, then the board falls flat and rolls away while the carriage goes back.
func carriage(at:float) -> void:
	const TRAVEL:=8.7
	var t:=fposmod(at,15.); var out:=smoothstep(.5,8.5,t); var back:=smoothstep(9.5,14.,t)
	slide("Carriage",Vector3(TRAVEL*(out-back),0,0))
	var fall:=smoothstep(8.6,9.4,t); var roll:=smoothstep(9.6,12.,t); var board:=node("Board")
	board.visible=t<12.1
	# From standing beside the log to lying in the middle of the table, which falls 8 cm over 7 m.
	slide("Board",Vector3(TRAVEL*out+2.45*roll,-.31*fall-.03*roll,-.63*fall)); board.rotation.x=-PI/2.*fall
## Grades 2 to 4: the log goes through the machine in a straight line.
func line(at:float) -> void:
	if parts.has("WheelA"):
		# The band takes the top board, which slides ahead on to the sloping table; the log comes back for the next cut.
		var t:=fposmod(at,14.); var out:=smoothstep(.5,7.5,t); var back:=smoothstep(8.,12.5,t); var ahead:=smoothstep(7.4,10.,t)
		slide("Log",Vector3(7.6*(out-back),0,0)); node("Board").visible=t<10.05
		slide("Board",Vector3(7.6*out+3.95*ahead,-.27*ahead,0)); node("Board").rotation.z=-.115*ahead
		return
	var t:=fposmod(at,12.); slide("Log",Vector3(11.4*smoothstep(.4,11.,t),0,0)); node("Log").visible=t<11.05
	if parts.has("Sash"): slide("Sash",Vector3(0,.24*cos(at*7.),0))
	if parts.has("Scan"): slide("Scan",Vector3(.35*sin(at*2.2),0,0))
	if parts.has("Arm"): 
		# From the line round to the stack; the grip keeps the boards square to it.
		var reach:=.785-.785*cos(at*.55); node("Arm").rotation.y=reach; node("Grip").rotation.y=-reach
