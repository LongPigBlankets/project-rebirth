extends Node3D
## The Heat Source at work: two people pump a see-saw lever, whose ratchet hauls the coal bucket up a sloping lattice way until it
## tips into the hopper on the tunnel's crown; fans blow under the fire and an iron gate stands open before the heat main. The pose
## follows one clock, which only runs while fuel burns. Lengths come from tools/blender/heat_source_tunnel_builder.py.
const TRAVEL:=7.829 # Up the track, metres.
const CYCLE:=64.
const FILL:=Vector2(2.,9.) # Seconds from the start of a cycle: the crew shovel coal into the skip.
const CLIMB:=Vector2(11.,44.6) # They pump: 24 double strokes of 1.4 s.
const TIP:=Vector2(45.,48.)
const POUR:=Vector2(49.,51.)
const DOWN:=Vector2(51.,61.) # The empty skip runs down on the brake.
const PUMP:=TAU/1.4
const SWING:=PI/10. # The lever rocks 18 degrees either way.
const BARREL:=.2596 # The radius at which the cable winds. 24 double strokes x 4 x SWING x BARREL = TRAVEL.
const PIVOT:=Vector3(-.70,1.25,6.20) # The lever's shaft.
const ARM:=1.90
const REACH:=.46 # From the handle back to the person.
const DECK:=.15
const GATE_DROP:=3.2
const LEAN:=1.0346 # The slope of the track, 59.3 degrees.
const HITCH:=Vector3(1.18,.30,0.) # Where the cable holds the skip, in the track's frame.
var clock:=0.
var gate:=0. # 1 when open.
var parts:={}
var rest:={}
func fit() -> void:
	for id in ["HeatTrack","HeatSkip","HeatLoad","HeatCable","HeatLever","HeatRatchet","HeatCrank","HeatFanA","HeatFanB","HeatGate","HeatGateChains","HeatWeight","HeatWeightChain","HeatFire"]:
		parts[id]=find_child(id,true,false); rest[id]=parts[id].transform
	rest.length=(rest.HeatCable.origin-rest.HeatTrack*HITCH).length()
	for mesh in parts.HeatFire.find_children("*","MeshInstance3D",true,false):
		mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in mesh.mesh.get_surface_count():
			if mesh.mesh.surface_get_material(i).resource_name=="Furnace_Ember": mesh.set_surface_override_material(i,coals())
	# The mouth of the heat main lights the ground before it.
	var light:=OmniLight3D.new(); light.name="Glow"; light.position=Vector3(-9.3,1.1,0); light.light_color=Color(1.,.55,.18); light.light_energy=2.4; light.omni_range=5.; light.distance_fade_enabled=true; light.distance_fade_begin=60.; light.distance_fade_length=20.; parts.HeatFire.add_child(light)
	burn(0.,false)
static var fire:ShaderMaterial
static func coals() -> ShaderMaterial:
	if fire==null: fire=ShaderMaterial.new(); fire.shader=preload("res://shaders/coal_fire.gdshader"); fire.resource_name="Coal_Fire"
	return fire
## `crew` people pump. One alone takes twice as long to lift the skip.
func burn(delta:float,burning:bool,crew:int=2) -> void:
	parts.HeatFire.visible=burning
	if delta<=0. and clock>0.: return
	gate=move_toward(gate,1. if burning else 0.,delta/6.)
	if burning: clock=fposmod(clock+delta*(.5 if crew<2 and fposmod(clock,CYCLE)>CLIMB.x and fposmod(clock,CYCLE)<CLIMB.y else 1.),CYCLE*11.)
	pose(clock,gate)
## Cable wound since the pumping began. Both strokes of the lever wind it, and a pawl holds it between them.
static func wound(t:float) -> float:
	var phase:=clampf(t-CLIMB.x,0.,CLIMB.y-CLIMB.x)*PUMP; var half:=floorf(phase/PI+.5)
	return BARREL*SWING*(2.*half+(1. if fposmod(half,2.)<1. else -1.)*sin(phase))
