extends RefCounted
## Reeds along still water and lily pads floating on it: the pond's margins and the
## floodplain river's slow places (wide reaches and the inside of bends). Visual only;
## navigation, fishing and building placement ignore them, and buildings clear them.
const PLANT_SHADER:=preload("res://shaders/river_plants.gdshader")
const NorthSwamp=preload("res://scripts/north_swamp.gd")

## Places the plants and returns their transforms by kind (reeds, pads, flowers).
static func scatter(terrain,model) -> Dictionary:
	# Every candidate has its own seed, so a moved shoreline changes only the plants along
	# it and cheap early rejections never shift another candidate's draws.
	var rng:=RandomNumberGenerator.new()
	var reeds:Array[Transform3D]=[]
	var pads:Array[Transform3D]=[]
	var flowers:Array[Transform3D]=[]
	# Reeds: clumps in small stands at the waterline.
	for stand in range(20000):
		rng.seed=60323+stand*7919
		var centre:=Vector2(rng.randf_range(1.0,199.0),rng.randf_range(1.0,199.0))
		var near:float=terrain.wetness(centre.x,centre.y)
		if near<0.3 or near>0.7 or not _still(terrain,centre): continue
		var clumps:=rng.randi_range(3,9)
		var draws:=PackedFloat32Array()
		for k in range(clumps*4): draws.append(rng.randf())
		for k in range(clumps):
			var p:=centre+Vector2(draws[k*4]-0.5,draws[k*4+1]-0.5)*2.6
			var wet:float=terrain.wetness(p.x,p.y)
			if wet<0.40 or wet>0.62 or _covered(terrain,model,p): continue
			var size:=lerpf(0.75,1.25,draws[k*4+2])
			reeds.append(Transform3D(Basis(Vector3.UP,draws[k*4+3]*TAU).scaled(Vector3.ONE*size),Vector3(p.x,terrain.surface_height(p.x,p.y),p.y)))
	# Lily pads: loose rafts on still water between 0.3 and 1.2 m deep.
	for raft in range(2500):
		rng.seed=90217+raft*6271
		var centre:=Vector2(rng.randf_range(1.0,199.0),rng.randf_range(1.0,199.0))
		if terrain.wetness(centre.x,centre.y)<0.8 or not _still(terrain,centre): continue
		var count:=rng.randi_range(4,14)
		var draws:=PackedFloat32Array()
		for k in range(count*4): draws.append(rng.randf())
		for k in range(count):
			var p:=centre+Vector2(draws[k*4]-0.5,draws[k*4+1]-0.5)*3.2
			var level:float=terrain.water_level_at(p.x,p.y)
			var depth:float=level-terrain.surface_height(p.x,p.y)
			if depth<0.3 or depth>1.2 or terrain.wetness(p.x,p.y)<0.75 or _covered(terrain,model,p): continue
			var radius:=lerpf(0.17,0.34,draws[k*4+2])
			var at:=Vector3(p.x,level+0.012,p.y)
			pads.append(Transform3D(Basis(Vector3.UP,draws[k*4+3]*TAU).scaled(Vector3(radius,1.0,radius)),at))
			if draws[k*4+2]>0.86: flowers.append(Transform3D(Basis(Vector3.UP,draws[k*4]*TAU).scaled(Vector3.ONE*0.11),at+Vector3(0,0.01,0)))
	# The backswamp: reed beds around its pools and across the peat near them, lily
	# pads crowding the pools.
	for stand in range(420):
		rng.seed=31013+stand*7717
		var centre:=Vector2(rng.randf_range(NorthSwamp.CENTRE.x-20.0,NorthSwamp.CENTRE.x+20.0),rng.randf_range(NorthSwamp.CENTRE.y-13.0,NorthSwamp.CENTRE.y+13.0))
		# Reed beds in patches, with open peat and water between them.
		if NorthSwamp.marsh(centre.x,centre.y)<0.5 or sin(centre.x*0.41+1.3)*sin(centre.y*0.53-0.7)<-0.15: continue
		var clumps:=rng.randi_range(2,8)
		var draws:=PackedFloat32Array()
		for k in range(clumps*4): draws.append(rng.randf())
		for k in range(clumps):
			var p:=centre+Vector2(draws[k*4]-0.5,draws[k*4+1]-0.5)*3.0
			var wet:float=terrain.wetness(p.x,p.y)
			if NorthSwamp.marsh(p.x,p.y)<0.35 or wet>0.66 or (wet<0.25 and draws[k*4+2]<0.55) or _covered(terrain,model,p): continue
			var size:=lerpf(0.8,1.35,draws[k*4+2])
			reeds.append(Transform3D(Basis(Vector3.UP,draws[k*4+3]*TAU).scaled(Vector3.ONE*size),Vector3(p.x,terrain.surface_height(p.x,p.y),p.y)))
	for raft in range(240):
		rng.seed=52361+raft*4933
		var centre:=Vector2(rng.randf_range(NorthSwamp.CENTRE.x-18.0,NorthSwamp.CENTRE.x+18.0),rng.randf_range(NorthSwamp.CENTRE.y-12.0,NorthSwamp.CENTRE.y+12.0))
		if terrain.wetness(centre.x,centre.y)<0.7: continue
		var count:=rng.randi_range(3,10)
		var draws:=PackedFloat32Array()
		for k in range(count*4): draws.append(rng.randf())
		for k in range(count):
			var p:=centre+Vector2(draws[k*4]-0.5,draws[k*4+1]-0.5)*2.6
			var level:float=terrain.water_level_at(p.x,p.y)
			var depth:float=level-terrain.surface_height(p.x,p.y)
			if depth<0.15 or depth>1.2 or terrain.wetness(p.x,p.y)<0.72 or _covered(terrain,model,p): continue
			var radius:=lerpf(0.15,0.3,draws[k*4+2])
			var at:=Vector3(p.x,level+0.012,p.y)
			pads.append(Transform3D(Basis(Vector3.UP,draws[k*4+3]*TAU).scaled(Vector3(radius,1.0,radius)),at))
			if draws[k*4+2]>0.9: flowers.append(Transform3D(Basis(Vector3.UP,draws[k*4]*TAU).scaled(Vector3.ONE*0.11),at+Vector3(0,0.01,0)))
	var material:=ShaderMaterial.new()
	material.shader=PLANT_SHADER
	terrain.add_detail_batch("RiverReeds",reed_mesh(7,3),reed_mesh(3,1),material,reeds,140)
	terrain.add_detail_batch("LilyPads",pad_mesh(),null,material,pads,120)
	terrain.add_detail_batch("LilyFlowers",flower_mesh(),null,material,flowers,90)
	return {"reeds":reeds,"pads":pads,"flowers":flowers}

