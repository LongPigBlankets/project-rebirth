extends RefCounted
## Display packs only. The inventory and payload limits remain in kilograms.
const PALLET := preload("res://assets/goods/props/loose_masonry_pallet.glb")
const SHINGLES := preload("res://assets/goods/props/loose_roof_shingles.glb")
const PACK_KG := {"concrete_block":15,"roof_tiles":10}
# Two columns per 840 mm pallet. Y is the rise per course, Z the row pitch.
const PITCH := {"concrete_block":Vector3(.40,.191,.20),"roof_tiles":Vector3(.40,.111,.33)}
const PER_PALLET := {"concrete_block":24,"roof_tiles":20}

static func packs(good:String,kg:int) -> int:
	return ceili(float(kg)/PACK_KG[good])

static func stack(parent:Node3D,good:String,scene:PackedScene,count:int,base:Vector3,shingles:int=0) -> void:
	var pitch:Vector3=PITCH[good]
	var rows:=mini(floori(.84/pitch.z),ceili(count*.5))
	for i in count:
		var pack:=(SHINGLES if i<shingles else scene).instantiate() as Node3D
		var row:=floori(i*.5)
		var x:=0. if count==1 else (i%2-.5)*pitch.x
		pack.position=base+Vector3(x,floori(float(row)/rows)*pitch.y,(row%rows-(rows-1)*.5)*pitch.z)
		parent.add_child(pack)

static func load_truck(parent:Node3D,kind:String,good:String,scene:PackedScene,counts:Vector2i,floor_y:float) -> void:
	# X counts timber bundles within the total number of display packs in Y.
	var count:=counts.y
	if kind=="pickup":
		stack(parent,good,scene,count,Vector3(0,floor_y,1.4),counts.x)
		return
	var capacity:int=PER_PALLET[good]
	var pallets:=ceili(float(count)/capacity)
	for i in pallets:
		var pallet:=PALLET.instantiate() as Node3D
		pallet.position=Vector3(0,floor_y,2.2065+(i-(pallets-1)*.5)*.91)
		parent.add_child(pallet)
		stack(pallet,good,scene,mini(capacity,count-i*capacity),Vector3(0,.112,0),counts.x-i*capacity)
