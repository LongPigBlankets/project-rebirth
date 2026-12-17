extends Node3D
## Terrain mesh follows the same half-step elevation field as the simulation.
const Elevation=preload("res://scripts/terrain_elevation.gd")
const WaterField=preload("res://scripts/water_field.gd")
const RiverCourse=preload("res://scripts/river_course.gd")
const NorthSwamp=preload("res://scripts/north_swamp.gd")
var terrain_heights: Dictionary={}
var garage_pad := Vector3.INF
## Filtered water mask at 2 m tile corners over the water field's extent: corner (i,j)
## sits at MASK_ORIGIN + 2*(i,j) and averages the four tiles that meet there.
var mask: Image
## The same values as a flat array, row-major, for fast sampling while building.
var mask_values:=PackedFloat32Array()
const MASK_ORIGIN:=Vector2(-300.0,-300.0)
const MASK_SIZE:=331
var water_material: ShaderMaterial
## Water state for rendering (scripts/water_field.gd), built from the map below.
var water_field
## Water tiles to draw: gameplay water plus the river's continuation beyond the map.
var visual_water: Dictionary={}
var ridge_noise:=FastNoiseLite.new()
var hill_noise:=FastNoiseLite.new()
var bank_noise:=FastNoiseLite.new()
## Depth and bank variation along both rivers: pools, scours, bars, ledges, shelves.
var bed_noise:=FastNoiseLite.new()
## Boulders in the western river's rapids: world x, z, radius and top height.
var west_boulders:Array[Vector4]=[]
## The quarter-metre surface over the detailed rapid (rapid_detail.gd), or null.
var rapid_detail
## West of this x (metres) the landscape belongs to the western river and its upland.
const WEST_SIDE:=-2.0
## Smoothed floodplain-river centreline (world x), signed bend curvature and half width
## (metres) per 2 m row, for tile rows CHANNEL_FIRST_ROW..99.
var channel_centre:=PackedFloat32Array()
var channel_half:=PackedFloat32Array()
## Both river centrelines as a 260×1 texture over the landscape (z −160…360 m, one
## texel per 2 m row): red the floodplain river, green the western river. For shaders.
var channel_texture:ImageTexture
var channel_curve:=PackedFloat32Array()
const CHANNEL_FIRST_ROW:=-25
const CHANNEL_ROWS:=125
## Water shaders read current speed in flow-map units; one unit is this many m/s.
const STAND_IN_METRES_PER_UNIT:=0.8
## Design discharges (m³/s). Every cross-section of a river carries its discharge
## (continuity, Q = width × mean depth × mean speed): the stand-in current is derived
## from it, and the bed is deepened where a section is too small to pass it at a
## plausible speed. tests/river_hydraulics_test.gd checks the result.
const WEST_DISCHARGE:=8.0
const MAIN_DISCHARGE:=2.5
## Fastest mean speed (m/s) a section may need: the western river's pools and runs,
## its rapids, and the floodplain river.
const WEST_POOL_SPEED:=1.8
const WEST_RAPID_SPEED:=3.5
const MAIN_SPEED:=1.3
## Capacity rows, one per metre of z over each river's playable reach: the wet extent
## (x from, x to) and the extra depth at its middle, a half-sine across it.
const CAPACITY_STEP:=1.0
var capacity:={"west":PackedVector3Array(),"main":PackedVector3Array()}
var capacity_ready:=false
var west_piers:Array[Vector3]=[]
## Centreline bend (second difference over ±2 rows, metres) that counts as a full bend:
## the strongest bend of the original map, so its bars and pools keep their approved size.
const FULL_BEND:=0.9176
const POOL_DEPTH:=1.3
const RIFFLE_RISE:=0.3
var material_textures: Dictionary={}
var clearing_texture: ImageTexture
var clearing_image:Image
var grass_clearing_texture:ImageTexture
var pit_layer:Image
var grass_clearing_image:Image
var pile_patches:Dictionary={}
const DetailBatch=preload("res://scripts/detail_batch.gd")
var detail_batches:Array[Node3D]=[]
var last_detail_camera:=Transform3D()
var last_detail_projection:=Projection()
var last_detail_viewport:=Vector2.ZERO
var detail_camera_initialized:=false
var last_cull_usec:int=0
var river_details
## Reed and lily transforms by kind (river_plants.gd), kept for inspection and tests.
var river_plants:Dictionary={}

func _process(_delta:float) -> void:
	var camera:=get_viewport().get_camera_3d()
	if camera!=null: update_detail_culling(camera)

func update_detail_culling(camera:Camera3D,force:bool=false) -> void:
	var projection:=camera.get_camera_projection()
	var viewport_size:=camera.get_viewport().get_visible_rect().size
	# A still camera skips the update, unless cells near it are still being built (the
	# grass past the map's edge is built a few cells a frame).
	if not force and detail_camera_initialized and last_detail_camera==camera.global_transform and last_detail_projection==projection and last_detail_viewport==viewport_size and not _details_building(): return
	var started:=Time.get_ticks_usec()
	last_detail_camera=camera.global_transform
	last_detail_projection=projection
	last_detail_viewport=viewport_size
	detail_camera_initialized=true
	for batch in detail_batches: batch.update_visibility(camera)
	last_cull_usec=Time.get_ticks_usec()-started

func _details_building() -> bool:
	for batch in detail_batches:
		if batch.get("building")==true: return true
	return false
