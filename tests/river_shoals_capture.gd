extends SceneTree
## Close and wide views of the regional channels, plus the open ford.
const Swash=preload("res://scripts/swash.gd")
const VIEWS:=[
	["shallows_live",4047,357,-.74,20.,.61],
	["riverside",4040,351,.44,39.,.29],
	["outflow",1566,-9688,.27,256.,.42],
	["fan",1619,-9732,-.02,243.,.64],
	["banks",4052,351,.39,52.,.35],
	["pool",4050,355,1.6,33.,.41],
	["mouth_low",1625,-9672,-.26,158.,.29],
	["basin",1590,-9652,-.08,450.,.58],
	["creek",465,2554,-.13,89.,.37],
	["coastal_surf",-400,-8886,.55,76.,.29],
	["coastline",1620,-9610,.81,498.,.34],
	["channel",1573,-9610,-.31,147.,.23],
	["bridge",45,98,.83,59.,.52],
	["mill",46,86,-.3,37.,.48],
	["valley_river",50,81,1.1,31.,.65],
	["sandbar",1760,-9701,.31,126.,.57],
	["foreshore",1781,-9706,-.49,235.,.82],
	["hook",1775,-9668,.7,282.,.61],
	["lagoon",1781,-9666,-.6,317.,.78],
	["delta_lip",1690,-9630,-.25,575.,.86],
	["tidal",1685,-9665,.04,620.,1.08],
	["western_bay",-3355,-8450,.35,540.,.87],
	["east_inlet",3655,-8805,-.35,490.,.78],
	["distributary",486,-9338,.13,480.,.86],
	["small_west",38,-8898,-.12,345.,.90],
	["centre_west",995,-9410,.05,410.,.84],
	["centre_east",2310,-9670,.22,410.,.84],
	["spit",2800,-9070,.62,435.,.91],
	["harbour",1617,-9710,-.39,397.,.56],
	["shoal",4048,355,1.5,47.,.32],
	["pines",1881,4476,1.2,85.,.32],
	["inland",4047,357,.58,102.,.51],
	["gravel_live",1738,-5808,.65,30.,.39],
	["westmouth",474,-9436,-.31,287.,.55],
	["mouth",1580,-9710,.43,231.],
	["estuary",1580,-9640,-.21,480.],
	["surf",-420,-8910,.92,198.],
	["fork",1670,-9050,.2,440.],
	["bar",4047,357,.61,42.],
	["stones",4047,357,-.74,20.],
	["current",1881,4476,1.2,62.],
	["stream",464,2553,1.1,88.],
	["shallows",1983,8486,-.85,53.],
	["main",1823,4446,1.65,102.],
	["bend",2820,4780,-1.1,515.],
	["bank",4060,350,.3,236.],
	["water",4060,350,.58,104.],
	["river",1990,-560,1.3,315.],
	["inlet",1277,-6401,.2,125.],
	["rapids",740,-5689,-1.18,57.],
	["ford",1871,9121,.32,248.],
	["branch",2620,4756,.3,59.],
	["gravel",1738,-5808,.65,30.],
	["delta",1400,-8430,.47,625.],
	["valley",465,2554,.55,230.],
]

func _init() -> void:
	run.call_deferred()

func run() -> void:
	if OS.get_cmdline_user_args().has("tides"):
		root.mode=Window.MODE_WINDOWED
		root.size=Vector2i(1600,900)
		root.content_scale_size=root.size
		root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	for child in app.get_children():
		if child is CanvasLayer: child.visible=false
	var w:WorldState=app.simulation._world
	w.elapsed=12.*3600.
	# Exercise the same temporary activation as an intake on the sampled bar.
	for tile in [Vector2i(2023,178)-Definitions.Extent.ORIGIN/2,Vector2i(869,-2904)-Definitions.Extent.ORIGIN/2]:
		w._rivers.withdraw(w,tile,.002)
	for i in 20: w.advance(120.)
	app.view.lighting.rain_override=0.
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_lighting(1)
	var args:=OS.get_cmdline_user_args()
	var movie:=args.has("movie")
	var tides:=args.has("tides")
	if movie or tides:
		app.set_process(false)
		app.set_physics_process(false)
	for view in VIEWS:
		if args.size()>1 and not args.has(view[0]): continue
		var point:=Vector2(view[1],view[2])
		if not view[0] in ["bridge","mill"]: point=Definitions.Extent.placed(point)
		# Repeat the woodland survey viewpoints for direct bank comparisons.
		var tilt:=.93 if view[4]>75. else .69
		if view[0] in ["bank","river","bend"]: tilt=.86
		if view[0]=="water": tilt=.57
		if view.size()>5: tilt=view[5]
		app.camera_controller.survey(point,view[3],tilt,view[4])
		for frame in 5:
			await process_frame
			RenderingServer.force_draw(false)
		print("River ",view[0]," ",point)
		if tides:
			await tide_views(app,args[0],view[0],movie)
			continue
		if movie:
			await clip(app,args[0],view[0])
			continue
		if root.get_texture().get_image().save_png(args[0].path_join(view[0]+".png"))!=OK:
			quit(1)
			return
	app.queue_free()
	await process_frame
	quit()

# Record four seconds of game-clock motion at 25 fps. Advance the same
# fixed simulation steps that normal playback publishes, between renders.
func clip(app,folder:String,label:String) -> void:
	var w:WorldState=app.simulation._world
	var start:=w.elapsed
	for i in 100:
		if i%5==0 and i>0:
			w.advance(120.)
			app.simulation.publish()
			app._sync_snapshot()
		app.view.update_lighting(1,start+i*Definitions.GAME_SECONDS_PER_REAL_SECOND/25.)
		await process_frame
		await RenderingServer.frame_post_draw
		var path:=folder.path_join("%s-%03d.jpg"%[label,i])
		if root.get_texture().get_image().save_jpg(path,.97)!=OK:
			quit(1)
			return
	app.simulation._world.advance(120.)

# Same noon lighting and camera throughout, with the water clock running
# from low to high at 5x. Stills also include the intermediate waterline.
func tide_views(app,folder:String,label:String,movie:bool) -> void:
	var count:=187 if movie else 3
	var phases:=["low","mean","high"]
	for i in count:
		var t:=Swash.TIDE_PERIOD*(.75+.5*i/(count-1))
		app.view.update_lighting(1,t)
		await process_frame
		RenderingServer.force_draw(false)
		var frame:=root.get_texture().get_image()
		if movie and frame.save_jpg(folder.path_join("%s-%03d.jpg"%[label,i]),.97)!=OK:
			quit(1)
			return
		var interval:=(count-1)/2
		if i%interval==0:
			var name:="%s-%s.png"%[label,phases[i/interval]]
			if frame.save_png(folder.path_join(name))!=OK:
				quit(1)
				return
