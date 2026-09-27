extends Node3D
## Terrain mesh follows the same half-step elevation field as the simulation.
const Elevation=preload("res://scripts/terrain_elevation.gd")
var terrain_heights: Dictionary={}
var mask: Image
var water_material: ShaderMaterial
var river_mouths := Vector2.ZERO
var ridge_noise:=FastNoiseLite.new()
var hill_noise:=FastNoiseLite.new()
var bank_noise:=FastNoiseLite.new()
## Smoothed river centreline (world x) and signed bend curvature per 2 m row.
var channel_centre:=PackedFloat32Array()
## The same centreline as a 100×1 float texture (row i at u=(i+0.5)/100), for shaders.
var channel_texture:ImageTexture
var channel_curve:=PackedFloat32Array()
const POOL_DEPTH:=1.3
const RIFFLE_RISE:=0.3
var material_textures: Dictionary={}
var clearing_texture: ImageTexture
var clearing_image:Image
var grass_clearing_texture:ImageTexture
var grass_clearing_image:Image
const DetailBatch=preload("res://scripts/detail_batch.gd")
var detail_batches:Array[Node3D]=[]
var last_detail_camera:=Transform3D()
var last_detail_projection:=Projection()
var last_detail_viewport:=Vector2.ZERO
var detail_camera_initialized:=false
var last_cull_usec:int=0
var river_details

func _process(_delta:float) -> void:
	var camera:=get_viewport().get_camera_3d()
	if camera!=null: update_detail_culling(camera)

func update_detail_culling(camera:Camera3D,force:bool=false) -> void:
	var projection:=camera.get_camera_projection()
	var viewport_size:=camera.get_viewport().get_visible_rect().size
	if not force and detail_camera_initialized and last_detail_camera==camera.global_transform and last_detail_projection==projection and last_detail_viewport==viewport_size: return
	var started:=Time.get_ticks_usec()
	last_detail_camera=camera.global_transform
	last_detail_projection=projection
	last_detail_viewport=viewport_size
	detail_camera_initialized=true
	for batch in detail_batches: batch.update_visibility(camera)
	last_cull_usec=Time.get_ticks_usec()-started
const BAKED={
	"ground_mosaic":preload("res://assets/terrain/ground_mosaic.png"),
	"dirt_color":preload("res://assets/terrain/dirt_color.png"),
	"dirt_surface":preload("res://assets/terrain/dirt_surface.png"),
	"meadow_color":preload("res://assets/terrain/meadow_color.png"),
	"grass_color":preload("res://assets/terrain/grass_color.png"),
	"grass_surface":preload("res://assets/terrain/grass_surface.png"),
	"soil_color":preload("res://assets/terrain/soil_color.png"),
	"soil_surface":preload("res://assets/terrain/soil_surface.png"),
	"rock_color":preload("res://assets/terrain/rock_color.png"),
	"rock_surface":preload("res://assets/terrain/rock_surface.png"),
	"riverbed_color":preload("res://assets/terrain/riverbed_color.png"),
	"riverbed_surface":preload("res://assets/terrain/riverbed_surface.png")
}

func _init() -> void:
	ridge_noise.seed=8291
	ridge_noise.frequency=0.016
	ridge_noise.fractal_type=FastNoiseLite.FRACTAL_RIDGED
	ridge_noise.fractal_octaves=3
	ridge_noise.fractal_gain=0.35
	ridge_noise.fractal_lacunarity=1.8
	hill_noise.seed=1938
	hill_noise.frequency=0.013
	bank_noise.seed=5519
	bank_noise.frequency=0.085
	bank_noise.fractal_octaves=3
	bank_noise.fractal_gain=0.55

func _baked_texture(id: String) -> ImageTexture:
	var texture: Texture2D=BAKED[id]
	var image:=texture.get_image()
	if image.is_compressed(): image.decompress()
	# Ten levels down to 1px, sampled anisotropically by both terrain shaders.
	if not image.has_mipmaps(): image.generate_mipmaps()
	var baked:=ImageTexture.create_from_image(image)
	material_textures[id]=baked
	return baked