const BAKED={
	"ground_mosaic":preload("res://assets/terrain/ground_mosaic.png"),
	"dirt_color":preload("res://assets/terrain/dirt_color.png"),
	"dirt_surface":preload("res://assets/terrain/dirt_surface.png"),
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
	bed_noise.seed=7717
	bed_noise.frequency=0.05
	bed_noise.fractal_octaves=2
	bed_noise.fractal_gain=0.5

func _baked_texture(id: String) -> ImageTexture:
	var texture: Texture2D=BAKED[id]
	var image:=texture.get_image()
	if image.is_compressed(): image.decompress()
	# Ten levels down to 1px, sampled anisotropically by both terrain shaders.
	if not image.has_mipmaps(): image.generate_mipmaps()
	var baked:=ImageTexture.create_from_image(image)
	material_textures[id]=baked
	return baked

## The meadow's ground (tools/bake_meadow_ground.gd): each family's colour and surface bakes as
## layers of two arrays, and where each family grows, from the tufts' own variant rules.
const MEADOW_FAMILIES:=["meadow","dry","sward","flowers","rank"]
const MEADOW_FAMILY_RECT:=Rect2(-400.0,-160.0,800.0,780.0)
func _bind_meadow(material:ShaderMaterial) -> void:
	for kind in ["color","surface"]:
		var layers:Array[Image]=[]
		for family in MEADOW_FAMILIES:
			var image:Image=load("res://assets/terrain/meadow_%s_%s.png"%[family,kind]).get_image()
			if image.is_compressed(): image.decompress()
			if not image.has_mipmaps(): image.generate_mipmaps()
			layers.append(image)
		var array:=Texture2DArray.new()
		array.create_from_images(layers)
		material_textures["meadow_"+kind+"s"]=array
		material.set_shader_parameter("meadow_"+kind+"s",array)
	var bloom_image:=Image.new()
	# Share a sampler with the footprint mask on Compatibility.
	var field:=preload("res://scripts/grass_field.gd").family_image(self,MEADOW_FAMILY_RECT,2.0,bloom_image)
	pit_layer=Image.create(field.get_width(),field.get_height(),false,Image.FORMAT_RGBA8)
	var families:=Texture2DArray.new()
	families.create_from_images([field,pit_layer])
	material_textures["meadow_families"]=families
	material.set_shader_parameter("meadow_families",families)
	# Wild flowers past the tufts (Forward+ only: Compatibility has no sampler to spare).
	var bloom:=ImageTexture.create_from_image(bloom_image)
	material_textures["meadow_bloom"]=bloom
	material.set_shader_parameter("meadow_bloom",bloom)
	material.set_shader_parameter("families_rect",Vector4(MEADOW_FAMILY_RECT.position.x,MEADOW_FAMILY_RECT.position.y,MEADOW_FAMILY_RECT.size.x,MEADOW_FAMILY_RECT.size.y))

## Bilinear water fraction from the mask, before the bank shaping below.
func _raw_wetness(x: float, z: float) -> float:
	var px := clampf((x-MASK_ORIGIN.x)*0.5,0.0,MASK_SIZE-1.001)
	var pz := clampf((z-MASK_ORIGIN.y)*0.5,0.0,MASK_SIZE-1.001)
	var ix := floori(px)
	var iz := floori(pz)
	var i := iz*MASK_SIZE+ix
	return lerpf(lerpf(mask_values[i],mask_values[i+1],px-ix),lerpf(mask_values[i+MASK_SIZE],mask_values[i+MASK_SIZE+1],px-ix),pz-iz)

func wetness(x: float, z: float) -> float:
	# The same lookup as _raw_wetness, inlined: this runs for every terrain vertex.
	var px := clampf((x-MASK_ORIGIN.x)*0.5,0.0,MASK_SIZE-1.001)
	var pz := clampf((z-MASK_ORIGIN.y)*0.5,0.0,MASK_SIZE-1.001)
	var ix := floori(px)
	var iz := floori(pz)
	var i := iz*MASK_SIZE+ix
	var wet := lerpf(lerpf(mask_values[i],mask_values[i+1],px-ix),lerpf(mask_values[i+MASK_SIZE],mask_values[i+MASK_SIZE+1],px-ix),pz-iz)
	# Uneven river banks: gravel bars push the waterline in, small bays let it out.
	# Only the waterline and bank slope move; dry navigation tiles (wet <= 0.30), the
	# channel core and the pond keep their exact profile.
	if wet <= 0.30 or x >= 100.0: return wet
	var river := 1.0-smoothstep(75.0,100.0,x)
	var band := smoothstep(0.30,0.52,wet)*(1.0-smoothstep(0.80,0.99,wet))*river
	var n := bank_noise.get_noise_2d(x,z)
	var shift := n*0.22 if n < 0.0 else n*0.08
	# Point bars: gravel builds out from the inside of each bend of the floodplain river.
	var bend := _channel_at(z)
	if absf(x-bend.x) < 16.0:
		var inner := smoothstep(0.15,0.85,(x-bend.x)/bend.w*signf(bend.y))
		shift -= inner*smoothstep(0.25,0.9,absf(bend.y))*0.30*bend.z
	return wet + band*shift

## Floodplain river at z: smoothed centre (world x), normalised curvature, a weight that
## fades the in-map channel shaping out beyond the map's north and south edges, and the
## smoothed half width (metres).
func _channel_at(z: float) -> Vector4:
	if channel_centre.is_empty(): return Vector4(50.0,0.0,0.0,4.0)
	var row := clampf(z*0.5-0.5-CHANNEL_FIRST_ROW,0.0,CHANNEL_ROWS-1)
	var i := floori(row)
	var f := row-i
	var j := mini(i+1,CHANNEL_ROWS-1)
	var inside := 1.0-smoothstep(0.0,20.0,maxf(-150.0-z,z-200.0))
	return Vector4(lerpf(channel_centre[i],channel_centre[j],f),lerpf(channel_curve[i],channel_curve[j],f),inside,lerpf(channel_half[i],channel_half[j],f))

func surface_height(x: float, z: float) -> float:
	var outside := maxf(maxf(-x,x-250.0),maxf(-150.0-z,z-200.0))
	# The expanded western annex joins the southwest half without moving the old camp.
	var annex_outside:=maxf(maxf(-260.0-x,x),maxf(100.0-z,z-520.0))
	outside=minf(outside,annex_outside)
	var wet := wetness(x,z)
	var hills := 0.0
	var west := x < WEST_SIDE and x >= -100.0 and z<=200.
	if outside > 0:
		var valley := 1.0
		# Both rivers run on through the hills beyond the map in their own valleys.
		if west:
			var half := RiverCourse.west_half_width(z)
			valley = smoothstep(half+3.0,half+18.0,absf(x-RiverCourse.west_centre(z)))
		elif z < -50.0 or z > 200.0:
			valley = smoothstep(7.0,22.0,absf(x-RiverCourse.main_centre(z)))
		var warp:=hill_noise.get_noise_2d(x,z)*11.0
		var ridge:=ridge_noise.get_noise_2d(x+warp,z-warp)*0.5+0.5
		var broad:=hill_noise.get_noise_2d(x+130,z-75)*0.5+0.5
		# The hills' foot wanders up to 14 m out from the map's edge and they climb gently
		# at first, so no straight crease marks the border (the western upland keeps its
		# own shape).
		var foot:=0.0 if west else (hill_noise.get_noise_2d(x*1.4+57.0,z*1.4-31.0)*0.5+0.5)*14.0
		hills = (1.0-smoothstep(0.01,0.35,wet))*smoothstep(foot,foot+(45.0 if west else 50.0),outside)*(3.0+ridge*10.0+broad*8.0)*valley
	# Hold the dry lip at walking height, then cut more sharply into the river.
	# Keep the pond's gradual shore and all navigation/water tiles unchanged.
	var river:=1.0-smoothstep(75.0,100.0,x)
	var tiles:=Elevation.height_at(terrain_heights,Vector3(x,0,z))
	var ground:=hills+tiles-0.035
	if west:
		# Seat the garage slab on the uphill corner. Blend back to the original
		# surface by the first walkable tile centre outside the 6 m footprint.
		var offset := maxf(absf(x - garage_pad.x), absf(z - garage_pad.z))
		if offset < 4.0:
			ground = lerpf(garage_pad.y - 0.035, ground, smoothstep(3.0, 4.0, offset))
		# Past the annex the western upland carries on under the hills.
		if outside > 0.0: ground=hills+lerpf(tiles,RiverCourse.west_upland(x,z),smoothstep(0.0,6.0,outside))-0.035
		return _west_channel(x,z,wet,ground)
	if wet<=0.18: return ground
	# Banks standing above the floodplain (the northern cut bank) fall to the water in a
	# steep earth face that reaches the bank top before a dry tile's centre.
	if tiles>0.05 and river>0.0:
		var back:=maxf((0.46-wet)*4.0,_water_distance(x,z))
		ground=minf(ground,hills-0.035+3.4*pow(minf(back,1.2),1.25))
	# Outer bends cut steeper banks; only the river's underwater slope is affected.
	var cut:=cut_bank(x,z) if river>0.0 and wet>0.43 else 0.0
	var drop:=lerpf(smoothstep(0.40,0.95,wet),smoothstep(0.43,0.76-0.14*cut,wet),river)
	# Small erosion dips along the bank lip (at most 6 cm, so dry tiles stay within
	# the navigation tolerance).
	var lip:=smoothstep(0.18,0.30,wet)*(1.0-smoothstep(0.36,0.46,wet))*river
	var dips:=maxf(0.0,bank_noise.get_noise_2d(x*2.3+11.0,z*2.3-5.0))*0.06*lip if lip>0.0 else 0.0
	# The pond's middle is uneven: soft holes and shallows away from its gradual shore.
	var hollow:=0.0
	if river<1.0 and wet>0.85: hollow=smoothstep(0.85,0.99,wet)*(1.0-river)*(bed_noise.get_noise_2d(x*1.6+900.0,z*1.6)*0.9+0.15)
	return ground-drop*0.95-dips-river*(channel_depth_offset(x,z,wet)+_capacity_extra("main",x,z))-hollow

## The western river's gorge: rock walls from the upland down to the waterline, gentle
## gravel on the low east beaches, pools of varying depth and shallow, rocky rapids.
## The banks change along the gorge: sheer rock in places, elsewhere a shorter cliff
## stepped by ledges over an apron of fallen rock that reaches into the water.
func _west_channel(x: float, z: float, wet: float, ground: float) -> float:
	if wet<=0.18: return ground
	var level:=RiverCourse.west_level(z)
	var lip:=level+0.12
	var centre:=RiverCourse.west_centre(z)
	var side:=1.0 if x>centre else -1.0
	var beach:=RiverCourse.west_beach(z) if side>0.0 else 0.0
	# Distance back from the smoothed waterline, never less than from the water tiles.
	# The wall reaches the rim before a dry tile's centre, so walking heights hold.
	var distance:=_water_distance(x,z)
	var back:=maxf((0.46-wet)*4.0,distance)
	var sheer:=bed_noise.get_noise_1d(z*0.8+side*230.0)*0.5+0.5
	var rise:=4.8*pow(minf(back,1.2),lerpf(1.0,2.6,smoothstep(0.35,0.75,sheer)))
	var step:=lerpf(0.55,1.1,bed_noise.get_noise_1d(z*1.3+side*57.0)*0.5+0.5)
	var phase:=bed_noise.get_noise_1d(z*0.9+side*91.0)*step
	var r:=(rise+phase)/step
	rise=maxf(0.0,(floorf(r)+smoothstep(0.6,1.0,r-floorf(r)))*step-phase)
	var wall:=lip+lerpf(rise,maxf(maxf(0.0,0.46-wet)*3.0,distance*1.2),beach)
	var bed:=minf(ground,wall)
	if wet>0.43:
		# The bed: pools that differ in depth along the river, deepest along a wandering
		# thalweg and in the plunge pool below each rapid, shallowing toward the next.
		var across:=(x-centre)/RiverCourse.west_half_width(z)
		var thalweg:=0.45*bed_noise.get_noise_1d(z*0.7+500.0)
		var lateral:=clampf(1.0-pow((across-thalweg)/0.95,2.0),0.0,1.0)
		var rapid:=RiverCourse.west_rapid(z)
		var pool_depth:=1.3*(0.8+0.55*bed_noise.get_noise_1d(z*0.45+800.0))
		var depth:=lerpf(pool_depth*(0.55+0.45*lateral),0.55,rapid)
		depth+=RiverCourse.west_plunge(z)*1.1*lateral-RiverCourse.west_tailout(z)*0.35
		# Down a rapid a smooth tongue runs along the thalweg between shallow rock,
		# crossed by ribs of harder rock.
		depth+=rapid*(0.2*lateral-0.2*(1.0-lateral))
		depth-=rapid*smoothstep(0.45,0.8,bed_noise.get_noise_1d(z*3.1+side*13.0))*0.35
		depth+=bank_noise.get_noise_2d(x*1.9,z*1.9)*lerpf(0.12,0.3,rapid)
		# In the wet corner beside a cove the bed stops short of the dry landing's centre.
		bed-=smoothstep(0.43,0.80,wet)*depth*(1.0-smoothstep(0.5,1.0,distance))
		bed-=_capacity_extra("west",x,z)+_pier_scour(x,z)
	# The apron at the foot of the wall: fallen rock and gravel from just under the water
	# to 1.4 m above it, flat for up to a metre, then down into the channel. Its height
	# and reach change every few metres; none on the beaches or at the coves.
	var shelter:=maxf(maxf(beach*2.0,RiverCourse.west_cove_nearby(z) if side>0.0 else 0.0),RiverCourse.west_bridge_nearby(z))
	var height:=lerpf(-0.5,1.4,smoothstep(0.2,0.85,bed_noise.get_noise_1d(z*1.7+side*311.0)*0.5+0.5))
	height=lerpf(height,-0.6,clampf(shelter,0.0,1.0))
	var reach:=lerpf(0.0,0.26,bed_noise.get_noise_1d(z*1.1+side*177.0)*0.5+0.5)
	var apron:=level+height-maxf(0.0,wet-0.46-reach)*6.0+bank_noise.get_noise_2d(x*3.1,z*3.1)*0.15
	return maxf(bed,minf(apron,ground))

## Capacity: each row's wet section is measured on the bed as shaped above, and the
## middle of the section is deepened until it can carry the river's discharge at no
## more than the river's plausible speed there.
func _build_capacity() -> void:
	capacity_ready=false
	for river in ["west","main"]:
		var rows:=PackedVector3Array()
		var z:=_capacity_start(river)+0.5*CAPACITY_STEP
		while z<_capacity_end(river):
			rows.append(_capacity_row(river,z))
			z+=CAPACITY_STEP
		capacity[river]=rows
	capacity_ready=true

func _capacity_start(river:String) -> float:
	return RiverCourse.WEST_FIRST_Z if river=="west" else -50.0

func _capacity_end(river:String) -> float:
	return RiverCourse.WEST_LAST_Z if river=="west" else 200.0

func _capacity_row(river:String,z:float) -> Vector3:
	var west:=river=="west"
	var level:=RiverCourse.west_level(z) if west else WaterField.FLAT_LEVEL
	var centre:float=RiverCourse.west_centre(z) if west else _channel_at(z).x
	var reach:=12.0 if west else 15.0
	var left:=INF
	var right:=-INF
	var area:=0.0
	var x:=centre-reach
	while x<=centre+reach:
		if wetness(x,z)>0.46:
			var depth:=level-surface_height(x,z)
			if depth>0.0:
				area+=depth*0.5
				left=minf(left,x)
				right=maxf(right,x)
		x+=0.5
	if right<=left: return Vector3.ZERO
	var speed:float=lerpf(WEST_POOL_SPEED,WEST_RAPID_SPEED,RiverCourse.west_rapid(z)) if west else MAIN_SPEED
	var needed:float=(WEST_DISCHARGE if west else MAIN_DISCHARGE)/speed
	# A half-sine across the section adds 2/π of its width times the extra depth.
	return Vector3(left,right,maxf(0.0,needed-area)/(0.6366*(right-left)))

## Extra depth (m) at (x, z) from the capacity pass: none at the banks.
func _capacity_extra(river:String,x:float,z:float) -> float:
	if not capacity_ready: return 0.0
	var rows:PackedVector3Array=capacity[river]
	if rows.is_empty(): return 0.0
	var start:=_capacity_start(river)
	var f:=(z-start)/CAPACITY_STEP-0.5
	if f<0.0 or f>rows.size()-1: return 0.0
	var i:=floori(f)
	var a:=rows[i]
	var b:=rows[mini(i+1,rows.size()-1)]
	var t:=f-i
	var left:=lerpf(a.x,b.x,t)
	var right:=lerpf(a.y,b.y,t)
	var extra:=lerpf(a.z,b.z,t)*smoothstep(0.0,3.0,z-start)*smoothstep(0.0,3.0,_capacity_end(river)-z)
	if extra<=0.0 or x<=left or x>=right: return 0.0
	return extra*sin(PI*(x-left)/(right-left))

## Scour holes the current digs round the concrete bridge's piers (m of extra depth).
func _pier_scour(x:float,z:float) -> float:
	var deepest:=0.0
	for pier in west_piers:
		var gap:=Vector2(maxf(absf(x-pier.x)-RiverCourse.WEST_PIER_WIDTH*0.5,0.0),maxf(absf(z-pier.y)-pier.z*0.5,0.0)).length()
		deepest=maxf(deepest,0.7*(1.0-smoothstep(0.0,2.5,gap)))
	return deepest

## Distance (metres) from (x, z) to the nearest water tile, up to 4 m; 0 inside one.
func _water_distance(x: float, z: float) -> float:
	var tile := Vector2i(floori(x*0.5),floori(z*0.5))
	var best := 4.0
	for dz in range(-2,3):
		for dx in range(-2,3):
			var t := tile+Vector2i(dx,dz)
			if not visual_water.has(t): continue
			var lo := Vector2(t)*2.0
			best=minf(best,Vector2(maxf(maxf(lo.x-x,x-lo.x-2.0),0.0),maxf(maxf(lo.y-z,z-lo.y-2.0),0.0)).length())
	return best

## 1 on the outer bank of a bend of the floodplain river (a steeper cut bank), 0 elsewhere.
func cut_bank(x: float, z: float) -> float:
	var bend := _channel_at(z)
	if bend.z <= 0.0 or absf(x-bend.x) >= 16.0: return 0.0
	return smoothstep(0.15,0.85,-(x-bend.x)/bend.w*signf(bend.y))*smoothstep(0.25,0.9,absf(bend.y))*bend.z

## Wetness up to which turf grows: along the river grass reaches the water in places
## and stops short elsewhere; the pond keeps its wider shore.
func grass_reach(x: float, z: float) -> float:
	var river := 1.0-smoothstep(75.0,100.0,x)
	var reach := 0.29+0.09*clampf(bank_noise.get_noise_2d(z*0.7+40.0,x*0.7-13.0)*1.6,-0.6,1.0)
	return lerpf(0.13,reach,river)

## Extra depth below the base channel profile (negative on riffles and bars). Pools
## form at bends with the thalweg toward the outer bank, and irregularly between them;
## the thalweg wanders on the straights, pools differ in depth, and scour holes, gravel
## bars and point bars break the bed up. Only the channel core (wet > 0.66) moves, so
## banks, the waterline and navigation stay put.
func channel_depth_offset(x: float, z: float, wet: float) -> float:
	var core := smoothstep(0.66,0.97,wet)
	if core <= 0.0: return 0.0
	var bend := _channel_at(z)
	if bend.z <= 0.0 or absf(x-bend.x) >= 16.0: return 0.0
	var pool := clampf(absf(bend.y)*0.85+0.5*(bed_noise.get_noise_1d(z*0.9)+0.3),0.0,1.0)
	var across := (x-bend.x)/bend.w
	var outer := -signf(bend.y)*absf(bend.y)*0.5+0.4*bed_noise.get_noise_1d(z*0.6+300.0)
	var spread := 1.1+0.35*bed_noise.get_noise_1d(z+71.0)
	var lateral := clampf(1.0-pow((across-outer)/spread,2.0),0.0,1.0)
	var deep := POOL_DEPTH*(0.8+0.7*bed_noise.get_noise_1d(z*0.5-150.0))
	var offset := deep*pool*lateral-RIFFLE_RISE*(1.0-pool)
	# Whole reaches run deeper or shallower than their neighbours.
	offset += 0.45*bed_noise.get_noise_1d(z*0.25+42.0)*lateral
	# Scour holes and gravel bars a few metres across, on a rough bed.
	var patch := bed_noise.get_noise_2d(x*2.2,z*2.2)
	offset += smoothstep(0.25,0.6,patch)*0.9*lateral
	offset -= smoothstep(0.2,0.55,-patch)*0.6*smoothstep(0.72,0.9,wet)
	offset += bed_noise.get_noise_2d(x*9.0+40.0,z*9.0)*0.08
	# Point bars: gravel builds out from the inside of each bend, almost to the surface.
	var inner := smoothstep(0.1,1.0,(across-outer)*signf(bend.y))
	offset -= inner*smoothstep(0.2,0.8,absf(bend.y))*0.6*smoothstep(0.72,0.9,wet)
	# Beyond the playable rows the apron channel keeps its plain profile. Bars stop a
	# few centimetres under the water and pools at about 2.7 m.
	return core*bend.z*clampf(offset,-0.76,1.85)

func _build_channel(model) -> void:
	channel_centre.resize(CHANNEL_ROWS)
	channel_curve.resize(CHANNEL_ROWS)
	channel_half.resize(CHANNEL_ROWS)
	var raw:=PackedFloat32Array()
	raw.resize(CHANNEL_ROWS)
	var raw_half:=PackedFloat32Array()
	raw_half.resize(CHANNEL_ROWS)
	for r in range(CHANNEL_ROWS):
		var total:=0.0
		var count:=0
		for x in range(40):
			if model.water_tiles.has(Vector2i(x,r+CHANNEL_FIRST_ROW)): total+=x*2+1; count+=1
		raw[r]=total/count if count>0 else (raw[r-1] if r>0 else 50.0)
		# Each 2 m water tile adds a metre to the half width.
		raw_half[r]=float(count) if count>0 else (raw_half[r-1] if r>0 else 4.0)
	# The tile centreline is stair-stepped; smooth it before taking curvature.
	for r in range(CHANNEL_ROWS):
		var sum:=0.0
		var half_sum:=0.0
		var weight:=0.0
		for k in range(-6,7):
			var w:=exp(-k*k/18.0)
			sum+=raw[clampi(r+k,0,CHANNEL_ROWS-1)]*w
			half_sum+=raw_half[clampi(r+k,0,CHANNEL_ROWS-1)]*w
			weight+=w
		channel_centre[r]=sum/weight
		channel_half[r]=half_sum/weight
	for r in range(CHANNEL_ROWS):
		var bend:=channel_centre[mini(r+2,CHANNEL_ROWS-1)]-2.0*channel_centre[r]+channel_centre[maxi(r-2,0)]
		channel_curve[r]=clampf(bend/FULL_BEND,-1.0,1.0)
	var centre_image:=Image.create(260,1,false,Image.FORMAT_RGF)
	for r in range(260):
		var z:=-160.0+r*2.0+1.0
		var row:=r-80-CHANNEL_FIRST_ROW
		var main:=channel_centre[row] if row>=0 and row<CHANNEL_ROWS else RiverCourse.main_centre(z)
		centre_image.set_pixel(r,0,Color(main,RiverCourse.west_centre(z),0))
	channel_texture=ImageTexture.create_from_image(centre_image)

## Gameplay water plus both rivers' continuations into the hills beyond the map.
func _collect_visual_water(model) -> void:
	visual_water.clear()
	for tile in model.water_tiles: visual_water[tile]=model.water_level(tile)
	preload("res://scripts/outer_rivers.gd").channels(visual_water,WaterField.FLAT_LEVEL,true)
	for y in range(-80,180):
		if y>=100:
			var span:=RiverCourse.main_span(y)
			for x in range(span.x,span.y+1): visual_water[Vector2i(x,y)]=WaterField.FLAT_LEVEL
		# The western river comes down from the hills north of the annex.
		if y<50:
			var west:=RiverCourse.west_span(y)
			for x in range(west.x,west.y+1): visual_water[Vector2i(x,y)]=RiverCourse.west_level(y*2.0+1.0)

func _build_mask() -> void:
	var corners:=PackedFloat32Array()
	corners.resize(MASK_SIZE*MASK_SIZE)
	var offset:=Vector2i(roundi(-MASK_ORIGIN.x*0.5),roundi(-MASK_ORIGIN.y*0.5))
	for tile in visual_water:
		var c:Vector2i=tile+offset
		for corner in [Vector2i.ZERO,Vector2i.RIGHT,Vector2i.DOWN,Vector2i.ONE]:
			var v:Vector2i=c+corner
			if v.x>=0 and v.y>=0 and v.x<MASK_SIZE and v.y<MASK_SIZE: corners[v.y*MASK_SIZE+v.x]+=0.25
	# A compact binomial filter removes tile-step corners without changing the nav mask.
	mask_values.resize(MASK_SIZE*MASK_SIZE)
	for z in range(MASK_SIZE):
		for x in range(MASK_SIZE):
			var value:=corners[z*MASK_SIZE+x]*0.6
			value+=corners[z*MASK_SIZE+maxi(x-1,0)]*0.1
			value+=corners[z*MASK_SIZE+mini(x+1,MASK_SIZE-1)]*0.1
			value+=corners[maxi(z-1,0)*MASK_SIZE+x]*0.1
			value+=corners[mini(z+1,MASK_SIZE-1)*MASK_SIZE+x]*0.1
			mask_values[z*MASK_SIZE+x]=value
	_smooth_scenery_banks()
	mask=Image.create_from_data(MASK_SIZE,MASK_SIZE,false,Image.FORMAT_RF,mask_values.to_byte_array())

## Beyond the map the river is scenery: its banks follow the smooth course instead of
## one-tile steps, blending in over the first metres past the map edge. The profile is
## the filtered cross-section of a straight tile river, so the two meet seamlessly.
func _smooth_scenery_banks() -> void:
	var region:=Definitions.map_region()
	for western in [false,true]:
		# Rows where each river is gameplay water: the whole map for the floodplain river,
		# the annex for the western river.
		var north:float=RiverCourse.WEST_FIRST_Z if western else region.position.y*2.0
		var south:float=520.0 if western else 200.0
		for j in range(MASK_SIZE):
			var z:=MASK_ORIGIN.y+j*2.0
			var beyond:=maxf(north-z,z-south)
			if beyond<=0.0: continue
			var blend:=smoothstep(0.0,8.0,beyond)
			var centre:float=RiverCourse.west_centre(z) if western else RiverCourse.main_centre(z)
			var half:float=RiverCourse.west_half_width(z) if western else RiverCourse.main_half_width(z)
			for i in range(maxi(0,floori((centre-half-8.0-MASK_ORIGIN.x)*0.5)),mini(MASK_SIZE,ceili((centre+half+8.0-MASK_ORIGIN.x)*0.5)+1)):
				var d:=absf(MASK_ORIGIN.x+i*2.0-centre)-half
				var k:=j*MASK_SIZE+i
				mask_values[k]=lerpf(mask_values[k],_bank_profile(d),blend)

## Filtered water fraction at distance d (metres) outside a straight tile river's edge.
static func _bank_profile(d: float) -> float:
	if d <= -4.0: return 1.0
	if d <= -2.0: return lerpf(1.0,0.95,(d+4.0)*0.5)
	if d <= 0.0: return lerpf(0.95,0.5,(d+2.0)*0.5)
	if d <= 2.0: return lerpf(0.5,0.05,d*0.5)
	if d <= 4.0: return lerpf(0.05,0.0,(d-2.0)*0.5)
	return 0.0

func build(model) -> void:
	street_regions=model.Frontier.District.Streets.regions()
	var streets:=preload("res://scripts/street_view.gd").new()
	streets.build(model.Frontier.District.Streets.RUNS,model)
	street_regions.append_array(streets.sidewalks)
	add_child(streets)
	terrain_heights=model.terrain_heights.duplicate()
	garage_pad = Definitions.tile_center(model.Frontier.RUIN)
	garage_pad.y = Elevation.height_at(terrain_heights, garage_pad)
	_extend_upland()
	_build_smooth_levels()
	_build_channel(model)
	_collect_visual_water(model)
	_build_mask()
	west_piers=RiverCourse.west_bridge_piers()
	_build_capacity()
	# Half-metre ground over the map and the annex, in chunks under one node that owns
	# the shared material; coarser outer hills in a separate ring mesh. The dense ground
	# stays out of shadow passes; coarse casters below keep the relief's shadows.
	var ground := MeshInstance3D.new()
	ground.name = "Ground"
	ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ground_material = ShaderMaterial.new()
	ground_material.shader = preload("res://shaders/ground.gdshader")
	for id in ["soil_color","soil_surface","rock_color","rock_surface","ground_mosaic","dirt_color","dirt_surface","riverbed_color","riverbed_surface"]:
		ground_material.set_shader_parameter(id,_baked_texture(id))
	_bind_meadow(ground_material)
	ground.material_override = ground_material
	add_child(ground)
	detail_areas.clear()
	for area_rect in [MAIN_AREA,ANNEX_SQUARE]:
		var area:=DetailArea.new(area_rect)
		area.sample(self,Rect2i(0,0,area.nx,area.nz))
		detail_areas.append(area)
		for c in area.chunk_coords(Rect2i(0,0,area.nx,area.nz)): _show_chunk(area,c)
	_build_hill_shadows()
	_build_annex_shadows()
	var backdrop := MeshInstance3D.new()
	backdrop.name = "SurroundingHills"
	backdrop.mesh = _ring_mesh()
	backdrop.material_override = ground_material
	add_child(backdrop)
	_build_water(model)
	for material in [ground_material]: _bind_field(material)
	_details(model)

## Stand-in water state: gameplay levels, beds from the terrain, currents along the channel.
func _build_water(_model) -> void:
	water_field=WaterField.new()
	for tile in visual_water:
		var cell:Vector2i=WaterField.tile_cell(tile)
		if not water_field.valid(cell): continue
		var c:=WaterField.cell_centre(cell)
		var level:float=visual_water[tile]
		var depth:=level-surface_height(c.x,c.y)
		var current:=_stand_in_current(c,depth)
		water_field.set_water(cell,level,depth,Vector2(current.x,current.y),current.z)
	# The backswamp: murky standing water, and boggy ground that stays dark and wet.
	for y in range(NorthSwamp.RECT.position.y,NorthSwamp.RECT.end.y):
		for x in range(NorthSwamp.RECT.position.x,NorthSwamp.RECT.end.x):
			var cell:=WaterField.tile_cell(Vector2i(x,y))
			var c:=WaterField.cell_centre(cell)
			var i:int=water_field.index(cell)
			if water_field.is_wet(cell): water_field.sediment[i]=maxf(water_field.sediment[i],0.7)
			else: water_field.wet_memory[i]=maxf(water_field.wet_memory[i],NorthSwamp.marsh(c.x,c.y)*0.8)
	_apply_continuity()
	_stamp_pier_wakes()
	_place_west_boulders()
	_stamp_boulder_wakes()
	water_field.upload()
	rapid_detail=null
	for rapid in RiverCourse.WEST_RAPIDS:
		if rapid.x in RiverCourse.WEST_DETAILED: rapid_detail=preload("res://scripts/rapid_detail.gd").build(self,rapid)
	var water := MeshInstance3D.new()
	water.name = "Water"
	water.mesh = _water_mesh(rapid_detail.rect if rapid_detail!=null else Rect2())
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	water_material = ShaderMaterial.new()
	water_material.shader = preload("res://shaders/river.gdshader")
	water_material.set_shader_parameter("shore_mask",ImageTexture.create_from_image(mask))
	water_material.set_shader_parameter("riverbed_color",material_textures.soil_color)
	water_material.set_shader_parameter("bed_texture",material_textures.riverbed_color)
	water_material.set_shader_parameter("channel_centre",channel_texture)
	_bind_field(water_material)
	water.material_override = water_material
	add_child(water)
	# The detailed rapid: a finer mesh over its patch, cut out of the main surface.
	if rapid_detail!=null:
		var patch := MeshInstance3D.new()
		patch.name = "WaterDetail"
		patch.mesh = rapid_detail.mesh(water_field)
		patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		patch.material_override = water_material
		add_child(patch)
		var area:Rect2=rapid_detail.rect
		water_material.set_shader_parameter("water_detail",rapid_detail.texture)
		water_material.set_shader_parameter("detail_rect",Vector4(area.position.x,area.position.y,area.size.x,area.size.y))
		water_material.set_shader_parameter("detail_texels",Vector2(rapid_detail.texels))

## The current from continuity: in each 2 m row of cells a river carries its design
## discharge, shared across the row by depth^(2/3) as in Manning's equation, so water
## runs fast over shallow, narrow sections and slowly through deep pools. Directions
## stay the stand-in's. Mixing rises with the Froude number as flow turns supercritical.
func _apply_continuity() -> void:
	for river in ["west","main"]:
		var discharge:=WEST_DISCHARGE if river=="west" else MAIN_DISCHARGE
		for cy in range(WaterField.SIZE.y):
			var rows:=PackedInt32Array()
			var total:=0.0
			for cx in range(WaterField.SIZE.x):
				var cell:=Vector2i(cx,cy)
				if not water_field.is_wet(cell): continue
				var c:=WaterField.cell_centre(cell)
				if c.x < -100.0 or (c.y < -65 and c.x > -27): continue
				if river=="west" and c.x>=WEST_SIDE: continue
				if river=="main" and (c.x<WEST_SIDE or c.x>=90.0): continue
				var i:int=water_field.index(cell)
				rows.append(i)
				total+=pow(maxf(water_field.depth[i],0.02),5.0/3.0)*WaterField.CELL
			if total<=0.0: continue
			for i in rows:
				var depth:=maxf(water_field.depth[i],0.02)
				var speed:=clampf(discharge*pow(depth,2.0/3.0)/total,0.05,5.0)
				var direction:=Vector2(water_field.vel_x[i],water_field.vel_z[i])
				direction=direction.normalized() if direction.length()>0.001 else Vector2(0.0,1.0)
				water_field.vel_x[i]=direction.x*speed
				water_field.vel_z[i]=direction.y*speed
				var froude:=speed/sqrt(9.81*depth)
				water_field.turbulence[i]=maxf(water_field.turbulence[i],smoothstep(0.75,1.6,froude)*(0.9 if river=="west" else 0.5))

## The concrete bridge's piers split the current: water heaps up and breaks on each
## upstream nose, runs faster past the sides, and leaves a whitewater wake that widens
## downstream with slack water right behind the pier.
func _stamp_pier_wakes() -> void:
	for pier in west_piers:
		var at:=Vector2(pier.x,pier.y)
		var half:=pier.z*0.5
		for dz in range(-4,9):
			for dx in range(-3,4):
				var cell:=WaterField.cell_of(at)+Vector2i(dx,dz)
				if not water_field.is_wet(cell): continue
				var offset:=WaterField.cell_centre(cell)-at
				var i:int=water_field.index(cell)
				var beside:=absf(offset.x)
				var behind:=offset.y-half
				var ahead:=-offset.y-half
				var spread:=1.3+maxf(behind,0.0)*0.3
				var wake:=exp(-pow(beside/spread,2.0))*smoothstep(-1.5,0.5,behind)*(1.0-smoothstep(2.0,10.0,behind))
				var cushion:=exp(-pow(beside/1.5,2.0))*smoothstep(-1.0,0.0,ahead)*(1.0-smoothstep(0.5,2.5,ahead))
				var past:=exp(-pow((beside-1.6)/1.0,2.0))*(1.0-smoothstep(half,half+1.0,absf(offset.y)))
				var scale:=(1.0+0.3*past)*(1.0-0.75*wake*exp(-maxf(behind,0.0)/4.0))
				water_field.vel_x[i]*=scale
				water_field.vel_z[i]*=scale
				water_field.turbulence[i]=maxf(water_field.turbulence[i],clampf(wake*0.95+cushion*0.9+past*0.25,0.0,0.95))

## Current (m/s) and riffle chop for the stand-in, matching the base of the local
## current field (river_details.gd): down the channel, faster in its core, slower over
## pools and broken over riffles; a slow drift on the pond.
func _stand_in_current(c: Vector2, depth:=1.0) -> Vector3:
	if c.x < -100.0 or (c.y < -65 and c.x > -27):
		var shore := 1.0 - smoothstep(0.45,1.0,_raw_wetness(c.x,c.y))
		var flow := (1.0-0.65*shore)*STAND_IN_METRES_PER_UNIT
		var drift := 0.07*sin((c.y+c.x)*0.16)
		return Vector3(drift,flow*0.7,0.06+shore*0.32) if c.x < -100 else Vector3(flow,drift,0.11+shore*0.32)
	if c.x < WEST_SIDE: return _west_current(c,depth)
	if c.x >= 100.0:
		var drift := Vector2(0.25,1.0).normalized()*0.10*STAND_IN_METRES_PER_UNIT
		return Vector3(drift.x,drift.y,0.0)
	var ahead := RiverCourse.main_centre(c.y+2.0) if _channel_at(c.y).z <= 0.0 else _channel_at(c.y+2.0).x
	var behind := RiverCourse.main_centre(c.y-2.0) if _channel_at(c.y).z <= 0.0 else _channel_at(c.y-2.0).x
	var direction := Vector2((ahead-behind)/4.0,1.0).normalized()
	var wet := _raw_wetness(c.x,c.y)
	var deeper := channel_depth_offset(c.x,c.y,wet)
	# The same discharge runs slower through wide reaches and faster through narrows.
	var narrowing := clampf(4.0/_channel_at(c.y).w,0.65,1.3)
	var speed := clampf(lerpf(0.35,0.9,smoothstep(0.5,0.95,wet))*(1.0-deeper*0.28)*narrowing,0.05,1.0)
	var velocity := direction*speed*STAND_IN_METRES_PER_UNIT
	return Vector3(velocity.x,velocity.y,clampf(-deeper*0.8,0.0,0.22))

## The western river: current from the local fall of its surface, 1.3 m/s over pools
## and 3 m/s down the rapids, with whitewater mixing on the steep reaches: most over
## shallow rock, least in the deeper tongue.
func _west_current(c: Vector2, depth:=1.0) -> Vector3:
	var direction := Vector2((RiverCourse.west_centre(c.y+2.0)-RiverCourse.west_centre(c.y-2.0))/4.0,1.0).normalized()
	var fall := maxf(0.0,(RiverCourse.west_level(c.y-1.0)-RiverCourse.west_level(c.y+1.0))*0.5)
	var core := lerpf(0.6,1.0,smoothstep(0.5,0.95,_raw_wetness(c.x,c.y)))
	var velocity := direction*clampf(0.8+fall*18.0,0.8,3.2)*core
	var shallow := 1.0-smoothstep(0.3,1.0,depth)
	return Vector3(velocity.x,velocity.y,clampf(fall*6.0*(0.5+0.8*shallow),0.0,0.9)*core)

## The half-metre areas: the map (with its northern and eastern strips) and the annex.
const MAIN_AREA:=Rect2(0,-50,250,250)
const ANNEX_SQUARE:=Rect2(-100,100,100,100)
var ground_material:ShaderMaterial
var detail_areas:Array=[]

## A half-metre height and wetness grid over one area, drawn as 25 m chunks. Normals
## come from the whole grid, so chunks meet without seams and one can be rebuilt alone.
class DetailArea:
	const STEP:=0.5
	const CHUNK:=50
	var rect:Rect2
	var nx:int
	var nz:int
	var heights:=PackedFloat32Array()
	## For shading only: how far a smoothed tile relief stands above the tiles' own
	## (terraced) relief here. Normals are taken from heights plus this, so a slope built
	## of half-metre tile steps shades as the smooth hill it stands for; the ground itself
	## (and walking height) keeps the tile steps.
	var shading:=PackedFloat32Array()
	var wets:=PackedFloat32Array()
	var trails:=PackedFloat32Array()
	var marshes:=PackedFloat32Array()
	var chunks:={}

	func _init(area:Rect2) -> void:
		rect=area
		nx=roundi(rect.size.x/STEP)+1
		nz=roundi(rect.size.y/STEP)+1
		heights.resize(nx*nz)
		shading.resize(nx*nz)
		wets.resize(nx*nz)
		trails.resize(nx*nz)
		marshes.resize(nx*nz)

	## Samples grid points in `cells` (grid indices) from the terrain's height functions.
	func sample(terrain,cells:Rect2i,with_wetness:=true) -> void:
		var area:=cells.intersection(Rect2i(0,0,nx,nz))
		for j in range(area.position.y,area.end.y):
			var z:=rect.position.y+j*STEP
			for i in range(area.position.x,area.end.x):
				var x:=rect.position.x+i*STEP
				heights[j*nx+i]=terrain._square_height(x,z,rect)
				shading[j*nx+i]=terrain.smooth_tile_offset(x,z)
				if with_wetness:
					wets[j*nx+i]=terrain.wetness(x,z)
					trails[j*nx+i]=terrain.trail_amount(x,z)
					marshes[j*nx+i]=NorthSwamp.marsh(x,z)

	## Grid points covering a world rectangle (metres), clamped to the area.
	func cells_for(world:Rect2) -> Rect2i:
		var lo:=Vector2i(floori((world.position.x-rect.position.x)/STEP),floori((world.position.y-rect.position.y)/STEP))
		var hi:=Vector2i(ceili((world.end.x-rect.position.x)/STEP),ceili((world.end.y-rect.position.y)/STEP))
		return Rect2i(lo,hi-lo+Vector2i.ONE).intersection(Rect2i(0,0,nx,nz))

	func chunk_coords(cells:Rect2i) -> Array[Vector2i]:
		var coords:Array[Vector2i]=[]
		var last:=Vector2i(ceili((nx-1)/float(CHUNK))-1,ceili((nz-1)/float(CHUNK))-1)
		# Normals reach one grid point past a change, which may sit on a chunk's edge.
		for cz in range(clampi(floori((cells.position.y-2)/float(CHUNK)),0,last.y),clampi(floori((cells.end.y)/float(CHUNK)),0,last.y)+1):
			for cx in range(clampi(floori((cells.position.x-2)/float(CHUNK)),0,last.x),clampi(floori((cells.end.x)/float(CHUNK)),0,last.x)+1):
				coords.append(Vector2i(cx,cz))
		return coords

	func mesh(c:Vector2i) -> ArrayMesh:
		var i0:=c.x*CHUNK
		var j0:=c.y*CHUNK
		var w:=mini(i0+CHUNK,nx-1)-i0+1
		var h:=mini(j0+CHUNK,nz-1)-j0+1
		var vertices:=PackedVector3Array()
		vertices.resize(w*h)
		var normals:=PackedVector3Array()
		normals.resize(w*h)
		var colors:=PackedColorArray()
		colors.resize(w*h)
		for j in range(h):
			var gj:=j0+j
			var up:=maxi(gj-1,0)
			var down:=mini(gj+1,nz-1)
			for i in range(w):
				var gi:=i0+i
				var left:=maxi(gi-1,0)
				var right:=mini(gi+1,nx-1)
				var k:=gj*nx+gi
				vertices[j*w+i]=Vector3(rect.position.x+gi*STEP,heights[k],rect.position.y+gj*STEP)
				var slope_x:=(heights[gj*nx+right]+shading[gj*nx+right]-heights[gj*nx+left]-shading[gj*nx+left])/((right-left)*STEP)
				var slope_z:=(heights[down*nx+gi]+shading[down*nx+gi]-heights[up*nx+gi]-shading[up*nx+gi])/((down-up)*STEP)
				normals[j*w+i]=Vector3(-slope_x,1.0,-slope_z).normalized()
				colors[j*w+i]=Color(wets[k],trails[k],marshes[k])
		var indices:=PackedInt32Array()
		indices.resize((w-1)*(h-1)*6)
		var n:=0
		for j in range(h-1):
			for i in range(w-1):
				var a:=j*w+i
				indices[n]=a
				indices[n+1]=a+1
				indices[n+2]=a+w+1
				indices[n+3]=a
				indices[n+4]=a+w+1
				indices[n+5]=a+w
				n+=6
		var arrays:=[]
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX]=vertices
		arrays[Mesh.ARRAY_NORMAL]=normals
		arrays[Mesh.ARRAY_COLOR]=colors
		arrays[Mesh.ARRAY_INDEX]=indices
		var result:=ArrayMesh.new()
		result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		return result

