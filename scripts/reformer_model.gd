extends Node3D
## The Reformers at work. The view calls run(); the lengths come from tools/blender/reformer_builder.py.
## From grade 2 fans cool the product on the heat exchanger. Grade 1 has nothing that moves.
const FAN:=7. # Radians a second as shown; faster only flickers.
const SETTLE:=3. # Seconds to reach full speed, and to run down.
var fans:=[]
var clock:=0.
var speed:=0.
func fit() -> void:
	fans=find_children("ReformerFan*","Node3D",true,false).filter(func(found): return not found is MeshInstance3D)
	rest()
func rest() -> void: speed=0.; clock=0.; pose(0.)
func run(delta:float,working:bool) -> void:
	if delta<=0. or fans.is_empty() or (not working and speed<=0.): return
	speed=move_toward(speed,1. if working else 0.,delta/SETTLE)
	clock+=delta*speed
	pose(clock)
func pose(at:float) -> void:
	for i in fans.size(): fans[i].rotation.y=at*FAN*(1. if i%2==0 else .92)
