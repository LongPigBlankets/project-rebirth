extends RefCounted
## A static local-current field, not a fluid simulation. No per-frame CPU work.
const RESOLUTION:int=512
const METRES:float=200.0
const PIXEL:float=METRES/RESOLUTION
var terrain
var obstacles:Array[Dictionary]=[]
var base_image:Image
var flow_image:Image
var flow_texture:ImageTexture
var active_signature:String="unbuilt"
var field_revision:int=0

## Smoothed centreline and half width of the floodplain river, from the terrain.
func center_at(z:float) -> float:
	return terrain._channel_at(z).x

func half_width_at(z:float) -> float:
	return terrain._channel_at(z).w

func direction_at(p:Vector2) -> Vector2:
	if p.x>90: return Vector2(0.25,1).normalized()
	return Vector2((center_at(p.y+2)-center_at(p.y-2))/4.0,1).normalized()

func build(owner,model) -> void:
	terrain=owner
	var rng:=RandomNumberGenerator.new()
	rng.seed=927184
	var rocks:Array[Transform3D]=[]
	var wood:Array[Transform3D]=[]
	# Partial bank-side bars: retain an open central channel, never a full dam.
	for z in range(14,193,11):
		var side:=1.0 if rng.randf()>0.5 else -1.0
		# Offsets scale with the channel so wide and narrow reaches keep an open lane.
		var scale:=half_width_at(z)/4.0
		for i in range(3 if z%3==0 else 2):
			var p:=Vector2(center_at(z)+side*(3.0-i*0.7)*scale,z+rng.randf_range(-1,1))
			_add_rock(p,rng.randf_range(0.65,1.12),rng,rocks)
		for bank in [-1,1]:
			if rng.randf()<0.2: continue
			var p:=Vector2(center_at(z)+bank*3.65*half_width_at(z+3.0)/4.0,z+3.0)
			_add_wood(p,rng,wood)
			if z%3==0:
				# A second caught branch makes a small jam, not a channel-wide dam.
				_add_wood(p+Vector2(-bank*0.45,0.65),rng,wood)
	# Quieter, occasional rock contacts on the pond; no river-strength rapids there.
	for i in range(12):
		var angle:=i*TAU/12.0
		var p:=Vector2(146,134)+Vector2(cos(angle),sin(angle))*14.8
		_add_rock(p,rng.randf_range(0.5,0.85),rng,rocks)
		if i%3==0: _add_wood(p+Vector2(cos(angle),sin(angle))*0.6,rng,wood)
	# A few boulders lie on the bed of the deeper pools, visible through High water.
	for z in range(10,196,7):
		var bend:Vector4=terrain._channel_at(z)
		var draws:=[rng.randf(),rng.randf(),rng.randf(),rng.randf()]
		var x:float=bend.x-signf(bend.y)*absf(bend.y)*0.5*bend.w+(draws[0]-0.5)*bend.w*0.6
		var wet:float=terrain.wetness(x,z)
		if draws[1]>0.55 or wet<0.8 or terrain.channel_depth_offset(x,z,wet)<0.6: continue
		var bed:float=terrain.surface_height(x,z)
		var radius:=lerpf(0.45,0.85,draws[2])
		var top:float=terrain.water_level_at(x,z)-lerpf(0.2,0.45,draws[3])
		var tall:=maxf((top-bed)/1.8,radius*0.5)
		rocks.append(Transform3D(Basis(Vector3.UP,draws[0]*TAU).scaled(Vector3(radius,tall,radius*0.8)),Vector3(x,top-1.25*tall,z)))
	# Boulders in the western river's rapids (placed by the terrain, which also stamps
	# their whitewater into the water field).
	for boulder in terrain.west_boulders:
		var ground:float=terrain.surface_height(boulder.x,boulder.y)
		var tall:float=maxf((boulder.w-ground)/1.8,boulder.z*0.6)
		# The stone's crown stands a little under the boulder's top as the flow sees it.
		var centre:float=boulder.w-1.1*tall
		rocks.append(Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3(boulder.z,tall,boulder.z*0.85)),Vector3(boulder.x,centre,boulder.y)))
	# Water-worn boulders: mossy, dark and glossy where the water reaches.
	var rock_mat:=ShaderMaterial.new()
	rock_mat.shader=preload("res://shaders/stone.gdshader")
	rock_mat.set_shader_parameter("rock_color",terrain.material_textures.rock_color)
	rock_mat.set_shader_parameter("lichen_amount",0.4)
	rock_mat.set_shader_parameter("moss_amount",0.8)
	terrain._bind_field(rock_mat)
	var Rocks:=preload("res://scripts/rock_library.gd")
	preload("res://scripts/meadow_details.gd").add_stones(terrain,"RiverBoulders",rocks,rock_mat,Rocks.LARGE,220,[Rocks.BOULDER],true)
	var wood_mat:=ShaderMaterial.new()
	wood_mat.shader=preload("res://shaders/river_debris.gdshader")
	wood_mat.set_shader_parameter("wood",true)
	wood_mat.set_shader_parameter("rock_color",terrain.material_textures.rock_color)
	terrain._bind_field(wood_mat)
	terrain.add_detail_batch("ShoreDriftwood",driftwood_mesh(),null,wood_mat,wood,220)
	_bake_base()

