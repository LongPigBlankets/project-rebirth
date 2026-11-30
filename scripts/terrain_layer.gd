extends Node3D
## Terrain mesh follows the same half-step elevation field as the simulation.
const Elevation=preload("res://scripts/terrain_elevation.gd")
var terrain_heights: Dictionary={}
var mask: Image
var water_material: ShaderMaterial
var river_mouths := Vector2.ZERO
var ridge_noise:=FastNoiseLite.new()
var hill_noise:=FastNoiseLite.new()
var material_textures: Dictionary={}
var clearing_texture: ImageTexture
var clearing_image:Image
var shaft_mask: ImageTexture
var grass_clearing_texture:ImageTexture
var grass_clearing_image:Image
const DetailBatch=preload("res://scripts/detail_batch.gd")
var detail_batches:Array[Node3D]=[]
var last_detail_camera:=Transform3D()
var last_detail_projection:=Projection()
var last_detail_viewport:=Vector2.ZERO
var detail_camera_initialized:=false
var last_cull_usec:int=0
var dynamic_water_view
var water_seen_revision := -1
var water_mesh_timer := 0.0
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
	"rock_surface":preload("res://assets/terrain/rock_surface.png")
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

func _baked_texture(id: String) -> ImageTexture:
	var texture: Texture2D=BAKED[id]
	var image:=texture.get_image()
	if image.is_compressed(): image.decompress()
	# Ten levels down to 1px, sampled anisotropically by both terrain shaders.
	if not image.has_mipmaps(): image.generate_mipmaps()
	var baked:=ImageTexture.create_from_image(image)
	material_textures[id]=baked
	return baked

func _surface_maps() -> Texture2DArray:
	# Layer order matches ground.gdshader. One binding instead of four leaves
	# room for the renderer's shadow and environment textures in Compatibility.
	var images:Array[Image]=[]
	for id in ["grass_surface","soil_surface","rock_surface","dirt_surface"]:
		var image:Image=BAKED[id].get_image()
		if image.is_compressed(): image.decompress()
		image.convert(Image.FORMAT_RGBA8)
		if not image.has_mipmaps(): image.generate_mipmaps()
		images.append(image)
	var texture:=Texture2DArray.new()
	var result:=texture.create_from_images(images)
	assert(result==OK,"Terrain surface texture array could not be created")
	return texture

func wetness(x: float, z: float) -> float:
	# Continue the endpoint cross-section through the non-playable landscape apron.
	var beyond := z-clampf(z,0.0,200.0)
	x += sin(beyond*0.06)*3.0
	var p := Vector2(clampf(x * 0.5,0,99.999),clampf(z * 0.5,0,99.999))
	var ix := floori(p.x)
	var iz := floori(p.y)
	return lerpf(lerpf(mask.get_pixel(ix,iz).r,mask.get_pixel(ix+1,iz).r,p.x-ix),lerpf(mask.get_pixel(ix,iz+1).r,mask.get_pixel(ix+1,iz+1).r,p.x-ix),p.y-iz)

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
	var drop:=lerpf(smoothstep(0.40,0.95,wet),smoothstep(0.43,0.76,wet),river)
	return hills+Elevation.height_at(terrain_heights,Vector3(x,0,z))-drop*0.95-0.035

func build(model) -> void:
	terrain_heights=model.terrain_heights.duplicate()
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
	for id in ["grass_color","meadow_color","soil_color","rock_color","ground_mosaic","dirt_color"]:
		ground_material.set_shader_parameter(id,_baked_texture(id))
	ground_material.set_shader_parameter("surface_maps",_surface_maps())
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
	water.material_override = water_material
	add_child(water)
	_details(model)
	if river_details==null: water_material.set_shader_parameter("interaction_strength",0.0)
	sync_water(model,true)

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
	var stone_mat := StandardMaterial3D.new()
	stone_mat.albedo_color = Color("65685a")
	stone_mat.roughness = 0.96
	positions.clear()
	for i in range(16000):
		var x := rng.randf_range(1,199)
		var z := rng.randf_range(1,199)
		var wet := wetness(x,z)
		if wet<0.08 or wet>0.68 or _building_at(model,Vector2i(x/2,z/2)): continue
		if x<75 and (wet<0.32 or i%4!=0): continue
		var size := rng.randf_range(0.06,0.25)
		positions.append(Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3(size,size*0.48,size*0.8)),Vector3(x,surface_height(x,z)+size*0.22,z)))
	add_detail_batch("BankPebbles",stone,null,stone_mat,positions,100)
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
	if model.water_frame.is_empty():
		river_details=preload("res://scripts/river_details.gd").new()
		river_details.build(self,model)
	update_clearings(model)

func update_clearings(model) -> void:
	# Includes the western annex, excavation, entrances and work areas. GPU mask
	# updates only on structural changes, never in simulation/movement hot loops.
	_update_shaft_openings(model.buildings)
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

