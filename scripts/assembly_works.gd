extends RefCounted
## Survey points are tile offsets from the northwest corner of the site.
const ID := 14
const AREA := Rect2i(94,2,30,30)
const LOADING_LANE := Rect2i(AREA.position+Vector2i(15,8),Vector2i(1,9))
const TITLES := {
	"press_hall":"Press hall",
	"conveyor_hall":"Conveyor hall",
	"electrical_stores":"Electrical stores",
	"engine_shop":"Engine shop",
	"crane_and_workshop":"Crane and workshop",
	"materials_yard":"Materials yard"
}
const DOORS := {
	"press_hall":Vector2i(8,22),
	"conveyor_hall":Vector2i(21,22),
	"electrical_stores":Vector2i(10,8),
	"engine_shop":Vector2i(19,8),
	"crane_and_workshop":Vector2i(8,12),
	"materials_yard":Vector2i(21,12)
}
const STOCK := {
	"press_hall":{"durable_alloy":1600,"steel":1700,"hydraulic_equipment":40,"motor":40,"compressor":20,"moving_parts":600},
	"conveyor_hall":{"lightweight_alloy":1400,"flexible_alloy":700,"steel_parts":600,"motor":60,"fastener":640},
	"electrical_stores":{"wire":2500,"conductive_alloy":800,"electrical_components":550,"printed_circuit_board":130,"transformer":20},
	"engine_shop":{"engine":60,"motor":40,"compressor":20,"high_temperature_alloy":600,"moving_parts":780},
	"crane_and_workshop":{"wire":500,"electrical_components":250,"battery":100,"tool":100,"hydraulic_equipment":30,"motor":12,"engine":4,"compressor":4},
	"materials_yard":{"alloy_scrap":1500,"steel":600}
}
const SITE := {"id":ID, "overgrowth":true, "area":AREA, "lane":LOADING_LANE, "doors":DOORS, "titles":TITLES,
	"stock":STOCK, "inventory":"works_stock", "surveys":"works_surveyed", "title":"u-shaped assembly works"}
