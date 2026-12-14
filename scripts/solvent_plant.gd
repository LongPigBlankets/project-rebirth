extends RefCounted
## Survey the three areas along the collapsed south wall.
const ID := 17
const AREA := Rect2i(95,51,13,10)
const LOADING_LANE := Rect2i(AREA.position+Vector2i(6,10),Vector2i(1,9))
const TITLES := {"mixers":"Mixing vessels","pigment":"Pigment stores","service":"Service bay"}
const DOORS := {"mixers":6,"pigment":3,"service":10}
const STOCK := {
	"mixers":{"solvent":2500},
	"pigment":{"pigment":500},
	"service":{"lubricant":800,"diesel":200}
}
const SITE := {"id":ID,"overgrowth":true,"area":AREA,"lane":LOADING_LANE,"doors":DOORS,"titles":TITLES,
	"stock":STOCK,"inventory":"solvent_plant_stock","surveys":"solvent_plant_surveyed","title":"solvent blending plant"}
