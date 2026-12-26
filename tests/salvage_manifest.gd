extends RefCounted
## Expected loads for a pickup or lorry collecting from all surveyed sections.
## A load can mix grades of one good.
var remaining:={}
var trips:=0
const Carts:=preload("res://scripts/cart_logistics.gd")
const Inventory:=preload("res://scripts/graded_inventory.gd")
var empty_cart:Dictionary

func _init(stock:Dictionary,kind:String):
	empty_cart={"vehicle_kind":kind,"cargo":{}}
	for section in stock.values():
		for token in section:
			var good:=Inventory.good(token)
			remaining[good]=int(remaining.get(good,0))+section[token]
	for good in remaining:
		trips+=ceili(float(remaining[good])/Carts.room_for(empty_cart,good))

func accept(cargo:Dictionary,amount:int) -> bool:
	if cargo.is_empty(): return false
	var good:=Inventory.good(cargo.keys()[0])
	var loaded:=0
	for token in cargo:
		if Inventory.good(token)!=good: return false
		loaded+=cargo[token]
	if amount<=0 or loaded!=amount or amount!=mini(remaining.get(good,0),Carts.room_for(empty_cart,good)): return false
	remaining[good]-=amount
	return true
