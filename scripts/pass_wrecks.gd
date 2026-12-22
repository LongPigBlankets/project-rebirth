extends "res://scripts/street_view.gd"
## One static salvage target per queue. Shared vehicle meshes allow the
## entire line to follow a bend without creating a live cart per vehicle.
const Car=preload("res://assets/goods/props/loose_car.glb")
const Pickup=preload("res://scripts/pickup_view.gd")
const Tractor=preload("res://assets/vehicles/trailer_trucks/flatbed_regular.glb")
const Rocks=preload("res://scripts/alpine_rock.gd")
const PAINT:=[Color("853e2a"),Color("b6b4a6"),Color("445460"),Color("696b42"),
	Color("bf9a54"),Color("353c43"),Color("335679"),Color("bc7455")]
var models:Dictionary={}
var granite:=ShaderMaterial.new()
var stones:Array[ArrayMesh]=[]
var rock_radii:=PackedFloat32Array()

func _init() -> void:
	furniture.vertex_color_use_as_albedo=true
	furniture.cull_mode=BaseMaterial3D.CULL_DISABLED
	furniture.roughness=.91
	granite.shader=preload("res://shaders/outcrop.gdshader")
	granite.set_shader_parameter("cliff_color",preload("res://assets/terrain/cliff_color.png"))
	granite.set_shader_parameter("fracture",preload("res://assets/terrain/cliff_surface.png"))
	for i in Rocks.VARIANTS:
		var model:=Rocks.mesh(Rocks.BOULDER,i)
		model.surface_set_material(0,granite)
		stones.append(model)
		# Account for every rotation and the ±.155 shear in outcrop.gdshader.
		var radius:=0.
		for p:Vector3 in model.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
			p.x=absf(p.x)+.155*absf(p.y)
			radius=maxf(radius,p.length())
		rock_radii.append(radius)

# Merge one detail level of the installed GLBs into a static mesh per
# vehicle and condition. The trailer stays on the jackknifed flatbed.
func _shell(kind:String,burnt:bool) -> ArrayMesh:
	var key:="%s%d"%[kind,int(burnt)]
	if models.has(key): return models[key]
	var scene:=Car if kind=="car" else Tractor if kind=="lorry" else Pickup.WRECK if burnt else Pickup.REGULAR
	var asset:=scene.instantiate() as Node3D
	var surface:=SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for part:MeshInstance3D in asset.find_children("*","MeshInstance3D",true,false):
		if kind!="car" and not part.name.ends_with("_medium"): continue
		if kind=="lorry" and "Trailer" in part.name: continue
		if burnt and kind=="lorry" and "Wheel_Steer_L" in part.name: continue
		var transform_part:=part.transform
		var parent:=part.get_parent()
		while parent!=asset:
			transform_part=parent.transform*transform_part
			parent=parent.get_parent()
		# Tractor geometry is offset .436 m from the articulation pivot.
		if kind=="lorry": transform_part.origin.z-=.436
		for i in part.mesh.get_surface_count():
			surface.append_from(part.mesh,i,transform_part)
	asset.free()
	var finish:=ShaderMaterial.new()
	finish.shader=preload("res://shaders/pass_wreck.gdshader")
	finish.set_shader_parameter("flatbed",preload("res://assets/vehicles/trailer_trucks/flatbed_regular_flatbed_regular_Albedo.png"))
	finish.set_shader_parameter("tractor",kind=="lorry")
	finish.set_shader_parameter("burned",burnt)
	finish.set_shader_parameter("roof",4.07 if kind=="lorry" else 1.99 if kind=="pickup" else 1.61)
	surface.set_material(finish)
	models[key]=surface.commit()
	return models[key]

# Broken tapered concrete barriers with exposed reinforcing steel.
func _concrete(scale_m:float) -> void:
	var section:=[Vector2(-.46,-.05),Vector2(-.44,.23),Vector2(-.19,.51),Vector2(-.14,1.06),
		Vector2(.14,1.06),Vector2(.19,.51),Vector2(.44,.23),Vector2(.46,-.05)]
	var left:Array[Vector3]=[]
	var right:Array[Vector3]=[]
	for v:Vector2 in section:
		left.append(_at(v.x,-.99*scale_m,v.y*scale_m))
		right.append(_at(v.x,(.92+rng.randf_range(-.24,.19))*scale_m,v.y*scale_m))
	for i in range(1,section.size()):
		var tint:=Color("968f82").darkened(rng.randf_range(.15,.48))
		_quad(left[i-1],right[i-1],right[i],left[i],tint)
		if i<=3:
			for end in [left,right]:
				_quad(end[i-1],end[i],end[7-i],end[8-i],tint.darkened(.18))
	for side in [-.09,.09]:
		_bar(_at(side,.48*scale_m,.48),_at(side,1.35*scale_m,.38),.023,RUST)
		_bar(_at(side,1.35*scale_m,.38),_at(side+.16,1.49*scale_m,.56),.023,IRON)
		for j in 5:
			var r:=rng.randf_range(.19,.64)
			var chunk:=_at(side*7.,rng.randf_range(-1.,1.))
			var axis:=along.rotated(Vector3.UP,rng.randf()*TAU)
			var top:=chunk+Vector3.UP*r*.81+axis*.21
			var col:=Color("878177").darkened(rng.randf_range(.06,.45))
			for facet in 5:
				var a:=chunk+axis.rotated(Vector3.UP,facet*TAU/5.)*r
				var b:=chunk+axis.rotated(Vector3.UP,(facet+1)*TAU/5.)*r
				_quad(a,b,b.lerp(top,.76),a.lerp(top,.88),col)
				_quad(a.lerp(top,.88),b.lerp(top,.76),top,top,col.lightened(.08))

