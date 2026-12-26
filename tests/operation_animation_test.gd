extends SceneTree
const OperationView = preload("res://scripts/operation_view.gd")
var failures := 0
var checks := 0

func check(ok: bool, label: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(label)

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var w := WorldState.new()
	w.needs_enabled = false
	w.research.cheat_unlock_all = true
	var b := BuildingData.new()
	b.kind = "kiln"
	b.current_recipe = "kiln"
	b.id = 99
	b.tile = Vector2i(20,20)
	b.quarter_turns = 1
	w.buildings.append(b)
	var worker := SettlerData.new()
	worker.id = 10
	worker.job = "Work"
	worker.workplace_id = b.id
	worker.position = Definitions.tile_center(b.work_tiles()[0])
	w.settlers.append(worker)
	var view := OperationView.new()
	root.add_child(view)
	var visual := Node3D.new()
	root.add_child(visual)
	visual.position = b.world_position()
	visual.rotation.y = -PI/2
	b.inventory_buffers.heat = 3. # Fired by an oven against it.
	w.stock.clay = 0
	w._tick()
	check(b.operation_starts == 0 and not b.operation_working, "Missing clay leaves the kiln idle")
	w.stock.clay = 36
	w._tick()
	check(b.operation_starts == 1 and b.operation_working, "First productive tick starts the kiln")
	var record = WorldSnapshot.new(w).get_building(b.id)
	view.sync(record, visual, .5)
	check(view.active.has(b.id), "A published start reaches the renderer")
	if view.active.has(b.id):
		var clip: Dictionary = view.active[b.id]
		check(is_equal_approx(clip.material.get_shader_parameter("pose"), 19.*.5/3.5), "Playback follows real seconds")
		check(clip.sprite.global_position.is_equal_approx(visual.to_global(OperationView.PROFILES.kiln[1])), "Effect at kiln chimney")
		view.sync(record, visual, 0)
		check(is_equal_approx(clip.age,.5), "Pause freezes the dissolve")
	view.sync(record, visual, 3.)
	check(view.active.is_empty(), "Clip ends at 3.5 seconds")
	w._tick()
	view.sync(b, visual, .1)
	check(b.operation_starts == 1 and view.active.is_empty(), "Continuing a batch leaves the clip finished")
	var saved := BuildingData.from_dict(JSON.parse_string(JSON.stringify(b.to_dict())))
	saved.note_recipe_work()
	check(saved.operation_starts == 0, "Reloading the same batch does not replay its start")
	b.progress = Definitions.RECIPES.kiln.duration - 1
	w._tick()
	check(b.batches == 1 and b.operation_starts == 1, "Completion is distinct from a start")
	w._tick()
	check(b.operation_starts == 2, "First productive tick of the next batch starts again")
	view.sync(b, visual, .1)
	b.enabled = false
	w._tick()
	view.sync(b, visual, .1)
	check(not b.operation_working and view.active.is_empty(), "Disabling a machine cuts off its effect")
	b.enabled = true
	w._tick()
	check(b.operation_starts == 2, "Resuming the reserved batch does not trigger a new start")
	w.set_recipe(b, "make_charcoal")
	w._tick()
	check(b.operation_starts == 3, "A different recipe starts its own clip")
	view.sync(b, visual, .1)
	view.prune({})
	check(view.active.is_empty() and view.seen.is_empty(), "Demolition clears active and observed state")
	var pump = preload("res://scripts/pump_factory.gd").create()
	visual.add_child(pump)
	var lever := pump.find_child("LeverAssembly", true, false) as Node3D
	var piston := pump.find_child("Piston", true, false) as Node3D
	check(lever != null and piston != null, "Complete pump linkage in the installed model")
	if lever != null and piston != null:
		var parked := lever.transform
		var rod := piston.position
		b.kind = "pump"
		b.operation_working = true
		view.sync(b, visual, .8)
		check(not lever.transform.is_equal_approx(parked) and piston.position.y < rod.y, "Lever raises the grips and pushes the piston down")
		view.sync(b, visual, 2.7)
		check(lever.transform.is_equal_approx(parked) and piston.position.is_equal_approx(rod), "Pump parks after its second stroke")
	print("OPERATION_ANIMATION_TEST: %d checks, %d failures" % [checks, failures])
	quit(1 if failures else 0)
