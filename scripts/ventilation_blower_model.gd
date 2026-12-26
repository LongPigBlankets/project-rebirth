extends Node3D
## The blower's shaft and the two belt wheels that turn it: the electric motor's, and that of the bed for an Engine. Both belts
## stay on, so both small wheels always turn. The view calls blow(); nothing here runs by itself.
const RADIUS:=Vector2(1.12,.46) # Of the blower's belt wheels and of the drivers', tools/blender/ventilation_blower_builder.py.
const PACE:=2.1 # Radians a second at full airflow.
const LOW:=.3 # A motor short of power still visibly turns.
var parts:={}
var phase:=0.
var speed:=0.
func fit() -> void:
	for id in ["VentilationRotor","VentilationMotorWheel","VentilationEngineWheel","MountedEngine"]: parts[id]=find_child(id,true,false)
## `airflow` is 0 to 6. The heavy wheel takes a few seconds to gather speed, and longer to stop.
func blow(delta:float,airflow:float,engine:bool) -> void:
	parts.MountedEngine.visible=engine
	if delta<=0.: return
	var wanted:=PACE*maxf(LOW,minf(airflow/6.,1.)) if airflow>0. else 0.
	speed=move_toward(speed,wanted,PACE*delta/(4. if wanted>speed else 9.))
	pose(phase+speed*delta)
func pose(at:float) -> void:
	phase=fposmod(at,TAU*RADIUS.y*50.) # Both wheels are back where they began after 23 turns of the great one and 56 of the small.
	parts.VentilationRotor.rotation.z=phase
	for id in ["VentilationMotorWheel","VentilationEngineWheel"]: parts[id].rotation.z=phase*RADIUS.x/RADIUS.y
