extends RefCounted
## Data-driven routes for modules installed by tools/asset-promote --new: the catalog entry says which
## factory builds the model ("factory"), where the model is ("asset"), how tall its click box is
## ("hit_height") and that it has no recipes yet ("prototype"). Kinds installed before this existed keep
## their entries in the factories' own lists; both work side by side.
const Catalog=preload("res://scripts/data/catalog.gd")
static func row(kind:String) -> Dictionary:
	var value:Variant=Catalog.index("buildings").get(kind,{})
	return value if value is Dictionary else {}
static func factory(kind:String) -> String:
	return str(row(kind).get("factory",""))
static func asset(kind:String) -> String:
	return str(row(kind).get("asset",""))
static func prototype(kind:String) -> bool:
	return bool(row(kind).get("prototype",false))
static func hit_height(kind:String) -> float:
	return float(row(kind).get("hit_height",0.0))
## One sentence per port for the inspector of a module that has no recipe yet.
static func port_summary(kind:String) -> String:
	var parts:Array=[]
	for port in preload("res://scripts/asset_contract.gd").ports(row(kind)):
		parts.append("%s on the %s edge at %s m"%[str(port.id).replace("_"," "),port.direction,str(port.height)])
	return ", ".join(parts)
