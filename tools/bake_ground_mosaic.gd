extends SceneTree
## Offline deterministic masks + seamless loam. No runtime noise-generation work.
const SIZE:=512
const DEST:="/private/tmp/rebirth-ground-mosaic/"
func noise_field(seed_value:int,frequency:float) -> FastNoiseLite:
	var field:=FastNoiseLite.new()
	field.seed=seed_value; field.frequency=frequency
	field.fractal_type=FastNoiseLite.FRACTAL_FBM; field.fractal_octaves=3
	field.fractal_gain=0.42
	return field
func periodic(field:FastNoiseLite,x:float,y:float) -> float:
	var a:=smoothstep(0,SIZE,x); var b:=smoothstep(0,SIZE,y)
	return lerpf(lerpf(field.get_noise_2d(x,y),field.get_noise_2d(x-SIZE,y),a),lerpf(field.get_noise_2d(x,y-SIZE),field.get_noise_2d(x-SIZE,y-SIZE),a),b)
func _init() -> void:
	DirAccess.make_dir_recursive_absolute(DEST)
	var earth:=noise_field(8941,0.095)
	var gravel:=noise_field(1397,0.15)
	var rock:=noise_field(6379,0.10)
	var moisture:=noise_field(4267,0.045)
	var warp:=noise_field(7361,0.06)
	var coverage:=Image.create(SIZE,SIZE,false,Image.FORMAT_RGBA8)
	var counts:=Vector3.ZERO
	for y in range(SIZE):
		for x in range(SIZE):
			var p:=Vector2(x,y)/float(SIZE-1)*520.0-Vector2(160,160)
			p+=Vector2(warp.get_noise_2d(p.x,p.y),warp.get_noise_2d(p.x+117,p.y-67))*6.0
			var dirt:=smoothstep(0.60,0.87,0.5+earth.get_noise_2d(p.x,p.y)*0.60)
			var stones:=smoothstep(0.69,0.91,0.5+gravel.get_noise_2d(p.x,p.y)*0.58)
			var ledge:=smoothstep(0.76,0.97,0.5+rock.get_noise_2d(p.x,p.y)*0.56)
			var green:=clampf(0.5+moisture.get_noise_2d(p.x,p.y),0,1)
			coverage.set_pixel(x,y,Color(dirt,stones,ledge,green))
			counts+=Vector3(dirt,stones,ledge)
	assert(coverage.save_png(DEST+"ground_mosaic.png")==OK)
	var fine:=noise_field(4823,0.37)
	var broad:=noise_field(1832,0.065)
	var color:=Image.create(SIZE,SIZE,false,Image.FORMAT_RGBA8)
	var heights:=PackedFloat32Array(); heights.resize(SIZE*SIZE)
	for y in range(SIZE):
		for x in range(SIZE):
			var grain:=periodic(fine,x,y); var clod:=periodic(broad,x,y)
			var aggregate:=smoothstep(0.0,0.58,clod)
			var h:=0.35+clod*0.18+grain*0.10+aggregate*0.07
			var shade:=Color("584632").lerp(Color("857354"),clampf(0.5+clod,0,1))
			shade*=1.0+grain*0.20; shade.a=h
			color.set_pixel(x,y,shade); heights[y*SIZE+x]=h
	var surface:=Image.create(SIZE,SIZE,false,Image.FORMAT_RGBA8)
	for y in range(SIZE):
		for x in range(SIZE):
			var dx:=heights[y*SIZE+posmod(x+1,SIZE)]-heights[y*SIZE+posmod(x-1,SIZE)]
			var dz:=heights[posmod(y+1,SIZE)*SIZE+x]-heights[posmod(y-1,SIZE)*SIZE+x]
			var normal:=Vector3(-dx*1.8,1,-dz*1.8).normalized()
			surface.set_pixel(x,y,Color(normal.x*0.5+0.5,normal.z*0.5+0.5,0.95,clampf(0.80+heights[y*SIZE+x]*0.3,0,1)))
	assert(color.save_png(DEST+"dirt_color.png")==OK)
	assert(surface.save_png(DEST+"dirt_surface.png")==OK)
	print("GROUND_MOSAIC_BAKED mean dirt/gravel/rock=",counts/float(SIZE*SIZE))
	quit()
