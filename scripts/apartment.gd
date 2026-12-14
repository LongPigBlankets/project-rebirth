extends RefCounted
## A five-storey walk-up. Survey the frontage from west to east.
const ID := 19
const AREA := Rect2i(31,84,11,6)
const LOADING_LANE := Rect2i(AREA.position+Vector2i(5,6),Vector2i(1,9))
const TITLES := {"flats":"West flats","services":"Building services","kitchens":"East kitchens"}
const DOORS := {"flats":2,"services":5,"kitchens":8}
const STOCK := {
	"flats":{"fabric":32,"clothing":18,"toiletries":10},
	"services":{"wire":50,"piping":30,"electrical_components":10},
	"kitchens":{"preserved_vegetables":20,"bottles":12,"cleaning_products":10,"window_hardware":8}
}
const SITE := {"id":ID,"overgrowth":true,"area":AREA,"lane":LOADING_LANE,"doors":DOORS,"titles":TITLES,
	"stock":STOCK,"inventory":"apartment_stock","surveys":"apartment_surveyed","title":"apartment block"}

# Both high-rises have a 22 × 14 m footprint. Save keys are per site so the
# two buildings can be surveyed, salvaged and restored independently.
const TOWER_ID := 20
const GARDEN_ID := 21
const TOWER_AREA := Rect2i(26,65,11,7)
const GARDEN_AREA := Rect2i(82,34,11,7)
const TOWER := {
	"foundation_good":"concrete_block",
	"id":TOWER_ID,"overgrowth":true,"area":TOWER_AREA,
	"lane":Rect2i(TOWER_AREA.position+Vector2i(5,7),Vector2i(1,9)),
	"doors":DOORS,"titles":{"flats":"West balconies","services":"Lift core","kitchens":"East kitchens"},
	"stock":{
		"flats":{"fabric":60,"clothing":42,"toiletries":18},
		"services":{"wire":95,"piping":60,"electrical_components":35},
		"kitchens":{"preserved_vegetables":35,"bottles":25,"cleaning_products":16,"window_hardware":14}
	},
	"inventory":"tower_stock","surveys":"tower_surveyed","title":"apartment tower"
}
const GARDEN := {
	"foundation_good":"concrete_block",
	"id":GARDEN_ID,"overgrowth":true,"area":GARDEN_AREA,
	"lane":Rect2i(GARDEN_AREA.position+Vector2i(5,7),Vector2i(1,9)),
	"doors":DOORS,"titles":{"flats":"Garden wing","services":"Building services","kitchens":"Tower kitchens"},
	"stock":{
		"flats":{"fabric":46,"clothing":24,"sawn_lumber":20},
		"services":{"wire":65,"piping":56,"electrical_components":19},
		"kitchens":{"preserved_fruit":34,"bottles":26,"cleaning_products":18,"window_hardware":12}
	},
	"inventory":"garden_tower_stock","surveys":"garden_tower_surveyed","title":"roof garden apartments"
}
