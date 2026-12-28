extends Node3D
## The Contactors at work: rain falls through a glass tower. The view calls run(); the parts come from tools/blender/contactor_rain_builder.py.
## Two sheets of falling water hang behind the panes, two more in the second stage of grade 4. A sheet's pattern repeats after the length that ends its node's name in centimetres
## (ContactorRain0Fall155), so it sinks by that much and starts again at the top, and the picture before and after is the same. When work stops, water, splashing and drives slow down;
## the water fades away and is hidden at rest.
const SETTLE:=3.       # Seconds to reach full speed, and to run down.
const SPEED:=[2.3,1.8] # Metres a second: the sheet in front, the one behind it.
## Radians a second. The engine's pulley at grade 1 is 2.4 times smaller than the blower's and turns that much faster.
const TURN:={"Blower":5.,"Engine":12.,"Fan":6.}
var parts:={}
var water:Array[Node]=[]
var clock:=0.
var speed:=0.
func fit() -> void:
	parts={}; water=[]
	for n in find_children("Contactor*","Node3D",true,false):
		if n is MeshInstance3D: continue
		var id:=str(n.name).trim_prefix("Contactor"); parts[id]={"node":n,"built":n.transform}
		if id.begins_with("Rain"):
			var behind:=id.trim_prefix("Rain").get_slice("Fall",0).to_int()%2
			# See-through things are drawn from the far one to the near one, by their middles. A sheet's middle moves, so the order is fixed here: back sheet, front sheet, splashing, panes.
			for m in n.find_children("*","GeometryInstance3D",true,false): water.append(m); m.sorting_offset=-2.5 if id=="RainFoam" else -5. if behind==0 else -7.5
			if "Fall" in id: parts[id].fall=float(id.get_slice("Fall",1))/100.; parts[id].speed=SPEED[behind]
		else:
			for kind in TURN: if id.begins_with(kind): parts[id].turn=TURN[kind]*(1. if id.trim_prefix(kind).is_empty() else 1.+.07*(int(id.trim_prefix(kind))%3))
	for m in water: m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	rest()
func rest() -> void:
	speed=0.; clock=0.; pose(0.)
func run(delta:float,working:bool) -> void:
	if delta<=0. or parts.is_empty() or (not working and speed<=0.): return
	speed=move_toward(speed,1. if working else 0.,delta/SETTLE); clock+=delta*speed; pose(clock)
func pose(at:float) -> void:
	for m in water: m.transparency=1.-speed; m.visible=speed>.01
	for id in parts:
		var p:Dictionary=parts[id]; var built:Transform3D=p.built
		if p.has("fall"): p.node.transform=Transform3D(built.basis,built.origin+Vector3.DOWN*fposmod(at*p.speed,p.fall))
		elif p.has("turn"): p.node.transform=Transform3D(built.basis*Basis(Vector3.UP,at*p.turn),built.origin)