func _show_chunk(area,c:Vector2i) -> void:
	var node:MeshInstance3D=area.chunks.get(c)
	if node==null:
		node=MeshInstance3D.new()
		node.name="Chunk_%d_%d_%d" % [detail_areas.find(area),c.x,c.y]
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.material_override=ground_material
		get_node("Ground").add_child(node)
		area.chunks[c]=node
	node.mesh=area.mesh(c)

## Trodden paths (1) that the ground draws as packed dirt: the coves' paths down to the
## western river, soft at their edges. Stored in the ground's vertex colour (green).
func trail_amount(x: float, z: float) -> float:
	if x>=0.0: return 0.0
	if trail_boxes.is_empty():
		for row in RiverCourse.WEST_COVE_ROWS:
			var path:=RiverCourse.west_cove_path(row)
			trail_boxes.append(Rect2(Vector2(path.position.x*2.0,path.position.y*2.0+1.2),Vector2(path.size.x*2.0,path.size.y*2.0-2.4)))
	var amount:=0.0
	for box in trail_boxes:
		var outside:=maxf(maxf(box.position.x-x,x-box.end.x),maxf(box.position.y-z,z-box.end.y))
		if outside<0.4: amount=maxf(amount,1.0-smoothstep(-0.6,0.4,outside))
	return amount
