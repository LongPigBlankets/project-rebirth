extends SceneTree
## Seamless 32m meadow material: coherent laid-grass strokes, not dirt/noise islands.
const SIZE:=1024
const DEST:="res://assets/terrain/meadow_color.png"
func _init() -> void:
	var rng:=RandomNumberGenerator.new()
	rng.seed=81927
	var image:=Image.create(SIZE,SIZE,false,Image.FORMAT_RGB8)
	for y in range(SIZE):
		for x in range(SIZE):
			var u:=float(x)/SIZE*TAU
			var v:=float(y)/SIZE*TAU
			# Periodic moisture/lay variation stays within one restrained meadow palette.
			var moisture:=0.5+0.18*sin(u+0.3*sin(v))+0.12*cos(v*2+0.3*sin(u))
			var color:=Color("68774c").lerp(Color("77815b"),moisture)
			color*=1.0+rng.randf_range(-0.025,0.025)
			image.set_pixel(x,y,color)
	for stroke in range(28000):
		var origin:=Vector2(rng.randf()*SIZE,rng.randf()*SIZE)
		var phase:=origin/SIZE*TAU
		var angle:=0.45+sin(phase.x)*0.45+cos(phase.y)*0.3+rng.randf_range(-0.35,0.35)
		var axis:=Vector2(cos(angle),sin(angle))
		var side:=Vector2(-axis.y,axis.x)
		var length:=rng.randf_range(8,50)
		var bend:=rng.randf_range(-5,5)
		var tint:=Color("8a8b63") if stroke%5==0 else Color("576e42")
		for step in range(ceili(length)):
			var t:=step/length
			var point:=origin+axis*step+side*bend*t*t
			var x:=posmod(roundi(point.x),SIZE)
			var y:=posmod(roundi(point.y),SIZE)
			image.set_pixel(x,y,image.get_pixel(x,y).lerp(tint,sin(t*PI)*0.20))
	assert(image.save_png(DEST)==OK)
	print("MEADOW_BAKED: 1024px seamless meadow, coherent grass lay, narrow colour range")
	quit()
