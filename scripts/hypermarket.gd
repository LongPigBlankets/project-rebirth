extends RefCounted
## The loading dock at the east end has separate equipment and parts stock.
const ID := 24
const AREA := Rect2i(36,12,24,16)
const SITE := {
	"id":ID, "area":AREA, "overgrowth":true, "title":"hypermarket",
	"lane":Rect2i(AREA.position+Vector2i(10,16),Vector2i(1,9)),
	"doors":{"bulk":4,"drinks":15,"essentials":18,"receiving":22},
	"titles":{"bulk":"Bulk food","drinks":"Beverages","essentials":"General merchandise","receiving":"Receiving dock"},
	"stock":{
		"bulk":{"grains":180,"vegetable_oil":60,"cooked_rice":30},
		"drinks":{"bottled_water":200},
		"essentials":{"clothing":80,"bandage":60,"battery":40},
		"receiving":{"piping":80,"electrical_components":90,"compressor":6,"motor":4}
	},
	"inventory":"hypermarket_stock", "surveys":"hypermarket_surveyed",
	"woodland":Rect2i(62,13,4,14)
}