func _point(view:WorldView,p:Vector2) -> Vector3:
	var point:=Vector3(p.x,0.,p.y)
	point.y=view.travel_height(point)
	return point

## One vehicle left beside the road, on whatever slope the road has there.
func park(view:WorldView,site:Dictionary) -> StaticBody3D:
	var wreck:=Node3D.new()
	wreck.name="RoadWreck%d"%site.id
	add_child(wreck)
	var mid:Vector2=(Vector2(site.area.position)+Vector2(site.area.size)*.5)*Definitions.TILE_SIZE
	wreck.position=_point(view,mid)
	rng.seed=site.id*7919
	var axis:=Vector2(sin(site.yaw),cos(site.yaw))
	var reach:=5. if site.wreck=="lorry" else 1.8
	var pitch:=-atan2(_point(view,mid+axis*reach).y-_point(view,mid-axis*reach).y,2.*reach)
	var hull:=Node3D.new()
	hull.basis=Basis(Vector3.UP,site.yaw)*Basis(Vector3.RIGHT,pitch)
	wreck.add_child(hull)
	trim=SurfaceTool.new()
	trim.begin(Mesh.PRIMITIVE_TRIANGLES)
	origin=Vector3.ZERO
	if site.wreck=="lorry":
		_vehicle(hull,"lorry",0.)
	else:
		var body:=MultiMesh.new()
		body.transform_format=MultiMesh.TRANSFORM_3D
		body.use_custom_data=true
		body.mesh=_shell(site.wreck,site.burnt)
		body.instance_count=1
		body.set_instance_transform(0,Transform3D(Basis(Vector3.BACK,rng.randf_range(.02,.07)),Vector3.ZERO))
		var paint:Color=PAINT[rng.randi()%PAINT.size()]
		paint.a=rng.randf()
		body.set_instance_custom_data(0,paint)
		var shell:=MultiMeshInstance3D.new()
		shell.multimesh=body
		shell.visibility_range_end=1150.
		hull.add_child(shell)
		along=Vector3.RIGHT
		crosswise=Vector3.BACK
	# Oil, torn panels and weeds around the wheels.
	for i in 26:
		var patch:=_at(rng.randf_range(-1.1,1.1),rng.randf_range(-reach,reach),.05)
		var arm:=along.rotated(Vector3.UP,rng.randf()*TAU)*rng.randf_range(.2,.7)
		var side:=arm.cross(Vector3.UP)
		_quad(patch-arm,patch+side,patch+arm,patch-side,Color("282420").darkened(rng.randf()*.32))
	for j in 30:
		var size:=rng.randf_range(.03,.26)
		var u:=rng.randf_range(-1.9,1.9)
		var v:=rng.randf_range(-reach-1.,reach+1.)
		_box(u,v,.05,size,size*.56,size*.43,IRON if j%3 else RUST)
		if j%6==0: _grass(u,v,.03)
	_finish(trim,furniture,"Debris",hull)
	var size:=Vector2(site.area.size)*Definitions.TILE_SIZE
	return view._collider(wreck,Vector3(size.x,site.height,size.y),Vector3.UP*site.height*.5,"ruin",site.id)

