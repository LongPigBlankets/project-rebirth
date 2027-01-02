extends Node3D
## Lets a Press run. One piece gets three blows, then it leaves by the chute to the conveyor and the next one is pushed in from the heater: sixteen seconds in all.
## G1: the shaft with the two discs never stops. It slides a little: the west disc on the lying wheel sends it down, the east disc brings it up; wheel, screw and ram move together.
## G2 to G4: the ring turns in its place and the screw climbs in it. The loading arm (G3) and the robots (G4) let go before every blow and come back for the next piece.
## Made for tools/blender/press_plant_builder.py, some of whose sizes the constants repeat. The view calls run(). The pose depends on the clock alone; at 0 everything stands as the model is drawn.
const PERIOD:=16.; const BLOW:=4.; const START:=.9; const DOWN:=.9; const HOLD:=.25; const UP:=1.6
const LEFT:=[1.,.84,.70,.58]                                      # how thick the piece still is before each blow and after the last
const GAP:={1:.64,2:.92,3:.92,4:.92}; const THICK:={1:.27,2:.33,3:.33,4:.33}; const PITCH:={1:.24,2:.30,3:.30,4:.30}      # ram to piece, thickness of the piece, climb of the screw in one turn
const HALF:=1.32; const SLIDE:=.06; const SHAFT:=3.4; const BELT:=2.3; const PINION:=6.      # half the piece's width; the shaft's way; its speed; engine to shaft; ring to pinion
const CHUTE:=[[0.,0.,0.],[1.75,0.,0.],[2.,-.25,38.],[2.4,-.66,42.]]      # the way of the finished piece: metres to the rear, metres up, degrees that its front end dips; it is gone when it touches the conveyor
const LID:=.36; const PUNCH:=.13; const SPIN:=8.
const AWAY:=.62; const ASIDE:=.54                                 # how far the arm draws back, how far a robot turns
const GLOWS:=["Rolling_Hot","Press_Plasma"]; const COOLS:=8.; const SCALE:=Color(.46,.72,1.5)      # what glows; seconds until it has lost its glow; the tint of cold metal
var parts:={}
var grade:=0
var speed:=0.
var clock:=0.
var heat:=1.                         # 1 while the metal glows as it is drawn, 0 when it is cold: nobody works at the Press, or it is a ruin
var shown:=1.
var fires:={}                        # this Press's own copies of what glows, and the colour of each one's light
func fit() -> void:
	for n in find_children("Press*","Node3D",true,false):
		if not n is MeshInstance3D and not parts.has(str(n.name)): parts[str(n.name)]=[n,n.transform]
	grade=1 if parts.has("PressShaft") else 2 if parts.has("PressPunch") else 3 if parts.has("PressArm") else 4 if parts.has("PressRobot1") else 0
	for m in find_children("*","MeshInstance3D",true,false):
		for i in m.mesh.get_surface_count():
			var from:=m.get_active_material(i) as BaseMaterial3D
			if from==null or not str(from.resource_name) in GLOWS: continue
			if not fires.has(str(from.resource_name)): fires[str(from.resource_name)]=[from.duplicate(),from.emission]
			m.set_surface_override_material(i,fires[str(from.resource_name)][0])
	rest()
func rest() -> void: speed=0.; clock=0.; pose(0.)
func run(delta:float,working:bool) -> void:
	heat=0. if clock==0. and not working else move_toward(heat,1. if working else 0.,delta/COOLS)
	if heat!=shown: glow()
	speed=move_toward(speed,1. if working else 0.,delta*.4); clock+=delta*speed; pose(clock)
## The glowing picture turns into dark mill scale as the metal cools, as at the Rolling Mill. Only the colour of the light fades: the strength belongs to the view, which raises it at night.
func glow() -> void:
	shown=heat
	for id in fires: fires[id][0].emission=fires[id][1]*heat; fires[id][0].albedo_color=SCALE.lerp(Color.WHITE,heat)
