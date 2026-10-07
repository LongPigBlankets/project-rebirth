extends Node3D
## Presentation only. All motion samples saved recipe progress, never wall time.
const SLOT_X=[-1.12,0.0,1.12]
const POSES=["Ready","Pour start","Half full","Pour stops","Press down","Press hold","Retract","Hot transfer","Release bar","Retract grab","Roll forward","Handoff to Cooling"]
# Fraction of the existing recipe cycle. Crane pickup/lift/traverse/lowering
# needs real time, rather than squeezing four moves into one equal pose slot.
const PHASE_EDGES=[0.0,.05,.13,.21,.23,.28,.31,.35,.83,.87,.92,.96,1.0]
const PARK_X=2.20
const HOIST_Y=3.39
const CLEAR_Y=2.55
const GRAB_PARK=Vector3(0,CLEAR_Y,2.14)
const OUTPUT=Vector3(0,.92,2.14)
const EXIT=Vector3(0,.92,3.90) # Supported by the connected Cooling inlet.
var parts:Dictionary={}
var active_slot:=0
var pose_index:=-1

static func bind(model:Node3D) -> void:
	# Imported rest height is the rig contract: 3.04m original, 3.39m revised.
	# Do not apply the taller candidate's sweep to the still-installed old mesh.
	var trolley:=model.find_child("CraneTrolley",true,false) as Node3D
	var revised:=trolley!=null and is_equal_approx(trolley.position.y,HOIST_Y)
	model.set_script(load("res://scripts/casting_model.gd" if revised else "res://scripts/casting_legacy_model.gd"))

static func phase_progress(frame:int,part:float=0.0) -> float:
	var index:=clampi(frame,0,POSES.size()-1)
	return lerpf(PHASE_EDGES[index],PHASE_EDGES[index+1],clampf(part,0,1))

static func cycle(progress:Variant,batches:Variant,active:bool,has_batch:bool,usable:bool=true,exit_connected:bool=true) -> Dictionary:
	var completed:=maxi(0,int(DataSchema.number(batches)))
	var p:=clampf(DataSchema.number(progress),0,1)
	var slot:=posmod(completed,3)
	var frame:=-1
	if has_batch and usable:
		frame=0
		while frame<POSES.size()-1 and p>=PHASE_EDGES[frame+1]:frame+=1
	var t:=0.0 if frame<0 else clampf(inverse_lerp(PHASE_EDGES[frame],PHASE_EDGES[frame+1],p),0,1)
	var result:Dictionary={"slot":slot,"frame":frame,"part":t,"fill":0.0,"press":0.0,"pour":false,"bar":false,"press_x":PARK_X,"bar_position":Vector3(SLOT_X[slot],.46,.27),"grab_position":GRAB_PARK,"grab_open":1.0}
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
			# Park the press first. Move the empty grab above both rails, descend
			# between them, then lift the whole billet above the front rail/shaft.
			result.grab_open=1.0-smoothstep(.28,.36,t)
			result.press_x=lerpf(x,PARK_X,smoothstep(0,.08,t))
			if t<.20:
				result.grab_position=GRAB_PARK.lerp(Vector3(x,CLEAR_Y,.27),smoothstep(.08,.20,t))
			elif t<.36:
				result.grab_position=Vector3(x,lerpf(CLEAR_Y,.46,smoothstep(.20,.36,t)),.27)
			else:
				if t<.60: result.bar_position=Vector3(x,lerpf(.46,CLEAR_Y,smoothstep(.36,.60,t)),.27)
				elif t<.82: result.bar_position=Vector3(x,CLEAR_Y,.27).lerp(Vector3(0,CLEAR_Y,2.14),smoothstep(.60,.82,t))
				else: result.bar_position=Vector3(0,lerpf(CLEAR_Y,.92,smoothstep(.82,1,t)),2.14)
				result.grab_position=result.bar_position
		8,9,10,11:
			result.bar=true; result.press_x=PARK_X
			result.bar_position=OUTPUT
			result.grab_position=OUTPUT
			if frame==8:
				result.grab_open=smoothstep(0,1,t)
			elif frame==9:
				result.grab_position=OUTPUT.lerp(GRAB_PARK,smoothstep(0,1,t))
			else:
				result.grab_position=GRAB_PARK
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
	parts.OutputBar.visible=usable and DataSchema.number(buffered)>0 and not (state.frame>7 or (state.frame==7 and state.part>.60))
	var grab:Vector3=state.grab_position
	var delta:=grab-Vector3(2.48,0,1.55)
	var angle:=atan2(delta.z,-delta.x)
	parts.CraneYaw.rotation.y=angle
	parts.CraneTrolley.position=Vector3(-Vector2(delta.x,delta.z).length(),HOIST_Y,0)
	parts.CraneGrab.position=Vector3(0,grab.y-HOIST_Y,0)
	parts.CraneGrab.rotation.y=-angle
	# Spread the existing tong assembly; no extra meshes, lights or physics.
	parts.CraneGrab.scale.x=lerpf(1.0,1.50,float(state.grab_open))
	parts.CraneChain.position=Vector3(0,-.2,0)
	parts.CraneChain.scale.y=maxf(.05,HOIST_Y-.2-(grab.y+.25))
