extends Node3D
## Furnaces G3 and G4 at work. Electrodes hang a little above the melt and trim all the time; they lift clear before the metal is poured.
## Grade 4 has two shells with three electrodes each: the current switches between them, so one always melts while the other pours and is loaded.
## The view calls run(); lengths come from tools/blender/arc_furnace_builder.py and twin_furnace.py.
const MELT:=26. # Seconds on screen of one heat at normal speed: melting, lifting, pouring or swinging, lowering.
const RAISE:=4.
const POUR:=9.
const HOIST:=15.2 # How far a skip climbs to tip into the tower.
const ROPE:=15.64 # From the drum down to a skip that stands in its pit.
var electrodes:=[]; var foot:=[]; var fans:=[]
var robot:Node3D
var glow:=[]; var streams:=[]; var pool:Node3D
var skips:=[]; var ropes:=[]
var clock:=0.
var wind:=0.
var heat:=0. # 0 cold, 1 at work: the glow and the fans follow it.
func fit() -> void:
	for i in 6:
		var rod:=find_child("ArcElectrode%d"%i,true,false)
		if rod!=null: electrodes.append(rod); foot.append(rod.position)
	for i in 4:
		var fan:=find_child("ArcFan%d"%i,true,false)
		if fan!=null: fans.append(fan)
	robot=find_child("ArcRobot",true,false); pool=find_child("ArcPool",true,false)
	for side in ["A","B"]:
		var g:=find_child("ArcGlow"+side,true,false)
		var tub:=find_child("ArcSkip"+side,true,false)
		if tub!=null: skips.append([tub,tub.position.y]); ropes.append(find_child("ArcRope"+side,true,false))
		if g!=null: glow.append(g); streams.append(find_child("ArcStream"+side,true,false))
	rest()
func twin() -> bool: return electrodes.size()==6
func lift() -> float: return 1.6 if twin() else 1.2
func period() -> float: return MELT+RAISE*2.+(0. if twin() else POUR)
## Cold: electrodes up, nothing glows.
func rest() -> void:
	heat=0.
	for i in electrodes.size(): electrodes[i].position=foot[i]+Vector3.UP*lift()
	for n in glow+streams+[pool]: n.visible=false
	for i in skips.size(): hoist(i,0.)
## 0 in the pit, 1 at the head of the tower; the rope is a metre long and stretched to fit.
func hoist(i:int,way:float) -> void:
	skips[i][0].position.y=skips[i][1]+HOIST*way; ropes[i].scale.y=ROPE-HOIST*way
func run(delta:float,working:bool) -> void:
	if delta<=0. or (not working and heat<=0.): return
	heat=move_toward(heat,1. if working else 0.,delta/(3. if working else 8.))
	wind=fposmod(wind+heat*7.*delta,TAU)
	for i in fans.size(): fans[i].rotation.y=wind+i
	if not working:
		# The current is off: the electrodes rise where they are and the last metal runs out.
		for i in electrodes.size(): electrodes[i].position.y=move_toward(electrodes[i].position.y,foot[i].y+lift(),lift()*delta/RAISE)
		for n in streams: n.visible=false
		if heat<=0.: rest()
		return
	pose(clock+delta)
func pose(at:float) -> void:
	var whole:=period()*(2. if twin() else 1.); clock=fposmod(at,whole)
	var second:=clock>=period(); var t:=fposmod(clock,period()); if heat<=0.: heat=1.
	var up:=smoothstep(MELT,MELT+RAISE,t)*(1.-smoothstep(period()-RAISE,period(),t))
	for i in electrodes.size():
		# Each electrode seeks its own arc: small unhurried moves, never in step.
		var trim:=.09*sin(t*(1.1+.23*i)+i*2.1)+.05*sin(t*(2.3-.31*i)+i)
		var idle:=1. if twin() and (i>=3)!=second else up # The set over the shell that pours stays up.
		electrodes[i].position.y=foot[i].y+lerpf(maxf(0.,.10+trim),lift(),idle)
	pool.visible=true
	if not twin():
		glow[0].visible=true; streams[0].visible=t>MELT+RAISE*.8 and t<period()-RAISE
		return
	# A is the right-hand shell. The one just left pours while the other melts.
	streams[0].visible=second and t>1. and t<1.+POUR; streams[1].visible=not second and t>1. and t<1.+POUR
	for g in glow: g.visible=true
	# The robot turns to the spout that pours, dips, and goes back.
	var side:=-1. if second else 1.; robot.rotation.y=-side*.62*smoothstep(0.,3.,t)*(1.-smoothstep(POUR+2.,POUR+6.,t))
	# The lift of the shell that is not melting makes two trips.
	for i in 2:
		var trip:=fposmod(t,period()*.5)/(period()*.5) if (i==0)==second else 0.
		hoist(i,smoothstep(.08,.45,trip)*(1.-smoothstep(.55,.92,trip)))
