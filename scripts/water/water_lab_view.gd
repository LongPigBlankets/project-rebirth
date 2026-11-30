extends Node3D
## Read-only 3D projection of the water grid. No independent visual water levels.
const Geometry=preload("res://scripts/water/water_surface_geometry.gd")
var protected_cells: Dictionary={}
var hard_cells: Dictionary={}
var corners: Array[Vector3]=[]
var reflection_probes: Array[ReflectionProbe]=[]
var reflection_clock:=0.0
var waves=preload("res://scripts/water/water_surface_motion.gd").new()
var wave_time:=0.0
var wave_target:=0.0
var motion_input_time:=-1.0
var motion_input_revision:=-1
var terrain := MeshInstance3D.new()
var water := MeshInstance3D.new()
var arrows := MeshInstance3D.new()
var barriers := MeshInstance3D.new()
var dam_geometry:=Node3D.new()
var route_signature:=""
var terrain_material := ShaderMaterial.new()
var depth_texture: ImageTexture
var water_material := ShaderMaterial.new()
var arrow_material := StandardMaterial3D.new()
var wall_material := StandardMaterial3D.new()
var rendered_time:=-1.0
var rendered_arrows:=false
var last_revision := -1
var last_mesh_usec := 0
var wet_count := 0
var triangle_count := 0

func _ready() -> void:
	for item in [terrain,water,arrows,barriers,dam_geometry]: add_child(item)
	terrain_material.shader = preload("res://shaders/water_lab_ground.gdshader")
	terrain.material_override = terrain_material
	water_material.shader = preload("res://shaders/surface_water.gdshader")
	water.layers=1<<19
	water.material_override = water_material; water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	arrow_material.albedo_color = Color("d0f3d9"); arrow_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; arrow_material.cull_mode = BaseMaterial3D.CULL_DISABLED
	arrows.material_override = arrow_material; arrows.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	wall_material.albedo_color = Color("bb8457"); wall_material.roughness = 0.8; wall_material.cull_mode = BaseMaterial3D.CULL_DISABLED
	barriers.material_override = wall_material

func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, colour: Color, velocity: Vector2 = Vector2.ZERO) -> void:
	for point in [a,d,c,a,c,b]:
		st.set_color(colour); st.set_uv(Vector2(point.x,point.z)); st.set_uv2(velocity); st.add_vertex(point)

func _top(st: SurfaceTool, x: float, z: float, y: float, size: float, colour: Color, velocity: Vector2 = Vector2.ZERO) -> void:
	_quad(st,Vector3(x,y,z),Vector3(x+size,y,z),Vector3(x+size,y,z+size),Vector3(x,y,z+size),colour,velocity)

func _mesh(st: SurfaceTool, count: int):
	if count == 0: return null
	st.generate_normals(); return st.commit()

func reset_motion() -> void:
	waves=preload("res://scripts/water/water_surface_motion.gd").new()
	wave_time=0;wave_target=0;motion_input_time=-1;motion_input_revision=-1;rendered_time=-1

func _process(delta: float) -> void:
	var previous:=wave_time
	wave_time=move_toward(wave_time,wave_target,delta)
	waves.advance(maxf(0,wave_time-previous),4)
	water_material.set_shader_parameter("simulation_time",wave_time)
	reflection_clock+=delta
	if reflection_clock>30.0:
		reflection_clock=0
		for probe in reflection_probes: probe.hide(); probe.show()

func _corner(x:int,z:int,width:int) -> Vector3: return corners[z*(width+1)+x]

func _ring(sim,x:int,z:int) -> Array:
	return [_corner(x,z,sim.width),_corner(x,z+1,sim.width),_corner(x+1,z+1,sim.width),_corner(x+1,z,sim.width)]

func _triangle(st:SurfaceTool,points:Array,colour:Color,velocity:Vector2=Vector2.ZERO) -> void:
	for p in points:
		st.set_color(colour); st.set_uv(Vector2(p.x,p.z)); st.set_uv2(velocity); st.add_vertex(p)

