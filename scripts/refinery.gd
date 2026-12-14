extends RefCounted
## Two banks of plant flank a six-tile north–south lorry route.
const ID := 15
const AREA := Rect2i(85,-37,30,24)
const LOADING_LANE := Rect2i(AREA.position+Vector2i(15,11),Vector2i(1,9))
const BLOCKS: Array[Rect2i] = [
	Rect2i(AREA.position,Vector2i(12,24)),
	Rect2i(AREA.position+Vector2i(18,0),Vector2i(12,22))
]
const TITLES := {
	"tanks":"Tank enclosure",
	"columns":"Process towers",
	"blending":"Blending hall",
	"maintenance":"Maintenance bay",
	"electrical":"Electrical room",
	"dispatch":"Dispatch dock"
}
const DOORS := {
	"tanks":Vector2i(12,20), "columns":Vector2i(12,9),
	"blending":Vector2i(17,4), "maintenance":Vector2i(12,3),
	"electrical":Vector2i(17,14), "dispatch":Vector2i(17,19)
}
const STOCK := {
	"tanks":{"diesel":8000},
	"columns":{"kerosene":2000,"piping":1000},
	"blending":{"solvent":2500},
	"maintenance":{"lubricant":1500,"moving_parts":950,"motor":40,"compressor":10},
	"electrical":{"wire":1500,"electrical_components":500},
	"dispatch":{"alkali":800,"industrial_salt":900,"pigment":300}
}
const SITE := {"id":ID, "overgrowth":true, "area":AREA, "lane":LOADING_LANE, "doors":DOORS, "titles":TITLES,
	"stock":STOCK, "inventory":"refinery_stock", "surveys":"refinery_surveyed", "title":"oil refinery"}

# Keep deposit indices and amounts stable in both generated maps and previous saves.
# Only move trees into free cells of the neighbouring forest. Leave a developed
# site alone if it cannot be cleared in full or a worker is harvesting there.
static func clear_site(world) -> bool:
	var trees := []
	var used := {}
	for resource in world.resources:
		used[resource.cell] = true
		if AREA.has_point(resource.cell) and resource.quantity>0:
			if resource.good!="wood": return false
			trees.append(resource)
	if trees.is_empty(): return true
	for person in world.settlers:
		if trees.any(func(tree): return tree.id==person.resource_id): return false
		used[Definitions.world_tile(person.position)] = true
	for cache in world.caches: used[DataSchema.vector2i_value(cache.location)] = true
	for pile in world.ground_goods: used[pile.cell] = true
	for cart in world.frontier.carts: used[Definitions.world_tile(world.Carts.position(cart))] = true
	var spots := []
	for y in range(-35,-3):
		for x in range(118,124):
			var tile := Vector2i(x,y)
			if used.has(tile) or world.water_tiles.has(tile): continue
			# Keep paths and the existing cache approach free.
			if x%4==0 or y%4==0 or tile.distance_to(Vector2i(115,-15))<4: continue
			if world.buildings.any(func(b): return Rect2i(b.tile,b.footprint()).grow(1).has_point(tile)): continue
			if world.enclosures.any(func(h): return world.Enclosures.rect(h).grow(1).has_point(tile)): continue
			spots.append(tile)
	if spots.size()<trees.size(): return false
	# Disperse the moved trees without advancing the map generation RNG.
	spots.sort_custom(func(a,b): return hash(a)<hash(b))
	for i in trees.size(): trees[i].cell=spots[i]
	return true
