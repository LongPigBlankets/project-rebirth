extends Node3D
## Lets a Rolling Mill run: hot ingots go one by one down the winding table and grow longer and flatter in every stand; every four seconds one finished length leaves the last stand, is trimmed by the shear and pushed onto the cooling rack, where walking beams carry it west, one place at a time, while it goes cold.
## `show_goods(group, metal)` chooses what lies on the last lane, the rack and in the yard: "frames", "sheet" or "rebar", in iron, steel, copper, lead or aluminium. A grade's own group is in its model; the two others are read from rolling_gN_goods.glb when they are first asked for.
## Made for tools/blender/rolling_mill_builder.py, whose way of the table and sizes the constants repeat. The view calls run() and show_order(). The pose depends on the clock alone; at 0 everything stands as the model is drawn.
const LANES:=[4.2,7.4,10.6,13.8,17.]; const STANDS:=13.5; const FRONTTURN:=7.9; const BACKTURN:=19.; const RUN:=22.2; const BEND:=1.2       # x of the five lanes, y of the stands, of the turns and of the run along the back; in the plot's metres from its south-west corner
const EDGE:=.80; const FLAT:=12.4; const LEVEL:={1:[1.05,1.95],2:[1.2,1.2],3:[1.4,1.4]}       # height at both edges and of the table going south and going north
const LONG:=[.95,1.10,1.25,1.40,1.50]; const MANY:=[7,7,6,6,5]       # length of the piece in each section, and how many are on the way there
const PERIOD:=4.; const REST:=.6; const LAST:=4.9; const FAST:=1.4; const FRONT:=.95; const SHEAR:=6.35
const RACK:={"frames":[10,15.80,.70,.15],"rebar":[10,15.80,.70,.31],"sheet":[7,15.68,.98,.45]}       # places, x of the first, their distance, half the width of the goods
const POCKET:=8.35; const DOWN:=.45; const EDGEX:=9.30; const FACE:=17.60; const LIE:=.012; const RISE:=.10; const CUT:=.42; const SINK:=1.05       # where the last length comes to rest; the skids slope down from EDGEX on; the pusher's face; how high the goods lie; the walking beams' rise; the blade's stroke; how deep the lowering table goes
const OWN:={1:"frames",2:"frames",3:"sheet"}
const METAL:={"iron":"474039","steel":"6d7479","copper":"6c4532","lead":"53585f","aluminium":"8f9598"}
const ROLLS:={1:1.6,2:1.4,3:3.5}; const FAN:=9.; const FINISHING:=8.; const SETTLE:=.4
const COOLS:=8.; const SCALE:=Color(.46,.72,1.5)       # seconds until metal that lies still has lost its glow; the tint that makes the glowing picture dark mill scale
var parts:={}
var grade:=0
var speed:=0.
var heat:=1.                         # 1 while the metal glows as it is drawn, 0 when it is cold: the mill stands idle, or is a ruin
var shown:=-1.
var clock:=0.
var group:=""
var metal:=""
var way:PackedVector3Array=[]; var along:PackedFloat32Array=[]; var gates:=[]
var cuts:=[0.,0.]                    # when the shear cuts: before the front end comes, and as soon as the rear end has passed
var materials:={}                    # one copy of the metal for every part that cools by itself
var origin:={}                       # the material that each surface had
func fit() -> void:
	collect(); grade=1 if parts.has("RollingWheel") else 3 if parts.has("RollingFinish") else 2 if parts.has("RollingPusher") else 0
	if grade==0: return
	group=OWN[grade]; metal=own_metal(group); route(); cuts=[minf(passing(0.)-.7,PERIOD+REST-.65),passing(LAST)+.05]; dress(); rest()
func collect() -> void:
	for n in find_children("Rolling*","Node3D",true,false):
		if not n is MeshInstance3D and not parts.has(str(n.name)): parts[str(n.name)]=[n,n.transform]
func rest() -> void: speed=0.; clock=0.; pose(0.)
func run(delta:float,working:bool) -> void:
	heat=0. if clock==0. and not working else move_toward(heat,1. if working else 0.,delta/COOLS)
	if heat!=shown: glow()
	speed=move_toward(speed,1. if working else 0.,delta*SETTLE); clock+=delta*speed; pose(clock)
