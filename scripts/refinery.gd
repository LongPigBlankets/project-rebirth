extends RefCounted
## Two banks of plant flank a six-tile north–south lorry route.
const ID := 15
const AREA := Rect2i(85,-37,30,24)
const LOADING_LANE := Rect2i(AREA.position+Vector2i(15,11),Vector2i(1,9))
const BLOCKS: Array[Rect2i] = [
	Rect2i(AREA.position,Vector2i(12,24)),
	Rect2i(AREA.position+Vector2i(18,0),Vector2i(12,22))
]
const TITLES := {
	"tanks":"Tank enclosure",
	"columns":"Process towers",
	"blending":"Blending hall",
	"maintenance":"Maintenance bay",
	"electrical":"Electrical room",
	"dispatch":"Dispatch dock"
}
const DOORS := {
	"tanks":Vector2i(12,20), "columns":Vector2i(12,9),
	"blending":Vector2i(17,4), "maintenance":Vector2i(12,3),
	"electrical":Vector2i(17,14), "dispatch":Vector2i(17,19)
}
# Intact plant keeps its real grade. Quantities are provisional.
const STOCK := {
	"tanks":{"diesel":8000},
	"columns":{"kerosene":2000,"piping@2":700,"piping@3":200,"piping@4":100,"vessel@2":80,"vessel@3":30,"vessel@4":8},
	"blending":{"solvent":2500},
	"maintenance":{"lubricant":1500,"moving_parts@2":750,"moving_parts@3":200,"motor@2":30,"motor@3":10,"compressor@2":8,"compressor@3":2},
	"electrical":{"wire":1500,"electrical_components":350,"electrical_components@2":150},
	"dispatch":{"alkali":800,"industrial_salt":900,"pigment":300}
}
const SITE := {"id":ID, "overgrowth":true, "area":AREA, "lane":LOADING_LANE, "doors":DOORS, "titles":TITLES,
	"stock":STOCK, "inventory":"refinery_stock", "surveys":"refinery_surveyed", "title":"oil refinery"}

# Keep deposit indices and amounts stable in both generated maps and previous saves.
# Only move trees into free cells of the neighbouring forest. Leave a developed
# site alone if it cannot be cleared in full or a worker is harvesting there.
static func clear_site(world) -> bool:
	return preload("res://scripts/factory_salvage.gd").clear_trees(world,AREA,Rect2i(118,-35,6,32))
