extends RefCounted
## The two sliding-door bays share one south-facing vehicle approach.
const ID := 16
const AREA := Rect2i(74,-21,8,6)
const LOADING_LANE := Rect2i(AREA.position+Vector2i(4,6),Vector2i(1,9))
const TITLES := {"dry":"Dry sacks","drums":"Sealed drums"}
const DOORS := {"dry":3,"drums":5}
const STOCK := {
	"dry":{"industrial_salt":800,"alkali":450,"pigment":250},
	"drums":{"cleaning_products":300,"solvent":200}
}
const SITE := {"id":ID,"overgrowth":true,"area":AREA,"lane":LOADING_LANE,"doors":DOORS,"titles":TITLES,
	"stock":STOCK,"inventory":"chemical_store_stock","surveys":"chemical_store_surveyed","title":"chemical store"}
