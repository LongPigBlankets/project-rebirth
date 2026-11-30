extends RefCounted
## Local excavations stay inside a quarry's reserved, non-walkable footprint.
const ID := "quarry_development_g1"
const Elevation = preload("res://scripts/terrain_elevation.gd")
const WORK_MINUTES := 240
const STAGES := 24
const BLOCK_MINUTES := 60
const COURSE_HEIGHT := 1.28
const SECOND_SWING := PI/4
const RADIUS := 4.017

# Two adjacent blocks per course; the next course starts at the last cut.
static func left_cut(index: int) -> bool:
	return posmod(index,4) in [1,2]

static func offset(index: int) -> Vector3:
	return Vector3(-RADIUS*sin(SECOND_SWING),0,RADIUS*(1.-cos(SECOND_SWING))) if left_cut(index) else Vector3.ZERO

static func depth(b,index: int) -> float:
	return float(b.stats.get("cut_depth_m",0.))+floori(index/2.)*COURSE_HEIGHT

const NEAR := Vector3(-2.42,0,-2.8)
const FAR := Vector3(4.84,0,2.96)

static func point(b, local: Vector3) -> Vector3:
	return b.world_position()+local.rotated(Vector3.UP,-b.quarter_turns*PI/2)

static func sample(heights: Dictionary,b,local: Vector3) -> float:
	return Elevation.height_at(heights,point(b,local))

static func datum(heights: Dictionary,b) -> float:
	return sample(heights,b,Vector3(2,0,3))

static func placement_error(heights: Dictionary,b) -> String:
	var apron := datum(heights,b)
	for x in [-4.,0.,4.]:
		if absf(sample(heights,b,Vector3(x,0,3))-apron)>.26:
			return "Turn the open working strip towards a level approach."
	for z in [-2.5,0.]:
		for x in [-4.,0.,4.]:
			var rise := sample(heights,b,Vector3(x,0,z))-apron
			if rise < -.26 or rise > 3.5:
				return "Face the quarry into the bank with the approach downhill."
	return ""

static func start(heights: Dictionary,b) -> void:
	var apron := datum(heights,b)
	var cover := INF
	# The intact block must fit below the original surface across its whole plan.
	for x in [.74,2.17,3.60]:
		for z in [-.58,.075,.72]:
			cover=minf(cover,sample(heights,b,Vector3(x,0,z)))
	b.stats.cut_index=0
	b.stats.cut_minutes=0
	b.stats.excavation_minutes=0
	b.stats.cut_depth_m=maxf(0,apron-cover+1.45)
	b.stats.erase("block_taken")

static func stage(b) -> int:
	return clampi(floori(float(b.stats.get("excavation_minutes",WORK_MINUTES))*STAGES/WORK_MINUTES),0,STAGES)

static func ready(b) -> bool:
	return stage(b)==STAGES and not b.stats.get("block_taken",false)

static func tick(world,network,b) -> void:
	if not world.usable_building(b) or b.mode!="production":
		b.status="Quarry face stopped"
	elif b.stats.get("block_taken",false):
		if b.stats.workers_present==0:
			b.status="Waiting for quarry worker to cut the next block"
			return
		if not b.stats.has("excavation_minutes"):
			start(world.terrain_heights,b)
			b.stats.excavation_minutes=WORK_MINUTES
			b.stats.block_taken=true
		network.operate(world,b,"digging")
		var minutes:=int(b.stats.get("cut_minutes",0))+1
		b.stats.cut_minutes=minutes
		b.status="Cutting block %d · %d%%" % [int(b.stats.get("cut_index",0))+2,100*minutes/BLOCK_MINUTES]
		if minutes>=BLOCK_MINUTES:
			b.stats.cut_index=int(b.stats.get("cut_index",0))+1
			b.stats.cut_minutes=0
			b.stats.block_taken=false
			b.status="Cut block ready at working face"
	elif ready(b):
		b.status="Cut block ready at working face"
	elif b.stats.workers_present==0:
		b.status="Assign a quarry worker to excavate · %d%%" % (100*int(b.stats.excavation_minutes)/WORK_MINUTES)
	else:
		b.stats.excavation_minutes=mini(WORK_MINUTES,int(b.stats.excavation_minutes)+1)
		network.operate(world,b,"digging")
		b.status="Cut block ready at working face" if ready(b) else "Excavating the working face · %d%%" % (100*int(b.stats.excavation_minutes)/WORK_MINUTES)

static func floor_height(local: Vector3,natural: float,finished_floor: float,progress: float) -> float:
	# Work back from the accessible toe, widening the strip while the floor
	# descends. Keep the shelter footing and the approach at their original grade.
	var back := lerpf(1.22,-2.40,progress) + .06*sin(local.x*2.7)
	var left := lerpf(.10,-1.93,progress) + .055*sin(local.z*4.1)
	var right := lerpf(2.65,4.73,progress)
	var face := smoothstep(back,back+.35,local.z)
	var sides := smoothstep(left,left+.29,local.x)*(1.-smoothstep(right-.22,right,local.x))
	var ramp := 1.-smoothstep(1.02,2.89,local.z)
	return lerpf(natural,minf(natural,finished_floor),progress*face*sides*ramp)