var trail_boxes:Array[Rect2]=[]

## Brings the ground up to date with the world's heights (a building flattening its
## site): resamples the changed patch and rebuilds only the chunks it touches.
## Tile levels smoothed over about two tiles (a Gaussian), for shading: see
## DetailArea.shading. Built for every tile that has a height, and its neighbours.
var smooth_levels:={}
const SMOOTH_REACH:=2
const SMOOTH_SIGMA:=1.1

func _smooth_levels_around(tiles:Rect2i) -> void:
	var zone:=tiles.grow(SMOOTH_REACH)
	for y in range(zone.position.y,zone.end.y):
		for x in range(zone.position.x,zone.end.x):
			var total:=0.0
			var weight:=0.0
			for dy in range(-SMOOTH_REACH,SMOOTH_REACH+1):
				for dx in range(-SMOOTH_REACH,SMOOTH_REACH+1):
					var w:=exp(-float(dx*dx+dy*dy)/(2.0*SMOOTH_SIGMA*SMOOTH_SIGMA))
					total+=w*float(terrain_heights.get(Vector2i(x+dx,y+dy),0.0))
					weight+=w
			var value:=total/weight
			if absf(value)>0.0001: smooth_levels[Vector2i(x,y)]=value
			else: smooth_levels.erase(Vector2i(x,y))