static func rocking(t:float) -> float: return SWING*sin((t-CLIMB.x)*PUMP) if t>CLIMB.x and t<CLIMB.y else 0.
## Where a member of the crew stands and what they do: 0 at the lever's end by the skip, who also fills it, 1 at the other end.
## Position and facing are the model's own. `hands` is the height of the handle they hold, or -1.
func post(index:int) -> Dictionary:
	var t:=fposmod(clock,CYCLE); var s:=1. if index==0 else -1.
	var at:=PIVOT+Vector3(s*(ARM+REACH),0,0); at.y=DECK
	var result:={"at":at,"face":Vector3(-s,0,0),"hands":PIVOT.y+s*ARM*sin(rocking(t)),"walk":0.,"dig":-1.}
	if index==0 and t<CLIMB.x-.2:
		# Along the plot's edge, round the skip, to the coal bay's open front.
		var way:=[at,Vector3(2.15,DECK,6.98),Vector3(3.86,DECK,7.25)]; var long:float=way[0].distance_to(way[1]); var whole:float=long+way[1].distance_to(way[2])
		var gone:=whole*clampf(minf(t/FILL.x,(CLIMB.x-.2-t)/(CLIMB.x-.2-FILL.y)),0.,1.); var back:=t>FILL.y
		result.at=way[0].lerp(way[1],gone/long) if gone<long else way[1].lerp(way[2],(gone-long)/(whole-long))
		if gone<whole: result.face=((way[1]-way[0]) if gone<long else (way[2]-way[1])).normalized()*(-1. if back else 1.); result.walk=gone; result.hands=-1.
		else:
			result.dig=fposmod((t-FILL.x)/(FILL.y-FILL.x)*5.,1.); result.hands=-1.
			result.face=Vector3(.7,0,-.7).lerp(Vector3(-.7,0,-.7),smoothstep(.35,.6,result.dig)*(1.-smoothstep(.85,1.,result.dig))).normalized()
	return result
func pose(at:float,open:float) -> void:
	var t:=fposmod(at,CYCLE)
	var up:=wound(t)/TRAVEL*(1.-smoothstep(DOWN.x,DOWN.y,t))
	var tipped:=smoothstep(TIP.x,TIP.y,t)*(1.-smoothstep(POUR.x,POUR.y,t))
	parts.HeatSkip.transform=Transform3D(Basis(Vector3.BACK,-tipped*deg_to_rad(74.)),Vector3(up*TRAVEL,0,0))
	parts.HeatLoad.visible=t>FILL.x+.4 and t<TIP.y-.6
	var full:=clampf((t-FILL.x)/(FILL.y-FILL.x),0.,1.); var level:=Transform3D(Basis(Vector3.BACK,-LEAN),Vector3(0,.60,0)) # The skip's body rides upright.
	parts.HeatLoad.transform=level*Transform3D(Basis.from_scale(Vector3(.80+.20*full,1.,.80+.20*full)),Vector3(0,-.62*(1.-full),0))*level.affine_inverse()
	var from:Vector3=rest.HeatCable.origin; var way:Vector3=rest.HeatTrack*(Vector3(up*TRAVEL,0,0)+HITCH)-from; var frame:Transform3D=rest.HeatCable
	var x:=way.normalized(); var side:=x.cross(Vector3.UP).normalized()
	parts.HeatCable.transform=Transform3D(Basis(x*way.length()/rest.length,side.cross(x),side),frame.origin)
	parts.HeatLever.rotation.z=rocking(t)
	parts.HeatRatchet.rotation.z=-up*TRAVEL/BARREL
	parts.HeatCrank.rotation.x=fposmod(at*2.4,TAU)
	for id in ["HeatFanA","HeatFanB"]: parts[id].rotation.x=fposmod(at*7.2,TAU)
	var shut:=(1.-open)*GATE_DROP
	parts.HeatGate.position=rest.HeatGate.origin-Vector3(0,shut,0); parts.HeatWeight.position=rest.HeatWeight.origin+Vector3(0,shut,0)
	parts.HeatGateChains.scale.y=1.+shut/.42; parts.HeatWeightChain.scale.y=1.-shut/4.27
