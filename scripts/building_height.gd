extends RefCounted
## How tall each kind of building stands (metres): the height of the collider that picks
## it (world_view.gd), and what a hall's roof must clear (enclosures.gd).
static func of(kind: String, furnace_layout: int = 2) -> float:
	var height: float = 0.3 if kind == "bridge" else 4.3 if kind == "tent" else 9.0 if kind=="furnace" and furnace_layout!=1 else 8.0 if kind in ["exhaust_tower","furnace"] else 12.0 if kind == "exhaust_chimneys" else 4.0
	if kind in ["water_wheel","coking_furnace"]: height=5.3
	if kind=="retort": height=5.0
	if kind=="brick_retort": height=6.0
	if kind=="alloy_retort": height=7.5
	if kind=="burner_g1": height=4.5
	if kind in ["burner_g2","burner_g4"]: height=3.6
	if kind=="burner_g3": height=3.9
	if kind=="process_chamber_g2": height=7.0
	if kind in ["process_chamber_g3","process_chamber_g4"]: height=7.5
	if kind=="injection_lance": height=3.4
	if kind=="electric_injection_lance": height=4.5
	var routed: float=preload("res://scripts/module_routes.gd").hit_height(kind)
	if routed>0.0: height=routed
	return height
