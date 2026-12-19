extends RefCounted
## Survey points are tile offsets from the northwest corner of the site.
const ID := 12
const AREA := Rect2i(30,-22,12,12)
const LOADING_LANE := Rect2i(AREA.position+Vector2i(6,12),Vector2i(1,9))
const TITLES := {
	"filling_line":"Filling line",
	"tank_floor":"Tank floor",
	"compressor_room":"Compressor room",
	"control_room":"Control room"
}
const DOORS := {
	"filling_line":Vector2i(2,12),
	"tank_floor":Vector2i(4,12),
	"compressor_room":Vector2i(7,12),
	"control_room":Vector2i(9,12)
}
const STOCK := {
	"filling_line":{"bottles":500,"glass":500,"salvaged_plastic":200,"moving_parts":180,"motor":20},
	"tank_floor":{"piping":550,"durable_alloy":550,"lightweight_alloy":400,"alloy_scrap":300},
	"compressor_room":{"compressor":12,"motor":10,"engine":4,"hydraulic_equipment":14,"steel":260},
	"control_room":{"wire":800,"conductive_alloy":300,"electrical_components":260,"printed_circuit_board":84,"transformer":6,"battery":50}
}
const SITE := {"id":ID, "overgrowth":true, "area":AREA, "lane":LOADING_LANE, "doors":DOORS, "titles":TITLES,
	"stock":STOCK, "inventory":"plant_stock", "surveys":"plant_surveyed", "title":"bottling plant"}
