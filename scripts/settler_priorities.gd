extends RefCounted
## Idle-only work; explicit player orders always take precedence.

# One serial decision pass. Build each index on demand and publish each
# settler's new claims before the next settler chooses.
class Reservations:
	var ready:=false
	var remaining:=PackedInt32Array()
	var staged:=false
	var counts: Dictionary={}
	var _jobs_ready:=false
	var claims:Dictionary={}
	var staff:Dictionary={}
	var _kitchens_ready:=false
	var _kitchens:Array[BuildingData]=[]
	var _rests:Dictionary={}
	var _open:Dictionary={}
	var _ranks:Variant=null

	# Include indoor settlers and count duplicate claims separately. Only
	# active fields count here, as in the original assignment scans.
	func _job(s:SettlerData,delta:int) -> void:
		if s.loose_target>=0: claims[s.loose_target]=claims.get(s.loose_target,0)+delta*s.pickup_units
		var workplace:=int(s.suspended_task.get("workplace",s.workplace_id))
		if workplace>=0: staff[workplace]=staff.get(workplace,0)+delta

	func prepare_jobs(world,current:SettlerData) -> void:
		if _jobs_ready: return
		_jobs_ready=true
		if world._core!=null:
			world._core.index_jobs(world,current,self)
			return
		for other in world.settlers:
			if other!=current: _job(other,1)

	func kitchens(world) -> Array[BuildingData]:
		if not _kitchens_ready:
			_kitchens_ready=true
			for building in world.prioritized_buildings():
				if building.kind in Definitions.KITCHENS or (building.kind=="kiln" and "cooking" in Definitions.RECIPES.get(building.current_recipe,{}).get("tags",[])):
					if world.usable_building(building) and building.mode=="production":
						_kitchens.append(building)
		return _kitchens

	# Buildings and walkability are fixed for this one priority pass.
	# Standing reservations are still read live after each assignment.
	func rest_sites(world,kind:String) -> Array:
		if not _rests.has(kind):
			var sites:=[]
			var buildings:Array=world.buildings
			if world._lookup.sites_ready:
				buildings=world._lookup.campfires if kind=="campfire" else world._lookup.tents
			for b:BuildingData in buildings:
				if b.kind!=kind or not world.usable_building(b): continue
				var anchor:=b.world_position() if kind=="campfire" else Definitions.tile_center(b.entrance_tile())
				sites.append({"anchor":anchor,"entries":b.entry_tiles()})
			_rests[kind]=sites
		return _rests[kind]

	# The piles a building sets down are as urgent as the building.
	func rank(world,pile:Dictionary) -> int:
		if _ranks==null: _ranks=world.Priorities.urgent(world)
		return world.Priorities.pile_rank(_ranks,pile)

	func open_tile(world,tile:Vector2i) -> bool:
		if not _open.has(tile): _open[tile]=world.walkable(tile)
		return _open[tile]

	func _mark(point: Vector3,delta: int) -> void:
		var tile:=Definitions.world_tile(point)
		# At 2 m per tile at most one centre can be strictly within 1 m.
		if point.distance_to(Definitions.tile_center(tile))<1.0:
			counts[tile]=counts.get(tile,0)+delta

	func mark(s: SettlerData,delta: int) -> void:
		if _jobs_ready: _job(s,delta)
		if not ready or s.inside_building>=0: return
		_mark(s.position,delta)
		if not s.path.is_empty(): _mark(s.path[-1],delta)

	func prepare(world,current: SettlerData) -> void:
		if ready: return
		ready=true
		if world._core!=null:
			world._core.index_space(world,current,counts)
			return
		for other in world.settlers:
			if other!=current and other.inside_building<0:
				_mark(other.position,1)
				if not other.path.is_empty(): _mark(other.path[-1],1)

static func update(world, s: SettlerData, reservations: Reservations=null) -> void:
	if s.combat.engaged: return
	world.support.auto_visit(world,s)
	if s.inside_building>=0 or world.Access.hold(world,s): return
	if s.manual_wait or s.eating or not s.need_task.is_empty(): return
	if s.job=="Cart":
		world.Carts.choose_load(world,s)
		return
	if s.auto_task=="cook" and not release_cook(world,s): return
	if s.auto_task in ["fire","tent"]:
		s.job = "Idle"
	if s.job != "Idle": return
	if not s.path.is_empty() and s.auto_task.is_empty(): return
	if s.carried_amount>0:
		deliver(world,s)
		return
	choose(world,s,reservations)

static func release_cook(world,s:SettlerData) -> bool:
	var station = world.get_building(s.workplace_id)
	var viable: bool = world.usable_building(station)
	if viable:
		var recipe := Definitions.cached_recipe(station.kind,station.current_recipe)
		viable = "cooking" in recipe.tags and can_cook(world,recipe)
	if cooked_total(world)>0 or not viable:
		world.assign(s,"Idle")
	else: return false
	return true

static func deliver(world,s:SettlerData) -> void:
	var destination: Dictionary = world._delivery_target(s,true)
	if destination.get("mode") in ["storage","cart"]:
		s.job = "Haul"
		s.auto_task = "haul"

