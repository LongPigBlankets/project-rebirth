extends RefCounted
## Idle-only work; explicit player orders always take precedence.

static func update(world, s: SettlerData) -> void:
	if s.combat.engaged: return
	world.support.auto_visit(world,s)
	if s.inside_building>=0 or world.Access.hold(world,s): return
	if s.manual_wait or s.eating or not s.need_task.is_empty(): return
	if s.auto_task == "cook":
		var oven = world.get_building(s.workplace_id)
		var viable: bool = world.usable_building(oven)
		if viable:
			for input in Definitions.recipe_for(oven.kind,oven.current_recipe).consumes:
				if DataSchema.number(world.stock.get(input.good))<input.qty: viable=false
		if cooked_total(world)>0 or not viable:
			world.assign(s,"Idle")
		else: return
	if s.auto_task in ["fire","tent","shack","house"]:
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
			if building.kind!="oven" or not world.usable_building(building) or not world.research.unlocked("oven"): continue
			var occupied := false
			for person in world.settlers:
				if person.workplace_id==building.id: occupied=true
			if occupied: continue
			for recipe_id in ["cook_mushrooms","cook_wild_game","cook_fish"]:
				var recipe: Dictionary = Definitions.recipe_for("oven",recipe_id)
				var possible := true
				for input in recipe.consumes:
					if DataSchema.number(world.stock.get(input.good))<input.qty: possible=false
				if possible and world.assign(s,"Work",building.id):
					world.set_recipe(building,recipe_id)
					s.auto_task="cook"
					return
	var desired := "fire" if DataSchema.number(s.health_components.get("warmth"),1)<1 else "tent"
	for kind in (["campfire","tent"] if desired=="fire" else ["tent"]):
		for b in world.buildings:
			if not world.usable_building(b): continue
			if kind=="tent" and world.Access.sleep_capacity(b)==0: continue
			if kind=="campfire" and b.kind!="campfire": continue
			var anchor: Vector3 = b.world_position() if kind=="campfire" else Definitions.tile_center(b.entrance_tile())
			var idle_task: String = {"housing_g2":"shack","housing_g3":"house","housing_g4":"house","housing_g5":"house","dense_housing_g1":"house","dense_housing_g2":"house","dense_housing_g3":"house"}.get(b.kind,desired) if desired=="tent" else desired
			if s.auto_task==idle_task:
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
					s.auto_task=idle_task
					s.activity="Staying by the "+idle_task
					return

static func cooked_total(world) -> float:
	var total := 0.0
	for good in ["cooked_mushrooms","cooked_meat","cooked_fish"]: total+=DataSchema.number(world.stock.get(good))
	return total
