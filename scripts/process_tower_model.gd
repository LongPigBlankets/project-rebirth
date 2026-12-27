extends Node3D
## The Process Towers at work. The view calls run(); lengths come from tools/blender/process_tower_builder.py.
## From grade 2 fans turn over the pipe rack. From grade 3 a lift serves the walkways of both towers. In grade 4 two robots go along the shells.
## Grade 1 has nothing that moves.
const FAN:=7. # Radians a second as shown; faster only flickers.
## Where the lift stops, in metres: the walkways of the big tower (even places) and of the small one, visited out of order as calls come in.
const STOPS:=[.35,37.2,16.6,69.8,52.4,20.9,40.5,53.5,28.5]
const LIFT:=2.4 # Metres a second.
const WAIT:=5.
const ROBOTS:={"RobotA":[-216.,-129.,19.],"RobotB":[-98.,-6.,16.]} # From and to, in degrees round the tower, and seconds one way.
var parts:={}
var clock:=0.
var speed:=0.
func fit() -> void:
	for found in find_children("Tower*","Node3D",true,false):
		var id:=str(found.name).trim_prefix("Tower")
		if not found is MeshInstance3D and (id.begins_with("Fan") or id=="Lift" or ROBOTS.has(id)): parts[id]=[found,found.position]
	rest()
func rest() -> void: speed=0.; clock=0.; pose(0.)
func node(id:String) -> Node3D: return parts[id][0]
func run(delta:float,working:bool) -> void:
	if delta<=0. or parts.is_empty() or (not working and speed<=0.): return
	speed=move_toward(speed,1. if working else 0.,delta/3.)
	clock+=delta*speed
	pose(clock)
## The height of the lift's floor at a moment of its round.
static func floor_at(at:float) -> float:
	var round_trip:=0.
	for i in STOPS.size(): round_trip+=WAIT+absf(STOPS[(i+1)%STOPS.size()]-STOPS[i])/LIFT
	var t:=fposmod(at,round_trip)
	for i in STOPS.size():
		var next:float=STOPS[(i+1)%STOPS.size()]; var trip:=absf(next-STOPS[i])/LIFT
		if t<WAIT: return STOPS[i]
		if t<WAIT+trip: return lerpf(STOPS[i],next,smoothstep(0.,1.,(t-WAIT)/trip))
		t-=WAIT+trip
	return STOPS[0]
func pose(at:float) -> void:
	for id: String in parts:
		if id.begins_with("Fan"): node(id).rotation.y=at*FAN*(1. if int(id.trim_prefix("Fan"))%2==0 else .92)
		elif id=="Lift": node(id).position.y=floor_at(at)
		else:
			var way:Array=ROBOTS[id]
			node(id).rotation.y=deg_to_rad(lerpf(way[0],way[1],smoothstep(.06,.94,pingpong(at/way[2],1.))))