func _build_smooth_levels() -> void:
	smooth_levels.clear()
	if terrain_heights.is_empty(): return
	var bounds:=Rect2i()
	var first:=true
	for tile in terrain_heights:
		bounds=Rect2i(tile,Vector2i.ONE) if first else bounds.expand(tile).expand(tile+Vector2i.ONE)
		first=false
	_smooth_levels_around(bounds)

## The smoothed tile relief minus the tiles' own at a point (metres; 0 away from tiles).
func smooth_tile_offset(x:float,z:float) -> float:
	if smooth_levels.is_empty() and terrain_heights.is_empty(): return 0.0
	return Elevation.height_at(smooth_levels,Vector3(x,0,z))-Elevation.height_at(terrain_heights,Vector3(x,0,z))

func update_terrain(model) -> void:
	var changed:=Rect2i()
	var found:=false
	for tile in model.terrain_heights:
		if not is_equal_approx(float(terrain_heights.get(tile,0.0)),float(model.terrain_heights[tile])):
			changed=Rect2i(tile,Vector2i.ONE) if not found else changed.expand(tile).expand(tile+Vector2i.ONE)
			found=true
	for tile in terrain_heights.keys():
		if Definitions.on_map(tile) and not model.terrain_heights.has(tile) and float(terrain_heights[tile])!=0.0:
			changed=Rect2i(tile,Vector2i.ONE) if not found else changed.expand(tile).expand(tile+Vector2i.ONE)
			found=true
	if not found: return
	for y in range(changed.position.y,changed.end.y):
		for x in range(changed.position.x,changed.end.x):
			var tile:=Vector2i(x,y)
			if not Definitions.on_map(tile): continue
			if model.terrain_heights.has(tile): terrain_heights[tile]=model.terrain_heights[tile]
			else: terrain_heights.erase(tile)
	_smooth_levels_around(changed)
	# A tile's height reaches the neighbouring tile centres, and its smoothed shading a
	# few tiles further, so resample around it.
	var reach:=2.0+SMOOTH_REACH*2.0
	var world:=Rect2(Vector2(changed.position)*2.0-Vector2(reach,reach),Vector2(changed.size)*2.0+Vector2(reach,reach)*2.0)
	for area in detail_areas:
		var cells:Rect2i=area.cells_for(world)
		if cells.size.x<=0 or cells.size.y<=0: continue
		area.sample(self,cells,false)
		for c in area.chunk_coords(cells): _show_chunk(area,c)
	for caster in ["PlayableHillShadows","AnnexShadows"]:
		var old:=get_node_or_null(caster)
		if old!=null:
			remove_child(old)
			old.queue_free()
	_build_hill_shadows()
	_build_annex_shadows()
	# Tufts stand on the ground they were built for: rebuild the cells over a levelled site.
	var grass=get_node_or_null("MeadowTufts")
	if grass!=null: grass.refresh_area(world)