func pose(at:float) -> void:
	if grade==0: return
	var w:float=ROLLS[grade]*at
	if grade==1: # Three rolls in a stand: the pieces go south below the middle one and north above it.
		turn("RollingShaftLow",w); turn("RollingShaftMid",-w); turn("RollingShaftTop",w); turn("RollingWheel",w*16./44.); turn("RollingPulley",w*16./44.*4.1/.75)
	else:
		for k in [["South",1.],["North",-1.]]: turn("RollingShaftLow"+k[0],w*k[1]); turn("RollingShaftTop"+k[0],-w*k[1])
		for i in 5: turn("RollingFan%d"%(i+1),-FAN*at)
		turn("RollingFinish",-FINISHING*at)
	pieces(fposmod(at+REST,PERIOD)); goods(at+REST)
# ---------------------------------------------------------------- the way of the table, as the builder draws it
func route() -> void:
	var lo:float=LEVEL[grade][0]; var hi:float=LEVEL[grade][1]; var q:=[EDGE]; way=[]; along=[]; gates=[]
	for t in [.6/6.77,2.485/6.77,4.885/6.77,1.]: q.append(lerpf(EDGE,lo,t))
	line(Vector2(9.,24.),Vector2(9.,RUN+BEND),q[0],q[1]); arc(Vector2(9.-BEND,RUN+BEND),0.,-90.,q[1],q[2]); line(Vector2(9.-BEND,RUN),Vector2(LANES[0]+BEND,RUN),q[2],q[3]); arc(Vector2(LANES[0]+BEND,RUN-BEND),90.,180.,q[3],q[4])
	var y:=RUN-BEND
	for i in 5:
		var x:float=LANES[i]; var z:=hi if i%2 else lo; var e:=FLAT if i==4 else FRONTTURN+BEND if i%2==0 else BACKTURN-BEND
		line(Vector2(x,y),Vector2(x,e),z,z); y=e
		if i<4: turning(x,LANES[i+1],z,lo if i%2 else hi,BACKTURN if i%2 else FRONTTURN,-1. if i%2 else 1.)
	line(Vector2(LANES[4],FLAT),Vector2(LANES[4],0.),lo,EDGE); along.append(0.)
	for i in range(1,way.size()): along.append(along[i-1]+way[i].distance_to(way[i-1]))
	for i in range(1,way.size()):
		var a:=way[i-1]; var b:=way[i]
		if b.x>3. and absf(b.y-a.y)>1e-6 and (a.y-STANDS)*(b.y-STANDS)<=0. and a.y!=STANDS: gates.append(along[i-1]+(along[i]-along[i-1])*(STANDS-a.y)/(b.y-a.y))
func add(p:Vector2,z:float) -> void:
	var v:=Vector3(p.x,p.y,z)
	if way.is_empty() or way[-1].distance_to(v)>1e-4: way.append(v)
func line(a:Vector2,b:Vector2,z0:float,z1:float) -> void:
	for i in 25: add(a.lerp(b,i/24.),lerpf(z0,z1,i/24.))
func arc(c:Vector2,a0:float,a1:float,z0:float,z1:float) -> void:
	for i in 11: add(c+Vector2.from_angle(deg_to_rad(lerpf(a0,a1,i/10.)))*BEND,lerpf(z0,z1,i/10.))
func turning(a:float,b:float,z0:float,z1:float,y:float,s:float) -> void:
	for i in 22:
		var w:=PI/2.*(i if i<11 else i-11)/10.
		add(Vector2(a+BEND-BEND*cos(w),y+s*BEND-s*BEND*sin(w)) if i<11 else Vector2(b-BEND+BEND*sin(w),y+s*BEND-s*BEND*cos(w)),lerpf(z0,z1,i/21.))
func place(s:float) -> Vector3:
	var i:=clampi(along.bsearch(s),1,along.size()-1); return way[i-1].lerp(way[i],(s-along[i-1])/(along[i]-along[i-1]))
