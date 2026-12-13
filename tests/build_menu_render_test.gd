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
	expect(groups.keys()==["housing","storage","amenities","extraction","production","transport","defence"],"Seven sections including Defence")
	expect(groups.housing==["tent","housing_g2","housing_g3","housing_g4","housing_g5","dense_housing_g1","dense_housing_g2","dense_housing_g3"],"Housing offers the five houses and all three apartment grades")
	expect(groups.storage==["storage"],"Storage contains only storage")
	expect(groups.amenities==["campfire","oven","medical_station","latrine"],"Amenities includes medical care and sanitation")
	expect(groups.defence==["trap","palisade","fortification","watchtower","armoury"],"Defence contains five requested structures")
	expect(groups.extraction==["pump","digsite","mine_control_g1","mine_control_g2","mine_control_g3","mine_control_g4","pit_development_g1","shaft_development_g1","shaft_depth_works_g1","underground_ventilation_g1","quarry_development_g1","block_handling_g1","block_processing_station_g1","survey_and_assay_g1","survey_and_assay_g2","survey_and_assay_g3","tunnel_support_g1","quarry_wall_support_g1","rehabilitation_yard_g1","ore_sorter_g1","ore_sorter_g2","ore_sorter_g3","concentrate_beneficiation_g1","concentrate_beneficiation_g2","concentrate_beneficiation_g3","mine_waste_handling_g1","haulage_loadout_g1"],"Extraction includes the mining modules")
	expect(groups.transport.is_empty(),"Transport is deliberately empty")
	expect("bridge" in groups.production,"Everything else, including bridge, is in Production")
	var all: Array=[]
	for list in groups.values(): all.append_array(list)
	expect(all.size()==Definitions.BUILDINGS.size(),"Every building appears once")
	for id in Definitions.BUILDINGS: expect(all.count(id)==1,"No duplicate/missing entry: "+id)
	var app=load("res://scenes/main.tscn").instantiate(); root.add_child(app); app.speed=0
	app._set_build_panel(true)
	var menu=app.build_panel.get_node("BuildCatalogue")
	await settle()
	expect(menu.active_section=="housing" and menu.sections.housing.content.visible,"Housing opens by default")
	var bottom=app.ui.get_node("BottomBar")
	expect(app.build_panel.size.y<=80.1,"Entire build menu is at most 80px tall")
	expect(bottom.size.y<=52.1,"Bottom bar is compact")
	expect(absf(app.build_panel.get_global_rect().get_center().x-app.ui.get_global_rect().get_center().x)<1,"Build menu is horizontally centred")
	expect(menu.building_scroll.get_global_rect().end.y<=menu.category_scroll.get_global_rect().position.y,"Buildings sit above categories")
	expect(app.build_panel.get_global_rect().end.y<bottom.get_global_rect().position.y,"Categories sit above bottom bar")
	for section in menu.sections.values(): expect(menu.category_scroll.get_global_rect().encloses(section.header.get_global_rect()),"All category buttons fit: "+section.title)
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("/private/tmp/rebirth-build-menu-housing.png")
	menu.sections.amenities.header.pressed.emit(); await settle()
	expect(menu.sections.amenities.content.visible and not menu.sections.housing.content.visible,"Accordion switches sections")
	menu.place_buttons.oven.pressed.emit()
	expect(app.build_kind=="oven","Place button chooses correct building")
	expect(not app.state.placement_error("oven",Vector2i(54,42),0).is_empty(),"Research restrictions remain enforced")
	app.build_kind=""
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("/private/tmp/rebirth-build-menu-amenities.png")
	menu.sections.transport.header.pressed.emit(); await settle()
	expect(menu.sections.transport.content.visible and menu.sections.transport.count==0,"Empty Transport section can be opened")
	menu.sections.transport.header.pressed.emit(); await settle()
	expect(menu.active_section.is_empty(),"Clicking open heading collapses it")
	menu.sections.production.header.pressed.emit(); await settle()
	expect(menu.right_arrow.disabled==false,"Production overflow exposes a next arrow")
	menu.right_arrow.pressed.emit(); await settle()
	expect(app.build_scroll.scroll_horizontal>0,"Production list scrolls horizontally")
	expect(app.build_panel.size.y<=80.1,"Long building list never increases menu height")
	menu.place_buttons.heat_source.pressed.emit()
	expect(app.build_kind=="heat_source","Production includes industrial modules")
	app._set_build_panel(false); app._set_build_panel(true)
	expect(menu.active_section=="production","Reopening retains selected section")
	app.build_kind=""
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("/private/tmp/rebirth-build-menu-production.png")
	print("BUILD_MENU_TEST: %d checks, %d failures"%[checks,failures])
	app.queue_free(); await process_frame; quit(1 if failures else 0)