func _add_rock(p:Vector2,radius:float,rng:RandomNumberGenerator,out:Array[Transform3D]) -> void:
	var yaw:=rng.randf()*TAU
	if terrain.wetness(p.x,p.y)<0.35: return
	var height:float=terrain.surface_height(p.x,p.y)
	var centre:=maxf(height+0.24,terrain.water_level_at(p.x,p.y)-radius*0.55)
	var tall:=radius*0.95
	# The mesh spans -0.55..1.25 of its scale. Over a deep pool, keep the visible top
	# and lengthen the rock down to the bed instead of leaving it floating.
	if centre-0.55*tall>height+0.03:
		var top:=centre+1.25*tall
		tall=(top-height+0.03)/1.8
		centre=top-1.25*tall
	var basis:=Basis(Vector3.UP,yaw).scaled(Vector3(radius,tall,radius*0.8))
	out.append(Transform3D(basis,Vector3(p.x,centre,p.y)))
	obstacles.append({"position":p,"radius":radius*0.85,"kind":"rock"})

func _add_wood(p:Vector2,rng:RandomNumberGenerator,out:Array[Transform3D]) -> void:
	var angle:=rng.randf_range(-0.65,0.65)
	var size:=rng.randf_range(0.8,1.25)
	if terrain.wetness(p.x,p.y)<0.12: return
	var height:float=maxf(terrain.water_level_at(p.x,p.y)-0.1,terrain.surface_height(p.x,p.y)+0.1)
	out.append(Transform3D(Basis(Vector3.UP,angle).scaled(Vector3.ONE*size),Vector3(p.x,height,p.y)))
	obstacles.append({"position":p,"radius":0.55*size,"kind":"wood"})

static func driftwood_mesh() -> ArrayMesh:
	var result:=SurfaceTool.new()
	result.begin(Mesh.PRIMITIVE_TRIANGLES)
	for part in [Vector4(0,0,0,0),Vector4(0.32,0.05,0.48,0.85),Vector4(-0.25,0.02,-0.36,-0.7)]:
		var log:=CylinderMesh.new()
		log.top_radius=0.065 if part.w==0 else 0.022
		log.bottom_radius=0.12 if part.w==0 else 0.065
		log.height=2.8 if part.w==0 else 1.2
		log.radial_segments=7
		log.rings=0
		var basis:=Basis.from_euler(Vector3(PI*0.5,part.w,0.06))
		result.append_from(log,0,Transform3D(basis,Vector3(part.x,part.y,part.z)))
	return result.commit()

