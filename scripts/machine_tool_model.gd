extends Node3D
## The Machine Tools at work. The view calls run(); lengths come from the builders in tools/blender: great_saw, great_lathe, portal_mill,
## bridge_grinder and cutting_cell.
## Grade 1: a carriage takes a log past a round saw, and one board at a time slides on to the goods line. Grade 2: an engine turns a line shaft that drives
## a lathe, a shaping machine and a drill. Grade 3: a table carries engine blocks under a portal with three milling heads, and open gears turn behind it. Grade 4: a bridge with a
## five-axis arm grinds a gear on a turning table, and a robot brings its heads. Grade 5: a log is scanned and sawn, and a laser cuts plate.
const SAW:=12. # Radians a second as shown; faster only flickers.
const SHAFT:=4.
## Wheels on one belt turn at speeds that fit their sizes. Each entry: the axis, then radians a second.
const SPINS:={
	"Blade":["z",-SAW],"Engine":["z",-SAW*.42/.34],"Fan1":["z",-SAW*.22/.16],"WheelA":["z",-SAW*.30/.28],"WheelB":["z",-SAW*.30/.28],
	"Shaft":["x",SHAFT],"Head":["x",SHAFT*.45/.42],"Counter":["x",SHAFT*.32/.42],"Top":["x",SHAFT*.28/.24],"Crank":["x",SHAFT*.50/.62],"Chuck":["x",1.1],"Fan2":["x",SHAFT*.50/.62],"Drill":["y",-7.],
	"Mill":["y",-6.],"End":["y",-9.],"Side":["z",-6.],"Stone":["z",-SAW],"Turn":["y",.22],
	# Grade 3's open gears; the speeds follow from their teeth: 34 with 10 and 14 with 19 behind the portal, 26 with 11 and 10 at the drive.
	"Gear0":["z",.9],"Gear1":["z",-.9*34./10.],"Gear2":["z",-.9*14./19.],"Gear3":["z",1.2],"Gear4":["z",-1.2*26./11.],"Gear5":["z",-1.2*26./10.],
	# Grade 4's pump, in the opening at the back: 24 teeth with 11.
	"Pump0":["x",1.6],"Pump1":["x",-1.6*24./11.]}
const IDS:=["Blade","Engine","Fan","WheelA","WheelB","Carriage","Board","Shaft","Head","Counter","Top","Crank","Chuck","Saddle","Ram","Drill","Rod0","Rod1","Rod2","Rod3","Table","Mill","End","Side","Bridge","Slide","Turret","Wrist","Jack","Plunger","Stone","Turn","Log","Scan","Arm","Grip","Gantry","Torch","Spark","Gear0","Gear1","Gear2","Gear3","Gear4","Gear5","Tend","Pump0","Pump1"]
const THROW:=.36  # The crank's arm and its rods, grade 2.
const ROD:=1.2
const PULL:=Vector2(-.50,.30)  # Grade 4: the wrist's cylinders, seen from its hinge as (north, up): on the turret and on the wrist's levers.
const HOLD:=Vector2(-.44,-.42)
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
	if has("Bridge"): arm(at)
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
## Grade 4: the arm grinds, rises, turns and tilts to look for its next place, and comes down again; the cylinders follow the wrist.
## While the arm is up, the robot beside it turns to the closed body for another head and comes back.
func arm(at:float) -> void:
	slide("Bridge",Vector3(.30*sin(at*.35),0,0))
	var t:=fposmod(at,26.); var side:=1. if fposmod(at,52.)<26. else -1.
	slide("Slide",Vector3(0,.36*(smoothstep(12.,14.5,t)-smoothstep(22.5,25.,t)),0))
	node("Turret").rotation.y=side*.85*(smoothstep(14.,17.,t)-smoothstep(19.5,22.5,t))
	var tilt:=side*.34*(smoothstep(14.5,17.5,t)-smoothstep(19.5,22.,t)); node("Wrist").rotation.x=tilt
	var pin:=HOLD.rotated(tilt); var lean:=atan2(pin.x-PULL.x,PULL.y-pin.y)
	slide("Plunger",Vector3(0,pin.y-HOLD.y,HOLD.x-pin.x)); node("Jack").rotation.x=lean; node("Plunger").rotation.x=lean
	if has("Tend"): node("Tend").rotation.y=-1.75*(smoothstep(11.,13.8,t)-smoothstep(22.6,25.4,t))
## Grade 5: the log goes through in a straight line; the torch draws one row of tiles after another; the arm swings from the line to the stack.
func cell(at:float) -> void:
	var t:=fposmod(at,12.); slide("Log",Vector3(11.4*smoothstep(.4,11.,t),0,0)); node("Log").visible=t<11.05
	slide("Scan",Vector3(.35*sin(at*2.2),0,0)); node("Table").rotation=Vector3(.35*sin(at*.5),at*.4,0)
	slide("Gantry",Vector3(3.9*fposmod(at/18.,1.),0,0)); slide("Torch",Vector3(0,0,.75*sin(at*1.4)))
	var reach:=.785-.785*cos(at*.55); node("Arm").rotation.y=PI-reach; node("Grip").rotation.y=reach