func wetness(x: float, z: float) -> float:
	# Continue the endpoint cross-section through the non-playable landscape apron.
	var beyond := z-clampf(z,0.0,200.0)
	x += sin(beyond*0.06)*3.0
	var p := Vector2(clampf(x * 0.5,0,99.999),clampf(z * 0.5,0,99.999))
	var ix := floori(p.x)
	var iz := floori(p.y)
	var wet := lerpf(lerpf(mask.get_pixel(ix,iz).r,mask.get_pixel(ix+1,iz).r,p.x-ix),lerpf(mask.get_pixel(ix,iz+1).r,mask.get_pixel(ix+1,iz+1).r,p.x-ix),p.y-iz)
	# Uneven river banks: gravel bars push the waterline in, small bays let it out.
	# Only the waterline and bank slope move; dry navigation tiles (wet <= 0.30), the
	# channel core and the pond keep their exact profile.
	if wet <= 0.30 or x >= 100.0: return wet
	var river := 1.0-smoothstep(75.0,100.0,x)
	var band := smoothstep(0.30,0.52,wet)*(1.0-smoothstep(0.80,0.99,wet))*river
	var n := bank_noise.get_noise_2d(x,z)
	var shift := n*0.22 if n < 0.0 else n*0.08
	# Point bars: gravel builds out from the inside of each bend.
	if not channel_centre.is_empty():
		var row := clampf(z*0.5-0.5,0.0,99.0)
		var i := floori(row)
		var f := row-i
		var centre := lerpf(channel_centre[i],channel_centre[mini(i+1,99)],f)
		var curve := lerpf(channel_curve[i],channel_curve[mini(i+1,99)],f)
		var inner := smoothstep(0.15,0.85,(x-centre)/4.0*signf(curve))
		var inside := 1.0-smoothstep(0.0,20.0,maxf(-z,z-200.0))
		shift -= inner*smoothstep(0.25,0.9,absf(curve))*0.30*inside
	return wet + band*shift

func surface_height(x: float, z: float) -> float:
	var outside := maxf(maxf(-x,x-250.0),maxf(-50.0-z,z-200.0))
	# A 100m square annex joins the southwest half without moving the old camp.
	var annex_outside:=maxf(maxf(-100.0-x,x),maxf(100.0-z,z-200.0))
	outside=minf(outside,annex_outside)
	var wet := wetness(x,z)
	var hills := 0.0
	if outside > 0:
		var valley := 1.0
		if z<0 or z>200:
			var center := (river_mouths.x if z<0 else river_mouths.y)-sin((z-clampf(z,0,200))*0.06)*3.0
			valley = smoothstep(7.0,22.0,absf(x-center))
		var warp:=hill_noise.get_noise_2d(x,z)*11.0
		var ridge:=ridge_noise.get_noise_2d(x+warp,z-warp)*0.5+0.5
		var broad:=hill_noise.get_noise_2d(x+130,z-75)*0.5+0.5
		hills = smoothstep(0.0,45.0,outside)*(3.0+ridge*10.0+broad*8.0)*valley
	# Hold the dry lip at walking height, then cut more sharply into the river.
	# Keep the pond's gradual shore and all navigation/water tiles unchanged.
	var river:=1.0-smoothstep(75.0,100.0,x)
	var ground:=hills+Elevation.height_at(terrain_heights,Vector3(x,0,z))-0.035
	if wet<=0.18: return ground
	# Outer bends cut steeper banks; only the river's underwater slope is affected.
	var cut:=cut_bank(x,z) if river>0.0 and wet>0.43 else 0.0
	var drop:=lerpf(smoothstep(0.40,0.95,wet),smoothstep(0.43,0.76-0.14*cut,wet),river)
	# Small erosion dips along the bank lip (at most 6 cm, so dry tiles stay within
	# the navigation tolerance).
	var lip:=smoothstep(0.18,0.30,wet)*(1.0-smoothstep(0.36,0.46,wet))*river
	var dips:=maxf(0.0,bank_noise.get_noise_2d(x*2.3+11.0,z*2.3-5.0))*0.06*lip if lip>0.0 else 0.0
	return ground-drop*0.95-dips-river*channel_depth_offset(x,z,wet)