func _bake_base() -> void:
	base_image=Image.create(RESOLUTION,RESOLUTION,false,Image.FORMAT_RGBAH)
	base_image.fill(Color(0.5,1,0.0,0))
	for y in range(RESOLUTION):
		for x in range(RESOLUTION):
			var p:=Vector2((x+0.5)*PIXEL,(y+0.5)*PIXEL)
			var wet:float=terrain.wetness(p.x,p.y)
			if wet<0.44: continue
			var river:float=1.0 if p.x<90 else 0.0
			var gradient:=Vector2(terrain.wetness(p.x+0.5,p.y)-terrain.wetness(p.x-0.5,p.y),terrain.wetness(p.x,p.y+0.5)-terrain.wetness(p.x,p.y-0.5))
			var normal:=gradient.normalized()
			var flow:=direction_at(p)
			flow=(flow-normal*flow.dot(normal)*0.85*(1.0-smoothstep(0.55,0.95,wet))).normalized()
			# The river's speed comes from the water field, where continuity carries the same
			# discharge through every section: slow in pools, fast over riffles and bars.
			var current:Vector3=terrain.water_field.current_at(p)
			var speed:=clampf(lerpf(0.10,Vector2(current.x,current.y).length()/terrain.STAND_IN_METRES_PER_UNIT,river),0.05,3.0)
			var deeper:float=terrain.channel_depth_offset(p.x,p.y,wet)*river
			var chop:=maxf(clampf(-deeper*0.8,0.0,0.22),current.z*0.6*river)
			base_image.set_pixel(x,y,Color(flow.x*0.5+0.5,flow.y*0.5+0.5,speed,chop))

func update_clearings(clearings:Image) -> void:
	var active:Array[Dictionary]=[]
	var signature:=""
	for i in range(obstacles.size()):
		var obstacle:Dictionary=obstacles[i]
		var p:Vector2=obstacle.position
		var blocked:bool=clearings.get_pixel(clampi(floori(p.x/2)+50,0,174),clampi(floori(p.y/2)+25,0,124)).r>0.5
		if not blocked: active.append(obstacle); signature+=str(i)+","
	if signature==active_signature: return
	active_signature=signature
	flow_image=base_image.duplicate()
	for obstacle in active: _stamp(obstacle)
	if flow_texture==null: flow_texture=ImageTexture.create_from_image(flow_image)
	else: flow_texture.update(flow_image)
	terrain.water_material.set_shader_parameter("flow_map",flow_texture)
	field_revision+=1

func _stamp(obstacle:Dictionary) -> void:
	var p:Vector2=obstacle.position
	var radius:float=obstacle.radius
	var downstream:=direction_at(p)
	var side:=Vector2(downstream.y,-downstream.x)
	var reach:float=radius*8+1.5
	for y in range(maxi(0,floori((p.y-reach)/PIXEL)),mini(RESOLUTION,ceili((p.y+reach)/PIXEL))):
		for x in range(maxi(0,floori((p.x-reach)/PIXEL)),mini(RESOLUTION,ceili((p.x+reach)/PIXEL))):
			var delta:=Vector2((x+0.5)*PIXEL,(y+0.5)*PIXEL)-p
			var r:=maxf(0.05,delta.length())
			var old:=flow_image.get_pixel(x,y)
			if old.b<0.02: continue
			var along:=delta.dot(downstream)
			var across:=delta.dot(side)
			var normal:=delta/r
			var influence:=minf(0.85,pow(radius/maxf(r,radius),2.0))*(1.0-smoothstep(radius*3,radius*5,r))
			var flow:=Vector2(old.r*2-1,old.g*2-1)
			flow+=(flow-normal*2*flow.dot(normal))*influence
			var wake:=exp(-pow(across/(radius*1.9),2))*smoothstep(0.0,radius,along)*(1.0-smoothstep(radius*2,radius*7,along))
			# Two counter-rotating lee eddies in the sheltered wake.
			for sign_value in [-1,1]:
				var eddy:Vector2=delta-downstream*radius*2.7-side*radius*1.1*sign_value
				var weight:=exp(-eddy.length_squared()/(radius*radius*2.5))*0.55
				flow+=Vector2(-eddy.y,eddy.x).normalized()*sign_value*weight
			flow=flow.normalized()
			var rim:float=(1.0-smoothstep(radius*0.18,radius*0.85,absf(r-radius)))*smoothstep(-radius*0.3,radius*0.8,-along)
			var turbulence:float=maxf(rim,wake*0.65)*(1.0 if p.x<90 else 0.35)
			var speed:float=clampf(old.b*(1.0-wake*0.65)+influence*0.12,0.05,1)
			flow_image.set_pixel(x,y,Color(flow.x*0.5+0.5,flow.y*0.5+0.5,speed,maxf(old.a,turbulence)))