## Worn ground (WorldState.foot_traffic, one texel per half-metre square): tufts thin out
## within half a metre of it (meadow.gdshader) and the ground shows bare earth
## (ground.gdshader, Forward+). Redrawn when the world publishes new wear, hourly at most.
var wear_texture:ImageTexture
func update_wear(traffic:PackedByteArray) -> void:
	var cells:=WorldState.TRAFFIC_CELLS
	var data:=traffic
	if data.size()!=cells.x*cells.y:
		data=PackedByteArray()
		data.resize(cells.x*cells.y)
	var image:=Image.create_from_data(cells.x,cells.y,false,Image.FORMAT_R8,data)
	# Mipmaps let the ground read wear softly (a metre-wide average at its edges).
	image.generate_mipmaps()
	if wear_texture==null:
		wear_texture=ImageTexture.create_from_image(image)
		ground_material.set_shader_parameter("ground_wear",wear_texture)
		get_node("MeadowTufts").material_override.set_shader_parameter("ground_wear",wear_texture)
	else: wear_texture.update(image)

## Mesh spacing (metres) of the 2 m cell whose corner is (x, z): half a metre in the two
## detailed squares, a metre along both rivers beyond them, two metres elsewhere.
func _cell_step(x: float, z: float) -> float:
	var centre := Vector2(x+1.0,z+1.0)
	if MAIN_AREA.has_point(centre) or ANNEX_SQUARE.has_point(centre): return 0.5
	if centre.x < -100.0 or centre.y < -50.0: return 1.0 if _raw_wetness(centre.x,centre.y) > 0.01 else 2.0
	if centre.x < WEST_SIDE:
		if absf(centre.x-RiverCourse.west_centre(centre.y)) < RiverCourse.west_half_width(centre.y)+10.0: return 1.0
	elif absf(centre.x-RiverCourse.main_centre(centre.y)) < RiverCourse.main_half_width(centre.y)+10.0: return 1.0
	return 2.0

const RING_ORIGIN:=Vector2i(-540,-300)
const RING_POINTS:=505

## The landscape around the detailed squares: a 2 m lattice (1 m along the rivers)
## sampled once per point, with shared vertices so normals are smooth.
func _ring_mesh() -> ArrayMesh:
	var n:=RING_POINTS
	var heights:=PackedFloat32Array()
	heights.resize(n*n)
	var wets:=PackedFloat32Array()
	wets.resize(n*n)
	for j in range(n):
		var z:=RING_ORIGIN.y+j*2.0
		for i in range(n):
			var x:=RING_ORIGIN.x+i*2.0
			# Points inside the detailed areas belong to no ring cell.
			if (x>0.0 and x<250.0 and z>-50.0 and z<200.0) or (x>-100.0 and x<=0.0 and z>100.0 and z<200.0): continue
			heights[j*n+i]=surface_height(x,z)
			wets[j*n+i]=wetness(x,z)
	var steps:=PackedFloat32Array()
	steps.resize((n-1)*(n-1))
	for j in range(n-1):
		for i in range(n-1): steps[j*(n-1)+i]=_cell_step(RING_ORIGIN.x+i*2.0,RING_ORIGIN.y+j*2.0)
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in range(n-1):
		for i in range(n-1):
			var step:=steps[j*(n-1)+i]
			if step<1.0: continue
			if step<2.0:
				_add_river_cell(st,i,j,heights,wets,steps)
				continue
			for corner in [Vector2i(0,0),Vector2i(1,0),Vector2i(1,1),Vector2i(0,0),Vector2i(1,1),Vector2i(0,1)]:
				var k:int=(j+corner.y)*n+i+corner.x
				st.set_color(Color(wets[k],0,0))
				st.add_vertex(Vector3(RING_ORIGIN.x+(i+corner.x)*2.0,heights[k],RING_ORIGIN.y+(j+corner.y)*2.0))
	# Share ring vertices before generating normals: no flat-shaded grid facets.
	st.index()
	st.generate_normals()
	return st.commit()

## A metre-spaced river cell (lattice cell i, j) in the ring. The middle vertex of an
## edge facing a coarser cell follows that cell's straight edge, so meshes meet without
## cracks.
func _add_river_cell(st: SurfaceTool, i: int, j: int, lattice: PackedFloat32Array, lattice_wets: PackedFloat32Array, steps: PackedFloat32Array) -> void:
	var n:=RING_POINTS
	var x:=RING_ORIGIN.x+i*2
	var z:=RING_ORIGIN.y+j*2
	var corners:=PackedFloat32Array([lattice[j*n+i],lattice[j*n+i+1],lattice[(j+1)*n+i],lattice[(j+1)*n+i+1]])
	var corner_wets:=PackedFloat32Array([lattice_wets[j*n+i],lattice_wets[j*n+i+1],lattice_wets[(j+1)*n+i],lattice_wets[(j+1)*n+i+1]])
	var heights:=PackedFloat32Array()
	heights.resize(9)
	var wets:=PackedFloat32Array()
	wets.resize(9)
	for b in range(3):
		for a in range(3):
			var coarse:=false
			if a!=1 and b!=1:
				heights[b*3+a]=corners[(b/2)*2+a/2]
				wets[b*3+a]=corner_wets[(b/2)*2+a/2]
				continue
			if a==1 and b!=1: coarse=_ring_step_at(i,j+b-1,steps)>=2.0
			elif b==1 and a!=1: coarse=_ring_step_at(i+a-1,j,steps)>=2.0
			if coarse and a==1:
				heights[b*3+a]=(corners[(b/2)*2]+corners[(b/2)*2+1])*0.5
				wets[b*3+a]=(corner_wets[(b/2)*2]+corner_wets[(b/2)*2+1])*0.5
			elif coarse:
				heights[b*3+a]=(corners[a/2]+corners[2+a/2])*0.5
				wets[b*3+a]=(corner_wets[a/2]+corner_wets[2+a/2])*0.5
			else:
				heights[b*3+a]=surface_height(x+a,z+b)
				wets[b*3+a]=wetness(x+a,z+b)
	for b in range(2):
		for a in range(2):
			for corner in [Vector2i(0,0),Vector2i(1,0),Vector2i(1,1),Vector2i(0,0),Vector2i(1,1),Vector2i(0,1)]:
				var v:Vector2i=Vector2i(a,b)+corner
				st.set_color(Color(wets[v.y*3+v.x],0,0))
				st.add_vertex(Vector3(x+v.x,heights[v.y*3+v.x],z+v.y))

## Mesh spacing of ring lattice cell (i, j); outside the lattice counts as coarse.
func _ring_step_at(i: int, j: int, steps: PackedFloat32Array) -> float:
	if i<0 or j<0 or i>=RING_POINTS-1 or j>=RING_POINTS-1: return 2.0
	return steps[j*(RING_POINTS-1)+i]

## Height of a vertex in a detailed square. Edge vertices facing coarser ring cells take
## the height of that cell's straight edge, so the meshes meet without cracks.
func _square_height(px: float, pz: float, square: Rect2) -> float:
	var along_x := false
	var across := Vector2.ZERO
	if is_equal_approx(pz,square.position.y): along_x=true; across=Vector2(0,-1)
	elif is_equal_approx(pz,square.end.y): along_x=true; across=Vector2(0,1)
	elif is_equal_approx(px,square.position.x): across=Vector2(-1,0)
	elif is_equal_approx(px,square.end.x): across=Vector2(1,0)
	else: return surface_height(px,pz)
	var cell := (Vector2(px,pz)+across*1.0+(Vector2(0.5,0) if along_x else Vector2(0,0.5))*0.01)
	var step := _cell_step(floorf(cell.x/2.0)*2.0,floorf(cell.y/2.0)*2.0)
	var t := px if along_x else pz
	var lo := floorf(t/step+0.0001)*step
	if absf(t-lo)<0.001 or step<1.0: return surface_height(px,pz)
	var a := Vector2(lo,pz) if along_x else Vector2(px,lo)
	var b := Vector2(lo+step,pz) if along_x else Vector2(px,lo+step)
	return lerpf(surface_height(a.x,a.y),surface_height(b.x,b.y),(t-lo)/step)

## Upland heights for the tiles just outside the annex, so the terrain continues across
## its edges. Rendering only: navigation keeps the world's own heights.
func _extend_upland() -> void:
	for y in range(46,104):
		for x in range(-54,0):
			var tile:=Vector2i(x,y)
			if Definitions.on_map(tile) or terrain_heights.has(tile): continue
			var h:=RiverCourse.west_upland(x*2.0+1.0,y*2.0+1.0)
			if h>0.0: terrain_heights[tile]=h

## The western river's tongue at world z: the line of its deepest bed, where the most
## water runs and a rapid's fast, unbroken water goes over the lip.
func west_tongue_x(z:float) -> float:
	var centre:=RiverCourse.west_centre(z)
	var half:=RiverCourse.west_half_width(z)
	var best:=centre
	var lowest:=INF
	var x:=centre-half*0.8
	while x<=centre+half*0.8:
		var bed:=surface_height(x,z)
		if bed<lowest:
			lowest=bed
			best=x
		x+=0.25
	return best

## Boulders strewn across the western river's rapids, some breaking the surface, clear
## of each rapid's tongue, and fallen rock along the foot of the gorge walls, thickest
## at the rapids.
func _place_west_boulders() -> void:
	west_boulders.clear()
	var rng:=RandomNumberGenerator.new()
	rng.seed=51207
	for rapid in RiverCourse.WEST_RAPIDS:
		var tongue:=west_tongue_x(rapid.x+0.5)
		for i in range(14):
			var z:float=rapid.x+rng.randf_range(-1.0,rapid.y+3.0)
			var half:=RiverCourse.west_half_width(z)
			var x:=RiverCourse.west_centre(z)+rng.randf_range(-0.85,0.85)*half
			var radius:=rng.randf_range(0.35,0.95)
			var top:=RiverCourse.west_level(z)+rng.randf_range(-0.25,0.45)
			var clear:=1.1+radius
			if absf(x-tongue)<clear: x=tongue+signf(x-tongue+0.001)*clear
			west_boulders.append(Vector4(x,z,radius,top))
	# Every draw is made before any is rejected, so the rapids' boulders above keep
	# their places whatever the banks do.
	var z:=RiverCourse.WEST_FIRST_Z-6.0
	while z<RiverCourse.WEST_LAST_Z+6.0:
		var draws:=[rng.randf(),rng.randf(),rng.randf(),rng.randf(),rng.randf()]
		var rapid:=RiverCourse.west_rapid(z)
		z+=lerpf(4.5,1.6,rapid)*(0.6+draws[0]*0.8)
		var side:=-1.0 if draws[1]<0.5 else 1.0
		if side>0.0 and RiverCourse.west_beach(z)>0.3: continue
		var edge:=RiverCourse.west_centre(z)+side*RiverCourse.west_half_width(z)
		var x:=edge-side*lerpf(-0.3,1.2,draws[2])
		var radius:=lerpf(0.3,0.9,draws[3])*lerpf(1.0,1.35,rapid)
		var top:=RiverCourse.west_level(z)+lerpf(-0.1,0.7,draws[4])
		west_boulders.append(Vector4(x,z,radius,top))