## Slow, calm water: the pond, the floodplain river's wide reaches and the inner banks of
## its bends. Never the western river, which runs too fast for either.
static func _still(terrain,p:Vector2) -> bool:
	if p.x>=100.0: return true
	var bend:Vector4=terrain._channel_at(p.y)
	if bend.z<=0.0 or absf(p.x-bend.x)>bend.w+3.0: return false
	return bend.w>=5.0 or ((p.x-bend.x)*signf(bend.y)>0.0 and absf(bend.y)>0.3)

static func _covered(terrain,model,p:Vector2) -> bool:
	return terrain._building_at(model,Vector2i(floori(p.x*0.5),floori(p.y*0.5)))

## A clump of `blades` tapering blades with `segments` bends each, plus a few seed heads.
## Vertex colour: red = height along the blade, green = per-blade tint, blue = seed head.
static func reed_mesh(blades:int,segments:int) -> ArrayMesh:
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rng:=RandomNumberGenerator.new()
	rng.seed=4471+blades
	for b in range(blades):
		var base:=Vector3(rng.randf_range(-0.14,0.14),0,rng.randf_range(-0.14,0.14))
		var height:=rng.randf_range(0.95,1.7)
		var lean:=Vector3(rng.randf_range(-0.25,0.25),0,rng.randf_range(-0.25,0.25))
		var facing:=rng.randf()*TAU
		var side:=Vector3(cos(facing),0,sin(facing))
		var tint:=rng.randf()
		var rows:Array[Vector3]=[]
		for s in range(segments+1):
			var f:=float(s)/segments
			rows.append(base+Vector3(0,height*f,0)+lean*f*f)
		for s in range(segments):
			var f0:=float(s)/segments
			var f1:=float(s+1)/segments
			var w0:=lerpf(0.032,0.003,f0)
			var w1:=lerpf(0.032,0.003,f1)
			var quad:=[rows[s]-side*w0,rows[s]+side*w0,rows[s+1]+side*w1,rows[s+1]-side*w1]
			var heights:=[f0,f0,f1,f1]
			for index in [0,1,2,0,2,3]:
				st.set_color(Color(heights[index],tint,0))
				st.add_vertex(quad[index])
		if b%3==0 and segments>1:
			# A cattail head just below the tip.
			var top:=rows[segments]-Vector3(0,height*0.14,0)+lean*0.02
			var head:=BoxMesh.new()
			head.size=Vector3(0.035,0.17,0.035)
			var arrays:=head.get_mesh_arrays()
			for index in arrays[Mesh.ARRAY_INDEX]:
				st.set_color(Color(0.86,tint,1))
				st.add_vertex(arrays[Mesh.ARRAY_VERTEX][index]+top)
	st.generate_normals()
	return st.commit()

## A round pad with a notch, unit radius, lying flat. Blue marks pad colouring.
static func pad_mesh() -> ArrayMesh:
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var steps:=16
	for i in range(steps):
		var a0:=0.35+float(i)/steps*(TAU-0.35)
		var a1:=0.35+float(i+1)/steps*(TAU-0.35)
		for point in [Vector3.ZERO,Vector3(cos(a1),0.004,sin(a1)),Vector3(cos(a0),0.004,sin(a0))]:
			st.set_color(Color(point.length(),0.5,0.5))
			st.set_normal(Vector3.UP)
			st.add_vertex(point)
	return st.commit()

## A small open flower: pointed petals around a golden centre. Blue above 0.7 marks it.
static func flower_mesh() -> ArrayMesh:
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(10):
		var a:=float(i)/10.0*TAU
		var out:=Vector3(cos(a),0.0,sin(a))
		var side:=Vector3(-sin(a),0.0,cos(a))*0.28
		var rise:=0.35 if i%2==0 else 0.55
		for point in [Vector3(0,0.1,0),out+Vector3(0,rise,0),out*0.45+side+Vector3(0,rise*0.4,0),Vector3(0,0.1,0),out*0.45-side+Vector3(0,rise*0.4,0),out+Vector3(0,rise,0)]:
			st.set_color(Color(point.length(),0.5,0.9))
			st.add_vertex(point)
	st.generate_normals()
	return st.commit()
