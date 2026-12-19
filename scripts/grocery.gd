extends RefCounted
## Neighbourhood grocer. Stock belongs to the two window displays.
const ID := 22
const AREA := Rect2i(82,58,6,5)
const SITE := {
	"id":ID, "area":AREA, "overgrowth":true, "title":"neighbourhood grocery",
	"lane":Rect2i(AREA.position+Vector2i(3,5),Vector2i(1,9)),
	"doors":{"preserves":1,"pantry":4},
	"titles":{"preserves":"Preserves","pantry":"Pantry shelves"},
	"stock":{
		"preserves":{"preserved_fruit":24,"preserved_vegetables":16},
		"pantry":{"sugar":24,"tea_and_coffee":12,"bottles":24,"bread":10}
	},
	"inventory":"grocery_stock", "surveys":"grocery_surveyed"
}