## How far the ram is down at the moment `t` of the cycle, and whether it is going up.
func depth(t:float) -> Array:
	var i:=int(t/BLOW)
	if i>2: return [0.,false]
	var u:=t-i*BLOW-START; var most:float=GAP[grade]+(1.-LEFT[i+1])*THICK[grade]
	if u<=0.: return [0.,false]
	if u<DOWN: return [most*pow(u/DOWN,1.8),false]
	u-=DOWN+HOLD
	return [most,false] if u<=0. else [most*(1.-smoothstep(0.,1.,minf(1.,u/UP))),u<UP]
func pose(at:float) -> void:
	if grade==0: return
	var t:=fposmod(at,PERIOD); var d:=depth(t); var low:float=d[0]; var round_:float=TAU*low/PITCH[grade]
	put("PressRam",Vector3(0.,-low,0.)); piece(t,low)
	if grade==1:
		var slide:=SLIDE if low>0. and not d[1] else -SLIDE if d[1] else 0.
		turn("PressWheel",-round_,Vector3(0.,-low,0.)); turn("PressShaft",SHAFT*at,Vector3(slide,0.,0.)); turn("PressPulley",SHAFT*at); turn("PressEngine",SHAFT*BELT*at)
		turn("PressCrank",5.*at); put("PressMould",Vector3(0.,-LID*(smoothstep(1.,3.,t)-smoothstep(12.,14.,t)),0.))
	else:
		turn("PressWheel",round_)
		for i in 2: turn("PressPinion%d"%(i+1),-round_*PINION)
		put("PressPunch",Vector3(0.,-PUNCH*(.5-.5*cos(TAU*1.25*at)),0.)); turn("PressFan",-SPIN*at)
		var free:=smoothstep(.05,.75,t)-smoothstep(14.6,15.6,t)      # let go for the blows, back for the next piece
		put("PressArm",Vector3(0.,0.,AWAY*free)); turn("PressRobot1",-ASIDE*free); turn("PressRobot2",ASIDE*free)
## The piece grows thinner under the ram. After the third blow it goes down the chute; the next one comes in from the east, where the heater stands.
func piece(t:float,low:float) -> void:
	if not parts.has("PressPiece"): return
	var node:Node3D=parts.PressPiece[0]; var home:Transform3D=parts.PressPiece[1]; var i:=int(t/BLOW); var thin:float=LEFT[mini(i,3)]
	if i<3: thin=minf(thin,1.-(low-GAP[grade])/THICK[grade]) if t-i*BLOW<START+DOWN+HOLD else LEFT[i+1]
	var by:=Vector3.ZERO; var tip:=0.; var long:=1.; var u:=t-12.3; node.visible=true
	if t>=12.3 and u<1.4:
		var s:float=CHUTE[-1][0]*pow(u/1.4,1.4)
		for k in 3: if s>=CHUTE[k][0]: by=Vector3(0.,remap(s,CHUTE[k][0],CHUTE[k+1][0],CHUTE[k][1],CHUTE[k+1][1]),-s); tip=remap(s,CHUTE[k][0],CHUTE[k+1][0],CHUTE[k][2],CHUTE[k+1][2])
	elif u>=1.4: thin=1.; long=clampf((t-14.)/1.,0.,1.); by.x=HALF*(1.-long); node.visible=long>.01
	node.transform=Transform3D(Basis(Vector3.RIGHT,-deg_to_rad(tip))*home.basis*Basis.from_scale(Vector3(maxf(.01,long),thin,1.)),home.origin+by)
func turn(id:String,by:float,shift:=Vector3.ZERO) -> void:
	if parts.has(id): var t:Transform3D=parts[id][1]; parts[id][0].transform=Transform3D(t.basis*Basis(Vector3.UP,fposmod(by,TAU)),t.origin+shift)
func put(id:String,by:Vector3) -> void:
	if parts.has(id): parts[id][0].position=parts[id][1].origin+by
