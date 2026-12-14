extends RefCounted
## Survey points are tile offsets from the northwest corner of the site.
const ID := 13
const AREA := Rect2i(99,78,22,18)
const LOADING_LANE := Rect2i(AREA.position+Vector2i(13,7),Vector2i(1,9))
const TITLES := {
	"ingot_yard":"Ingot yard",
	"furnace_bay":"Furnace bay",
	"casting_line":"Casting line",
	"power_room":"Power room",
	"tool_store":"Tool store"
}
const DOORS := {
	"ingot_yard":Vector2i(7,15),
	"furnace_bay":Vector2i(7,11),
	"casting_line":Vector2i(8,7),
	"power_room":Vector2i(14,7),
	"tool_store":Vector2i(19,7)
}
const STOCK := {
	"ingot_yard":{"iron":1200,"pig_iron":900,"steel":900},
	"furnace_bay":{"high_temperature_alloy":900,"alloy_scrap":900,"brick":500,"charcoal":200},
	"casting_line":{"durable_alloy":800,"moving_parts":260,"hydraulic_equipment":16,"motor":12,"engine":4,"compressor":8},
	"power_room":{"wire":750,"electrical_components":160,"conductive_alloy":280,"transformer":10},
	"tool_store":{"steel_parts":160,"tool":40}
}
const SITE := {"id":ID, "overgrowth":true, "area":AREA, "lane":LOADING_LANE, "doors":DOORS, "titles":TITLES,
	"stock":STOCK, "inventory":"foundry_stock", "surveys":"foundry_surveyed", "title":"l-shaped foundry"}
