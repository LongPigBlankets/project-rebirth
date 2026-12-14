extends RefCounted
## A finite inventory, shared by all loaders. Only the simulation mutates it.
const ID := 10
const AREA := Rect2i(40,-3,5,5)
const LOADING_LANE := Rect2i(AREA.position+Vector2i(2,5),Vector2i(1,9))
const TITLES := {"tools":"Tool room","beds":"Machine beds","bench":"Electrical bench","bin":"Offcut bin"}
const DOORS := {"tools":1,"beds":2,"bench":3,"bin":4}
const STOCK := {
	"tools":{"tool":40,"basic_tools":20,"fastener":240,"steel_parts":100},
	"beds":{"durable_alloy":320,"alloy_scrap":400,"moving_parts":98,"motor":6,
		"engine":2,"compressor":2,"hydraulic_equipment":2},
	"bench":{"wire":300,"electrical_components":80,"conductive_alloy":100,"printed_circuit_board":20},
	"bin":{"steel":270}
}

const SITE := {"id":ID, "overgrowth":true, "area":AREA, "lane":LOADING_LANE, "doors":DOORS, "titles":TITLES,
	"stock":STOCK, "inventory":"shop_stock", "surveys":"shop_surveyed", "title":"machine shop"}

const Factory := preload("res://scripts/factory_salvage.gd")

static func total(stock: Dictionary) -> int:
	return Factory.total(stock)

static func door(section: String) -> Vector2i:
	return Factory.door(SITE,section)

static func dock(cart: Dictionary) -> Vector2i:
	return Factory.dock(SITE,cart)

static func parked(world, cart: Dictionary) -> bool:
	return Factory.parked(SITE,world,cart)

static func collect(world, args: Dictionary, person, cart: Dictionary) -> Dictionary:
	return Factory.collect(SITE,world,args,person,cart)