func fall(y:float) -> float: return LEVEL[grade][0] if y>=FLAT else lerpf(EDGE,LEVEL[grade][0],y/FLAT)
## From the plot's metres to the model's axes.
static func game(p:Vector3) -> Vector3: return Vector3(p.x-10.,p.z,12.-p.y)
## Lays a part along `d`; only `k` of its length shows.
func lay(id:String,p:Vector3,d:Vector3,k:float) -> void:
	if not parts.has(id): return
	var f:=Vector3(d.x,d.z,-d.y).normalized(); var side:=Vector3.UP.cross(f).normalized(); var up:=f.cross(side); parts[id][0].transform=Transform3D(Basis(side,f*k,-up),game(p)+up*LIE)
# ---------------------------------------------------------------- the hot pieces
func pieces(t:float) -> void:
	for n in 5:
		var from:float=.04 if n==0 else gates[n-1]; var v:float=(gates[n]-from)/(MANY[n]*PERIOD); var long:float=LONG[n]; var next:float=LAST/FAST if n==4 else LONG[n+1]/((gates[n+1]-gates[n])/(MANY[n+1]*PERIOD))
		for j in MANY[n]+1:
			var shown:float; var s:float
			if j<MANY[n]: var f:float=v*(t+j*PERIOD); shown=minf(long,f); s=from+f-shown/2.
			else: shown=long*maxf(0.,1.-t/next); s=gates[n]-shown/2.
			var id:="RollingPiece%d_%d"%[n,j]
			var h:=maxf(.05,maxf(.001*long,shown)/2.); var p:=place(s); var a:=place(maxf(0.,s-h)); var b:=place(minf(along[-1],s+h)); p.z=maxf(p.z,(a.z+b.z)/2.)       # straight pieces on a table that climbs
			if parts.has(id): parts[id][0].visible=shown>.002; lay(id,p,b-a,maxf(.001,shown/long))
# ---------------------------------------------------------------- finished lengths
static func eased(t:float) -> float: return smoothstep(0.,1.,clampf(t,0.,1.))
## Where the front end of a finished length is, `t` seconds after it left the last roll.
static func front(t:float) -> float:
	var first:=LAST/FAST
	if t<=first: return STANDS-FAST*t
	var h:=6.-first; var u:=minf(1.,(t-first)/h); var y:=STANDS-LAST; return y*(2.*u*u*u-3.*u*u+1.)-FAST*h*(u*u*u-2.*u*u+u)+FRONT*(3.*u*u-2.*u*u*u)
## When the point `behind` metres behind the front end passes the shear.
static func passing(behind:float) -> float:
	var a:=0.; var b:=6.
	for i in 30:
		var m:=(a+b)/2.
		if front(m)+behind>SHEAR: a=m
		else: b=m
	return b
func goods(time:float) -> void:
	var id:="Rolling"+group.capitalize(); var set_:Array=RACK[group]; var pitch:float=set_[2]; var t:=fposmod(time,PERIOD)
	var up:=RISE*(eased((t-3.)/.18)-eased((t-3.84)/.16)); var step:=pitch*eased((t-3.16)/.70); var lift:=maxf(0.,up-RISE/2.)       # up, one place west, down, and back again below the goods
	var home:float=RACK[OWN[grade]][2]; put("RollingCarrier",Vector3(home-step if t>=2.8 else lerpf(home-pitch,home,eased((t-.9)/1.7)),up,0.))
	put(id+"Rack",Vector3(-step,lift,0.))
	var x0:float=set_[1]-pitch*(set_[0]-1); var x:=lerpf(x0,POCKET,eased((t-3.16)/.84)); var down:=DOWN*clampf((EDGEX-x)/(EDGEX-8.88),0.,1.); put(id+"Last",Vector3(x-x0,-down+lift*clampf((x-EDGEX)/.2,0.,1.),0.))
	# The lowering table takes the length before it down into the pit and comes up empty in time for this one.
	var low:=SINK*eased((t-.9)/.8); put("RollingLift",Vector3(0.,-low+SINK*eased((t-1.85)/.95),0.)); put(id+"Pocket",Vector3(0.,-low,0.))
	if parts.has(id+"Pocket"): parts[id+"Pocket"][0].visible=t<1.75
	var shift:float=.90/(set_[0]+1)*clampf((t-REST)/(PERIOD-REST),0.,1.); warm("Cool",shift)
	for k in 2:
		var u:=fposmod(time+PERIOD*k,2.*PERIOD); var y:=front(u); var x_:=lerpf(LANES[4],set_[1],eased(u-6.))-(step if u>7. else 0.); var share:=clampf(u*FAST/LAST,.001,1.); var a:=Vector3(x_,y+LAST*share,fall(y+LAST*share)); var b:=Vector3(x_,y,fall(y))
		var name_:String=id+["RunA","RunB"][k]; lay(name_,a,b-a,share); warm(["RunA","RunB"][k],shift if u>=PERIOD else 0.)
		if parts.has(name_): parts[name_][0].position.y+=lift if u>7. else 0.
	# The pusher waits east of the lane, comes up to the goods while they stop, pushes them onto the rack and draws back.
	var p:=fposmod(t-1.4,PERIOD)+5.4; var touch:float=LANES[4]+set_[3]; var face:=lerpf(FACE,touch,eased((p-5.4)/.6))
	if p>6.: face=lerpf(LANES[4],set_[1],eased(p-6.))+set_[3]
	if p>7.: face=lerpf(set_[1]+set_[3],FACE,eased((p-7.)/1.4))
	put("RollingPusher",Vector3(face-FACE,0.,0.))
	# The shear cuts off both ends: its wheel makes one turn for each, just before the metal comes and as soon as it has gone.
	var turned:=0.
	for c in cuts: var q:=fposmod(t-c+PERIOD/2.,PERIOD)-PERIOD/2.; turned+=clampf(q/.6,0.,1.)
	turn("RollingShearWheel",TAU*eased(fposmod(turned,1.))); put("RollingBlade",Vector3(0.,-CUT*(1.-cos(TAU*eased(fposmod(turned,1.))))/2.,0.))
