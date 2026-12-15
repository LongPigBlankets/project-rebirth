extends RefCounted
## Sample the same world-space material coverage as ground.gdshader once at scatter.
const MAP=preload("res://assets/terrain/ground_mosaic.png")
static var image:Image

static func coverage(x:float,z:float) -> Color:
	if image==null:
		image=MAP.get_image()
		if image.is_compressed(): image.decompress()
	# Match normalized, linear-filtered GPU texture coordinates (texel-centre offset).
	var px:=clampf(pingpong(x+160.0,520.0)/520.0*image.get_width()-0.5,0,image.get_width()-1)
	var pz:=clampf(pingpong(z+160.0,520.0)/520.0*image.get_height()-0.5,0,image.get_height()-1)
	var ix:=floori(px); var iz:=floori(pz)
	var nx:=mini(ix+1,image.get_width()-1); var nz:=mini(iz+1,image.get_height()-1)
	return image.get_pixel(ix,iz).lerp(image.get_pixel(nx,iz),px-ix).lerp(image.get_pixel(ix,nz).lerp(image.get_pixel(nx,nz),px-ix),pz-iz)

static func retention(material:Color,wet:float,x:float) -> float:
	var river:=1.0-smoothstep(75.0,100.0,x)
	var shore:=smoothstep(lerpf(0.035,0.28,river),lerpf(0.28,0.49,river),wet)
	var soil:=smoothstep(0.08,0.78,material.r)*0.45
	var gravel:=maxf(smoothstep(0.14,0.84,material.g),shore)*0.90
	var rock:=smoothstep(0.18,0.85,material.b)*0.97
	return 1.0-maxf(soil,maxf(gravel,rock))

static func rank(x:int,z:int,attempt:int) -> float:
	var value: int=(x*73856093)^(z*19349663)^(attempt*83492791)
	value=((value>>13)^value)&0x7fffffff
	value=(value*1274126177)&0x7fffffff
	return float(value&0xffff)/65536.0
