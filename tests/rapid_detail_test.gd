extends SceneTree
## The detailed rapid (scripts/rapid_detail.gd): the exit cascade's quarter-metre surface
## falls its full drop over a glassy lip, churns white where it lands, raises standing
## waves below, heaps up on boulders and meets the 2 m water surface without a gap.
const RiverCourse=preload("res://scripts/river_course.gd")
const WaterField=preload("res://scripts/water_field.gd")
var failures:=0
var checks:=0

func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func _init() -> void:
	var w:=WorldState.new()
	w.create_map()
	var terrain=load("res://scripts/terrain_layer.gd").new()
	root.add_child(terrain)
	preload("res://tests/ready_town.gd").bare()
	terrain.build(w)
	var detail=terrain.rapid_detail
	expect(detail!=null,"The exit cascade has a detailed surface")
	if detail==null:
		_finish()
		return
	var rapid:Vector3=detail.rapid
	expect(rapid.x in RiverCourse.WEST_DETAILED,"The detailed rapid is one listed in WEST_DETAILED")
	var area:Rect2=detail.rect
	expect(area.position.y<=rapid.x-3.0 and area.end.y>=detail.foot+10.0,"The patch runs from above the lip to past the wave train: %s" % area)
	expect(detail.texels==Vector2i(roundi(area.size.x/0.25)+1,roundi(area.size.y/0.25)+1),"The patch samples every quarter metre")
	for corner in [area.position,area.end]: expect(is_equal_approx(corner.x,roundf(corner.x)) and is_equal_approx(corner.y,roundf(corner.y)),"The patch lies on whole metres, meeting the 1 m water mesh: %s" % corner)
	var line:float=detail.thalweg_x
	# The drop: the full fall from the pool above to the pool below.
	var above:Vector4=detail.sample(Vector2(line,rapid.x-3.0))
	var below:float=RiverCourse.west_level(detail.foot+1.0)
	expect(absf((above.x-below)-rapid.z)<0.25,"The surface falls the rapid's drop: %.2f m of %.2f" % [above.x-below,rapid.z])
	# A glassy lip, and the tongue unbroken down the upper face.
	for z in [rapid.x-1.0,rapid.x+0.3,rapid.x+rapid.y*0.3]:
		var s:Vector4=detail.sample(Vector2(line,z))
		expect(s.y<0.3,"The tongue stays glassy at z %.1f: aeration %.2f" % [z,s.y])
	var drawn:float=detail.sample(Vector2(line,rapid.x+0.3)).x
	expect(drawn<RiverCourse.west_level(rapid.x)-0.08,"The surface draws down to the brink: %.2f below the pool" % (RiverCourse.west_level(rapid.x)-drawn))
	# The white band where the drop lands, right across the channel.
	var z_band:float=detail.foot+1.0
	var centre:=RiverCourse.west_centre(z_band)
	var half:=RiverCourse.west_half_width(z_band)
	var white:=0
	var samples:=0
	var x:=centre-half*0.8
	while x<=centre+half*0.8:
		samples+=1
		if detail.sample(Vector2(x,z_band)).y>=0.6: white+=1
		x+=0.25
	expect(white>=samples*0.6,"The drop lands in a white band across the channel: %d of %d points" % [white,samples])
	# Standing waves below the boil: crests about 2πv²/g apart, shrinking downstream.
	var profile:Array[float]=[]
	var z:float=detail.foot+2.4
	while z<=detail.foot+12.0:
		profile.append(detail.sample(Vector2(line,z)).x-RiverCourse.west_level(z))
		z+=0.25
	var highest:=-INF
	var lowest:=INF
	for rel in profile:
		highest=maxf(highest,rel)
		lowest=minf(lowest,rel)
	# Crests: highest points that stand at least 4 cm above the troughs either side.
	var crests:Array[float]=[]
	for k in range(1,profile.size()-1):
		if profile[k]<profile[k-1] or profile[k]<profile[k+1]: continue
		var left:=profile[k]
		for m in range(k,-1,-1): left=minf(left,profile[m])
		var right:=profile[k]
		for m in range(k,profile.size()): right=minf(right,profile[m])
		if profile[k]-maxf(left,right)>=0.04: crests.append(detail.foot+2.4+k*0.25)
	expect(highest-lowest>=0.15,"Standing waves stand up to be seen: %.2f m crest to trough" % (highest-lowest))
	expect(crests.size()>=2,"A train of standing waves: %d crests" % crests.size())
	if crests.size()>=2: expect(crests[1]-crests[0]>2.2 and crests[1]-crests[0]<4.2,"Waves stand %.1f m apart (2πv²/g is %.1f m)" % [crests[1]-crests[0],detail.wavelength])
	# Boulders: water heaps up on the upstream face of each one standing out of the water.
	var heaped:=0
	var emergent:=0
	for boulder in detail.boulders:
		if boulder.y<rapid.x-1.0 or boulder.y>detail.foot+2.0: continue
		if boulder.w<=detail._base_level(boulder.y)+0.03: continue
		var front:=Vector2(boulder.x,boulder.y-boulder.z*1.05)
		if not area.has_point(front): continue
		emergent+=1
		var s:Vector4=detail.sample(front)
		if s.x-detail._base_level(front.y)>=0.03 and s.y>=0.5: heaped+=1
	expect(emergent>=3,"Boulders stand out of the rapid: %d" % emergent)
	expect(heaped>=emergent*0.7,"Water heaps up white on their upstream faces: %d of %d" % [heaped,emergent])
	# Presentation only: gameplay water and the field keep their levels.
	var field=terrain.water_field
	for row in range(floori(rapid.x*0.5)-1,ceili(detail.foot*0.5)+1):
		var span:=RiverCourse.west_span(row)
		var tile:=Vector2i((span.x+span.y)/2,row)
		var index:int=field.index(WaterField.tile_cell(tile))
		expect(absf(field.surface[index]-w.water_level(tile))<0.01,"The field keeps the gameplay level on row %d" % row)
	# The main surface leaves the patch to its own finer mesh, and they meet at its edge.
	var water:MeshInstance3D=terrain.get_node("Water")
	var arrays:=water.mesh.surface_get_arrays(0)
	var vertices:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var indices:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
	var inside:=0
	for i in range(0,indices.size(),3):
		var middle:=(vertices[indices[i]]+vertices[indices[i+1]]+vertices[indices[i+2]])/3.0
		if area.grow(-0.01).has_point(Vector2(middle.x,middle.z)): inside+=1
	expect(inside==0,"The main water mesh leaves the patch out: %d triangles inside" % inside)
	var patch:MeshInstance3D=terrain.get_node("WaterDetail")
	expect(patch!=null and patch.mesh.surface_get_array_index_len(0)/3>=4000,"The patch has its own quarter-metre mesh")
	expect(patch.material_override==terrain.water_material,"The patch uses the water material, whatever its quality")
	for p in [area.position,Vector2(area.end.x,area.position.y),area.end,Vector2(area.position.x+area.size.x*0.5,area.end.y)]:
		expect(is_zero_approx(detail.weight(p)),"The patch fades out at its edge: %s" % p)
	expect(is_equal_approx(detail.weight(area.get_center()),1.0),"The patch is fully drawn inside")
	var material:ShaderMaterial=terrain.water_material
	expect(material.get_shader_parameter("water_detail")==detail.texture,"The water shaders read the patch")
	_finish()

func _finish() -> void:
	print("RAPID_DETAIL_TESTS: %d checks, %d failures" % [checks,failures])
	quit(1 if failures>0 else 0)
