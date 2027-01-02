extends Node3D
## Lets an Electrolyser work: the crane lifts the rack of copper plates out of the open cell, lets it drip, carries it to the rinsing place in the south, lowers it, rinses it and brings it back.
## Made for tools/blender/electrolyser_plant_builder.py, whose LIFT, FALL and way from the open cell to RINSE these numbers repeat. The view calls run(). The pose depends on the clock alone.
## At rest the rack hangs high over its cell, as the model is drawn: that is the clock's beginning. Drops and rings fade with the speed, so that nothing hangs in the air when work stops.
const GRADES:={"electrolyser_g1":{"lift":2.17,"way":4.25625,"fall":.55,"travel":.62,"pool":.04},"electrolyser_g2":{"lift":2.37,"way":4.6125,"fall":.95,"travel":.70},"electrolyser_g3":{"lift":2.52,"way":4.46667,"fall":.95,"travel":.75}}
const HOIST:=.32        # metres a second, up and down
const DRIP:=2.5         # seconds the rack drips before it moves on
const BATH:=5.          # seconds in the cell, and in the rinse
const SINK:=2.6         # metres a second: how fast the drops fall
const DRUM:=.215        # radius of the rope drum
const SETTLE:=.4
var parts:={}
var grade:={}
var speed:=0.
var clock:=0.
var glow:RefCounted
func fit() -> void:
	parts={}
	for n in find_children("Electrolyser*","Node3D",true,false):
		if not n is MeshInstance3D: parts[str(n.name)]=[n,n.transform]
	grade=GRADES.electrolyser_g1 if parts.has("ElectrolyserDrum") else GRADES.electrolyser_g3
	var load_:Vector3=parts.ElectrolyserLoad[1].origin if parts.has("ElectrolyserLoad") else Vector3.ZERO
	if parts.has("ElectrolyserDrum") and load_.y>3.: grade=GRADES.electrolyser_g2
	if glow==null: glow=preload("res://scripts/cooling_glow.gd").new(self)
	rest()
func rest() -> void:
	speed=0.; clock=0.; pose(0.)
func run(delta:float,working:bool) -> void:
	glow.run(delta,working,clock==0.)
	speed=move_toward(speed,1. if working else 0.,delta*SETTLE); clock+=delta*speed; pose(clock)
static func eased(t:float) -> float:
	return smoothstep(0.,1.,clampf(t,0.,1.))
## Where the rack is at a moment: how far south of its cell, how far down, and how wet it is (0 to 1).
func place(at:float) -> Array:
	var go:float=grade.way/grade.travel; var dip:float=grade.lift/HOIST; var half:=DRIP+go+dip+BATH+dip; var t:=fposmod(at,2.*half); var away:=t<half
	var u:=t if away else t-half; var from:=0. if away else 1.; var to:=1.-from
	if u<DRIP: return [from,0.,1.]
	u-=DRIP
	if u<go: return [lerpf(from,to,eased(u/go)),0.,1.-clampf(u/.6,0.,1.)]
	u-=go
	if u<dip: return [to,eased(u/dip),0.]
	u-=dip
	if u<BATH: return [to,1.,0.]
	u-=BATH
	return [to,1.-eased(u/dip),clampf((u/dip-.8)*6.,0.,1.)]
func pose(at:float) -> void:
	if grade.is_empty(): return
	var p:=place(at); var south:Vector3=Vector3.BACK*float(p[0])*grade.way; var down:float=float(p[1])*grade.lift
	put("ElectrolyserBridge",south); put("ElectrolyserLoad",south+Vector3.DOWN*down); put("ElectrolyserMast",south+Vector3.DOWN*down*.5)
	if parts.has("ElectrolyserRope"):       # drawn as long as it is when the rack hangs high
		var n:Node3D=parts.ElectrolyserRope[0]; var t:Transform3D=parts.ElectrolyserRope[1]; var long:=length(n)
		n.transform=Transform3D(t.basis.scaled(Vector3(1.,(long+down)/long,1.)),t.origin+south)
	if parts.has("ElectrolyserDrum"):
		var t:Transform3D=parts.ElectrolyserDrum[1]; parts.ElectrolyserDrum[0].transform=Transform3D(t.basis*Basis(Vector3.UP,down/DRUM),t.origin+south)
	if parts.has("ElectrolyserDrops"):
		put("ElectrolyserDrops",south+Vector3.DOWN*fposmod(at*SINK,float(grade.fall))); fade("ElectrolyserDrops",float(p[2])*speed)
	if parts.has("ElectrolyserRings"):      # on the liquor below the rack, and only while it hangs still
		put("ElectrolyserRings",south+Vector3.DOWN*float(grade.get("pool",0.))*float(p[0])); fade("ElectrolyserRings",float(p[2])*speed*(.6+.4*sin(at*7.)) if float(p[0])<.001 or float(p[0])>.999 else 0.)
func put(id:String,by:Vector3) -> void:
	if parts.has(id): parts[id][0].position=parts[id][1].origin+by
func fade(id:String,much:float) -> void:
	var n:Node3D=parts[id][0]; n.visible=much>.01
	for m in n.find_children("*","GeometryInstance3D",true,false): m.transparency=1.-much
func length(n:Node3D) -> float:
	for m in n.find_children("*","MeshInstance3D",true,false): return maxf(.1,-m.mesh.get_aabb().position.y)
	return 1.