## Whitewater in the water field around and below each rapids boulder.
func _stamp_boulder_wakes() -> void:
	for boulder in west_boulders:
		var at:=Vector2(boulder.x,boulder.y)
		var downstream:=Vector2(0.0,1.0)
		for dz in range(-1,5):
			for dx in range(-1,2):
				var cell:Vector2i=WaterField.cell_of(at)+Vector2i(dx,dz)
				if not water_field.is_wet(cell): continue
				var offset:=WaterField.cell_centre(cell)-at
				var along:=offset.dot(downstream)
				var wake:=exp(-pow(offset.x/(boulder.z*2.2),2.0))*(1.0-smoothstep(0.0,9.0,along))*(0.6 if along<-0.5 else 1.0)
				var i:int=water_field.index(cell)
				water_field.turbulence[i]=maxf(water_field.turbulence[i],clampf(wake,0.0,1.0))

## Water surface height for things placed in or beside the water.
func water_level_at(x: float, z: float) -> float:
	return water_field.level_near(Vector2(x,z)) if water_field!=null else WaterField.FLAT_LEVEL

func _bind_field(material: ShaderMaterial) -> void:
	material.set_shader_parameter("field_a",water_field.field_a)
	material.set_shader_parameter("field_b",water_field.field_b)
	material.set_shader_parameter("field_rect",WaterField.uv_transform())
	material.set_shader_parameter("field_bound",true)

## Water surface mesh: 1 m quads over wet cells and a two-cell margin. Vertices sit at the
## field's level and the shader re-reads it, so level changes need no rebuild. Quads
## inside `hole` are left out: the detailed rapid's own mesh covers them.
func _water_mesh(hole:=Rect2()) -> ArrayMesh:
	var levels:PackedFloat32Array=water_field.dilated
	var size:Vector2i=WaterField.SIZE
	var vertices:=PackedVector3Array()
	var indices:=PackedInt32Array()
	var lattice:={}
	for i in range(levels.size()):
		if levels[i]<=WaterField.DRY*0.5: continue
		var x:=i%size.x
		var y:=i/size.x
		if x<1 or y<1 or x>=size.x-1 or y>=size.y-1: continue
		# Every texel the shader's bilinear lookup can touch must hold a level.
		var covered:=true
		for dy in range(-1,2):
			for dx in range(-1,2):
				if levels[i+dy*size.x+dx]<=WaterField.DRY*0.5: covered=false
		if not covered: continue
		# A 3×3 lattice of 1 m points per cell, shared with neighbouring cells.
		var ids:=PackedInt32Array()
		for sy in range(3):
			for sx in range(3):
				var key:=Vector2i(x*2+sx,y*2+sy)
				var id:int=lattice.get(key,-1)
				if id<0:
					id=vertices.size()
					lattice[key]=id
					var pw:=WaterField.ORIGIN+Vector2(key)
					vertices.append(Vector3(pw.x,_level_between(levels,pw),pw.y))
				ids.append(id)
		for sy in range(2):
			for sx in range(2):
				if hole.has_area() and hole.has_point(WaterField.ORIGIN+Vector2(x*2+sx,y*2+sy)+Vector2(0.5,0.5)): continue
				var a:=ids[sy*3+sx]
				indices.append_array([a,ids[sy*3+sx+1],ids[sy*3+sx+4],a,ids[sy*3+sx+4],ids[sy*3+sx+3]])
	var normals:=PackedVector3Array()
	normals.resize(vertices.size())
	normals.fill(Vector3.UP)
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=vertices
	arrays[Mesh.ARRAY_NORMAL]=normals
	arrays[Mesh.ARRAY_INDEX]=indices
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return mesh

## Bilinear level between cell centres, ignoring cells without water.
func _level_between(levels: PackedFloat32Array, pw: Vector2) -> float:
	var p:=(pw-WaterField.ORIGIN)/WaterField.CELL-Vector2(0.5,0.5)
	var base:=Vector2i(floori(p.x),floori(p.y))
	var f:=p-Vector2(base)
	var total:=0.0
	var weight:=0.0
	for offset in [Vector2i.ZERO,Vector2i.RIGHT,Vector2i.DOWN,Vector2i.ONE]:
		var cell:Vector2i=base+offset
		if cell.x<0 or cell.y<0 or cell.x>=WaterField.SIZE.x or cell.y>=WaterField.SIZE.y: continue
		var level:float=levels[cell.y*WaterField.SIZE.x+cell.x]
		if level<=WaterField.DRY*0.5: continue
		var w:=(f.x if offset.x==1 else 1.0-f.x)*(f.y if offset.y==1 else 1.0-f.y)
		total+=level*w
		weight+=w
	return total/weight if weight>0.0001 else WaterField.FLAT_LEVEL

## How far the 2 m relief casters sit below the ground they stand for. The half-metre
## ground dips up to about a decimetre below a 2 m facet between its samples; a caster
## any higher striped the slopes with its own shadow along the contours under a low sun.
const CASTER_SINK:=0.15

## The annex's upland and gorge cast shadows through a 2 m caster, as they did when the
## coarse ring drew the annex; the half-metre annex mesh stays out of shadow passes.
func _build_annex_shadows() -> void:
	var heights:=PackedFloat32Array()
	heights.resize(51*51)
	for j in range(51):
		for i in range(51): heights[j*51+i]=surface_height(ANNEX_SQUARE.position.x+i*2.0,ANNEX_SQUARE.position.y+j*2.0)-CASTER_SINK
	var surface:=SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in range(50):
		for i in range(50):
			for corner in [Vector2i(0,0),Vector2i(1,0),Vector2i(1,1),Vector2i(0,0),Vector2i(1,1),Vector2i(0,1)]:
				var v:Vector2i=Vector2i(i,j)+corner
				surface.add_vertex(Vector3(ANNEX_SQUARE.position.x+v.x*2.0,heights[v.y*51+v.x],ANNEX_SQUARE.position.y+v.y*2.0))
	surface.index()
	surface.generate_normals()
	var caster:=MeshInstance3D.new()
	caster.name="AnnexShadows"
	caster.mesh=surface.commit()
	caster.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	add_child(caster)

func _build_hill_shadows() -> void:
	var cells: Dictionary={}
	for tile in terrain_heights:
		if tile.x<0: continue # The annex has its own caster (_build_annex_shadows).
		for offset in [Vector2i.ZERO,Vector2i.LEFT,Vector2i.UP,Vector2i(-1,-1)]: cells[tile+offset]=true
	if cells.is_empty(): return
	var surface:=SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for tile in cells:
		for offset in [Vector2i.ZERO,Vector2i.RIGHT,Vector2i.ONE,Vector2i.ZERO,Vector2i.ONE,Vector2i.DOWN]:
			var point:=Vector2(tile+offset)*2.0+Vector2.ONE
			surface.add_vertex(Vector3(point.x,surface_height(point.x,point.y)-CASTER_SINK,point.y))
	surface.generate_normals()
	var caster:=MeshInstance3D.new()
	caster.name="PlayableHillShadows"
	caster.mesh=surface.commit()
	caster.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	add_child(caster)

func _details(model) -> void:
	preload("res://scripts/meadow_details.gd").scatter(self)
	_bind_field(get_node("MeadowTufts").material_override)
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
		# Many small stones, a few cobbles, skewed toward small. Drawn before filtering so
		# a moved shoreline does not reshuffle the outcrops that continue this stream.
		var size := 0.04+0.30*pow((rng.randf_range(0.06,0.25)-0.06)/0.19,2.4)
		var yaw := rng.randf()*TAU
		var wet := wetness(x,z)
		if wet<0.08 or wet>0.68 or _building_at(model,Vector2i(x/2,z/2)): continue
		if x<75 and (wet<0.32 or i%4!=0): continue
		positions.append(Transform3D(Basis(Vector3.UP,yaw).scaled(Vector3(size,size*0.4,size*0.8)),Vector3(x,surface_height(x,z)+size*0.05,z)))
	# Waterline clusters from their own random stream, so the outcrop layout below
	# (which continues the shared stream) is unchanged.
	var shore_rng := RandomNumberGenerator.new()
	shore_rng.seed = 44117
	for cluster in range(760):
		var cz := shore_rng.randf_range(1,199)
		var side := -1.0 if shore_rng.randf()<0.5 else 1.0
		var cx := channel_centre[clampi(int(cz*0.5)-CHANNEL_FIRST_ROW,0,CHANNEL_ROWS-1)]+side*shore_rng.randf_range(2.6,5.2)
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
	var pebble:=preload("res://scripts/rock_library.gd").levels(preload("res://scripts/rock_library.gd").SLAB,0,preload("res://scripts/rock_library.gd").PEBBLE)
	add_detail_batch("BankPebbles",pebble[0],pebble[1],stone_mat,positions,100)
	# Larger fractured outcrops break the smooth hillside silhouette and cast shadows.
	positions.clear()
	for i in range(1100):
		var x:=rng.randf_range(-90,290)
		var z:=rng.randf_range(-90,290)
		# Bedrock breaking through: two to four times the old boulders, half buried.
		var radius:=rng.randf_range(0.5,1.8)*2.6
		var lean:=Vector3(rng.randf()-0.5,0.0,rng.randf()-0.5)*0.3
		var yaw:=rng.randf()*TAU
		if Definitions.on_map(Vector2i(floori(x/2.0),floori(z/2.0))): continue
		var height:=surface_height(x,z)
		if height<7 or wetness(x,z)>0.1: continue
		if ridge_noise.get_noise_2d(x,z)<0.1: continue
		# Laid along the hillside (its slope across the rock's own width) and sunk along it,
		# so the rim beds into the ground all round instead of standing clear downhill.
		var d:=radius*0.8
		var up:=Vector3(surface_height(x-d,z)-surface_height(x+d,z),2.0*d,surface_height(x,z-d)-surface_height(x,z+d)).normalized()
		up=(up+lean).normalized()
		var turn:=Basis(Quaternion(Vector3.UP,up))*Basis(Vector3.UP,yaw)
		var origin:=Vector3(x,height,z)-up*radius*0.32
		# Where the ground falls away under the rim (a crest, a knoll), sink it further,
		# until the rock's widest girth is under the turf all round; where that would bury
		# all but a sliver of its crown (a sharp crest), no outcrop.
		var girth:=origin+up*radius*0.08
		var deeper:=0.0
		for k in range(8):
			var a:=k*TAU/8.0
			var rim:=girth+turn*Vector3(cos(a)*radius,0.0,sin(a)*radius*1.15)
			deeper=maxf(deeper,rim.y-surface_height(rim.x,rim.z)+radius*0.08)
		if deeper>radius*0.2: continue
		origin.y-=deeper
		positions.append(Transform3D(turn*Basis.from_scale(Vector3(radius,radius*0.55,radius*1.15)),origin))
	# Weathered blocks and fractured slabs, lichen-crusted: dry hill rock.
	var outcrop_mat:=ShaderMaterial.new()
	outcrop_mat.shader=preload("res://shaders/stone.gdshader")
	outcrop_mat.set_shader_parameter("rock_color",material_textures.rock_color)
	outcrop_mat.set_shader_parameter("lichen_amount",1.4)
	outcrop_mat.set_shader_parameter("moss_amount",0.6)
	outcrop_mat.set_shader_parameter("fade_start",560.0)
	outcrop_mat.set_shader_parameter("fade_end",600.0)
	outcrop_mat.set_shader_parameter("basalt_share",0.0)
	var Rocks:=preload("res://scripts/rock_library.gd")
	preload("res://scripts/meadow_details.gd").add_stones(self,"HillOutcrops",positions,outcrop_mat,Rocks.LARGE,600,[Rocks.BLOCK,Rocks.FRACTURED],true)
	river_details=preload("res://scripts/river_details.gd").new()
	river_details.build(self,model)
	river_plants=preload("res://scripts/river_plants.gd").scatter(self,model)
	# Bushes, in drifts, clumps and round the woods (bush_layer.gd).
	var bushes=preload("res://scripts/bush_layer.gd").new()
	bushes.name="Bushes"
	add_child(bushes)
	bushes.plant(self,model)
	for bridge in model.fixed_bridges: add_child(preload("res://scripts/concrete_bridge.gd").build(self,bridge))
	# Spray over the rapids and mist on the water, drawn only with High water.
	var spray=preload("res://scripts/river_spray.gd").new()
	spray.build()
	add_child(spray)
	var mist=preload("res://scripts/river_mist.gd").new()
	mist.build(water_field,water_material.get_shader_parameter("shore_mask"))
	add_child(mist)
	update_clearings(model)
	update_wear(model.foot_traffic)

