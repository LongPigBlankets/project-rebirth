extends RefCounted
## Idle-only work; explicit player orders always take precedence.

static func update(world, s: SettlerData) -> void:
	if s.combat.engaged: return
	world.support.auto_visit(world,s)
	if s.inside_building>=0 or world.Access.hold(world,s): return
	if s.manual_wait or s.eating or not s.need_task.is_empty(): return
	if s.auto_task == "cook":
		var station = world.get_building(s.workplace_id)
		var viable: bool = world.usable_building(station)
		if viable:
			var recipe := Definitions.recipe_for(station.kind,station.current_recipe)
			viable = "cooking" in recipe.tags and can_cook(world,recipe)
		if cooked_total(world)>0 or not viable:
			world.assign(s,"Idle")
		else: return
	if s.auto_task in ["fire","tent"]:
		s.job = "Idle"
	if s.job != "Idle": return
	if not s.path.is_empty() and s.auto_task.is_empty(): return
	if s.carried_amount>0:
		var destination: Dictionary = world._delivery_target(s,true)
		if destination.get("mode") in ["storage","cart"]:
			s.job = "Haul"
			s.auto_task = "haul"
		return
	var store: Dictionary = world._delivery_target(s,true)
	if store.get("mode") in ["storage","cart"] and not world.navigation.get_id_path(Definitions.world_tile(s.position),store.tile).is_empty():
		var piles: Array = world.ground_goods.duplicate()
		piles.sort_custom(func(a,b): return s.position.distance_squared_to(Definitions.tile_center(a.cell))<s.position.distance_squared_to(Definitions.tile_center(b.cell)))
		for pile in piles:
			if pile.quantity<1 or world.pickup_capacity(s,pile)<=0: continue
			var reserved := false
			for person in world.settlers:
				if person!=s and person.loose_target==int(pile.id): reserved=true
			if not reserved and world.assign_pickup(s,pile.id,false): return
	if cooked_total(world)<=0:
		for building in world.prioritized_buildings():
			if building.kind not in Definitions.KITCHENS and building.kind!="kiln": continue
			if not world.usable_building(building): continue
			# Only borrow a kiln the player has explicitly switched to cooking.
			if building.kind=="kiln" and "cooking" not in Definitions.RECIPES.get(building.current_recipe,{}).get("tags",[]): continue
			if building.mode!="production": continue
			var occupied := false
			for person in world.settlers:
				if person.workplace_id==building.id: occupied=true
			if occupied: continue
			var choices: Array = Definitions.BUILDING_TYPES[building.kind].allowed_recipes
			if building.kind=="kiln" or building.progress>0 or building.current_recipe=="butcher_wild_game":
				choices=[building.current_recipe]
			for recipe_id in choices:
				var recipe: Dictionary = Definitions.RECIPES.get(recipe_id,{})
				if "cooking" not in recipe.get("tags",[]) or not can_cook(world,recipe): continue
				if world.assign(s,"Work",building.id):
					world.set_recipe(building,recipe_id)
					s.auto_task="cook"
					return
	var desired := "fire" if DataSchema.number(s.health_components.get("warmth"),1)<1 else "tent"
	for kind in (["campfire","tent"] if desired=="fire" else ["tent"]):
		for b in world.buildings:
			if b.kind!=kind or not world.usable_building(b): continue
			var anchor: Vector3 = b.world_position() if kind=="campfire" else Definitions.tile_center(b.entrance_tile())
			if s.auto_task==desired:
				if kind=="campfire" and s.position.distance_to(anchor)<5.0:
					s.path.clear()
					return
				if not s.path.is_empty(): return
				if Definitions.world_tile(s.position) not in b.entry_tiles() and s.position.distance_to(anchor)<(5.0 if kind=="campfire" else 7.0):
					return
			# Give each idle person their own nearby standing point, not one doorway.
			for offset_index in range(32):
				var angle := (s.id+offset_index)*2.39996
				var radius := 2.0+float(offset_index%(4 if kind=="campfire" else 7))*0.7
				var point: Vector3 = anchor+Vector3(cos(angle),0,sin(angle))*radius
				var tile := Definitions.world_tile(point)
				if kind!="campfire" and tile in b.entry_tiles(): continue
				var reserved := false
				for other in world.settlers:
					if other==s or other.inside_building>=0: continue
					if other.position.distance_to(Definitions.tile_center(tile))<1.0 or (not other.path.is_empty() and other.path[-1].distance_to(Definitions.tile_center(tile))<1.0): reserved=true
				if not reserved and world.command_move(s,tile,false):
					s.auto_task=desired
					s.activity="Staying by the fire" if desired=="fire" else "Staying by the tent"
					return

static func can_cook(world,recipe: Dictionary) -> bool:
	for input in recipe.consumes:
		if DataSchema.number(world.stock.get(input.good))<input.qty: return false
	return true

static func cooked_total(world) -> float:
	var total := 0.0
	for good in Definitions.PREPARED_FOODS: total+=DataSchema.number(world.stock.get(good))
	return total
