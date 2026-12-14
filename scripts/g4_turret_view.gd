extends Node3D
const TurretSlot = preload("res://scripts/data/g4_turret_slot.gd")
const FRAME := Color("434d49")
const SAGE := Color("84988a")
const GOLD := Color("e0ae54")
const INSET := Color("263833")

var current: Node3D
var picking_body: StaticBody3D

func setup(view, b) -> void:
	name = "TurretSlot"
	position = Vector3(0, 2.25, -1.56)
	view.cylinder(self, .91, .08, Vector3.UP * .04, FRAME, .86)
	view.cylinder(self, .79, .025, Vector3.UP * .09, GOLD)
	view.cylinder(self, .70, .03, Vector3.UP * .11, INSET)
	sync(view, b)

func sync(view, b) -> void:
	var installed := TurretSlot.occupied(b)
	if picking_body != null:
		picking_body.collision_layer = 1 if b.hp > 0 else 0
	if current != null:
		if (current.name == &"AutomatedTurret") == installed:
			return
		picking_body = null
		remove_child(current)
		current.queue_free()
	var module := Node3D.new()
	module.name = "AutomatedTurret" if installed else "Vacant"
	add_child(module)
	current = module
	if not installed:
		view.box(module, Vector3(.75, .018, .14), Vector3.UP * .13, Color("ebe5cd"))
		view.box(module, Vector3(.14, .018, .75), Vector3.UP * .132, Color("ebe5cd"))
		return
	# A stylised sentry pod with a dark wraparound visor.
	view.cylinder(module, .63, .30, Vector3.UP * .27, SAGE, .49)
	view.cylinder(module, .43, .20, Vector3.UP * .50, FRAME)
	view.cylinder(module, .51, .24, Vector3.UP * .69, SAGE, .78)
	view.cylinder(module, .75, .33, Vector3.UP * .97, INSET)
	view.cylinder(module, .79, .25, Vector3.UP * 1.26, SAGE, .60)
	view.cylinder(module, .57, .055, Vector3.UP * 1.41, FRAME, .52)
	for x in [-.64, .64]:
		view.box(module, Vector3(.22, .49, .58), Vector3(x, .98, 0), FRAME)
	for z in [-.72, .72]:
		view.box(module, Vector3(.40, .105, .06), Vector3(0, .97, z), GOLD)
	picking_body = view._collider(module, Vector3(1.5, 1.32, 1.5), Vector3.UP * .78, "building", b.id)
	picking_body.collision_layer = 1 if b.hp > 0 else 0