static func choose(world,s:SettlerData,reservations:Reservations) -> void:
	if reservations==null: reservations=Reservations.new()
	if not world.ground_goods.is_empty() and try_pickup(world,s,reservations): return
	if try_cook(world,s,reservations): return
	rest(world,s,reservations,"fire" if DataSchema.number(s.health_components.get("warmth"),1)<1 else "tent")

static func try_cook(world,s:SettlerData,reservations:Reservations) -> bool:
	if cooked_total(world)<=0:
		for building in reservations.kitchens(world):
			reservations.prepare_jobs(world,s)
			if s.workplace_id==building.id or reservations.staff.get(building.id,0)>0: continue
			var choices: Array = Definitions.BUILDING_TYPES[building.kind].allowed_recipes
			if building.kind=="kiln" or building.progress>0:
				choices=[building.current_recipe]
			for recipe_id in choices:
				var recipe: Dictionary = Definitions.RECIPES.get(recipe_id,{})
				if "cooking" not in recipe.get("tags",[]) or not can_cook(world,recipe): continue
				if world.assign(s,"Work",building.id):
					world.set_recipe(building,recipe_id)
					s.auto_task="cook"
					return true
	return false

# A preview changes only a private reservation count. It may be superseded
# by cooking, pickups or services when the real priorities run in order.
static func rest(world,s:SettlerData,reservations:Reservations,desired:String,preview:Variant=null) -> void:
	for kind in (["campfire","tent"] if desired=="fire" else ["tent"]):
		var offsets:=PackedVector3Array()
		# Residents of the mine apartments wait at their own door.
		var home:BuildingData=world.Restoration.home(world,s) if kind=="tent" else null
		var sites:Array=reservations.rest_sites(world,kind) if home==null else \
			[{"anchor":Definitions.tile_center(home.entrance_tile()),"entries":home.entry_tiles()}]
		for site in sites:
			var anchor:Vector3=site.anchor
			if s.auto_task==desired:
				if kind=="campfire" and s.position.distance_to(anchor)<5.0:
					if preview==null: s.clear_path()
					return
				if not s.path.is_empty(): return
				if Definitions.world_tile(s.position) not in site.entries and s.position.distance_to(anchor)<(5.0 if kind=="campfire" else 7.0):
					return
			reservations.prepare(world,s)
			# Reuse each person's exact offsets across sites of this kind. Add
			# the anchor before rounding so negative coordinates keep their tile.
			for offset_index in range(32):
				if offset_index==offsets.size():
					var angle:=(s.id+offset_index)*2.39996
					var radius:=2.0+float(offset_index%(4 if kind=="campfire" else 7))*0.7
					offsets.append(Vector3(cos(angle),0,sin(angle))*radius)
				var tile:=Definitions.world_tile(anchor+offsets[offset_index])
				if kind!="campfire" and tile in site.entries: continue
				if reservations.counts.get(tile,0)>0 or not reservations.open_tile(world,tile): continue
				if preview!=null:
					var origin:=Definitions.world_tile(s.position)
					if not world.navigation.region.has_point(origin) or not world.navigation.region.has_point(tile): return
					if not world.navigation.connected_if_known(origin,tile): continue
					preview.append(Vector2i(world.navigation._id(origin),world.navigation._id(tile)))
					reservations.counts[tile]=reservations.counts.get(tile,0)+1
					return
				if world.command_move(s,tile,false):
					s.auto_task=desired
					s.activity="Staying by the fire" if desired=="fire" else "Staying by the tent"
					return

static func try_pickup(world,s:SettlerData,reservations:Reservations) -> bool:
	reservations.prepare_jobs(world,s)
	var piles:Array=world.ground_goods.duplicate()
	piles.sort_custom(func(a,b):
		var one:=reservations.rank(world,a); var two:=reservations.rank(world,b)
		return one<two if one!=two else s.position.distance_squared_to(Definitions.tile_center(a.cell))<s.position.distance_squared_to(Definitions.tile_center(b.cell)))
	for pile in piles:
		if pile.quantity<1 or int(pile.quantity)<=reservations.claims.get(pile.id,0) or world.pickup_capacity(s,pile)<=0: continue
		if world.assign_pickup(s,pile.id,false): return true
	return false

## Buildings with a priority of their own, and the ground around them where their goods lie.
static func urgent(world) -> Array:
	return world.buildings.filter(func(b): return b.priority!=BuildingData.NORMAL).map(func(b): return [Rect2i(b.tile,b.footprint()).grow(2),b.priority])
static func pile_rank(ranks:Array,pile:Dictionary) -> int:
	var best:=-1
	for row in ranks:
		if row[0].has_point(pile.cell): best=row[1] if best<0 else mini(best,row[1])
	return BuildingData.NORMAL if best<0 else best

static func can_cook(world,recipe: Dictionary) -> bool:
	for input in recipe.consumes:
		if DataSchema.number(world.stock.get(input.good))<input.qty: return false
	return true

static func cooked_total(world) -> float:
	var total := 0.0
	for token in world.stock:
		if world.stock[token]>0 and world.Inventory.good(token) in Definitions.PREPARED_FOODS: total+=world.stock[token]
	return total
