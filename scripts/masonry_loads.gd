extends RefCounted
## Display packs only. A copper pack represents pieces. Other packs represent kilograms.
const PALLET := preload("res://assets/goods/props/loose_masonry_pallet.glb")
const CLAY := preload("res://assets/goods/props/loose_roof_tiles.glb")
const SLATE := preload("res://assets/goods/props/loose_roof_slate.glb")
const SHINGLES := preload("res://assets/goods/props/loose_roof_shingles.glb")
const PACK_UNITS := {"insulation":5,"copper_plates":5,"concrete_block":15,"roof_tiles":10}
# Two columns per 840 mm pallet. Y is the rise per course, Z the row pitch.
const PITCH := {"insulation":Vector3(.40,.2175,.81),"copper_plates":Vector3(.40,.082,.27),
	"concrete_block":Vector3(.40,.191,.20),"roof_tiles":Vector3(.40,.111,.33)}
const PER_PALLET := {"insulation":10,"copper_plates":24,"concrete_block":24,"roof_tiles":20}

static func packs(good:String,amount:int) -> int:
	return ceili(float(amount)/PACK_UNITS[good])

static func roof_model(grade:int) -> PackedScene:
	if grade==1: return SHINGLES
	return CLAY if grade==2 else SLATE

static func ground(parent:Node3D,good:String,scene:PackedScene,amount:int) -> void:
	var items:Array[PackedScene]=[]
	items.resize(mini(packs(good,amount),PER_PALLET[good]))
	items.fill(scene)
	if good=="concrete_block" and items.size()==3:
		# Bridge the lower pair with the third block, as in the inventory icon.
		for offset in [Vector3(-.2,0,0),Vector3(.2,0,0),Vector3(0,.191,0)]:
			var block:=scene.instantiate() as Node3D
			block.position=offset
			parent.add_child(block)
		return
	stack(parent,good,items,Vector3.ZERO)

static func stack(parent:Node3D,good:String,items:Array[PackedScene],base:Vector3,depth:float=.84) -> void:
	var pitch:Vector3=PITCH[good]
	var rows:=mini(floori(depth/pitch.z),ceili(items.size()*.5))
	for i in items.size():
		var pack:=items[i].instantiate() as Node3D
		var row:=floori(i*.5)
		var x:=0. if items.size()==1 else (i%2-.5)*pitch.x
		pack.position=base+Vector3(x,floori(float(row)/rows)*pitch.y,(row%rows-(rows-1)*.5)*pitch.z)
		parent.add_child(pack)

static func load_truck(parent:Node3D,kind:String,good:String,items:Array[PackedScene],floor_y:float) -> void:
	if kind=="pickup":
		stack(parent,good,items,Vector3(0,floor_y,1.4),1.68 if good=="insulation" else .84)
		return
	var capacity:int=PER_PALLET[good]
	var pallets:=ceili(float(items.size())/capacity)
	var columns:=2 if good=="insulation" else 1
	var rows:=ceili(float(pallets)/columns)
	for i in pallets:
		var pallet:=PALLET.instantiate() as Node3D
		var row:=floori(float(i)/columns)
		var width:=mini(columns,pallets-row*columns)
		var x:=(i%columns-(width-1)*.5)*.93
		pallet.position=Vector3(x,floor_y,2.2065+(row-(rows-1)*.5)*.91)
		parent.add_child(pallet)
		stack(pallet,good,items.slice(i*capacity,(i+1)*capacity),Vector3(0,.112,0))
