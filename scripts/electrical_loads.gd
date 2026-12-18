extends RefCounted
## Bed layouts at full load. Each cell holds one asset or a stack of boards.
## A compact scale is also kept for legacy heavy loads on small carts.
const FLATBED := preload("res://scripts/cart_logistics.gd").LORRY_TRANSFORMERS
# Columns × rows on a pickup, then on a lorry.
const LAYOUT := {
	"chips": Vector4i(4,9,8,25),
	"printed_circuit_board": Vector4i(3,4,5,20),
	"lighting": Vector4i(2,4,4,22),
	"motor": Vector4i(2,2,4,13),
	"computers": Vector4i(1,4,3,15),
	"transformer": Vector4i(1,1,FLATBED.x,FLATBED.y),
}
const BOARD_STACK := {"pickup":10, "lorry":20}
const CARRY := {"motor":0.61, "computers":0.69, "transformer":0.31}
const GROUND := {
	"chips":0.26, "printed_circuit_board":0.37,
	"lighting":0.54, "motor":0.83, "computers":0.84, "transformer":1.65,
}

# Each quarter is a prefix of the full load so loading more never moves a piece.
# Pickup deck and wheel-arch measurements come from tools/goods_icons/loads.py.
static func truck_spaces(good:String,kind:String,quarter:int,units:int) -> Array[Rect2]:
	var layout:Vector4i=LAYOUT[good]
	var pickup:=kind=="pickup"
	var columns:=layout.x if pickup else layout.z
	var rows:=layout.y if pickup else layout.w
	var depth:=(2.04 if pickup else 11.44)/rows
	var start:=0.38 if pickup else -3.56
	var heavy:=not pickup and good=="transformer"
	if heavy:
		# The actual deck extends from -3.613 to +8.026 m. Use its full
		# length with 8 mm between rows and clearance at both ends.
		start=-3.594
		depth=1.658
	var spaces:Array[Rect2]=[]
	var count:=roundi(columns*rows*quarter/4.0)
	if good=="transformer": count=mini(units,rows*columns)
	if good=="printed_circuit_board": count=mini(ceili(float(units)/BOARD_STACK[kind]),rows*columns)
	for i in count:
		var z:float=start+floori(float(i)/columns)*depth
		var width:=2.24
		if pickup:
			width=1.50 if z+depth<=1.04 or z>=1.82 else 1.08
		var x:float=-width/2+(i%columns)*width/columns
		# Straddle the raised centre of the distant trailer's front deck.
		if heavy and i<columns: x+=-0.17 if i==0 else 0.17
		var cell:=Rect2(x,z,width/columns,depth)
		if pickup and good=="printed_circuit_board":
			# Keep a little fore/aft stagger without leaving a gap between rows.
			cell=cell.grow_individual(0,-0.05,0,-0.05)
		spaces.append(cell)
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
		"transformer":
			if space.x<model.get_child(0).get_aabb().size.x:
				model.rotation.y=PI/2
		"printed_circuit_board":
			_place(model.get_child(0),area.grow(-.02),rng)
		_:
			_place(model.get_child(0),area,rng)

# Each board uses the same imported mesh. A slight alternating offset reveals
# the laminate edge without letting the stack drift sideways as it grows.
static func stack_boards(model:Node3D,amount:int) -> void:
	var bottom:MeshInstance3D=model.get_child(0)
	var thickness:=bottom.get_aabb().size.y
	for layer in range(1,amount):
		var board:=MeshInstance3D.new()
		board.mesh=bottom.mesh
		var side:=1 if layer%2 else -1
		var shift:=Vector3(side*0.005,layer*thickness,sin(layer*2.1)*0.004)
		board.transform=bottom.transform*Transform3D(Basis(Vector3.UP,side*0.024),shift)
		model.add_child(board)
