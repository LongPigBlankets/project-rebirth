extends RefCounted
## A local equivalent of the valley canopy map. Stamp two-metre texels from
## the actual instances on patch changes only. Red is shelter under trees,
## green is contact under stone and blue is the surrounding loose gravel.
const METRES:=2
var kernels:Dictionary={}
var marks:Dictionary={}
var texture:ImageTexture
var material:ShaderMaterial

func add(key:Vector2i,at:Vector3,radius:float,tree:bool) -> void:
	if not marks.has(key): marks[key]=[]
	var cells:=clampi(ceili(radius/METRES),2,12)
	# Reuse small brushes. Store the source points in world space so that
	# a patch can paint across its border into neighbouring patches.
	var brush:=cells if tree else -cells
	if not kernels.has(brush):
		var image:=Image.create(2*cells+1,2*cells+1,false,Image.FORMAT_RGBA8)
		for y in range(-cells,cells+1):
			for x in range(-cells,cells+1):
				var distance:=Vector2(x,y).length()/cells
				var weight:=1.-smoothstep(.0,1.,distance)
				var colour:=Color(1.,0.,0.,.70*weight) if tree else Color(0.,weight,1.,.82*weight)
				image.set_pixel(x+cells,y+cells,colour)
		kernels[brush]=image
	marks[key].append(Vector3i(floori(at.x/METRES)-cells,floori(at.z/METRES)-cells,brush))

func refresh(area:Rect2i,patch_size:int) -> void:
	if material==null: return
	var size:=area.size.x*patch_size/METRES
	var origin:=area.position*patch_size/METRES
	var field:=Image.create(size,size,false,Image.FORMAT_RGBA8)
	field.fill(Color.BLACK)
	# Blend in map order, independent of the direction of camera travel.
	for z in range(area.position.y,area.end.y):
		for x in range(area.position.x,area.end.x):
			for m:Vector3i in marks.get(Vector2i(x,z),[]):
				var kernel:Image=kernels[m.z]
				field.blend_rect(kernel,Rect2i(Vector2i.ZERO,kernel.get_size()),Vector2i(m.x,m.y)-origin)
	if texture==null:
		texture=ImageTexture.create_from_image(field)
		material.set_shader_parameter("local_cover",texture)
	else:
		texture.update(field)
	material.set_shader_parameter("cover_rect",Vector3(origin.x,origin.y,size)*METRES)