func place(view:WorldView,site:Dictionary) -> StaticBody3D:
	var gate:Dictionary=site.blockade
	var pile:=Node3D.new()
	pile.name="PassWreck%d"%site.id
	pile.set_meta("site_id",site.id)
	pile.position=_point(view,gate.centre)
	add_child(pile)
	rng.seed=site.id*7919
	var batches:={}
	for i in range(1,gate.vehicles.size()):
		var v:Dictionary=gate.vehicles[i]
		var model:=_shell(v.kind,v.destroyed)
		var axis:=Vector2(sin(v.yaw),cos(v.yaw))
		var front:=_point(view,v.point+axis*1.8)
		var back:=_point(view,v.point-axis*1.8)
		var basis:=Basis(Vector3.UP,v.yaw)*Basis(Vector3.RIGHT,-atan2(front.y-back.y,3.6))
		var tilt:=.13 if v.destroyed else .052
		var roll:=rng.randf_range(-tilt,tilt)
		if v.verge: roll=rng.randf_range(.21,.49)*(-1 if i%2 else 1)
		basis=basis*Basis(Vector3.BACK,roll)
		var centre:=(front+back)*.5-pile.position
		if v.verge: centre.y+=absf(roll)*.47
		var tint:Color=PAINT[rng.randi()%PAINT.size()]
		tint.a=rng.randf()
		if not batches.has(model): batches[model]=[]
		batches[model].append([Transform3D(basis,centre),tint])
	trim=SurfaceTool.new()
	trim.begin(Mesh.PRIMITIVE_TRIANGLES)
	for item:Vector4 in gate.debris:
		origin=_point(view,Vector2(item.x,item.y))-pile.position
		along=Vector3.RIGHT.rotated(Vector3.UP,item.z)
		crosswise=along.cross(Vector3.UP)
		if item.w<0:
			var pitch:=rng.randf_range(-.24,.24)
			along=along.rotated(crosswise,pitch)
			crosswise=crosswise.rotated(along,rng.randf_range(-.21,.21))
			_concrete(-item.w)
		else:
			for j in 5:
				var r:=item.w if j==0 else rng.randf_range(.22,.86)
				var variant:=rng.randi()%stones.size()
				var stone:=stones[variant]
				var p:=origin if j==0 else _at(rng.randf_range(-1.,1.),rng.randf_range(-1.,1.))
				var axes:=Basis(Vector3.UP,rng.randf()*TAU)*Basis(Vector3.RIGHT,rng.randf_range(-.4,.4))
				var point:=Vector2(p.x+pile.position.x,p.z+pile.position.z)
				# Decode the signed offset exactly like outer_land.gdshader.
				# Leave room for stripe filtering and atlas quantisation.
				var field:=preload("res://scripts/mountain_trails.gd").road_field(point)
				var free:float=absf(field.b*25.5-12.8)-gate.width*.5-.4
				r=minf(r,free/rock_radii[variant])
				if r<.12: continue
				p.y=view.travel_height(p+pile.position)-pile.position.y
				if not batches.has(stone): batches[stone]=[]
				batches[stone].append([Transform3D(axes.scaled_local(Vector3(r,r*.9,r*.94)),p+Vector3.UP*r*.21),Color.WHITE])
	for model in batches:
		var group:=MultiMesh.new()
		group.transform_format=MultiMesh.TRANSFORM_3D
		group.use_custom_data=true
		group.mesh=model
		group.instance_count=batches[model].size()
		for i in group.instance_count:
			group.set_instance_transform(i,batches[model][i][0])
			group.set_instance_custom_data(i,batches[model][i][1])
		var batch:=MultiMeshInstance3D.new()
		batch.multimesh=group
		if model in stones: batch.add_to_group("pass_boulders")
		batch.visibility_range_end=1150.
		pile.add_child(batch)
	origin=Vector3.ZERO
	_vehicle(pile,gate.vehicles[0].kind,gate.vehicles[0].yaw)
	# Keep loose metal on the actual slope, including the sloping ends
	# of longer queues. All segments belong to the same click target.
	var body:=StaticBody3D.new()
	body.set_meta("category","ruin")
	body.set_meta("entity_id",site.id)
	pile.add_child(body)
	var a:=_point(view,gate.spine[0])
	for i in range(1,gate.spine.size()):
		var b:=_point(view,gate.spine[i])
		var shape:=CollisionShape3D.new()
		var box:=BoxShape3D.new()
		box.size=Vector3(gate.width+7.5,site.height,a.distance_to(b)+.35)
		shape.shape=box
		body.add_child(shape)
		shape.basis=Basis.looking_at(b-a)
		shape.position=(a+b)*.5-pile.position+shape.basis.y*site.height*.5
		for j in 6:
			var pos:=a.lerp(b,rng.randf())+shape.basis.x*rng.randf_range(-gate.width*.5,gate.width*.5)
			origin=_point(view,Vector2(pos.x,pos.z))-pile.position
			along=Vector3.RIGHT.rotated(Vector3.UP,rng.randf()*TAU)
			crosswise=along.cross(Vector3.UP)
			var size:=rng.randf_range(.15,.74)
			if j==0: _bar(_at(-size,0.,.04),_at(size,.14,size*.47),.052,IRON)
			for k in 3:
				_box(rng.randf_range(-.35,.35),rng.randf_range(-.41,.41),.01,size,size*.45,size*.24,RUST if k==1 else IRON)
		a=b
	_finish(trim,furniture,"Debris",pile)
	return body
