extends SceneTree
## Check the installed mine pair through normal placement, imported art and network discovery.
const Pit = "pit_development_g1"
const Sorter = "ore_sorter_g1"
const Industry = preload("res://scripts/industrial_modules.gd")
const Factory = preload("res://scripts/power_factory.gd")
const Site = preload("res://scripts/pit_development.gd")

var failures := 0

func check(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		push_error(message)

func _init() -> void:
	run.call_deferred()

func building(kind: String, tile: Vector2i, turn: int) -> BuildingData:
	var b := BuildingData.new()
	b.kind = kind
	b.tile = tile
	b.quarter_turns = turn
	return b

func inlet(b: BuildingData) -> Dictionary:
	for p in Industry.ports(b):
		if p.id == "mixed_in": return p
	return {}

func run() -> void:
	var menu = preload("res://scripts/build_catalog.gd").grouped_buildings()
	check(menu.extraction.has(Pit) and menu.extraction.has(Sorter), "Extraction menu")
	var pit_model = Factory.create(Pit)
	var sorter_model = Factory.create(Sorter)
	var slope_model = Factory.create(Pit, true)
	check(pit_model.get_node("FlatCut").visible and not pit_model.get_node("HillsideCut").visible, "Flat cut")
	check(slope_model.get_node("HillsideCut").visible and not slope_model.get_node("FlatCut").visible, "Hillside cut")
	root.add_child(pit_model)
	root.add_child(sorter_model)
	var anchor := Vector2i(30, 30)
	var hillside := {Vector2i(30,29): 0.5, Vector2i(31,29): 0.5}
	var terrain = Site.site(hillside, building(Pit, anchor, 0))
	check(terrain.slope and terrain.error.is_empty() and is_zero_approx(terrain.deck_y), "Uphill north face and level cart bench")
	check(not Site.site({anchor + Vector2i(1,2): 1.0}, building(Pit, anchor, 0)).error.is_empty(), "Keep the working floor clear")
	for turn in range(4):
		var outlet = Industry.ports(building(Pit, anchor, turn))[0]
		var sorter_tile: Vector2i = outlet.cell + outlet.direction - inlet(building(Sorter, Vector2i.ZERO, turn)).cell
		for pit_first in [true, false]:
			var world := WorldState.new()
			var pit: BuildingData
			var sorter: BuildingData
			if pit_first:
				pit = world.place_building(Pit, anchor, turn, true)
				sorter = world.place_building(Sorter, sorter_tile, turn, true)
			else:
				sorter = world.place_building(Sorter, sorter_tile, turn, true)
				pit = world.place_building(Pit, anchor, turn, true)
			check(pit != null and sorter != null, "Place adjacent pair at turn %d" % turn)
			if pit == null or sorter == null: continue
			world.industry.rebuild(world)
			check(world.industry.connected(world, pit, "raw_ore_out") == sorter, "Pit to sorter")
			check(world.industry.connected(world, sorter, "mixed_in") == pit, "Sorter to pit")
			pit_model.position = pit.world_position()
			sorter_model.position = sorter.world_position()
			pit_model.rotation.y = -turn * PI / 2
			sorter_model.rotation.y = pit_model.rotation.y
			var discharge = pit_model.find_child("Port_raw_ore_out", true, false).global_position
			var intake = sorter_model.find_child("Port_mixed_in", true, false).global_position
			check(discharge.distance_to(outlet.position) < .001 and discharge.distance_to(intake) < .001, "Imported mouths align at turn %d" % turn)
			var restored := BuildingData.from_dict(pit.to_dict())
			check(restored.kind == Pit and restored.tile == anchor and restored.quarter_turns == turn, "Restored pit placement")
			sorter.tile += outlet.direction
			world.industry.rebuild(world)
			check(world.industry.connected(world, pit, "raw_ore_out") == null, "One-tile gap breaks link")
	pit_model.free()
	sorter_model.free()
	slope_model.free()
	print("Pit / sorter placement, terrain, imported ports and network in both orders at four rotations. Failures: ", failures)
	quit(1 if failures else 0)
