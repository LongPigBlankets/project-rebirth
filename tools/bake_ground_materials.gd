extends SceneTree
## Offline seamless material baker. Run with --headless --script tools/bake_ground_materials.gd.
const SIZE:=512
const DEST:="res://assets/terrain/"
var rng:=RandomNumberGenerator.new()
func _init() -> void:
	DirAccess.make_dir_recursive_absolute(DEST)
	for kind in ["grass","soil","rock"]: bake(kind)
	quit()
func periodic(noise: FastNoiseLite,x: float,y: float) -> float:
	var a:=smoothstep(0,SIZE,x)
	var b:=smoothstep(0,SIZE,y)
	return lerpf(lerpf(noise.get_noise_2d(x,y),noise.get_noise_2d(x-SIZE,y),a),lerpf(noise.get_noise_2d(x,y-SIZE),noise.get_noise_2d(x-SIZE,y-SIZE),a),b)
func bake(kind: String) -> void:
	rng.seed=71932+kind.hash()
	var fine:=FastNoiseLite.new()
	fine.seed=192
	fine.frequency=0.31
	var broad:=FastNoiseLite.new()
	broad.seed=762
	broad.frequency=0.036 if kind!="rock" else 0.018
	var colors:=Image.create(SIZE,SIZE,false,Image.FORMAT_RGBA8)
	var heights:=PackedFloat32Array()
	heights.resize(SIZE*SIZE)
	for y in range(SIZE):
		for x in range(SIZE):
			var grain:=periodic(fine,x,y)
			var patch:=periodic(broad,x,y)
			var h:=0.24+patch*0.12+grain*0.08
			var color:=Color("4b5030").lerp(Color("74744b"),patch*0.5+0.5)
			if kind=="soil":
				color=Color("5a5143").lerp(Color("a59a7c"),patch*0.6+0.5)
				h=0.30+patch*0.2+grain*0.10
			elif kind=="rock":
				var fracture:=pow(maxf(0,1.0-absf(patch)*1.7),3.0)
				h=0.30+fracture*0.26+grain*0.06
				color=Color("5b5c52").lerp(Color("9d9c89"),fracture*0.7+0.1)
			color*=clampf(1.0+grain*0.25,0.7,1.2)
			color.a=1
			colors.set_pixel(x,y,color)
			heights[y*SIZE+x]=h
	if kind=="grass":
		# Thousands of overlapping tapered, curved blades and dry litter strokes.
		for blade in range(16000):
			var origin:=Vector2(rng.randf()*SIZE,rng.randf()*SIZE)
			var angle:=rng.randf()*TAU
			var axis:=Vector2(cos(angle),sin(angle))
			var side:=Vector2(-axis.y,axis.x)
			var length:=rng.randf_range(7,33)
			var bend:=rng.randf_range(-7,7)
			var width:=rng.randf_range(0.7,1.8)
			var green:=Color("4c5d31").lerp(Color("8b9451"),rng.randf())
			if blade%5==0: green=Color("8d825c")
			for step in range(ceili(length)):
				var t:=step/length
				var center:=origin+axis*step+side*bend*t*t
				for edge in range(-2,3):
					var cover:=clampf(width*(1-t)-absf(edge)+0.7,0,1)
					if cover<=0: continue
					var point:=center+side*edge
					var x:=posmod(roundi(point.x),SIZE)
					var y:=posmod(roundi(point.y),SIZE)
					colors.set_pixel(x,y,colors.get_pixel(x,y).lerp(green*(0.82+sin(t*PI)*0.20),cover))
					heights[y*SIZE+x]=lerpf(heights[y*SIZE+x],0.40+sin(t*PI)*0.10,cover)
	elif kind=="soil":
		for pebble in range(1900):
			var center:=Vector2i(rng.randi_range(0,SIZE-1),rng.randi_range(0,SIZE-1))
			var radius:=rng.randf_range(1.5,9)
			var shade:=Color("615f53").lerp(Color("b6af95"),rng.randf())
			for dy in range(-ceili(radius),ceili(radius)+1):
				for dx in range(-ceili(radius),ceili(radius)+1):
					var d:=Vector2(dx,dy*1.25).length()/radius
					if d>=1: continue
					var x:=posmod(center.x+dx,SIZE)
					var y:=posmod(center.y+dy,SIZE)
					var roundness:=sqrt(1-d*d)
					colors.set_pixel(x,y,shade*(0.72+roundness*0.28))
					heights[y*SIZE+x]=0.32+roundness*0.32
	var surface:=Image.create(SIZE,SIZE,false,Image.FORMAT_RGBA8)
	for y in range(SIZE):
		for x in range(SIZE):
			var h:=heights[y*SIZE+x]
			var dx:=heights[y*SIZE+posmod(x+1,SIZE)]-heights[y*SIZE+posmod(x-1,SIZE)]
			var dz:=heights[posmod(y+1,SIZE)*SIZE+x]-heights[posmod(y-1,SIZE)*SIZE+x]
			var normal:=Vector3(-dx*2.3,1,-dz*2.3).normalized()
			var color:=colors.get_pixel(x,y)
			color.a=clampf(h,0,1)
			colors.set_pixel(x,y,color)
			# RG=normal XZ, B=roughness, A=occlusion; color alpha=height.
			surface.set_pixel(x,y,Color(normal.x*0.5+0.5,normal.z*0.5+0.5,0.90 if kind=="grass" else 0.78,clampf(0.73+h*0.45,0,1)))
	assert(colors.save_png(DEST+kind+"_color.png")==OK)
	assert(surface.save_png(DEST+kind+"_surface.png")==OK)
	print("BAKED_MATERIAL: ",kind," · ",SIZE,"px · color/height + normal/roughness/AO")
