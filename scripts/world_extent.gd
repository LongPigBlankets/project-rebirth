extends RefCounted
## Version 1 geography is independent of the starting supplies and weather seeds.
## Horizontal coordinates here are metres. Simulation tiles are 2 m squares.
const REGION:=Rect2i(-2500,-5000,5000,10000)
const CORE:=Rect2i(-130,-75,255,335)
const SEA_LEVEL:=-0.15
const SEED:=24062026
const VERSION:=1
static var phases:=_edge_phases(SEED)

static func _edge_phases(seed_value:int) -> PackedVector3Array:
	var random:=RandomNumberGenerator.new()
	random.seed=seed_value
	var result:=PackedVector3Array()
	for side in 3:
		result.append(Vector3(random.randf()*TAU,random.randf()*TAU,random.randf()*TAU))
	return result

static func width(s:float,phase:Vector3) -> float:
	return 125.0+46.0*sin(TAU*s/1720.0+phase.x)+21.0*sin(TAU*s/673.0+phase.y)+8.0*sin(TAU*s/229.0+phase.z)

static func shore(z:float) -> float:
	return -4500.0+90.0*sin(TAU*z/4800.0)+35.0*sin(TAU*z/1650.0)+15.0*sin(TAU*z/460.0)

static func sea(tile:Vector2i) -> bool:
	return tile.x < -2178 and tile.x*2.0+1.0 < shore(tile.y*2.0+1.0)+1.0

static func mountain(x:float,z:float) -> float:
	if absf(z)<9800.0 and x<4800.0: return 0.0
	var factor:=0.0
	if z<=-9800.0: factor=1.0-smoothstep(0.0,width(x,phases[0]),10000.0+z)
	if x>=4800.0: factor=maxf(factor,1.0-smoothstep(0.0,width(z,phases[1]),5000.0-x))
	if z>=9800.0: factor=maxf(factor,1.0-smoothstep(0.0,width(x,phases[2]),10000.0-z))
	return factor*smoothstep(0.0,350.0,x-shore(z))

static func usable(tile:Vector2i) -> bool:
	if not REGION.has_point(tile) or sea(tile): return false
	return mountain(tile.x*2.0+1.0,tile.y*2.0+1.0)<=0.0

## The valley, its two rivers and the old apron have their own height samples.
## A broad flat collar joins the continuous inland hills to the old mesh.
static func ground(x:float,z:float) -> float:
	var edge:=maxf(maxf(-540.0-x,x-468.0),maxf(-300.0-z,z-708.0))
	if edge<=0.0: return 0.0
	var distance:=x-shore(z)
	var plain:=10.0+4.0*sin(x*0.007+z*0.003)+3.0*cos(z*0.009-x*0.004)+1.5*sin(x*0.021-z*0.012)
	var beach:=SEA_LEVEL+clampf(distance*0.093,-12.0,2.5)
	var h:=lerpf(beach,plain*smoothstep(0.0,280.0,edge),smoothstep(20.0,260.0,distance))
	var weight:=mountain(x,z)
	if weight>0.0:
		var peak:=120.0+34.0*sin(x*0.026+z*0.018)+19.0*cos(z*0.043-x*0.032)+11.0*sin(x*0.079+z*0.068)
		# Fractured spurs on the impassable side of the foothill line.
		var folds:=sin(x*0.059+z*0.047+1.2*sin(z*0.039-x*0.051))+0.46*cos(x*0.112-z*0.077)
		peak+=19.0-31.0*absf(folds)+6.5*sin(0.25*z+0.17*x+folds)
		h+=weight*peak
	return h

static func level(tile:Vector2i) -> float:
	return ground(tile.x*2.0+1.0,tile.y*2.0+1.0)
