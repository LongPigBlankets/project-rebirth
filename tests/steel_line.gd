extends RefCounted
## Gives a test's Process Chamber its molten iron: a Basic Furnace to the west, joined by two sections of Molten Metal
## Channel. `chamber` is the chamber's tile, unturned.
static func iron(w,chamber: Vector2i,held: float=0.) -> BuildingData:
	var furnace:BuildingData=w.place_building("furnace",chamber+Vector2i(-14,-6),0,true)
	if furnace==null: push_error("The furnace has no room: "+w.placement_error("furnace",chamber+Vector2i(-14,-6),0,-1,true)); return null
	for x in [-4,-2]:
		if w.place_building("molten_channel_g1",chamber+Vector2i(x,4),1,true)==null: push_error("The iron channel has no room")
	stoke(furnace)
	if held>0.: furnace.inventory_buffers.molten_hematite=held
	return furnace
## Heat enough for any test, as if a Heat Source had stood beside the furnace for weeks.
static func stoke(furnace) -> void: furnace.inventory_buffers["heat@3"]=100000.
## The Coolant Tank of the same works, standing against its Cooling.
static func coolant(w,chamber: Vector2i) -> BuildingData:
	var tank:BuildingData=w.place_building("coolant_tank_g1",chamber+Vector2i(-16,27),0,true)
	tank.inventory_buffers.water=500.
	return tank
