extends SceneTree
const Menu=preload("res://scripts/build_catalog.gd")
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func settle() -> void:
	for i in range(8): await process_frame
func run() -> void:
	var groups:=Menu.grouped_buildings()
	expect(groups.keys()==["housing","storage","amenities","extraction","production","structures","transport","defence"],"Eight sections including Structures and Defence")
	expect(groups.structures.is_empty(),"Structures holds halls, not buildings")
	expect(groups.housing==["tent"],"Housing contains only tent")
	expect(groups.storage==["storage","storage_g2","storage_g3","storage_g4","loose_store_g1","loose_store_g2","loose_store_g3","loose_store_g4","pallet_store_g1","mixed_store_g1","mixed_store_g2","gas_storage_g1","gas_storage_g2","gas_storage_g3","frozen_storage_g1","frozen_storage_g2","coolant_tank_g1","coolant_tank_g2","coolant_tank_g3","coolant_tank_g4","liquid_storage_g1","liquid_storage_g2","liquid_storage_g3","liquid_storage_g4"],"Storage lists dry, loose, palletised, gas, frozen, coolant and liquid grades in order")
	expect(groups.amenities==["campfire","improvised_kitchen","kitchen","food_hall","medical_station","medical_station_g2","medical_station_g3","latrine","public_toilets","public_toilets_g3"],"Amenities includes medical care and sanitation")
	expect(groups.defence==["trap","trap_g2","fortification","fortification_g2","fortification_g2_long",
		"fortification_g3","fortification_g3_tower","fortification_g4","fortification_g4_tower",
		"watchtower","watchtower_g2","watchtower_g3","watchtower_g4","armoury","armoury_g2","armoury_g3","armoury_g4"],"Defence includes all fortification variants")
	expect(groups.extraction==["pump","water_pipe","water_pipe_elbow","hot_water_pipe","hot_water_pipe_elbow","steam_pipe","steam_pipe_elbow","garden_g1","garden_g2","garden_g3","garden_g4","digsite"],"Extraction includes water supply and gardens")
	expect(groups.transport.is_empty(),"Transport is deliberately empty")
	expect("bridge" in groups.production,"Everything else, including bridge, is in Production")
	var all: Array=[]
	for list in groups.values(): all.append_array(list)
	expect(all.size()==Definitions.BUILDINGS.size(),"Every building appears once")
	for id in Definitions.BUILDINGS: expect(all.count(id)==(0 if id=="apartment_g1" else 1),"No duplicate/missing entry: "+id)
	var app=load("res://scenes/main.tscn").instantiate(); root.add_child(app); app.speed=0
	app._set_build_panel(true)
	var menu=app.build_panel.get_node("BuildCatalogue")
	await settle()
	expect(menu.active_section=="housing" and menu.sections.housing.content.visible,"Housing opens by default")
	var bottom=app.ui.get_node("BottomBar")
	expect(app.build_panel.size.y<=176,"The construction strip is at most 176px tall (%.0f)"%app.build_panel.size.y)
	expect(bottom.size.y<=56,"The tool row is compact (%.0f)"%bottom.size.y)
	expect(absf(app.build_panel.get_global_rect().get_center().x-app.ui.get_global_rect().get_center().x)<1,"Build menu is horizontally centred")
	expect(menu.category_scroll.get_global_rect().end.y<=menu.building_scroll.get_global_rect().position.y,"Categories sit above their buildings")
	expect(app.build_panel.get_global_rect().end.y<bottom.get_global_rect().position.y,"The strip sits above the tool row")
	for section in menu.sections.values(): expect(menu.category_scroll.get_global_rect().encloses(section.header.get_global_rect()),"All category buttons fit: "+section.title)
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("/private/tmp/rebirth-build-menu-housing.png")
	menu.sections.defence.header.pressed.emit(); await settle()
	for kind in Definitions.WATCHTOWERS:
		menu.place_buttons[kind].pressed.emit()
		expect(app.build_kind==kind,kind+" button places matching grade")
		app.build_kind=""
	menu.sections.extraction.header.pressed.emit(); await settle()
	for kind in Definitions.GARDENS+Definitions.WATER_PIPES:
		menu.place_buttons[kind].pressed.emit()
		expect(app.build_kind==kind,"Place "+kind+" through the build menu")
		app.build_kind=""
	menu.sections.amenities.header.pressed.emit(); await settle()
	expect(menu.sections.amenities.content.visible and not menu.sections.housing.content.visible,"Accordion switches sections")
	menu.place_buttons.improvised_kitchen.pressed.emit()
	expect(app.build_kind=="improvised_kitchen","Place button chooses correct building")
	expect(not app.state.placement_error("improvised_kitchen",Vector2i(54,42),0).is_empty(),"Research restrictions remain enforced")
	app.build_kind=""
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("/private/tmp/rebirth-build-menu-amenities.png")
	menu.sections.structures.header.pressed.emit(); await settle()
	expect(menu.sections.structures.content.visible and menu.sections.structures.count==2 and menu.enclosure_buttons.has("steel_hall") and menu.poster_button!=null,"Structures offers the steel hall and posters")
	menu.poster_button.pressed.emit()
	expect(app.poster_tool and app.enclosure_kind.is_empty(),"The poster button starts hanging a poster")
	app._cancel_build()
	menu.enclosure_buttons.steel_hall.pressed.emit()
	expect(app.enclosure_kind=="steel_hall" and app.build_kind.is_empty(),"The hall button starts drawing a hall")
	app._cancel_build()
	expect(app.enclosure_kind.is_empty(),"Cancelling stops drawing it")
	menu.sections.transport.header.pressed.emit(); await settle()
	expect(menu.sections.transport.content.visible and menu.sections.transport.count==0,"Empty Transport section can be opened")
	menu.sections.transport.header.pressed.emit(); await settle()
	expect(menu.active_section.is_empty(),"Clicking open heading collapses it")
	menu.sections.production.header.pressed.emit(); await settle()
	expect(menu.right_arrow.disabled==false,"Production overflow exposes a next arrow")
	menu.right_arrow.pressed.emit(); await settle()
	expect(app.build_scroll.scroll_horizontal>0,"Production list scrolls horizontally")
	expect(app.build_panel.size.y<=176,"Long building list never increases menu height")
	menu.place_buttons.heat_source.pressed.emit()
	expect(app.build_kind=="heat_source","Production includes industrial modules")
	app._set_build_panel(false); app._set_build_panel(true)
	expect(menu.active_section=="production","Reopening retains selected section")
	app.build_kind=""
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("/private/tmp/rebirth-build-menu-production.png")
	print("BUILD_MENU_TEST: %d checks, %d failures"%[checks,failures])
	app.queue_free(); await process_frame; quit(1 if failures else 0)
