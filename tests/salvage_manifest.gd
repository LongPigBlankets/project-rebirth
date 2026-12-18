extends RefCounted
## Expected loads for a pickup or lorry collecting from all surveyed sections.
var remaining:={}
var trips:=0
var capacity:int

func _init(stock:Dictionary,limit:int):
	capacity=limit
	for section in stock.values():
		for good in section:
			remaining[good]=int(remaining.get(good,0))+section[good]
	for good in remaining:
		trips+=ceili(float(remaining[good])/Definitions.units_that_fit(good,capacity))

func accept(cargo:Dictionary,amount:int) -> bool:
	if cargo.size()!=1: return false
	var good:String=cargo.keys()[0]
	if amount<=0 or cargo[good]!=amount or amount!=mini(remaining.get(good,0),Definitions.units_that_fit(good,capacity)): return false
	remaining[good]-=amount
	return true
