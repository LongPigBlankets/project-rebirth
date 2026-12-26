extends Node3D
## The Machine Tools at work. The view calls run(); lengths come from the builders in tools/blender: great_saw, great_lathe, portal_mill,
## bridge_grinder and cutting_cell.
## Grade 1: a carriage takes a log past a round saw, and one board at a time slides on to the goods line. Grade 2: an engine turns a line shaft that drives
## a lathe, a shaping machine and a drill. Grade 3: a table carries engine blocks under a portal with three milling heads. Grade 4: a bridge grinds a
## gear on a turning table. Grade 5: a log is scanned and sawn, and a laser cuts plate.
const SAW:=12. # Radians a second as shown; faster only flickers.
const SHAFT:=4.
## Wheels on one belt turn at speeds that fit their sizes. Each entry: the axis, then radians a second.
const SPINS:={
	"Blade":["z",-SAW],"Engine":["z",-SAW*.42/.34],"Fan1":["z",-SAW*.22/.16],"WheelA":["z",-SAW*.30/.28],"WheelB":["z",-SAW*.30/.28],
	"Shaft":["x",SHAFT],"Head":["x",SHAFT*.45/.42],"Counter":["x",SHAFT*.32/.42],"Top":["x",SHAFT*.28/.24],"Crank":["x",SHAFT*.50/.62],"Chuck":["x",1.1],"Fan2":["x",SHAFT*.50/.62],"Drill":["y",-7.],
	"Mill":["y",-6.],"End":["y",-9.],"Side":["z",-6.],"Stone":["z",-SAW],"Turn":["y",.22]}
const IDS:=["Blade","Engine","Fan","WheelA","WheelB","Carriage","Board","Shaft","Head","Counter","Top","Crank","Chuck","Saddle","Ram","Drill","Rod0","Rod1","Rod2","Rod3","Table","Mill","End","Side","Bridge","Stone","Turn","Log","Scan","Arm","Grip","Gantry","Torch","Spark"]
const THROW:=.36  # The crank's arm and its rods, grade 2.
const ROD:=1.2
var parts:={}
var clock:=0.
var speed:=0.
func fit() -> void:
	for id in IDS:
		var found:=find_child("Cut"+id,true,false)
		if found!=null: parts[id]=[found,found.position]
	rest()
func rest() -> void:
	speed=0.; clock=0.; pose(0.)
	if has("Spark"): node("Spark").visible=false
func has(id:String) -> bool: return parts.has(id)
func node(id:String) -> Node3D: return parts[id][0]
func run(delta:float,working:bool) -> void:
	if delta<=0. or (not working and speed<=0.): return
	speed=move_toward(speed,1. if working else 0.,delta/2.)
	clock+=delta*speed
	for id in parts:
		var spin:Array=SPINS.get(id if id!="Fan" else ("Fan2" if has("Crank") else "Fan1"),[])
		if spin.is_empty() or (has("Scan") and id=="Table"): continue
		node(id).rotation["xyz".find(spin[0])]+=delta*speed*spin[1]
	if has("Spark"): node("Spark").visible=speed>.3 and fposmod(clock,.17)>.05
	pose(clock)
func slide(id:String,offset:Vector3) -> void: node(id).position=parts[id][1]+offset
func pose(at:float) -> void:
	if has("Carriage"): carriage(at)
	if has("Crank"): engine(at)
	if has("Bridge"): slide("Bridge",Vector3(.30*sin(at*.35),0,0))
	if has("Scan"): cell(at)
	elif has("Table"):
		# The table feeds slowly under the cutters and runs back fast.
		var t:=fposmod(at,40.); slide("Table",Vector3(5.55*(smoothstep(1.,29.,t)-smoothstep(32.,39.,t)),0,0))
## Grade 1: past the saw in 8 s; then the board falls on the skids, slides on to the rollers and leaves, while the carriage goes back.
func carriage(at:float) -> void:
	const TRAVEL:=7.25
	var t:=fposmod(at,15.); var out:=smoothstep(.5,8.5,t); var back:=smoothstep(9.5,14.,t)
	slide("Carriage",Vector3(TRAVEL*(out-back),0,0))
	var fall:=smoothstep(8.6,9.4,t); var over:=smoothstep(9.5,10.4,t); var roll:=smoothstep(10.5,12.,t); var board:=node("Board")
	board.visible=t<12.1
	# From standing beside the log to lying on the skids, then 8 cm lower on the rollers.
	slide("Board",Vector3(TRAVEL*out+2.2*roll,-.49*fall-.08*over,-.43*fall-.95*over)); board.rotation.x=-PI/2.*fall+.09*fall*(1.-over)
## Grade 2: the rods follow the crank; the tool creeps along the roll and runs back; the shaping ram goes to and fro; the drill goes down and up.
func engine(at:float) -> void:
	var turned:float=node("Crank").rotation.x
	for i in 4:
		var side:float=[1.,-1.,-1.,1.][i]; var pin:=Vector3(0,side*THROW*cos(turned),side*THROW*sin(turned)); var rod:=node("Rod%d"%i)
		rod.position=Vector3(parts["Rod%d"%i][1].x,node("Crank").position.y,node("Crank").position.z)+pin; rod.rotation.x=-asin(pin.z/ROD)
	var cut:=fposmod(at,30.); slide("Saddle",Vector3(2.85*(cut/26. if cut<26. else (30.-cut)/4.),0,0))
	slide("Ram",Vector3(.26*sin(at*1.6),0,0)); slide("Drill",Vector3(0,-.24*smoothstep(0.,1.,.5-.5*cos(at*.5)),0))
## Grade 5: the log goes through in a straight line; the torch draws one row of tiles after another; the arm swings from the line to the stack.
func cell(at:float) -> void:
	var t:=fposmod(at,12.); slide("Log",Vector3(11.4*smoothstep(.4,11.,t),0,0)); node("Log").visible=t<11.05
	slide("Scan",Vector3(.35*sin(at*2.2),0,0)); node("Table").rotation=Vector3(.35*sin(at*.5),at*.4,0)
	slide("Gantry",Vector3(3.9*fposmod(at/18.,1.),0,0)); slide("Torch",Vector3(0,0,.75*sin(at*1.4)))
	var reach:=.785-.785*cos(at*.55); node("Arm").rotation.y=PI-reach; node("Grip").rotation.y=reach
