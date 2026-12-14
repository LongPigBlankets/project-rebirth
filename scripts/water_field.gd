extends RefCounted
## Water state for rendering: a grid of 2 m cells over the whole landscape (map and
## surrounding hills). Today a stand-in fills it from the fixed map; a water simulation
## can write the same arrays and call upload() instead. Contract: docs/water-field.md.
## Presentation only: gameplay reads world.water_tiles and world.water_surface.
const CELL:=2.0
const ORIGIN:=Vector2(-300.0,-300.0) # world metres at the corner of cell (0,0)
const SIZE:=Vector2i(330,330) # cells; covers -300..360 m on both axes
const TILE_OFFSET:=Vector2i(150,150) # map tile (0,0) is cell (150,150): cells and tiles align
const DRY:=-1000.0
const FLAT_LEVEL:=-0.12 # the floodplain river and pond surface

var surface:=PackedFloat32Array() # water surface height, m; DRY where no water
var depth:=PackedFloat32Array() # water column above the bed, m
var vel_x:=PackedFloat32Array() # current, m/s (world X)
var vel_z:=PackedFloat32Array() # current, m/s (world Z)
var turbulence:=PackedFloat32Array() # 0..1 local mixing (foam, chop)
var sediment:=PackedFloat32Array() # 0..1 suspended silt (optics)
var pollutant:=PackedFloat32Array() # 0..1 industrial discharge (optics)
var wet_memory:=PackedFloat32Array() # 0..1 how recently the ground here was under water
var revision:=0
## Surface levels as last uploaded, dilated into the dry cells beside water.
var dilated:=PackedFloat32Array()
var field_a:ImageTexture # RGBAH: surface (dilated into dry edge cells), depth, vel_x, vel_z
var field_b:ImageTexture # RGBA8: turbulence, sediment, pollutant, wet memory

func _init() -> void:
	var count:=SIZE.x*SIZE.y
	for array in [surface,depth,vel_x,vel_z,turbulence,sediment,pollutant,wet_memory]: array.resize(count)
	surface.fill(DRY)

static func cell_of(world_xz:Vector2) -> Vector2i:
	return Vector2i(floori((world_xz.x-ORIGIN.x)/CELL),floori((world_xz.y-ORIGIN.y)/CELL))

static func cell_centre(cell:Vector2i) -> Vector2:
	return ORIGIN+(Vector2(cell)+Vector2(0.5,0.5))*CELL

static func tile_cell(tile:Vector2i) -> Vector2i:
	return tile+TILE_OFFSET

func valid(cell:Vector2i) -> bool:
	return cell.x>=0 and cell.y>=0 and cell.x<SIZE.x and cell.y<SIZE.y

func index(cell:Vector2i) -> int:
	return cell.y*SIZE.x+cell.x

func is_wet(cell:Vector2i) -> bool:
	return valid(cell) and surface[index(cell)]>DRY*0.5

## Bilinear water surface height at a world position; DRY well away from water.
func level_at(world_xz:Vector2) -> float:
	var p:=(world_xz-ORIGIN)/CELL-Vector2(0.5,0.5)
	var base:=Vector2i(floori(p.x),floori(p.y))
	var f:=p-Vector2(base)
	var total:=0.0
	var weight:=0.0
	for offset in [Vector2i.ZERO,Vector2i.RIGHT,Vector2i.DOWN,Vector2i.ONE]:
		var cell:Vector2i=base+offset
		if not is_wet(cell): continue
		var w:=(f.x if offset.x==1 else 1.0-f.x)*(f.y if offset.y==1 else 1.0-f.y)
		total+=surface[index(cell)]*w
		weight+=w
	return total/weight if weight>0.0001 else DRY

## Bilinear current (x, z in m/s) and mixing (z of the result) over the wet cells
## around a world position; zero away from water.
func current_at(world_xz:Vector2) -> Vector3:
	var p:=(world_xz-ORIGIN)/CELL-Vector2(0.5,0.5)
	var base:=Vector2i(floori(p.x),floori(p.y))
	var f:=p-Vector2(base)
	var total:=Vector3.ZERO
	var weight:=0.0
	for offset in [Vector2i.ZERO,Vector2i.RIGHT,Vector2i.DOWN,Vector2i.ONE]:
		var cell:Vector2i=base+offset
		if not is_wet(cell): continue
		var w:=(f.x if offset.x==1 else 1.0-f.x)*(f.y if offset.y==1 else 1.0-f.y)
		var i:=index(cell)
		total+=Vector3(vel_x[i],vel_z[i],turbulence[i])*w
		weight+=w
	return total/weight if weight>0.0001 else Vector3.ZERO

