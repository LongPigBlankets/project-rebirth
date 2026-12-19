extends RefCounted
## Expected loads for a pickup or lorry collecting from all surveyed sections.
var remaining:={}
var trips:=0
const Carts:=preload("res://scripts/cart_logistics.gd")
var empty_cart:Dictionary

func _init(stock:Dictionary,kind:String):
	empty_cart={"vehicle_kind":kind,"cargo":{}}
	for section in stock.values():
		for good in section:
			remaining[good]=int(remaining.get(good,0))+section[good]
	for good in remaining:
		trips+=ceili(float(remaining[good])/Carts.room_for(empty_cart,good))

func accept(cargo:Dictionary,amount:int) -> bool:
	if cargo.size()!=1: return false
	var good:String=cargo.keys()[0]
	if amount<=0 or cargo[good]!=amount or amount!=mini(remaining.get(good,0),Carts.room_for(empty_cart,good)): return false
	remaining[good]-=amount
	return true