## 1 on the outer bank of a bend (a steeper cut bank), 0 elsewhere.
func cut_bank(x: float, z: float) -> float:
	if channel_centre.is_empty() or z<0.0 or z>200.0: return 0.0
	var row := clampf(z*0.5-0.5,0.0,99.0)
	var i := floori(row)
	var f := row-i
	var centre := lerpf(channel_centre[i],channel_centre[mini(i+1,99)],f)
	var curve := lerpf(channel_curve[i],channel_curve[mini(i+1,99)],f)
	return smoothstep(0.15,0.85,-(x-centre)/4.0*signf(curve))*smoothstep(0.25,0.9,absf(curve))

## Wetness up to which turf grows: along the river grass reaches the water in places
## and stops short elsewhere; the pond keeps its wider shore.
func grass_reach(x: float, z: float) -> float:
	var river := 1.0-smoothstep(75.0,100.0,x)
	var reach := 0.29+0.09*clampf(bank_noise.get_noise_2d(z*0.7+40.0,x*0.7-13.0)*1.6,-0.6,1.0)
	return lerpf(0.13,reach,river)

## Extra depth below the base channel profile (negative on riffles). Pools form at
## bends with the thalweg toward the outer bank, riffles between them. Only the
## channel core (wet > 0.66) moves, so banks, the waterline and navigation stay put.
func channel_depth_offset(x: float, z: float, wet: float) -> float:
	var core := smoothstep(0.66,0.97,wet)
	if core <= 0.0 or channel_centre.is_empty(): return 0.0
	var row := clampf(z*0.5-0.5,0.0,99.0)
	var i := floori(row)
	var f := row-i
	var centre := lerpf(channel_centre[i],channel_centre[mini(i+1,99)],f)
	var curve := lerpf(channel_curve[i],channel_curve[mini(i+1,99)],f)
	var pool := clampf(absf(curve)*0.85+0.35*(0.5+0.5*sin(z*0.17+1.3))-0.12,0.0,1.0)
	var across := (x-centre)/4.0
	var outer := -signf(curve)*absf(curve)*0.5
	var lateral := clampf(1.0-pow((across-outer)/1.15,2.0),0.0,1.0)
	# Beyond the playable rows the apron channel keeps its plain profile.
	var inside := 1.0-smoothstep(0.0,20.0,maxf(-z,z-200.0))
	return core*inside*(POOL_DEPTH*pool*lateral-RIFFLE_RISE*(1.0-pool))

func _build_channel(model) -> void:
	channel_centre.resize(100)
	channel_curve.resize(100)
	var raw:=PackedFloat32Array()
	raw.resize(100)
	for z in range(100):
		var total:=0.0
		var count:=0
		for x in range(40):
			if model.water_tiles.has(Vector2i(x,z)): total+=x*2+1; count+=1
		raw[z]=total/count if count>0 else (raw[z-1] if z>0 else 50.0)
	# The tile centreline is stair-stepped; smooth it before taking curvature.
	for z in range(100):
		var sum:=0.0
		var weight:=0.0
		for k in range(-6,7):
			var w:=exp(-k*k/18.0)
			sum+=raw[clampi(z+k,0,99)]*w
			weight+=w
		channel_centre[z]=sum/weight
	var strongest:=0.0001
	for z in range(100):
		channel_curve[z]=channel_centre[mini(z+2,99)]-2.0*channel_centre[z]+channel_centre[maxi(z-2,0)]
		strongest=maxf(strongest,absf(channel_curve[z]))
	for z in range(100): channel_curve[z]/=strongest
	var centre_image:=Image.create(100,1,false,Image.FORMAT_RF)
	for z in range(100): centre_image.set_pixel(z,0,Color(channel_centre[z],0,0))
	channel_texture=ImageTexture.create_from_image(centre_image)

