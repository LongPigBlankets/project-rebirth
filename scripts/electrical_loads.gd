extends RefCounted
## Bed layouts at full load. Each cell holds one asset, sometimes several loose
## pieces. Hand and mixed-cart loads scale down the three bulky machines only.
# Columns × rows on a pickup, then on a lorry.
const LAYOUT := {
	"chips": Vector4i(4,9,8,25),
	"printed_circuit_board": Vector4i(3,5,6,28),
	"electrical_components": Vector4i(2,6,5,26),
	"battery": Vector4i(2,5,5,26),
	"lighting": Vector4i(2,4,4,22),
	"motor": Vector4i(2,2,4,13),
	"computers": Vector4i(1,4,3,15),
	"transformer": Vector4i(1,4,2,20),
}
const CARRY := {"motor":0.61, "computers":0.69, "transformer":0.68}
const GROUND := {
	"chips":0.26, "printed_circuit_board":0.37, "electrical_components":0.46,
	"battery":0.44, "lighting":0.54, "motor":0.83, "computers":0.84, "transformer":0.86,
}

# Each quarter is a prefix of the full load so loading more never moves a piece.
# Pickup deck and wheel-arch measurements come from tools/goods_icons/loads.py.
static func truck_spaces(good:String,kind:String,quarter:int) -> Array[Rect2]:
	var layout:Vector4i=LAYOUT[good]
	var pickup:=kind=="pickup"
	var columns:=layout.x if pickup else layout.z
	var rows:=layout.y if pickup else layout.w
	var depth:=(2.04 if pickup else 11.44)/rows
	var spaces:Array[Rect2]=[]
	for i in roundi(columns*rows*quarter/4.0):
		var z:float=(0.38 if pickup else -3.56)+floori(float(i)/columns)*depth
		var width:=2.24
		if pickup:
			width=1.50 if z+depth<=1.04 or z>=1.82 else 1.08
		var x:float=-width/2+(i%columns)*width/columns
		spaces.append(Rect2(x,z,width/columns,depth))
	return spaces

# Choose a heading and place the actual rotated mesh anywhere inside its allotted
# area. Fall back to an axis-aligned turn for close fits. Keep the base on the deck.
static func _place(part:MeshInstance3D,area:Rect2,rng:RandomNumberGenerator,tip:bool=false) -> void:
	var bounds:=part.get_aabb()
	var turn:=rng.randi_range(0,3)
	var jitter:=rng.randf_range(-PI/4,PI/4)
	for attempt in 16:
		# Try both axes before narrowing the angle. Long motors need only a
		# few degrees of play between the wheels, even in an otherwise open bed.
		var angle:float=(turn+attempt%2)*PI/2+jitter
		if attempt%2: jitter=0.0 if attempt==13 else jitter*0.5
		var rotation:=Vector3(PI/2 if tip else 0.0,angle,0)
		var box:=Transform3D(Basis.from_euler(rotation),Vector3.ZERO)*bounds
		if box.size.x>area.size.x or box.size.z>area.size.y: continue
		part.rotation=rotation
		part.position=Vector3(rng.randf_range(area.position.x,area.end.x-box.size.x),
			0,rng.randf_range(area.position.y,area.end.y-box.size.z))-box.position
		return
	assert(false,"No room for %s in %s" % [part.name,area])

# Split the area into two bands, choosing which end gets the first band.
static func _split(area:Rect2,axis:int,fraction:float,rng:RandomNumberGenerator) -> Array[Rect2]:
	var first:=area
	first.size[axis]*=fraction
	area.size[axis]-=first.size[axis]
	if rng.randf()<0.5: first.position[axis]+=area.size[axis]
	else: area.position[axis]+=first.size[axis]
	return [first,area]

# Subdivide only as much as needed to keep the pieces of a set apart.
static func arrange(model:Node3D,good:String,space:Vector2,seed_value:int) -> void:
	var rng:=RandomNumberGenerator.new()
	rng.seed=seed_value
	var area:=Rect2(-space/2,space)
	match good:
		"chips":
			var axis:=rng.randi_range(0,1)
			var pair:=_split(area,axis,rng.randf_range(0.47,0.56),rng)
			_place(model.get_node("Cap"),pair[0],rng)
			_place(model.get_node("Pins"),pair[1],rng)
		"lighting":
			var halves:=_split(area,0,0.66,rng)
			var small:=_split(halves[1],1,0.55,rng)
			_place(model.get_node("Lamp"),halves[0],rng)
			_place(model.get_node("Bulb"),small[0],rng,rng.randf()<0.6)
			_place(model.get_node("Indicators"),small[1],rng)
		"computers":
			var columns:=_split(area,0,rng.randf_range(0.71,0.75),rng)
			var main:=_split(columns[0],1,rng.randf_range(0.43,0.6),rng)
			var side:=_split(columns[1],1,0.6,rng)
			_place(model.get_node("Screen"),main[0],rng)
			_place(model.get_node("Keyboard"),main[1],rng)
			_place(model.get_node("Tower"),side[0],rng)
			_place(model.get_node("Mouse"),side[1],rng)
		"battery":
			var bands:=_split(area,1,0.42,rng)
			var cells:=_split(bands[1],0,0.42,rng)
			_place(model.get_node("Backup"),bands[0],rng)
			_place(model.get_node("Cell"),cells[0],rng,rng.randf()<0.55)
			_place(model.get_node("Pack"),cells[1],rng)
		"electrical_components":
			var bands:=_split(area,1,0.36,rng)
			var halves:=_split(bands[1],0,0.5,rng)
			_place(model.get_node("Strip"),bands[0],rng)
			_place(model.get_node("Fuses"),halves[0],rng)
			_place(model.get_node("Switch"),halves[1],rng)
		_:
			_place(model.get_child(0),area,rng)
