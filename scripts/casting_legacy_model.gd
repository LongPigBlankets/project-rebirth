extends Node3D
## Presentation only. All motion samples saved recipe progress, never wall time.
const SLOT_X=[-1.12,0.0,1.12]
const POSES=["Ready","Pour start","Half full","Pour stops","Press down","Press hold","Retract","Hot transfer","Release bar","Retract grab","Roll forward","Handoff to Cooling"]
const PARK_X=2.05
const OUTPUT=Vector3(0,.92,2.14)
const EXIT=Vector3(0,.92,3.90) # Supported by the connected Cooling inlet.
var parts:Dictionary={}
var active_slot:=0
var pose_index:=-1

# Uniform phases belong to the original, lower crane geometry.
static func phase_progress(frame:int,part:float=0.0) -> float:
	return (clampi(frame,0,POSES.size()-1)+clampf(part,0,1))/POSES.size()

static func cycle(progress:Variant,batches:Variant,active:bool,has_batch:bool,usable:bool=true,exit_connected:bool=true) -> Dictionary:
	var completed:=maxi(0,int(DataSchema.number(batches)))
	var p:=clampf(DataSchema.number(progress),0,1)
	var slot:=posmod(completed,3)
	var frame:=mini(POSES.size()-1,int(p*POSES.size())) if has_batch and usable else -1
	var t:=clampf(p*POSES.size()-float(maxi(frame,0)),0,1)
	var result:Dictionary={"slot":slot,"frame":frame,"part":t,"fill":0.0,"press":0.0,"pour":false,"bar":false,"press_x":PARK_X,"bar_position":Vector3(SLOT_X[slot],.46,.27),"grab_position":Vector3(0,1.55,2.14),"grab_open":1.0}
	var x:float=SLOT_X[slot]
	if frame<0: return result
	result.press_x=x
	match frame:
		0: result.press_x=lerpf(PARK_X,x,smoothstep(0,.5,t))
		1: result.fill=lerpf(.05,.5,t); result.pour=active
		2: result.fill=lerpf(.5,1,t); result.pour=active
		3: result.fill=1.0
		4: result.fill=1.0; result.press=smoothstep(0,1,t)
		5: result.fill=1.0; result.press=1.0
		6: result.press=1.0-smoothstep(0,1,t); result.bar=true
		7:
			result.bar=true
			result.grab_open=1.0-smoothstep(.15,.30,t)
			result.press_x=lerpf(x,PARK_X,smoothstep(0,.15,t))
			if t<.15:
				result.grab_position=Vector3(0,1.55,2.14).lerp(Vector3(x,1.55,.27),smoothstep(0,.15,t))
			elif t<.30:
				result.grab_position=Vector3(x,lerpf(1.55,.46,smoothstep(.15,.30,t)),.27)
			else:
				if t<.5: result.bar_position=Vector3(x,lerpf(.46,1.10,smoothstep(.3,.5,t)),.27)
				elif t<.8: result.bar_position=Vector3(x,1.10,.27).lerp(Vector3(0,1.10,2.14),smoothstep(.5,.8,t))
				else: result.bar_position=Vector3(0,lerpf(1.10,.92,smoothstep(.8,1,t)),2.14)
				result.grab_position=result.bar_position
		8,9,10,11:
			result.bar=true; result.press_x=PARK_X
			result.bar_position=OUTPUT
			result.grab_position=OUTPUT
			if frame==8:
				result.grab_open=smoothstep(0,1,t)
			elif frame==9:
				result.grab_position=OUTPUT.lerp(Vector3(0,1.55,2.14),smoothstep(0,1,t))
			else:
				result.grab_position=Vector3(0,1.55,2.14)
				if exit_connected:
					result.bar_position=OUTPUT.lerp(EXIT,smoothstep(0,1,(float(frame-10)+t)/2))
	return result

func _cache() -> void:
	if not parts.is_empty(): return
	for name in ["PressCarriage","PressRam","CastingFill","CastingStream","CastingBath","CastingBar","OutputBar","CraneYaw","CraneTrolley","CraneChain","CraneGrab","Stopper0","Stopper1","Stopper2"]:
		var part:=find_child(name,true,false) as Node3D
		if part!=null: parts[name]=part

func sync_cycle(progress:Variant,batches:Variant,active:bool,has_batch:bool,buffered:Variant,usable:bool=true,exit_connected:bool=true) -> void:
	_cache()
	if parts.size()!=14: return # Partial/missing legacy assets remain safe.
	var state:=cycle(progress,batches,active,has_batch,usable,exit_connected)
	active_slot=state.slot; pose_index=state.frame
	var x:float=SLOT_X[active_slot]
	parts.PressCarriage.position.x=state.press_x
	parts.PressRam.position.y=-.91*float(state.press)
	parts.CastingFill.position=Vector3(x,.31,.27)
	parts.CastingFill.scale.y=maxf(.005,float(state.fill))
	parts.CastingFill.visible=usable and float(state.fill)>0
	parts.CastingStream.position.x=x
	parts.CastingStream.visible=bool(state.pour) and usable
	parts.CastingBath.visible=usable and has_batch
	for i in range(3):
		parts["Stopper"+str(i)].position.y=.61+(.08 if state.pour and active_slot==i else 0.0)
	parts.CastingBar.position=state.bar_position
	parts.CastingBar.visible=usable and state.bar
	# One representative output bar, not additional inventory or a cooled product.
	parts.OutputBar.position=EXIT if exit_connected else OUTPUT
	parts.OutputBar.visible=usable and DataSchema.number(buffered)>0 and not (state.frame>7 or (state.frame==7 and state.part>.5))
	var grab:Vector3=state.grab_position
	var delta:=grab-Vector3(2.48,0,1.55)
	var angle:=atan2(delta.z,-delta.x)
	parts.CraneYaw.rotation.y=angle
	parts.CraneTrolley.position=Vector3(-Vector2(delta.x,delta.z).length(),3.04,0)
	parts.CraneGrab.position=Vector3(0,grab.y-3.04,0)
	parts.CraneGrab.rotation.y=-angle
	# Spread the existing tong assembly; no extra meshes, lights or physics.
	parts.CraneGrab.scale.x=lerpf(1.0,1.65,float(state.grab_open))
	parts.CraneChain.position=Vector3(0,-.2,0)
	parts.CraneChain.scale.y=maxf(.05,3.04-.2-(grab.y+.25))
