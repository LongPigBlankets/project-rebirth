extends Node3D
## The Process Chamber's moving parts. While steel is being made, the lid swings up 90 degrees now and then, the hoist
## tips a pan of liquid iron into the drum, and the lid comes down again. Presentation only: the timing never touches the
## recipe, and it stands still while the game is paused.
const Channel:=preload("res://scripts/molten_channel.gd")
const RANGES:={"near":Vector2(0,75),"medium":Vector2(75,190),"far":Vector2(190,0)}
## Seconds of play between two openings, and what happens in one: [what, from, to].
const EVERY:=45.
const CLIP:=17.
## Where a ruined chamber stopped: the lid ajar and the pan part-way up.
const STUCK:=2.7
const LID_UP:=Vector2(1.,6.)
const LID_DOWN:=Vector2(11.5,16.5)
const CLIMB:=Vector2(0.,5.4)
const REACH:=Vector2(5.4,7.)
const TIP:=Vector2(7.,8.4)
const POUR:=Vector2(7.7,9.7)
const LEVEL:=Vector2(9.4,10.4)
const BACK:=Vector2(10.4,11.8)
const DESCEND:=Vector2(11.8,16.5)
## How far the balance blocks sink: a quarter turn of the wheels their cables wind on.
const WHEEL:=3.1
const TIPPED:=1.25
var lid:Node3D
var hot:Node3D
var weights:Node3D
var cables:Node3D
var winch:Node3D
var car:Node3D
var pan:Node3D
var glows:Array=[]
var steel:Array=[]
var stream:Node3D
## The underside of the lid, which cools while it is up.
var linings:Array=[]
static var bricks:={}
var pan_hot:Node3D
var foot:=Vector3.ZERO
var bend:=Vector3.ZERO
var top:=Vector3.ZERO
var cable:=0.
var rope:=0.
var busy:=false
var ruined:=false
var stands:={}
var warm:=false
## Seconds since the last opening began. The first comes soon after work starts.
var clock:=EVERY-4.

func fit() -> void:
	lid=find_child("ChamberLid",true,false); hot=find_child("ChamberHot",true,false)
	weights=find_child("LidWeights",true,false)
	if weights==null: return # An older model without the lid gear.
	cables=find_child("LidCables",true,false); winch=find_child("WinchCables",true,false)
	car=find_child("HoistCar",true,false); pan=find_child("HoistPan",true,false); pan_hot=find_child("PanHot",true,false); stream=find_child("PourStream",true,false)
	foot=car.position; bend=find_child("HoistBend",true,false).position; top=find_child("HoistTop",true,false).position
	glows=[hot,find_child("LidHot",true,false)]
	steel=find_children("steel_*","MeshInstance3D",true,false)
	cable=cables.position.y-13.5; rope=9.5-winch.position.y # Their length with the lid down.
	for mesh in find_children("*","MeshInstance3D",true,false):
		if mesh.get_parent() in [hot,pan_hot,stream]:
			for i in mesh.mesh.get_surface_count():
				if mesh.mesh.surface_get_material(i).resource_name=="Furnace_Hot": mesh.set_surface_override_material(i,Channel.surface)
				elif mesh.mesh.surface_get_material(i).resource_name=="Furnace_Ember": mesh.set_surface_override_material(i,lining(false))
			mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if mesh.get_parent()==glows[1]: mesh.set_surface_override_material(0,lining(true)); linings.append(mesh)
		for level in RANGES: # A 40 m plot is seen from farther away than the other modules.
			if str(mesh.name).ends_with("_"+level): mesh.visibility_range_begin=RANGES[level].x; mesh.visibility_range_end=RANGES[level].y
	pose(CLIP)
	dress([],false)

## What stands on the plot: the small flue and lance a found chamber comes with, or what follows them, and the damage.
func dress(starter:Array,broken:bool) -> void:
	var wanted:={"StarterFlue":"flue" in starter,"FumeDuct":"flue" not in starter,"StarterLance":"lance" in starter,"Ruin":broken}
	if stands==wanted or find_child("StarterFlue",true,false)==null: return
	stands=wanted
	for part in stands: find_child(part,true,false).visible=stands[part]
	if broken!=ruined: ruined=broken; pose(STUCK if broken else CLIP)

static func lining(of_lid:bool) -> ShaderMaterial:
	if not bricks.has(of_lid):
		var made:=ShaderMaterial.new(); made.shader=preload("res://shaders/hot_lining.gdshader"); made.resource_name="Hot_Lining"
		made.set_shader_parameter("of_lid",of_lid); bricks[of_lid]=made
	return bricks[of_lid]

func sync_state(usable:bool, processing:bool, molten:bool) -> void:
	if weights==null: return
	busy=usable and processing; warm=usable and (processing or molten)
	for glow in glows: glow.visible=warm
	for mesh in steel: mesh.visible=usable and molten

func play(delta:float) -> void:
	if weights==null or delta<=0.: return
	if clock<CLIP: clock+=delta; pose(clock); return # An opening once begun is finished.
	if not busy: return
	clock+=delta
	if clock>=EVERY: clock=0.; pose(0.)

static func share(t:float,span:Vector2) -> float: return smoothstep(span.x,span.y,t)
## Everything at one moment of an opening. `t` past CLIP is the rest between two.
func pose(t:float) -> void:
	var open:=share(t,LID_UP)-share(t,LID_DOWN)
	# Godot's X axis: the front edge of the lid swings up.
	lid.rotation.x=-open*PI*.5
	var sunk:=open*PI*.5*WHEEL
	weights.position.y=-sunk; cables.scale.y=cable+sunk; winch.scale.y=rope-sunk
	for mesh in linings: mesh.set_instance_shader_parameter("heat",1.-.5*share(t,Vector2(LID_UP.x,LID_DOWN.y)))
	var climb:=share(t,CLIMB)-share(t,DESCEND); var reach:=share(t,REACH)-share(t,BACK)
	car.position=foot.lerp(bend,climb).lerp(top,reach) if reach>0. else foot.lerp(bend,climb)
	var axis:=Vector3(1,0,-1).normalized() # Across the hoist.
	pan.basis=Basis(axis,TIPPED*(share(t,TIP)-share(t,LEVEL)))
	pan_hot.visible=warm and t<POUR.y-.3
	stream.visible=t>POUR.x and t<POUR.y