## Grass grows to within half a metre of a building's walls, so it has its own mask:
## four texels per metre over the grass fields (the area meadow.gdshader samples).
const GRASS_MASK_ORIGIN:=Vector2(-260.0,-150.0)
const GRASS_MASK_SIZE:=Vector2i(510,670)
const GRASS_MASK_TEXELS:=4
## Tufts stand at least this far outside a footprint: their blades reach the walls.
const GRASS_CLEARANCE:=0.25
## Field stones' footprints (x, z, radius; meadow_details.gd), kept clear of tufts.
var stone_footprints:Array[Vector3]=[]

# A pit spans at most four tiles. Store the portion cut from each tile in
# local coordinates so adjoining pits stay distinct, even on the outer map.
func _pit_openings(buildings) -> void:
	pit_layer.fill(Color(1,1,0,0))
	var any_open := false
	for b in buildings:
		if b.kind!="trap" or b.under_construction or b.hp<=0: continue
		any_open=true
		var area := Rect2i(b.tile,b.footprint())
		var mid := Vector2(area.position)+Vector2(area.size)*0.5
		var half := Vector2.ONE*Definitions.trap_width(b)/(2.0*Definitions.TILE_SIZE)
		for z in range(area.position.y,area.end.y):
			for x in range(area.position.x,area.end.x):
				var low := (mid-half-Vector2(x,z)).clamp(Vector2.ZERO,Vector2.ONE)
				var high := (mid+half-Vector2(x,z)).clamp(Vector2.ZERO,Vector2.ONE)
				pit_layer.set_pixel(x+130,z+75,Color(low.x,low.y,high.x,high.y))
	ground_material.set_shader_parameter("has_pits",any_open)
	if any_open: material_textures.meadow_families.update_layer(pit_layer,1)

var street_regions:Array[Rect2i]=[]

func update_clearings(model) -> void:
	_pit_openings(model.buildings)
	# Includes the western annex, excavation, entrances and work areas. GPU mask
	# updates only on structural changes, never in simulation/movement hot loops.
	var clearings:=Image.create(255,335,false,Image.FORMAT_R8)
	var regions:Array[Rect2i]=[Rect2i(68,49,7,7),Rect2i(model.Frontier.RUIN-Vector2i(3,3),Vector2i(7,7))]
	regions.append_array(street_regions)
	for id in model.Frontier.RUINS:
		if id != 0 and id not in model.frontier.omitted_houses and not model.Frontier.RUINS[id].has("wreck"):
			regions.append(model.Frontier.ruin_area(id,model.frontier.omitted_houses).grow(1))
			if model.Frontier.FACTORIES.has(id): regions.append(model.Frontier.FACTORIES[id].lane.grow(1))
	# The concrete bridge's deck and the coves' paths stay clear of grass and stones.
	for bridge in model.fixed_bridges: regions.append(bridge.rect.grow(1))
	for row in RiverCourse.WEST_COVE_ROWS: regions.append(RiverCourse.west_cove_path(row))
	# Grass: those fixed areas, and each building's footprint plus GRASS_CLEARANCE. Its
	# doors and work spots keep their grass until settlers wear it away (foot traffic).
	var grass_areas:Array[Rect2]=[]
	for region in regions: grass_areas.append(Rect2(Vector2(region.position)*2.0,Vector2(region.size)*2.0))
	# A hall's floor (enclosures.gd): no grass, flowers or stones inside its walls.
	for hall in model.enclosures:
		var r: Array=hall.rect
		var floor_rect:=Rect2i(int(r[0]),int(r[1]),int(r[2]),int(r[3]))
		regions.append(floor_rect)
		grass_areas.append(Rect2(Vector2(floor_rect.position)*2.0,Vector2(floor_rect.size)*2.0).grow(GRASS_CLEARANCE))
	for building in model.buildings:
		if building.kind in Definitions.TRAPS and not building.under_construction:
			if building.kind=="trap":
				var c:Vector3=building.world_position()
				var side:=Vector2.ONE*Definitions.trap_width(building)
				grass_areas.append(Rect2(Vector2(c.x,c.z)-side*0.5,side))
			regions.append(Rect2i(building.tile,building.footprint()))
			continue
		var clearance := 0.0 if building.kind == "fortification" and not building.under_construction else GRASS_CLEARANCE
		grass_areas.append(Rect2(Vector2(building.tile)*2.0,Vector2(building.footprint())*2.0).grow(clearance))
		regions.append(Rect2i(building.tile,building.footprint()).grow(1))
		for tile in building.entry_tiles()+building.work_tiles(): regions.append(Rect2i(tile-Vector2i.ONE,Vector2i(3,3)))
	_paint_clearings(clearings,regions)
	# Bushes give way where the ground is cleared (bush_layer.gd); under the rest, no grass.
	var bushes=get_node_or_null("Bushes")
	var bush_cores:Array[Vector3]=bushes.update_clearings(clearings) if bushes!=null else ([] as Array[Vector3])
	if grass_clearing_image==null: grass_clearing_image=Image.create(GRASS_MASK_SIZE.x*GRASS_MASK_TEXELS,GRASS_MASK_SIZE.y*GRASS_MASK_TEXELS,false,Image.FORMAT_R8)
	grass_clearing_image.fill(Color.BLACK)
	for area in grass_areas:
		var a:=Vector2i(((area.position-GRASS_MASK_ORIGIN)*GRASS_MASK_TEXELS).floor())
		var b:=Vector2i(((area.end-GRASS_MASK_ORIGIN)*GRASS_MASK_TEXELS).ceil())
		grass_clearing_image.fill_rect(Rect2i(a,b-a),Color.WHITE)
	# Field stones and bushes: no tuft grows out of a stone or up through a bush (tufts
	# beside them lean over them).
	for stone in stone_footprints+bush_cores:
		var centre:=(Vector2(stone.x,stone.y)-GRASS_MASK_ORIGIN)*GRASS_MASK_TEXELS
		var r:=stone.z*0.8*GRASS_MASK_TEXELS
		for ty in range(floori(centre.y-r),ceili(centre.y+r)+1):
			for tx in range(floori(centre.x-r),ceili(centre.x+r)+1):
				if tx<0 or ty<0 or tx>=grass_clearing_image.get_width() or ty>=grass_clearing_image.get_height(): continue
				if Vector2(tx+0.5,ty+0.5).distance_to(centre)<=r: grass_clearing_image.set_pixel(tx,ty,Color.WHITE)
	pile_patches.clear()
	update_pile_clearings(model.ground_goods)
	# Deposits and the supply area keep their own clearance from field rocks.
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
		for label in ["RiverBoulders","ShoreDriftwood","RiverReeds","LilyPads","LilyFlowers"]:
			get_node(label).material_override.set_shader_parameter("building_clearings",clearing_texture)
		river_details.update_clearings(clearings)

## Drop sites cover a metre of grass. Save just the underlying 4x4 mask
## patches, so collection restores any overlapping building or stone clearings.
func update_pile_clearings(piles: Array) -> void:
	for corner in pile_patches:
		var patch: Image = pile_patches[corner]
		grass_clearing_image.blit_rect(patch,Rect2i(Vector2i.ZERO,patch.get_size()),corner)
	pile_patches.clear()
	for pile in piles:
		if pile.quantity <= 0: continue
		var center := Definitions.tile_center(pile.cell)
		var corner := Vector2i((Vector2(center.x,center.z)-GRASS_MASK_ORIGIN-Vector2.ONE*0.5)*GRASS_MASK_TEXELS)
		if pile_patches.has(corner): continue
		var area := Rect2i(corner,Vector2i.ONE*GRASS_MASK_TEXELS)
		if not Rect2i(Vector2i.ZERO,grass_clearing_image.get_size()).encloses(area): continue
		pile_patches[corner] = grass_clearing_image.get_region(area)
		grass_clearing_image.fill_rect(area,Color.WHITE)
	if grass_clearing_texture==null: grass_clearing_texture=ImageTexture.create_from_image(grass_clearing_image)
	else: grass_clearing_texture.update(grass_clearing_image)

## The sky the tree crowns leave open (canopy_map.gd) for the ground, the grass and the
## stones (shaders/canopy.gdshaderinc).
func set_canopy(texture:Texture2D) -> void:
	ground_material.set_shader_parameter("canopy_open",texture)
	get_node("MeadowTufts").material_override.set_shader_parameter("canopy_open",texture)
	for batch in detail_batches:
		var material=batch.material_override
		if material is ShaderMaterial and material.shader.code.contains("canopy.gdshaderinc"): material.set_shader_parameter("canopy_open",texture)

func _paint_clearings(clearings:Image,regions:Array[Rect2i]) -> void:
	for region in regions:
		for z in range(maxi(-75,region.position.y),mini(260,region.end.y)):
			for x in range(maxi(-130,region.position.x),mini(125,region.end.x)):
				clearings.set_pixel(x+130,z+75,Color.WHITE)

func add_detail_batch(label:String,mesh:Mesh,medium:Mesh,mat:Material,positions:Array[Transform3D],limit:float,far:Mesh=null) -> void:
	var node:=DetailBatch.new()
	node.name = label
	# Sparse stones benefit more from fewer submissions than from grass-sized cells
	# (the meadow has its own batch, grass_batch.gd).
	node.cell_size=24.0
	add_child(node)
	node.build(mesh,medium,mat,positions,limit,far)
	detail_batches.append(node)

func _building_at(model, tile: Vector2i) -> bool:
	for building in model.buildings:
		if Rect2i(building.tile,building.footprint()).has_point(tile): return true
	return false