func velocity_at(world_xz:Vector2) -> Vector2:
	var cell:=cell_of(world_xz)
	if not valid(cell): return Vector2.ZERO
	var i:=index(cell)
	return Vector2(vel_x[i],vel_z[i])

func set_water(cell:Vector2i,level:float,water_depth:float,velocity:Vector2,mixing:float=0.0) -> void:
	if not valid(cell): return
	var i:=index(cell)
	surface[i]=level
	depth[i]=maxf(water_depth,0.0)
	vel_x[i]=velocity.x
	vel_z[i]=velocity.y
	turbulence[i]=clampf(mixing,0.0,1.0)

## Uploads the arrays as two textures. Dry cells next to water take the mean level of
## their wet neighbours (three rings), so the water mesh meets the banks level instead
## of dropping to DRY; the depth buffer then clips it against the terrain.
func upload() -> void:
	var levels:=dilated_levels()
	dilated=levels
	var a:=PackedFloat32Array()
	a.resize(SIZE.x*SIZE.y*4)
	var b:=PackedByteArray()
	b.resize(SIZE.x*SIZE.y*4)
	for i in range(SIZE.x*SIZE.y):
		a[i*4]=levels[i]; a[i*4+1]=depth[i]; a[i*4+2]=vel_x[i]; a[i*4+3]=vel_z[i]
		b[i*4]=int(clampf(turbulence[i],0.0,1.0)*255.0)
		b[i*4+1]=int(clampf(sediment[i],0.0,1.0)*255.0)
		b[i*4+2]=int(clampf(pollutant[i],0.0,1.0)*255.0)
		b[i*4+3]=int(clampf(wet_memory[i],0.0,1.0)*255.0)
	var image_a:=Image.create_from_data(SIZE.x,SIZE.y,false,Image.FORMAT_RGBAF,a.to_byte_array())
	# Half floats: linear filtering works on every renderer and GPU.
	image_a.convert(Image.FORMAT_RGBAH)
	var image_b:=Image.create_from_data(SIZE.x,SIZE.y,false,Image.FORMAT_RGBA8,b)
	if field_a==null: field_a=ImageTexture.create_from_image(image_a)
	else: field_a.update(image_a)
	if field_b==null: field_b=ImageTexture.create_from_image(image_b)
	else: field_b.update(image_b)
	revision+=1

## Level at a world position for things placed in or beside water (wheels, rocks):
## the bilinear level, else the nearest wet cell within a few metres, else fallback.
func level_near(world_xz:Vector2,fallback:float=FLAT_LEVEL) -> float:
	var level:=level_at(world_xz)
	if level>DRY*0.5: return level
	var centre:=cell_of(world_xz)
	var best:=INF
	for dy in range(-3,4):
		for dx in range(-3,4):
			var cell:=centre+Vector2i(dx,dy)
			if is_wet(cell) and dx*dx+dy*dy<best: best=dx*dx+dy*dy; level=surface[index(cell)]
	return level if best<INF else fallback

## Surface levels with DRY cells near water filled from their wet neighbours.
func dilated_levels(rings:int=3) -> PackedFloat32Array:
	var levels:=surface.duplicate()
	var lo:=SIZE
	var hi:=Vector2i(-1,-1)
	for y in range(SIZE.y):
		for x in range(SIZE.x):
			if levels[y*SIZE.x+x]>DRY*0.5:
				lo=Vector2i(mini(lo.x,x),mini(lo.y,y)); hi=Vector2i(maxi(hi.x,x),maxi(hi.y,y))
	if hi.x<0: return levels
	lo=Vector2i(maxi(lo.x-rings,0),maxi(lo.y-rings,0))
	hi=Vector2i(mini(hi.x+rings,SIZE.x-1),mini(hi.y+rings,SIZE.y-1))
	for ring in range(rings):
		var next:=levels.duplicate()
		for y in range(lo.y,hi.y+1):
			for x in range(lo.x,hi.x+1):
				var i:=y*SIZE.x+x
				if levels[i]>DRY*0.5: continue
				var total:=0.0
				var count:=0
				if x>0 and levels[i-1]>DRY*0.5: total+=levels[i-1]; count+=1
				if x<SIZE.x-1 and levels[i+1]>DRY*0.5: total+=levels[i+1]; count+=1
				if y>0 and levels[i-SIZE.x]>DRY*0.5: total+=levels[i-SIZE.x]; count+=1
				if y<SIZE.y-1 and levels[i+SIZE.x]>DRY*0.5: total+=levels[i+SIZE.x]; count+=1
				if count>0: next[i]=total/count
		levels=next
	return levels

## Shader uniforms that map world XZ to field texture coordinates.
static func uv_transform() -> Vector4:
	return Vector4(ORIGIN.x,ORIGIN.y,SIZE.x*CELL,SIZE.y*CELL)
