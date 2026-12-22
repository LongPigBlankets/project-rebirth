extends RefCounted
## Surveyed underground fields are not surface resources. They can be built
## over, never gathered by hand, and retain depletion across site changes.
const Catalog=preload("res://scripts/data/catalog.gd")
const NAMES:={
	"brine":"Natural brine", "gas":"Natural gas", "helium_gas":"Helium-bearing gas",
	"crude_g1":"G1 heavy sour crude",
	"crude_g2":"G2 medium sour crude", "crude_g3":"G3 medium sweet crude", "crude_g4":"G4 light crude"
}
const PUMPS:=["pump","pump_g2","pump_g3"]

static func supports(kind:String) -> bool:
	return kind in Definitions.WELLHEADS or kind in PUMPS

static func accepts(kind:String,type:String) -> bool:
	if type=="brine": return kind in PUMPS
	if type=="gas" or type=="helium_gas": return kind=="oil_g2"
	return kind in Definitions.WELLHEADS

static func center(field:Dictionary) -> Vector3:
	return Definitions.tile_center(DataSchema.vector2i_value(field.center))

static func at_site(b) -> Dictionary:
	if not supports(b.kind): return {}
	var point:Vector3=b.world_position()
	for field in Catalog.rows("underground_fields"):
		if not accepts(b.kind,field.type): continue
		var offset:=center(field)-point
		if offset.x*offset.x+offset.z*offset.z<=field.radius_m*field.radius_m:
			return field
	return {}

static func left(world,field:Dictionary) -> int:
	return maxi(0,int(field.batches)-int(world.production_state.get("draw/"+field.id,0)))

# A pump intake reaches three tiles from its footprint. The northern
# shoreline is terrain data, separate from the fresh-water tile dictionary.
static func near_sea(b) -> bool:
	if b.kind not in PUMPS: return false
	var reach:=Rect2i(b.tile,b.footprint()).grow(3).intersection(Definitions.Extent.REGION)
	if not reach.has_area(): return false
	# Sea extends north from shore(x), so only the northern edge needs testing.
	for x in range(reach.position.x,reach.end.x):
		if Definitions.Extent.sea(Vector2i(x,reach.position.y)): return true
	return false

static func fresh_water(world,b) -> bool:
	var reach:=Rect2i(b.tile,b.footprint()).grow(3)
	for x in range(reach.position.x,reach.end.x):
		for y in range(reach.position.y,reach.end.y):
			if preload("res://scripts/water/river_reach.gd").wet(world,Vector2i(x,y)): return true
	return false

static func site_issue(world,b,spec:Dictionary) -> String:
	if spec.has("deposit"): return reason(world,b,spec.deposit)
	if spec.get("coastal",false) and not near_sea(b): return "Requires a sea coast within 3 tiles"
	return ""

static func reason(world,b,type:String) -> String:
	var field:=at_site(b)
	if field.get("type")!=type: return "Requires a %s deposit under site centre"%NAMES[type]
	if left(world,field)==0: return "Depleted · "+NAMES[type]
	return ""

static func draw(world,b) -> void:
	var field:=at_site(b)
	var key:String="draw/"+field.id
	world.production_state[key]=int(world.production_state.get(key,0))+1

static func summary(world,field:Dictionary) -> String:
	return "%s · %d batches left"%[NAMES[field.type],left(world,field)]

static func default_order(b) -> String:
	var field:=at_site(b)
	for id in Definitions.BUILDING_TYPES[b.kind].allowed_recipes:
		var spec:Dictionary=Definitions.RECIPES[id].production
		if not field.is_empty() and spec.get("deposit")==field.type: return id
		if spec.get("coastal",false) and near_sea(b): return id
	return b.current_recipe

static func placement_hint(world,kind:String,tile:Vector2i) -> String:
	var b:=BuildingData.new()
	b.kind=kind
	b.tile=tile
	var field:=at_site(b)
	if not field.is_empty(): return summary(world,field)
	if near_sea(b): return "Sea coast · concentrate seawater"
	var nearest:Dictionary={}
	var distance:=INF
	for site in Catalog.rows("underground_fields"):
		if not accepts(kind,site.type) or left(world,site)==0: continue
		var d:=center(site).distance_squared_to(b.world_position())
		if d<distance:
			nearest=site
			distance=d
	if nearest.is_empty(): return "No remaining surveyed deposits"
	return "Nearest %s at %d, %d"%[NAMES[nearest.type],nearest.center[0],nearest.center[1]]
