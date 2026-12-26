extends RefCounted
const BridgeLayout = preload("res://scripts/bridge_layout.gd")
## How tall each kind of building stands (metres): the height of the collider that picks
## it (world_view.gd), and what a hall's roof must clear (enclosures.gd).
static func of(kind: String) -> float:
	if kind in Definitions.IRRIGATED_SITES or kind in Definitions.WATER_PIPES or kind in Definitions.TRAPS or Definitions.visitor_slots(kind)>0 or kind in Definitions.MEDICAL_STATIONS or kind in Definitions.WATCHTOWERS: return Definitions.BUILDING_TYPES[kind].hit_height
	if Definitions.ARMOURY_HEIGHTS.has(kind): return Definitions.ARMOURY_HEIGHTS[kind]
	if Definitions.FORTIFICATION_HEIGHTS.has(kind): return Definitions.FORTIFICATION_HEIGHTS[kind]
	var height: float = 0.3 if BridgeLayout.supports(kind) else 4.3 if kind == "tent" else 17.2 if kind=="apartment_g1" else 30.2 if kind=="furnace" else 22.0 if kind=="exhaust_tower" else 40.0 if kind == "exhaust_chimneys" else 4.0
	if kind in ["water_wheel","coking_furnace"]: height=5.3
	if kind=="retort": height=5.0
	if kind=="brick_retort": height=6.0
	if kind=="alloy_retort": height=7.5
	if kind=="burner_g1": height=4.5
	if kind in ["burner_g2","burner_g4"]: height=3.6
	if kind=="burner_g3": height=3.9
	if kind=="process_chamber": height=17.0 # The drum with its lid down; open it reaches 35 m.
	if kind=="process_chamber_g2": height=7.0
	if kind in ["process_chamber_g3","process_chamber_g4"]: height=7.5
	if kind=="injection_lance": height=11.6
	if kind=="carbon_feeder": height=11.1
	if kind=="heat_source": height=10.5
	if kind=="rudimentary_ventilation": height=11.1
	if kind=="casting_mould": height=10.5
	if kind=="cooling": height=9.0
	if kind=="electric_injection_lance": height=4.5
	var routed: float=preload("res://scripts/module_routes.gd").hit_height(kind)
	if routed>0.0: height=routed
	return height
