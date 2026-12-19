extends RefCounted
## Three independent survey points along the supermarket frontage.
const ID := 23
const AREA := Rect2i(64,77,13,9)
const SITE := {
	"id":ID, "area":AREA, "overgrowth":true, "title":"supermarket",
	"lane":Rect2i(AREA.position+Vector2i(5,9),Vector2i(1,9)),
	"doors":{"tins":2,"household":7,"dry_goods":10},
	"titles":{"tins":"Tinned food","household":"Household supplies","dry_goods":"Dry groceries"},
	"stock":{
		"tins":{"preserved_meat":48,"preserved_fish":42,"cooked_food":20},
		"household":{"cleaning_products":60,"toiletries":40},
		"dry_goods":{"rice":72,"flour":38}
	},
	"inventory":"supermarket_stock", "surveys":"supermarket_surveyed",
	"woodland":Rect2i(54,85,8,12)
}