static func cut_surface(b,local: Vector3,natural: float,deck: float) -> float:
	var stage_fraction:=float(stage(b))/STAGES
	var face_index:=int(b.stats.get("cut_index",0))
	var next_fraction:=float(int(b.stats.get("cut_minutes",0))/5*5)/BLOCK_MINUTES
	var base_depth:=depth(b,0)
	var right_weight:=smoothstep(.56,.74,local.x)
	var base:=floor_height(local,natural,deck-base_depth,stage_fraction)
	var initial:=lerpf(natural,base,right_weight)
	if face_index==0 and next_fraction==0.: return initial
	var floor_y:=initial
	for side in [false,true]:
		var latest:=face_index
		while latest>=0 and left_cut(latest)!=side: latest-=1
		var level:=natural if latest<0 else deck-depth(b,latest)
		var next:=face_index+1
		if left_cut(next)==side:
			level=lerpf(level,deck-depth(b,next),next_fraction)
		var w:=right_weight if not side else 1.-right_weight
		var walls:=smoothstep(-2.40,-2.15,local.x)*(1.-smoothstep(4.50,4.73,local.x))*smoothstep(-2.40,-1.99,local.z)
		var ramp:=1.-smoothstep(2.01 if side else 1.02,2.90,local.z)
		floor_y=minf(floor_y,lerpf(natural,minf(level,natural),w*walls*ramp))
	return floor_y

static func height_at(heights: Dictionary,b,world_point: Vector3,natural: float) -> float:
	var local: Vector3=(world_point-b.world_position()).rotated(Vector3.UP,b.quarter_turns*PI/2)
	return cut_surface(b,local,natural,datum(heights,b))

static func update_model(model: Node3D,b,terrain,heights: Dictionary) -> void:
	if not b.stats.has("excavation_minutes"): return # Installed before staged excavation.
	var current := stage(b)
	var profile:=Vector3i(current,int(b.stats.get("cut_index",0)),int(b.stats.get("cut_minutes",0))/5)
	if model.get_meta("excavation_profile",Vector3i(-1,-1,-1))==profile: return
	model.set_meta("excavation_profile",profile)
	var deck := datum(heights,b)
	var floor_y := deck-float(b.stats.cut_depth_m)
	for name in ["Bedrock","Crest","WorkingStrip"]: model.get_node(name).hide()
	if not model.has_meta("shelter_fitted"):
		var feet: Array[Vector3]=[]
		var high: float=-INF
		for x in [-4.47,-2.66]:
			for z in [-.45,1.19]:
				var foot:=Vector3(x,0,z)
				foot.y=sample(heights,b,foot)-deck
				high=maxf(high,foot.y)
				feet.append(foot)
		model.get_node("ToolShelter").position.y=high
		for foot in feet:
			if high-foot.y<.02: continue
			var pedestal:=MeshInstance3D.new()
			var base:=BoxMesh.new()
			base.size=Vector3(.39,high-foot.y+.08,.39)
			pedestal.mesh=base
			var finish:=StandardMaterial3D.new()
			finish.albedo_color=Color("796e5d")
			finish.roughness=1.
			pedestal.material_override=finish
			pedestal.position=Vector3(foot.x,(high+foot.y)*.5-.04,foot.z)
			model.add_child(pedestal)
		model.set_meta("shelter_fitted",true)
	var end: Node3D=model.get_node("EndReturn")
	end.visible=current==STAGES
	end.position.y=floor_y-deck
	end.scale.y=maxf(.05,(sample(heights,b,Vector3(4.5,0,-.8))-floor_y)/2.7)
	var patch: MeshInstance3D=model.get_node_or_null("ExcavatedGround")
	if patch==null:
		patch=MeshInstance3D.new()
		patch.name="ExcavatedGround"
		model.add_child(patch)
		var ground: ShaderMaterial=terrain.get_node("Ground").material_override.duplicate()
		ground.set_shader_parameter("quarry_surface",true)
		patch.material_override=ground
	var surface:=SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	const NX:=56
	const NZ:=48
	for iz in range(NZ+1):
		for ix in range(NX+1):
			var local:=Vector3(lerpf(NEAR.x-.015,FAR.x+.015,float(ix)/NX),0,lerpf(NEAR.z-.015,FAR.z+.015,float(iz)/NZ))
			var pos:=point(b,local)
			var natural:=Elevation.height_at(heights,pos)
			var cut:=cut_surface(b,local,natural,deck)
			local.y=terrain.surface_height(pos.x,pos.z)-deck+(cut-natural)
			surface.set_color(Color(terrain.wetness(pos.x,pos.z),clampf((natural-cut)*3.,0,1),0))
			surface.add_vertex(local)
	for iz in range(NZ):
		for ix in range(NX):
			var i:=iz*(NX+1)+ix
			for v in [i,i+1,i+NX+2,i,i+NX+2,i+NX+1]: surface.add_index(v)
	surface.generate_normals()
	patch.mesh=surface.commit()