# ---------------------------------------------------------------- what is made, and of what
func own_metal(kind:String) -> String: return "aluminium" if kind=="sheet" else "iron" if grade==1 else "steel"
## Shows one group of finished goods in one metal and hides the others. Asked twice, it changes nothing. An unknown name leaves everything as it is.
func show_goods(kind:String,of:String="") -> bool:
	if grade==0: fit()
	if grade==0 or not RACK.has(kind): return false
	if of.is_empty(): of=own_metal(kind)
	if not METAL.has(of): return false
	var id:="Rolling"+kind.capitalize()
	if not parts.has(id+"Yard"):
		var path:="res://assets/buildings/rolling_plant/rolling_g%d_goods.glb"%grade
		if not ResourceLoader.exists(path): return false
		var more:Node3D=load(path).instantiate(); more.name="Goods"; load("res://scripts/power_factory.gd").configure(more,load("res://scripts/building_finish.gd").industry("rolling_mill")); like(more); add_child(more); collect()
	if kind==group and of==metal: return true
	group=kind; metal=of
	for k in RACK:
		for part in ["Rack","Last","Pocket","RunA","RunB","Yard"]:
			var name_:String="Rolling"+k.capitalize()+part
			if parts.has(name_): parts[name_][0].visible=k==kind
	dress(); pose(clock); return true
## What a recipe makes lies on show: beams and their joints for frames, bars for Rebar, sheets for the rest, in the metal it is rolled from.
const LOOKS:={"iron":"iron","steel":"steel","copper":"copper","copper_plates":"copper","lead":"lead","aluminium":"aluminium","lightweight_alloy":"aluminium","durable_alloy":"aluminium","high_temperature_alloy":"aluminium","sheet":"steel"}
func show_order(recipe:Dictionary) -> void:
	if recipe.is_empty() or recipe.get("consumes",[]).is_empty(): return
	show_goods({"frame":"frames","rebar":"rebar"}.get(recipe.product_family,"sheet"),LOOKS.get(recipe.consumes[0].good,"steel"))
## The goods that come later are seen from as far as the meshes the model has already.
func like(more:Node3D) -> void:
	var seen:={}
	for m in find_children("*","MeshInstance3D",true,false):
		var end:=str(m.name).get_slice("_",str(m.name).get_slice_count("_")-1)
		if not seen.has(end): seen[end]=m
	for m in more.find_children("*","MeshInstance3D",true,false):
		var end:=str(m.name).get_slice("_",str(m.name).get_slice_count("_")-1)
		if seen.has(end): var o:MeshInstance3D=seen[end]; m.visible=o.visible; m.visibility_range_begin=o.visibility_range_begin; m.visibility_range_end=o.visibility_range_end; m.visibility_range_begin_margin=o.visibility_range_begin_margin; m.visibility_range_end_margin=o.visibility_range_end_margin; m.visibility_range_fade_mode=o.visibility_range_fade_mode; m.cast_shadow=o.cast_shadow