func rebuild_ground(sim) -> void:
	hard_cells=protected_cells.duplicate()
	for z in sim.height:
		for x in sim.width:
			var i:int=sim.index(x,z)
			for east in [true,false]:
				if is_finite(sim.crest_x[i] if east else sim.crest_z[i]) or sim.half_barriers.has("%d:%d"%[i,int(east)]):
					hard_cells[i]=true
					hard_cells[i+(1 if east else sim.width)]=true
	# Steep excavated cliffs remain discrete. Blend only natural, lower banks;
	# averaging a cliff corner into a protected footing creates artificial spikes.
	for z in sim.height:
		for x in sim.width:
			var i:int=sim.index(x,z)
			for side in [Vector2i.RIGHT,Vector2i.DOWN]:
				if sim.valid_cell(x+side.x,z+side.y):
					var j:int=sim.index(x+side.x,z+side.y)
					if absf(sim.bed[i]-sim.bed[j])>2.5: hard_cells[i]=true;hard_cells[j]=true
	var core:Array=hard_cells.keys() if not sim.dams.is_empty() or not protected_cells.is_empty() else []
	for i in core:
		for dz in [-1,0,1]:
			for dx in [-1,0,1]:
				var x:int=int(i)%sim.width+dx;var z:int=int(i)/sim.width+dz
				if sim.valid_cell(x,z):hard_cells[sim.index(x,z)]=true
	corners.clear()
	for z in sim.height+1:
		for x in sim.width+1: corners.append(Geometry.node(sim,x,z,hard_cells))
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var walls := SurfaceTool.new(); walls.begin(Mesh.PRIMITIVE_TRIANGLES)
	var wall_count := 0
	var size: float = sim.cell_size
	for z in sim.height:
		for x in sim.width:
			var i: int = sim.index(x,z); var y: float = sim.bed[i]; var px: float = x*size; var pz: float = z*size
			var variation := 0.035*sin(x*7.1+z*3.7)
			var slope := 0.0
			if x+1 < sim.width: slope = maxf(slope,absf(y-sim.bed[i+1]))
			if z+1 < sim.height: slope = maxf(slope,absf(y-sim.bed[i+sim.width]))
			var colour := Color("71846a").lerp(Color("9e9b89"),clampf(slope/2,0,1))
			colour = colour.lightened(variation)
			if hard_cells.has(i): _top(st,px,pz,y,size,colour)
			else:
				var ring:=_ring(sim,x,z)
				for k in 4: _triangle(st,[Vector3(px+size/2,y,pz+size/2),ring[k],ring[(k+1)%4]],colour)
			# Vertical faces make bank cuts and the finite-volume bed unambiguous.
			for side in [Vector2i.RIGHT,Vector2i.DOWN]:
				var other: Vector2i = Vector2i(x,z)+side
				var low: float = sim.bed[sim.index(other.x,other.y)] if sim.valid_cell(other.x,other.y) else -1
				var a := Vector3(px+size,y,pz) if side.x else Vector3(px,y,pz+size)
				var b := Vector3(px+size,y,pz+size)
				if hard_cells.has(i) or hard_cells.has(sim.index(other.x,other.y)) or not sim.valid_cell(other.x,other.y):
					_quad(st,a,b,Vector3(b.x,low,b.z),Vector3(a.x,low,a.z),Color("727367"))
				var crest: float = sim.crest_x[i] if side.x else sim.crest_z[i]
				if is_finite(crest):
					_quad(walls,Vector3(a.x,minf(y,low),a.z),Vector3(b.x,minf(y,low),b.z),Vector3(b.x,crest,b.z),Vector3(a.x,crest,a.z),Color.WHITE)
					wall_count += 1
	terrain.mesh = _mesh(st,sim.width*sim.height)
	barriers.mesh = _mesh(walls,wall_count)
	preload("res://scripts/water/river_dam_view.gd").build(sim,dam_geometry)
	last_revision = sim.terrain_revision
	if reflection_probes.is_empty():
		for part in 1:
			var probe:=ReflectionProbe.new()
			probe.size=Vector3(sim.width*size+8,50,sim.height*size+16)
			probe.position=Vector3(sim.width*size*.5,3,sim.height*size*(.25+.5*part))
			probe.origin_offset=Vector3(0,1,0); probe.max_distance=300
			probe.cull_mask=(1<<19)-1; probe.box_projection=false
			probe.update_mode=ReflectionProbe.UPDATE_ONCE; probe.intensity=.85
			probe.ambient_mode=ReflectionProbe.AMBIENT_DISABLED
			add_child(probe); reflection_probes.append(probe)
	for part in reflection_probes.size():
		var probe:=reflection_probes[part]
		probe.size=Vector3(sim.width*size+8,50,sim.height*size+16)
		var x:int=sim.width/2;var z:int=clampi(int(sim.height*.5),0,sim.height-1)
		probe.position=Vector3((x+.5)*size,sim.surface(sim.index(x,z))+.5,(z+.5)*size)
		probe.origin_offset=Vector3.ZERO
		probe.hide();probe.show()

