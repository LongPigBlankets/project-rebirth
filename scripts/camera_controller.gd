extends Node3D
## Owns the camera, its orbit state, and mouse/trackpad/keyboard navigation.
var camera := Camera3D.new()
var target := Vector3(100, 0, 99)
var yaw: float = 0.3
var tilt: float = 0.85
var distance: float = 90.0
var input_blocked := false
var height_sampler: Callable

func _ready() -> void:
	camera.name = "Camera"
	camera.fov = 42
	camera.near = 0.1
	camera.far = 3200.0
	add_child(camera)
	update_camera()

func _process(delta: float) -> void:
	var focus := get_viewport().gui_get_focus_owner()
	if not input_blocked and not (focus is LineEdit or focus is TextEdit):
		var movement := Vector2.ZERO
		if Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP): movement.y -= 1
		if Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN): movement.y += 1
		if Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT): movement.x -= 1
		if Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT): movement.x += 1
		if Input.is_physical_key_pressed(KEY_Q): yaw += delta * 0.8
		if Input.is_physical_key_pressed(KEY_E): yaw -= delta * 0.8
		pan(movement * delta * distance * (2.8 if Input.is_physical_key_pressed(KEY_SHIFT) else 0.35))
	update_camera()

func pan(amount: Vector2) -> void:
	target += Vector3(cos(yaw), 0, -sin(yaw)) * amount.x + Vector3(sin(yaw), 0, cos(yaw)) * amount.y
	target.x = clampf(target.x, Definitions.Extent.CORNER.x+1, Definitions.Extent.CORNER.x+9999)
	target.z = clampf(target.z, Definitions.Extent.CORNER.y+1, Definitions.Extent.camera_limit(target.x))

func survey(at:Vector2,bearing:float,angle:float,range_m:float) -> void:
	target=Vector3(at.x,0.0,at.y)
	yaw=bearing
	tilt=angle
	distance=range_m
	pan(Vector2.ZERO)
	update_camera()

func handle_input(event: InputEvent) -> void:
	if input_blocked: return
	if event is InputEventMagnifyGesture:
		distance = clampf(distance / maxf(event.factor, 0.01), 14, 820)
	elif event is InputEventPanGesture:
		if event.shift_pressed:
			yaw -= event.delta.x * 0.025
			tilt = clampf(tilt + event.delta.y * 0.025, 0.10, 1.45)
		else: pan(event.delta * distance * 0.015)
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP: distance = maxf(14, distance * pow(0.9, event.factor))
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN: distance = minf(820, distance / pow(0.9, event.factor))
	elif event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_MIDDLE):
		yaw -= event.relative.x * 0.006
		tilt = clampf(tilt + event.relative.y * 0.004, 0.10, 1.45)
	update_camera()

func update_camera() -> void:
	if height_sampler.is_valid(): target.y=maxf(Definitions.Extent.SEA_LEVEL,height_sampler.call(target))
	camera.position = target + Vector3(sin(yaw) * cos(tilt), sin(tilt), cos(yaw) * cos(tilt)) * distance
	if height_sampler.is_valid(): camera.position.y=maxf(camera.position.y,maxf(Definitions.Extent.SEA_LEVEL,float(height_sampler.call(camera.position)))+2.0)
	camera.near=clampf(distance/750.0,0.1,1.0)
	if camera.is_inside_tree(): camera.look_at(target)