func build(model) -> void:
	terrain_heights=model.terrain_heights.duplicate()
	_build_channel(model)
	mask = Image.create(101,101,false,Image.FORMAT_RF)
	for z in range(101):
		for x in range(101):
			var wet := 0.0
			for dz in [-1,0]:
				for dx in [-1,0]:
					if model.water_tiles.has(Vector2i(clampi(x+dx,0,99),clampi(z+dz,0,99))): wet += 0.25
			mask.set_pixel(x,z,Color(wet,0,0))
	# A compact binomial filter removes tile-step corners without changing the nav mask.
	var original: Image = mask.duplicate()
	for z in range(101):
		for x in range(101):
			var value := original.get_pixel(x,z).r * 0.6
			for offset in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
				value += original.get_pixel(clampi(x+offset.x,0,100),clampi(z+offset.y,0,100)).r*0.1
			mask.set_pixel(x,z,Color(value,0,0))
	for endpoint in range(2):
		var weighted := 0.0
		var total := 0.0
		for x in range(101):
			var wet := mask.get_pixel(x,endpoint*100).r
			weighted += x*2.0*wet
			total += wet
		river_mouths[endpoint] = weighted/maxf(total,0.001)
	var ground := MeshInstance3D.new()
	ground.name = "Ground"
	# Keep the dense ground out of shadow passes; a coarse hill-only caster below
	# preserves the new relief's shadows without resubmitting 320,000 triangles.
	ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Half-metre channel sampling, coarser outer hills in a separate ring mesh.
	for z in range(401):
		for x in range(401):
			var px := x*0.5
			var pz := z*0.5
			surface.set_color(Color(wetness(px,pz),0,0))
			surface.add_vertex(Vector3(px,surface_height(px,pz),pz))
	for z in range(400):
		for x in range(400):
			var i := z*401+x
			for index in [i,i+1,i+402,i,i+402,i+401]: surface.add_index(index)
	surface.generate_normals()
	ground.mesh = surface.commit()
	var ground_material := ShaderMaterial.new()
	ground_material.shader = preload("res://shaders/ground.gdshader")
	for id in ["grass_color","grass_surface","meadow_color","soil_color","soil_surface","rock_color","rock_surface","ground_mosaic","dirt_color","dirt_surface","riverbed_color","riverbed_surface"]:
		ground_material.set_shader_parameter(id,_baked_texture(id))
	ground.material_override = ground_material
	add_child(ground)
	_build_hill_shadows()
	var hills := SurfaceTool.new()
	hills.begin(Mesh.PRIMITIVE_TRIANGLES)
	for z in range(-160,360,2):
		for x in range(-160,360,2):
			if x>=0 and x<200 and z>=0 and z<200: continue
			for offset in [Vector2(0,0),Vector2(2,0),Vector2(2,2),Vector2(0,0),Vector2(2,2),Vector2(0,2)]:
				var px: float = x+offset.x
				var pz: float = z+offset.y
				hills.set_color(Color(wetness(px,pz),0,0))
				hills.add_vertex(Vector3(px,surface_height(px,pz),pz))
	# Share ring vertices before generating normals: no flat-shaded grid facets.
	hills.index()
	hills.generate_normals()
	var backdrop := MeshInstance3D.new()
	backdrop.name = "SurroundingHills"
	backdrop.mesh = hills.commit()
	backdrop.material_override = ground_material
	add_child(backdrop)
	var water_mesh := PlaneMesh.new()
	water_mesh.size = Vector2(200,520)
	var water := MeshInstance3D.new()
	water.name = "Water"
	water.mesh = water_mesh
	water.position = Vector3(100,-0.12,100)
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	water_material = ShaderMaterial.new()
	water_material.shader = preload("res://shaders/river.gdshader")
	water_material.set_shader_parameter("shore_mask",ImageTexture.create_from_image(mask))
	water_material.set_shader_parameter("riverbed_color",material_textures.soil_color)
	water_material.set_shader_parameter("channel_centre",channel_texture)
	water.material_override = water_material
	add_child(water)
	_details(model)

