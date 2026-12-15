extends RefCounted
## How much of the sky the valley's tree crowns leave open over the ground, one texel a
## metre over the map (shaders/canopy.gdshaderinc). The ground, the grass and the stones
## take it as ambient occlusion, so under a crown the sky's fill drops.
##
## A crown hides the share of the sky that its underside covers, seen from a point below
## it: the view factor of a disc (the crown's radius, at its lower third) from a
## horizontal patch of ground, times how dense the crown is. Directly under an oak it
## hides about half the sky; a crown's radius out, about a quarter; two radii out, almost
## nothing. Crowns overlapping in a wood hide the sky as independent occluders, so each
## texel keeps the sum of the logs of the sky each crown leaves, and a crown can be taken
## away again exactly (a felled tree).
const Trees=preload("res://scripts/tree_library.gd")
const ORIGIN:=Vector2(-260.0,-150.0)
const SIZE:=Vector2i(510,670)
## Crowns reach this many radii out.
const REACH:=2.6
## Never darker than this under the deepest wood (bounce light from the crowns).
const FLOOR:=0.12
var log_open:=PackedFloat32Array()
## Crowns in the map, by id: [centre (x, z), radius, height of the underside, density].
var crowns:={}
var image:Image
var texture:ImageTexture

func _init() -> void:
	log_open.resize(SIZE.x*SIZE.y)
	image=Image.create(SIZE.x,SIZE.y,false,Image.FORMAT_L8)
	image.fill(Color.WHITE)
	texture=ImageTexture.create_from_image(image)

## A tree's crown from its node (tree_factory.gd): the mesh's plan, scaled and placed.
static func crown_of(tree:MeshInstance3D) -> Array:
	if tree==null or tree.mesh==null or not tree.mesh.has_meta("tree"): return []
	var key:Vector3i=tree.mesh.get_meta("tree")
	var plan:Dictionary=Trees.plan(key.x,key.y,key.z)
	var scale:=tree.global_transform.basis.x.length()
	var conifer:=key.x==Trees.SPRUCE or key.x==Trees.FIR
	var bole:float=plan.bole
	var height:float=plan.height
	var underside:=(bole+(height-bole)*(0.15 if conifer else 0.3))*scale
	var at:=tree.global_position
	return [Vector2(at.x,at.z),float(plan.width)*scale,maxf(underside,0.5),0.9 if conifer else 0.8]

## Adds or takes away a crown (present: the tree stands).
func set_crown(id:Variant,crown:Array,present:bool) -> Rect2i:
	if crown.is_empty() or present==crowns.has(id): return Rect2i()
	if present: crowns[id]=crown
	else: crowns.erase(id)
	return _stamp(crown,1.0 if present else -1.0)

## Writes the texels of an area (all of them by default) into the texture.
func refresh(area:=Rect2i(Vector2i.ZERO,SIZE)) -> void:
	area=area.intersection(Rect2i(Vector2i.ZERO,SIZE))
	for z in range(area.position.y,area.end.y):
		for x in range(area.position.x,area.end.x):
			var open:=clampf(exp(log_open[z*SIZE.x+x]),FLOOR,1.0)
			image.set_pixel(x,z,Color(open,open,open))
	texture.update(image)

## The sky left open at a world point (tests and tools).
func open_at(x:float,z:float) -> float:
	var t:=Vector2i(floori(x-ORIGIN.x),floori(z-ORIGIN.y))
	if t.x<0 or t.y<0 or t.x>=SIZE.x or t.y>=SIZE.y: return 1.0
	return clampf(exp(log_open[t.y*SIZE.x+t.x]),FLOOR,1.0)

func _stamp(crown:Array,sign:float) -> Rect2i:
	var centre:Vector2=crown[0]
	var radius:float=crown[1]
	var under:float=crown[2]
	var density:float=crown[3]
	var reach:=radius*REACH
	var from:=Vector2i(maxi(0,floori(centre.x-reach-ORIGIN.x)),maxi(0,floori(centre.y-reach-ORIGIN.y)))
	var to:=Vector2i(mini(SIZE.x-1,ceili(centre.x+reach-ORIGIN.x)),mini(SIZE.y-1,ceili(centre.y+reach-ORIGIN.y)))
	var h:=under/radius
	var h2:=h*h
	for z in range(from.y,to.y+1):
		for x in range(from.x,to.x+1):
			var d:=Vector2(x+0.5+ORIGIN.x,z+0.5+ORIGIN.y).distance_to(centre)/radius
			if d>REACH: continue
			var d2:=d*d
			# View factor from a horizontal patch to a parallel disc of unit radius at height
			# h, offset d from its axis.
			var view:=0.5*(1.0-(h2+d2-1.0)/sqrt((h2+d2+1.0)*(h2+d2+1.0)-4.0*d2))
			log_open[z*SIZE.x+x]+=sign*log(maxf(1.0-density*view,0.02))
	return Rect2i(from,to-from+Vector2i.ONE)
