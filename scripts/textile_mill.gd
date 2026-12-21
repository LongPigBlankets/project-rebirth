extends RefCounted
## Northlight mill. The four collection points face the loading lane to the south.
const ID := 11
const AREA := Rect2i(84,-12,15,9)
const LOADING_LANE := Rect2i(AREA.position+Vector2i(7,9),Vector2i(1,9))
const TITLES := {"stores":"Fabric stores","drives":"Loom drives","switches":"Switch room","maintenance":"Maintenance bay"}
const DOORS := {"stores":2,"drives":6,"switches":10,"maintenance":13}
const STOCK := {
	"stores":{"fabric":800,"wool":280,"thread":300,"clothing":100,"silk":20},
	"drives":{"motor":32,"compressor":4,"moving_parts":264,"flexible_alloy":400,"steel":300},
	"switches":{"wire":650,"electrical_components":150,"conductive_alloy":150,"printed_circuit_board":48,"transformer":2},
	"maintenance":{"alloy_scrap":280,"durable_alloy":150,"fastener":68,"engine":2}
}

const SITE := {"id":ID, "overgrowth":true, "area":AREA, "lane":LOADING_LANE, "doors":DOORS, "titles":TITLES,
	"stock":STOCK, "inventory":"mill_stock", "surveys":"mill_surveyed", "title":"textile mill"}