func _build_hill_shadows() -> void:
	var cells: Dictionary={}
	for tile in terrain_heights:
		if tile.x<0: continue # Annex relief already belongs to the coarse ring mesh.
		for offset in [Vector2i.ZERO,Vector2i.LEFT,Vector2i.UP,Vector2i(-1,-1)]: cells[tile+offset]=true
	if cells.is_empty(): return
	var surface:=SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for tile in cells:
		for offset in [Vector2i.ZERO,Vector2i.RIGHT,Vector2i.ONE,Vector2i.ZERO,Vector2i.ONE,Vector2i.DOWN]:
			var point:=Vector2(tile+offset)*2.0+Vector2.ONE
			surface.add_vertex(Vector3(point.x,surface_height(point.x,point.y)-0.015,point.y))
	surface.generate_normals()
	var caster:=MeshInstance3D.new()
	caster.name="PlayableHillShadows"
	caster.mesh=surface.commit()
	caster.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	add_child(caster)

func _details(model) -> void:
	preload("res://scripts/meadow_details.gd").scatter(self)
	var rng := RandomNumberGenerator.new()
	rng.seed = 71932
	var positions: Array[Transform3D] = []
	var stone := SphereMesh.new()
	stone.radius = 1.0
	stone.height = 2.0
	stone.radial_segments = 7
	stone.rings = 3
	# Mixed river stones: basalt, slate, brown, ochre and sandstone, darker when wet.
	var stone_mat := ShaderMaterial.new()
	stone_mat.shader = preload("res://shaders/bank_stone.gdshader")
	stone_mat.set_shader_parameter("rock_color",material_textures.rock_color)
	positions.clear()
	for i in range(16000):
		var x := rng.randf_range(1,199)
		var z := rng.randf_range(1,199)
		var wet := wetness(x,z)
		if wet<0.08 or wet>0.68 or _building_at(model,Vector2i(x/2,z/2)): continue
		if x<75 and (wet<0.32 or i%4!=0): continue
		# Many small stones, a few cobbles: same draw as before, skewed toward small.
		var size := 0.04+0.30*pow((rng.randf_range(0.06,0.25)-0.06)/0.19,2.4)
		positions.append(Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3(size,size*0.48,size*0.8)),Vector3(x,surface_height(x,z)+size*0.22,z)))
	# Waterline clusters from their own random stream, so the outcrop layout below
	# (which continues the shared stream) is unchanged.
	var shore_rng := RandomNumberGenerator.new()
	shore_rng.seed = 44117
	for cluster in range(760):
		var cz := shore_rng.randf_range(1,199)
		var side := -1.0 if shore_rng.randf()<0.5 else 1.0
		var cx := channel_centre[clampi(int(cz*0.5),0,99)]+side*shore_rng.randf_range(2.6,5.2)
		for k in range(shore_rng.randi_range(2,7)):
			var px := cx+shore_rng.randf_range(-0.9,0.9)
			var pz := cz+shore_rng.randf_range(-1.4,1.4)
			var size := 0.035+0.22*pow(shore_rng.randf(),2.3)
			var yaw := shore_rng.randf()*TAU
			var flat := shore_rng.randf_range(0.38,0.6)
			var long := shore_rng.randf_range(0.7,1.2)
			var wet := wetness(px,pz)
			if wet<0.38 or wet>0.80 or _building_at(model,Vector2i(floori(px/2),floori(pz/2))): continue
			# Half-buried: stones sit in the bed rather than on it.
			positions.append(Transform3D(Basis(Vector3.UP,yaw).scaled(Vector3(size,size*flat,size*long)),Vector3(px,surface_height(px,pz)+size*flat*0.05,pz)))
	add_detail_batch("BankPebbles",preload("res://scripts/meadow_details.gd").rock_mesh(),null,stone_mat,positions,100)
	# Larger fractured outcrops break the smooth hillside silhouette and cast shadows.
	positions.clear()
	for i in range(1100):
		var x:=rng.randf_range(-90,290)
		var z:=rng.randf_range(-90,290)
		if Definitions.on_map(Vector2i(floori(x/2.0),floori(z/2.0))): continue
		var height:=surface_height(x,z)
		if height<7 or wetness(x,z)>0.1: continue
		if ridge_noise.get_noise_2d(x,z)<0.1: continue
		var radius:=rng.randf_range(0.5,1.8)
		var basis:=Basis.from_euler(Vector3(rng.randf()*0.4,rng.randf()*TAU,rng.randf()*0.3))
		positions.append(Transform3D(basis.scaled(Vector3(radius,radius*0.65,radius*1.3)),Vector3(x,height-radius*0.25,z)))
	var rock_arrays:=stone.surface_get_arrays(0)
	var dry_colors:=PackedColorArray()
	dry_colors.resize(rock_arrays[Mesh.ARRAY_VERTEX].size())
	dry_colors.fill(Color(0,0,0,1)) # Red is shoreline wetness, not a colour tint.
	rock_arrays[Mesh.ARRAY_COLOR]=dry_colors
	var outcrop_mesh:=ArrayMesh.new()
	outcrop_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,rock_arrays)
	add_detail_batch("HillOutcrops",outcrop_mesh,null,get_node("Ground").material_override,positions,600)
	river_details=preload("res://scripts/river_details.gd").new()
	river_details.build(self,model)
	update_clearings(model)

