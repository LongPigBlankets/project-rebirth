extends SceneTree
## Halls in the game (main.gd, enclosure_view.gd): choosing the steel hall in the build
## menu, dragging its rectangle with the mouse over the preview, the hall standing,
## selected and cut away, closing when deselected, H hiding every roof, picking it by its
## roof, and taking it down from its inspector, which refunds it. A drag too small is
## refused with a reason.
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
	app._set_roofs(false)
	await settle()
	expect(app.view.enclosure_view.is_open(id) and "Show roofs" in app.roofs_toggle.text,"H hides every roof")
	app._set_roofs(true)
	await settle()
	expect(not app.view.enclosure_view.is_open(id),"And shows them again")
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
func finish(app) -> void:
	print("ENCLOSURE_UI_TEST: %d checks, %d failures"%[checks,failures])
	app.queue_free()
	await process_frame
	quit(1 if failures else 0)
