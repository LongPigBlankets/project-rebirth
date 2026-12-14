extends RefCounted
## Lorries park between the western containment wall and the pump island.
const ID := 18
const AREA := Rect2i(50,-8,20,13)
const LOADING_LANE := Rect2i(AREA.position+Vector2i(10,7),Vector2i(1,9))
const TITLES := {"tanks":"Tank enclosure","canopy":"Loading canopy","shed":"Pump shed"}
const DOORS := {"tanks":Vector2i(7,10),"canopy":Vector2i(12,10),"shed":Vector2i(18,13)}
const STOCK := {
	"tanks":{"diesel":6000},
	"canopy":{"kerosene":1500},
	"shed":{"lubricant":500}
}
const SITE := {"id":ID,"overgrowth":true,"area":AREA,"lane":LOADING_LANE,"doors":DOORS,"titles":TITLES,
	"stock":STOCK,"inventory":"tank_farm_stock","surveys":"tank_farm_surveyed","title":"fuel tank farm"}