# Each map cell stores its clipped shaft rectangle in local [0,1] coordinates.
# This opens the terrain precisely at the lining, including on rotated placements.
func _update_shaft_openings(buildings: Array) -> void:
	var shafts := buildings.filter(func(b): return ((b.kind=="quarry_development_g1" and b.stats.has("excavation_minutes")) or b.kind in ["shaft_development_g1","shaft_depth_works_g1","rehabilitation_yard_g1","concentrate_beneficiation_g1","mine_waste_handling_g1"]) and not b.under_construction)
	var mat: ShaderMaterial = get_node("Ground").material_override
	mat.set_shader_parameter("has_shafts",not shafts.is_empty())
	if shafts.is_empty(): return
	var img := Image.create(175,125,false,Image.FORMAT_RGBA8)
	img.fill(Color(1,1,0,0))
	for shaft in shafts:
		var r := Basis(Vector3.UP,-shaft.quarter_turns*PI/2)
		var near := Vector3(-1.04,0,-1.18)
		var far := Vector3(1.86,0,1.16)
		if shaft.kind=="quarry_development_g1":
			near=preload("res://scripts/quarry_excavation.gd").NEAR
			far=preload("res://scripts/quarry_excavation.gd").FAR
		if shaft.kind=="shaft_depth_works_g1":
			near=Vector3(1.415,0,.55)
			far=Vector3(2.865,0,1.69)
		if shaft.kind=="rehabilitation_yard_g1":
			near=Vector3(1.55,0,-.85)
			far=Vector3(5.30,0,3.40)
		if shaft.kind in ["concentrate_beneficiation_g1","mine_waste_handling_g1"]:
			# Both assets provide their own excavated ground throughout their footprint.
			var size := DataSchema.vector2i_value(Definitions.BUILDING_TYPES[shaft.kind].footprint)
			near=Vector3(-size.x,0,-size.y)
			far=Vector3(size.x,0,size.y)
		var a: Vector3 = shaft.world_position()+r*near
		var b: Vector3 = shaft.world_position()+r*far
		var low := Vector2(a.x,a.z).min(Vector2(b.x,b.z))/2
		var high := Vector2(a.x,a.z).max(Vector2(b.x,b.z))/2
		for x in range(floori(low.x),ceili(high.x)):
			for z in range(floori(low.y),ceili(high.y)):
				if x < -50 or x >= 125 or z < -25 or z >= 100: continue
				var cell := Vector2(x,z)
				var lo := (low-cell).clamp(Vector2.ZERO,Vector2.ONE)
				var hi := (high-cell).clamp(Vector2.ZERO,Vector2.ONE)
				img.set_pixel(x+50,z+25,Color(lo.x,lo.y,hi.x,hi.y))
	if shaft_mask==null: shaft_mask=ImageTexture.create_from_image(img)
	else: shaft_mask.update(img)
	mat.set_shader_parameter("shaft_openings",shaft_mask)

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

func sync_water(model,force: bool=false) -> void:
	if model.water_frame.is_empty(): return
	var record: Dictionary=model.water_frame
	if water_seen_revision==int(record.revision): return
	if not force and Time.get_ticks_msec()/1000.0-water_mesh_timer<0.15: return
	water_mesh_timer=Time.get_ticks_msec()/1000.0
	var game=preload("res://scripts/water/game_water.gd")
	if dynamic_water_view==null:
		dynamic_water_view=preload("res://scripts/water/water_lab_view.gd").new()
		dynamic_water_view.position=Vector3(game.ORIGIN.x*2,0,game.ORIGIN.y*2)
		add_child(dynamic_water_view)
		for node in [get_node("Ground"),get_node("SurroundingHills"),get_node("Water")]:
			node.material_override.set_shader_parameter("dynamic_water_rect",Vector4(32,0,72,200))
		# Static decorative contacts would float over changed water elevations.
		for label in ["RiverBoulders","ShoreDriftwood"]:
			var debris=get_node_or_null(label)
			if debris!=null: debris.hide()
	var protected:Dictionary={}
	for building in model.buildings:
		for z in range(building.tile.y-1,building.tile.y+building.footprint().y+1):
			for x in range(building.tile.x-1,building.tile.x+building.footprint().x+1):
				var local:Vector2i=Vector2i(x,z)-game.ORIGIN
				if Rect2i(Vector2i.ZERO,game.SIZE).has_point(local): protected[local.y*game.SIZE.x+local.x]=true
	if protected!=dynamic_water_view.protected_cells:
		dynamic_water_view.protected_cells=protected; dynamic_water_view.last_revision=-1
	dynamic_water_view.refresh(game.display_model(record),false)
	water_seen_revision=int(record.revision)
