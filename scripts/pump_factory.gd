extends RefCounted
## Approved timber force-pump tower. Water and mechanisms are visual rest poses;
## production, source selection and hauling remain owned by the existing pump simulation.
const MODEL_PATH="res://assets/buildings/water_pump/pump.glb"
const GRIP_HEIGHT=1.08
const GRIP_DIAMETER=0.065
static func create() -> Node3D:
	var pump:Node3D=load(MODEL_PATH).instantiate()
	pump.name="DetailedWaterPump"
	configure(pump)
	return pump
static func configure(node:Node) -> void:
	preload("res://scripts/retort_factory.gd").configure(node,"civic")