## Every part of the group gets its own copy of the metal, so that it can cool by itself. The model carries the metal's colour already; another one is laid over it as a ratio.
func dress() -> void:
	var was:=Color(METAL[own_metal(group)]).srgb_to_linear(); var now:=Color(METAL[metal]).srgb_to_linear(); var ratio:=Color(now.r/was.r,now.g/was.g,now.b/was.b).linear_to_srgb(); var id:="Rolling"+group.capitalize(); materials={}
	for part in [["Rack","Cool"],["Last","Cool"],["RunA","RunA"],["RunB","RunB"],["Yard","Yard"],["Pocket","Yard"]]: paint(id+part[0],part[1],ratio)
	for name_ in parts:
		if name_.begins_with("RollingPiece"): paint(name_,"Piece",now.linear_to_srgb()*1.3)
	for m in find_children("*","MeshInstance3D",true,false):       # What glows in the frame itself cools too.
		if str(m.get_parent().name).begins_with("Rolling") or str(m.name).begins_with("Rolling"): continue
		for i in m.mesh.get_surface_count():
			if not origin.has([m,i]): origin[[m,i]]=m.get_active_material(i)
			var from:=origin[[m,i]] as BaseMaterial3D
			if from!=null and from.resource_name=="Rolling_Hot": m.set_surface_override_material(i,fire("Frame",from))
	glow()
func paint(id:String,key:String,colour:Color) -> void:
	if not parts.has(id): return
	for m in parts[id][0].find_children("*","MeshInstance3D",true,false):
		for i in m.mesh.get_surface_count():
			var slot:=[m,i]
			if not origin.has(slot): origin[slot]=m.get_active_material(i)
			var from:=origin[slot] as BaseMaterial3D
			if from==null or not str(from.resource_name) in ["Rolling_Goods","Rolling_Stock","Rolling_Hot"]: continue
			var hot:=from.resource_name=="Rolling_Hot"
			if hot and metal!="lead": m.set_surface_override_material(i,fire("Piece",from)); continue
			var k:=key+str(from.resource_name)
			if not materials.has(k):
				var own:=from.duplicate() as BaseMaterial3D; own.albedo_color=colour; own.uv1_offset=Vector3.ZERO
				if metal=="lead": own.emission_enabled=false; own.albedo_texture=null; own.metallic=.3; own.roughness=.5
				materials[k]=own
			m.set_surface_override_material(i,materials[k])
func fire(key:String,from:BaseMaterial3D) -> BaseMaterial3D:
	if not materials.has(key+"Fire"): materials[key+"Fire"]=from.duplicate()
	return materials[key+"Fire"]
## The finished goods run from cold to hot along their picture, so a cold one shows its cold end only; the glowing pieces turn dark. Only the
## colour of their light fades: its strength belongs to the view, which raises it at night.
func glow() -> void:
	shown=heat
	for k in materials:
		var m:BaseMaterial3D=materials[k]
		if k.ends_with("Fire"): m.emission=Color.WHITE*heat; m.albedo_color=SCALE.lerp(Color.WHITE,heat)
		elif k.ends_with("Rolling_Goods"): m.uv1_scale=Vector3(heat,1.,1.); m.uv1_offset.x=.02*(1.-heat)       # a little off the edge, where the picture would run over into its hot end
func warm(key:String,shift:float) -> void:
	var m:=materials.get(key+"Rolling_Goods") as BaseMaterial3D
	if m!=null: m.uv1_offset=Vector3(-shift*heat+.02*(1.-heat),0.,0.)
func turn(id:String,by:float) -> void:
	if parts.has(id): var t:Transform3D=parts[id][1]; parts[id][0].transform=Transform3D(t.basis*Basis(Vector3.UP,fposmod(by,TAU)),t.origin)
func put(id:String,by:Vector3) -> void:
	if parts.has(id): parts[id][0].position=parts[id][1].origin+by
