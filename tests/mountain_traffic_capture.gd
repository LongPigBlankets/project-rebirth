extends SceneTree
## Render an actual two-pickup meeting, including the wait and departure.
## Supply the capture folder after -- and optionally the dirt pass index.
const Land=preload("res://scripts/world_extent.gd")

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var args:=OS.get_cmdline_user_args()
	var road:Dictionary=Land.passes[int(args[1]) if args.size()>1 else 5]
	var app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	for child in app.get_children():
		if child is CanvasLayer: child.visible=false
	var w:WorldState=app.simulation._world
	w.elapsed=60.*3600.
	w.needs_enabled=false
	var a:SettlerData=w.settlers[0]
	var b:SettlerData=w.settlers[1]
	var ends:Array[Vector2i]=[(road.start-Vector2i.ONE)/2,(road.goal-Vector2i.ONE)/2]
	for i in 2:
		var s:SettlerData=w.settlers[i]
		w.teleport(s,Definitions.tile_center(ends[i]))
		var cart:=w.Carts.create(w,ends[i],"pickup")
		s.cart_id=cart.id
		s.driving=true
		cart.driver=s.id
		cart.fuel_metres=6000.
		if not w.Carts.order(w,cart,ends[1-i],false):
			quit(1)
			return
	var stage:=0
	var axis:=Vector2.ZERO
	var focus:=Vector2.ZERO
	var elapsed:=0.
	while elapsed<road.metres*15. and stage<3:
		var dt:=2. if a.position.distance_to(b.position)<48 else 60.
		w.Movement.advance(w,dt)
		elapsed+=dt
		var between:=Vector2(a.position.x-b.position.x,a.position.z-b.position.z)
		if stage==0 and between.length()<24.:
			axis=between.normalized()
		elif stage==1:
			if between.length()>6.1 or between.dot(axis)>=1.: continue
		elif stage==2:
			if between.dot(axis)>=-18.: continue
		else: continue
		focus=Vector2(a.position.x+b.position.x,a.position.z+b.position.z)*.5
		app.simulation.publish()
		app._sync_snapshot()
		app.view.update_lighting(1)
		app.view.update_people()
		app.camera_controller.survey(focus,atan2(axis.x,axis.y)+.68,.89,28. if stage==1 else 64.)
		for j in 7:
			await process_frame
			RenderingServer.force_draw(false)
		var path:=args[0].path_join("meeting%d.png"%stage)
		print("Survey ",stage," centres ",between.length()," at ",focus)
		if root.get_texture().get_image().save_png(path)!=OK:
			quit(1)
			return
		stage+=1
	app.queue_free()
	await process_frame
	quit(0 if stage==3 else 1)
