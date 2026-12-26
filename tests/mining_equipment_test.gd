extends SceneTree
## Graded kit shipments use one full-size case on a pickup.
const Cargo=preload("res://scripts/cargo_visual.gd")
const Cart=preload("res://scripts/cart_logistics.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const GOOD="mining_equipment"

func _initialize() -> void:
	var icons=preload("res://scripts/good_icons.gd")
	assert(icons.installed(GOOD)!=null)
	var pile:=Node3D.new()
	Cargo.pile(pile,GOOD,1,5)
	assert(pile.get_child_count()==1 and pile.get_child(0).name=="LooseCargo")
	assert(not pile.find_children("*","MeshInstance3D",true,false).is_empty())
	pile.free()
	var pickup:Dictionary={"vehicle_kind":"pickup","cargo":{}}
	var truck:=Node3D.new()
	for grade in range(1,6):
		var token:=Inventory.key(GOOD,grade)
		assert(Cart.load_cargo(pickup,token,5)==1)
		assert(Cart.full(pickup) and Cart.room_for(pickup,GOOD)==0)
		assert(Cart.load_cargo(pickup,GOOD,1)==0 and pickup.cargo[token]==1)
		Cargo.update_vehicle(truck,pickup)
		var load_root:=truck.get_node("Cargo")
		assert(load_root.get_child_count()==1)
		var box:=load_root.get_child(0) as Node3D
		assert(box.get_meta("good")==GOOD)
		assert((box.scale*Cargo.FreightCrate.SIZE).is_equal_approx(Vector3(1.06,0.86,1.86)))
		assert(box.position.is_equal_approx(Vector3(0,0.835,1.395)))
		pickup.cargo.clear()
		Cargo.update_vehicle(truck,pickup)
		assert(not truck.has_node("Cargo"))
	truck.free()
	for kind in ["wheelbarrow","cart"]:
		assert(Cart.room_for({"vehicle_kind":kind,"cargo":{}},GOOD)==0)
	var lorry:Dictionary={"vehicle_kind":"lorry","cargo":{}}
	assert(Cart.load_cargo(lorry,GOOD,30)==16 and Cart.full(lorry))
	assert(Cargo.load_plan(lorry.cargo,40,1000,true)==[GOOD])
	print("MINING_EQUIPMENT_TEST: PASS")
	quit()