func refresh(sim, show_arrows: bool = true) -> void:
	# Wave textures animate independently; unchanged hydraulic meshes are reused.
	if rendered_time==sim.elapsed and last_revision==sim.terrain_revision and rendered_arrows==show_arrows and route_signature==str(sim.turbine_routes):return
	rendered_time=sim.elapsed;rendered_arrows=show_arrows
	var started := Time.get_ticks_usec()
	if sim.elapsed!=motion_input_time or sim.terrain_revision!=motion_input_revision or last_revision==-1:
		waves.configure(sim);motion_input_time=sim.elapsed;motion_input_revision=sim.terrain_revision
	water_material.set_shader_parameter("motion_field",waves.texture)
	water_material.set_shader_parameter("current_field",waves.flow_texture)
	# Float texture B carries actual kg/m³; the shader owns visibility thresholds.
	var image := Image.create(sim.width,sim.height,false,Image.FORMAT_RGBAF)
	for z in sim.height:
		for x in sim.width: image.set_pixel(x,z,Color(sim.depth[sim.index(x,z)],sim.quality.mixing[sim.index(x,z)],sim.quality.kg_per_m3(sim,sim.index(x,z)),sim.quality.pollutant[sim.index(x,z)]/maxf(sim.depth[sim.index(x,z)]*sim.cell_size*sim.cell_size,0.001)))
	if depth_texture == null: depth_texture = ImageTexture.create_from_image(image)
	else: depth_texture.set_image(image)
	terrain_material.set_shader_parameter("water_depth",depth_texture)
	terrain_material.set_shader_parameter("map_size",Vector2(sim.width,sim.height)*sim.cell_size)
	water_material.set_shader_parameter("water_field",depth_texture)
	water_material.set_shader_parameter("map_size",Vector2(sim.width,sim.height)*sim.cell_size)
	var signature:=str(sim.turbine_routes)
	if last_revision != sim.terrain_revision or signature!=route_signature:
		rebuild_ground(sim); route_signature=signature
	var levels:=PackedFloat64Array(); levels.resize((sim.width+1)*(sim.height+1))
	for z in sim.height+1:
		for x in sim.width+1: levels[z*(sim.width+1)+x]=Geometry.level(sim,x,z)
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var vectors := SurfaceTool.new(); vectors.begin(Mesh.PRIMITIVE_TRIANGLES)
	var arrow_count := 0; wet_count = 0; var quads := 0.0
	var size: float = sim.cell_size
	for z in sim.height:
		for x in sim.width:
			var i: int = sim.index(x,z)
			var y: float = sim.surface(i)+0.012; var px: float = x*size; var pz: float = z*size
			var velocity: Vector2 = sim.velocity(i)
			var colour := Color(sim.depth[i]/16.0,sim.quality.mixing[i],sim.quality.kg_per_m3(sim,i),1)
			if hard_cells.has(i):
				if sim.depth[i]<.025: continue
				_top(st,px,pz,y,size,colour,velocity); wet_count+=1; quads+=1
			else:
				var ring:=_ring(sim,x,z)
				var h:Array=[levels[z*(sim.width+1)+x],levels[(z+1)*(sim.width+1)+x],levels[(z+1)*(sim.width+1)+x+1],levels[z*(sim.width+1)+x+1]]
				var centre_level:float=sim.surface(i) if sim.depth[i]>.025 else -10000.0
				if centre_level<-999:
					var total:=0.0; var count:=0
					for v in h:
						if v>-999: total+=v; count+=1
					centre_level=total/count if count>0 else -10000.0
				if centre_level<-999: continue
				var centre:=Vector3(px+size/2,sim.bed[i],pz+size/2)
				for k in 4:
					var next: int=(k+1)%4
					var clipped:=Geometry.clip([centre,ring[k],ring[next]],[centre_level,h[k] if h[k]>-999 else centre_level,h[next] if h[next]>-999 else centre_level])
					for t in range(1,clipped.size()-1):
						var a:Array=clipped[0];var b:Array=clipped[t];var c:Array=clipped[t+1]
						var ab:Array=[(a[0]+b[0])*.5,(a[1]+b[1])*.5]
						var bc:Array=[(b[0]+c[0])*.5,(b[1]+c[1])*.5]
						var ca:Array=[(c[0]+a[0])*.5,(c[1]+a[1])*.5]
						for v in [a,ab,ca,ab,b,bc,ca,bc,c,ab,bc,ca]:
							st.set_color(Color(v[1]/16.0,colour.g,colour.b,1));st.set_uv(Vector2(v[0].x,v[0].z));st.set_uv2(velocity);st.add_vertex(v[0])
						quads+=2
				if sim.depth[i]>.025: wet_count+=1
			# Hard structural boundaries retain curtains; never smooth across a dam.
			for side in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
				if not hard_cells.has(i): continue
				var other: Vector2i = Vector2i(x,z)+side
				if not sim.valid_cell(other.x,other.y): continue
				var j: int = sim.index(other.x,other.y)
				var fi:int=i if side.x>0 or side.y>0 else j
				var crest:float=sim.crest_x[fi] if side.x else sim.crest_z[fi]
				for half in sim.half_barriers.get("%d:%d"%[fi,int(side.x!=0)],[]):
					if half!=null: crest=maxf(crest,float(half))
				if crest>=y-.025: continue
				var low: float = maxf(sim.bed[i],sim.surface(j))+0.012
				if y <= low+0.005: continue
				var a := Vector3(px+(size if side.x>0 else 0.0),y,pz+(size if side.y>0 else 0.0))
				var b := a+Vector3(0,0,size) if side.x else a+Vector3(size,0,0)
				_quad(st,a,b,Vector3(b.x,low,b.z),Vector3(a.x,low,a.z),colour,velocity); quads += 1
			if show_arrows and x%3 == 1 and z%3 == 1 and velocity.length() > 0.025 and sim.depth[i] > 0.04:
				var along := Vector3(velocity.x,0,velocity.y).normalized()
				var across := Vector3(-along.z,0,along.x)
				var centre := Vector3(px+size/2,y+0.07,pz+size/2)
				for point in [centre+along*0.9,centre-along*0.5+across*0.35,centre-along*0.5-across*0.35]: vectors.add_vertex(point)
				arrow_count += 1
	water.mesh = _mesh(st,int(quads*2)); arrows.mesh = _mesh(vectors,arrow_count)
	wave_target=sim.elapsed
	if absf(wave_target-wave_time)>1: wave_time=wave_target
	water_material.set_shader_parameter("simulation_time",wave_time)
	triangle_count = quads*2+arrow_count
	last_mesh_usec = Time.get_ticks_usec()-started