func update_clearings(model) -> void:
	# Includes the western annex, excavation, entrances and work areas. GPU mask
	# updates only on structural changes, never in simulation/movement hot loops.
	var clearings:=Image.create(175,125,false,Image.FORMAT_R8)
	var regions:Array[Rect2i]=[Rect2i(68,49,7,7),Rect2i(model.Frontier.RUIN-Vector2i(3,3),Vector2i(7,7))]
	for building in model.buildings:
		regions.append(Rect2i(building.tile,building.footprint()).grow(1))
		for tile in building.entry_tiles()+building.work_tiles(): regions.append(Rect2i(tile-Vector2i.ONE,Vector2i(3,3)))
	_paint_clearings(clearings,regions)
	# Grass grows beneath deposits/supplies; rocks still leave them readable.
	grass_clearing_image=clearings.duplicate()
	if grass_clearing_texture==null: grass_clearing_texture=ImageTexture.create_from_image(grass_clearing_image)
	else: grass_clearing_texture.update(grass_clearing_image)
	regions.assign([Rect2i(model.depot-Vector2i(2,2),Vector2i(5,5))])
	for resource in model.resources:
		if resource.good!="wood": regions.append(Rect2i(DataSchema.vector2i_value(resource.cell)-Vector2i.ONE,Vector2i(3,3)))
	_paint_clearings(clearings,regions)
	clearing_image=clearings
	if clearing_texture==null: clearing_texture=ImageTexture.create_from_image(clearings)
	else: clearing_texture.update(clearings)
	get_node("MeadowTufts").material_override.set_shader_parameter("building_clearings",grass_clearing_texture)
	get_node("FieldRocks").material_override.set_shader_parameter("building_clearings",clearing_texture)
	if river_details!=null:
		for label in ["RiverBoulders","ShoreDriftwood"]:
			get_node(label).material_override.set_shader_parameter("building_clearings",clearing_texture)
		river_details.update_clearings(clearings)

func _paint_clearings(clearings:Image,regions:Array[Rect2i]) -> void:
	for region in regions:
		for z in range(maxi(-25,region.position.y),mini(100,region.end.y)):
			for x in range(maxi(-50,region.position.x),mini(125,region.end.x)):
				clearings.set_pixel(x+50,z+25,Color.WHITE)

func add_detail_batch(label:String,mesh:Mesh,medium:Mesh,mat:Material,positions:Array[Transform3D],limit:float,far:Mesh=null) -> void:
	var node:=DetailBatch.new()
	node.name = label
	# Sparse stones benefit more from fewer submissions than from grass-sized cells.
	node.cell_size=12.0 if label=="MeadowTufts" else 24.0
	add_child(node)
	node.build(mesh,medium,mat,positions,limit,far)
	detail_batches.append(node)

func _building_at(model, tile: Vector2i) -> bool:
	for building in model.buildings:
		if Rect2i(building.tile,building.footprint()).has_point(tile): return true
	return false
