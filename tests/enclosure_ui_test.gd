extends SceneTree
## Halls in the game (main.gd, enclosure_view.gd): choosing the steel hall in the build
## menu, dragging its rectangle with the mouse over the preview, the hall standing,
## selected and cut away, closing when deselected, picking it by its roof, and taking it
## down from its inspector, which refunds it. A drag too small is refused with a reason.
## The view menu (view_menu.gd): the eye in the bottom left corner opens Show roofs and
## Show trees, both ticked; unticking them cuts every hall away (as H does, which the box
## follows) and hides every tree with its shade and picking; a click elsewhere closes it.
## Posters: the Structures section's Poster, pointed at the hall's south wall, hung with a
## click, listed in the hall's inspector and removed from there.
const Enclosures=preload("res://scripts/enclosures.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func settle(frames:int=4) -> void:
	for i in range(frames):
		await process_frame
		await physics_frame
func screen_of(app,tile:Vector2i) -> Vector2:
	var point:=Definitions.tile_center(tile)
	point.y=app.state.walking_surface_height(point)
	return app.camera.unproject_position(point)
func mouse(app,tile:Vector2i,pressed:bool) -> void:
	var event:=InputEventMouseButton.new()
	event.button_index=MOUSE_BUTTON_LEFT
	event.pressed=pressed
	event.position=screen_of(app,tile)
	app._unhandled_input(event)
func run() -> void:
	var app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	await settle()
	var world=app.simulation._world
	world.research.cheat_unlock_all=true
	world.apply_research()
	world.stock["brick"]=float(world.stock.get("brick",0.0))+300.0
	world.stock["iron"]=float(world.stock.get("iron",0.0))+300.0
	app.simulation.publish()
	app._sync_snapshot()
	# A clear 6 × 5 rectangle near the camp.
	var r:=Rect2i()
	for dy in range(-30,31,2):
		for dx in range(-30,31,2):
			var candidate:=Rect2i(world.depot+Vector2i(dx,dy),Vector2i(6,5))
			if r.has_area(): break
			if Enclosures.error(world,"steel_hall",candidate).is_empty(): r=candidate
	expect(r.has_area(),"There is room for a hall near the camp")
	if not r.has_area():
		finish(app)
		return
	var centre:=Vector3(r.position.x+r.size.x*0.5,0,r.position.y+r.size.y*0.5)*Definitions.TILE_SIZE
	app.camera_target=centre
	app.distance=60.0
	app.tilt=1.0
	app._update_camera()
	await settle()
	var brick:float=world.stock.brick
	var iron:float=world.stock.iron
	app._set_build_panel(true)
	app.build_panel.get_node("BuildCatalogue").enclosure_buttons.steel_hall.pressed.emit()
	expect(app.enclosure_kind=="steel_hall","The build menu's steel hall starts drawing a hall")
	# Too small: refused, with the reason.
	mouse(app,r.position,true)
	mouse(app,r.position,false)
	expect(world.enclosures.is_empty() and "at least" in app.notice.text,"A one-tile drag is refused: "+app.notice.text)
	expect(app.enclosure_kind=="steel_hall","The tool stays chosen after a refusal")
	# Press on one corner, drag to the other: the preview follows, then release.
	var far:=r.end-Vector2i.ONE
	mouse(app,r.position,true)
	expect(app.enclosure_anchor==r.position,"Pressing marks the first corner")
	app._update_enclosure_preview(screen_of(app,far))
	expect(app.view.preview.visible and app.view.preview.get_child_count()>=2*(r.size.x+r.size.y),"The preview outlines the hall (%d pieces)"%app.view.preview.get_child_count())
	expect("release to build" in app.build_hint.text and "6 × 5" in app.build_hint.text,"The hint gives its size and cost: "+app.build_hint.text)
	mouse(app,far,false)
	expect(world.enclosures.size()==1,"Releasing raises the hall")
	if world.enclosures.size()!=1:
		finish(app)
		return
	var id:=int(world.enclosures[0].id)
	expect(Enclosures.rect(world.enclosures[0])==r,"Over the dragged tiles (%s)"%str(Enclosures.rect(world.enclosures[0])))
	var bill:=Enclosures.cost("steel_hall",r)
	expect(is_equal_approx(world.stock.brick,brick-bill.brick) and is_equal_approx(world.stock.iron,iron-bill.iron),"It is paid for from storage")
	expect(app.selected_kind=="enclosure" and app.selected_id==id and app.enclosure_kind.is_empty(),"It is selected and the tool put away")
	await settle()
	expect(app.view.enclosure_view.halls.has(id) and app.view.enclosure_view.is_open(id),"Selected, it is cut away")
	app.selected_kind=""
	app.selected_id=-1
	await settle()
	expect(not app.view.enclosure_view.is_open(id) and app.view.enclosure_view.halls[id].roof.visible,"Deselected, its roof is back")
	await view_menu_checks(app,id)
	await poster_checks(app,id)
	# Clicking its roof picks the hall.
	app._pick(screen_of(app,Vector2i(r.position.x+r.size.x/2,r.position.y+r.size.y/2)))
	expect(app.selected_kind=="enclosure" and app.selected_id==id,"Clicking the roof selects the hall (%s %d)"%[app.selected_kind,app.selected_id])
	var take_down:Button=null
	for child in app.inspector.get_children():
		if child is Button and child.text=="Take down": take_down=child
	expect(take_down!=null,"Its inspector offers to take it down")
	if take_down!=null:
		take_down.pressed.emit()
		await settle()
		expect(world.enclosures.is_empty() and app.view.enclosure_view.halls.is_empty(),"Taken down, it is gone")
		expect(is_equal_approx(world.stock.brick,brick) and is_equal_approx(world.stock.iron,iron),"And refunded in full")
	finish(app)
func view_menu_checks(app,id:int) -> void:
	var menu=app.view_menu
	var eye:Button=menu.button
	var screen:Rect2=app.ui.get_global_rect()
	var corner:Rect2=eye.get_global_rect()
	expect(corner.position.x>screen.size.x*0.3 and corner.end.x<screen.size.x*0.5 and corner.end.y>screen.size.y*0.9 and eye.icon!=null,"The eye starts the tool row at the bottom (%s of %s)"%[corner,screen.size])
	eye.button_pressed=true
	await settle()
	expect(menu.visible and menu.roofs.text=="Show roofs" and menu.trees.text=="Show trees" and menu.roofs.button_pressed and menu.trees.button_pressed,"The eye opens Show roofs and Show trees, both ticked")
	expect(menu.get_global_rect().end.y<=corner.position.y and menu.get_global_rect().position.y>=0.0,"Above the eye (%s)"%menu.get_global_rect())
	menu.roofs.button_pressed=false
	await settle()
	expect(app.view.enclosure_view.is_open(id) and not app.roofs_shown,"Unticking Show roofs cuts every hall away")
	menu.roofs.button_pressed=true
	await settle()
	expect(not app.view.enclosure_view.is_open(id),"Ticking it puts the roofs back")
	var h:=InputEventKey.new()
	h.pressed=true
	h.keycode=KEY_H
	h.physical_keycode=KEY_H
	app._unhandled_input(h)
	await settle()
	expect(app.view.enclosure_view.is_open(id) and not menu.roofs.button_pressed,"H does the same, and the box follows")
	app._unhandled_input(h)
	await settle()
	expect(not app.view.enclosure_view.is_open(id) and menu.roofs.button_pressed,"H again puts them back")
	# Show trees.
	var shade:int=app.view.canopy.crowns.size()
	menu.trees.button_pressed=false
	await settle()
	var trees:=0
	var shown:=0
	var pickable:=0
	for r in app.state.resources:
		if r.good!="wood": continue
		trees+=1
		var node:Node3D=app.view.resource_nodes[r.id]
		if node.get_child(0).visible: shown+=1
		for body in node.find_children("*","StaticBody3D",true,false):
			if body.collision_layer!=0: pickable+=1
	expect(trees>0 and shown==0 and pickable==0 and app.view.canopy.crowns.is_empty(),"Unticking Show trees hides all %d trees, their shade and their picking (%d shown, %d pickable, %d crowns)"%[trees,shown,pickable,app.view.canopy.crowns.size()])
	menu.trees.button_pressed=true
	await settle()
	shown=0
	pickable=0
	var standing:=0
	for r in app.state.resources:
		if r.good!="wood": continue
		var node:Node3D=app.view.resource_nodes[r.id]
		if node.get_meta("available",false): standing+=1
		if node.get_child(0).visible: shown+=1
		for body in node.find_children("*","StaticBody3D",true,false):
			if body.collision_layer!=0: pickable+=1
	expect(shown==trees and pickable==standing and app.view.canopy.crowns.size()==shade,"Ticking it brings them back (%d shown, %d pickable of %d standing, %d of %d crowns)"%[shown,pickable,standing,app.view.canopy.crowns.size(),shade])
	menu.close_unless_on(screen.get_center())
	expect(not menu.visible and not eye.button_pressed,"A click elsewhere closes the menu")

func poster_checks(app,id:int) -> void:
	var world=app.simulation._world
	var Builder=preload("res://scripts/enclosure_builder.gd")
	app._set_build_panel(true)
	app.build_panel.get_node("BuildCatalogue").poster_button.pressed.emit()
	expect(app.poster_tool,"The Poster button starts hanging a poster")
	await settle()
	expect(not app.view.enclosure_view.is_open(id),"The halls stay closed while a poster is aimed")
	var spot:Transform3D=Builder.poster_transform(app.view.enclosure_view.halls[id].frame,{"face":"wall","side":[0,1],"at":0})
	var on_wall:=app.camera.unproject_position(spot.origin-spot.basis.z*(Builder.MOUNT-Builder.THICK*0.5)) as Vector2
	app._update_poster_preview(on_wall)
	expect(app.view.preview.visible and "south wall" in app.build_hint.text and "click to hang it" in app.build_hint.text,"Pointing at the south wall shows where it would hang: "+app.build_hint.text)
	var press:=InputEventMouseButton.new()
	press.button_index=MOUSE_BUTTON_LEFT
	press.pressed=true
	press.position=on_wall
	app._unhandled_input(press)
	var hall:Dictionary=Enclosures.get_hall(world,id)
	expect(hall.posters.size()==1 and hall.posters[0].face=="wall" and str(hall.posters[0].side)==str([0,1]) and hall.posters[0].at==0,"Clicking hangs it there (%s)"%str(hall.posters))
	expect(not app.poster_tool and app.selected_kind=="enclosure" and app.selected_id==id,"Then the hall is selected")
	await settle()
	var remove:Button=null
	for button in app.inspector.find_children("*","Button",true,false):
		if button.text=="Remove poster": remove=button
	expect(remove!=null,"Its inspector lists the poster")
	if remove!=null:
		remove.pressed.emit()
		expect(Enclosures.get_hall(world,id).posters.is_empty(),"And removes it")
	app.selected_kind=""
	app.selected_id=-1
	await settle()

func finish(app) -> void:
	print("ENCLOSURE_UI_TEST: %d checks, %d failures"%[checks,failures])
	app.queue_free()
	await process_frame
	quit(1 if failures else 0)
