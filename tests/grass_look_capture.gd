extends SceneTree
## Captures the meadow grass from fixed review cameras, and optionally times it, so
## grass changes can be compared like for like. Environment variables (all optional):
##   GRASS_LOOK_OUT      output folder under res://test-results/grass-look/ (default current)
##   GRASS_LOOK_VIEWS    comma-separated view names (default: all)
##   GRASS_LOOK_LIGHTING lighting look id from lighting_looks.gd (default: the game's)
##   GRASS_LOOK_HOUR     hour of day (default 10)
##   GRASS_LOOK_DAY      day of the game, from 0 (the cloud follows it: weather.gd; 0 and 1
##                       are sunny, 2 has scattered cloud, 3 is cloudy, 4 has full cloud)
##   GRASS_LOOK_RAIN     rain: a number from 0 (the default, dry) to 1 forces that much, with
##                       full cloud and wet ground; "weather" follows the seed's rain spells
##   GRASS_LOOK_WEATHER_SEED the seed that picks the rain spells (default 0)
##   GRASS_LOOK_TIMING   "1" times each view with the grass shown and hidden, alternating
##   GRASS_LOOK_SUBJECT  what timing shows and hides: "grass" (default), "bushes" or "trees" (every
##                       resource visual, nearly all of them trees). With trees, a config may
##                       set "tree_shade":false (no tree shadows), "tree_far":true (far
##                       meshes at every distance), "tree_range" (metres), "tree_fade":true
##                       (dither between levels), "leaf_unshaded":true or "leaf_turn"
##                       (radians leaf cards may turn toward the viewer; 0 for none)
##   GRASS_LOOK_ROUNDS   timing rounds per view (default 6)
##   GRASS_LOOK_FRAMES   frames per timing sample (default 30)
##   GRASS_LOOK_JSON     optional path for the timing results
##   GRASS_LOOK_SET      one JSON config (as below) applied before capturing
##   GRASS_LOOK_PLACE    "kind@x,y[,turns];..." finished buildings placed first (tiles)
##   GRASS_LOOK_STEEL_MILL "1" builds the steel mill cheat's roofed mill (cheats.gd); the
##                       "mill-*" views aim at its hall
##   GRASS_LOOK_POSTERS  "1" hangs posters on the steel mill: its east roof slope and south wall
##   GRASS_LOOK_ROOFS    "hidden" cuts every hall away (the view menu's Show roofs, or H)
##   GRASS_LOOK_TREES_SHOWN "0" hides every tree (the view menu's Show trees)
##   GRASS_LOOK_UI       "1" keeps the game's interface on screen, with the view menu open
##   GRASS_LOOK_RUN      game hours to simulate before capturing (settlers walk, paths wear)
##   GRASS_LOOK_ENV      JSON of environment switches applied after the look, e.g.
##                       {"ssao":false,"ssil":false,"msaa":0,"taa":true,"soft_shadows":4,
##                       "sun_shadows":false,"hide":["RiverMist"]} (hide: terrain children),
##                       "no_cast":["Bushes"] (terrain children still drawn, casting no
##                       shadow; shadow-only casters are hidden), "sun_energy":0 (sky light
##                       only), "cloud_overlay":false (standard materials take no cloud
##                       shadows, cloud_shade.gd), "debug_draw":
##                       "pssm_splits" (or "lighting", "ssao", "unshaded": Godot's views)
##   GRASS_LOOK_SEASON   "autumn,leaf_fall" for the broadleaves (tree_library.gd set_season)
##   GRASS_LOOK_LEAF_TURN radians leaf cards may turn toward the viewer (0: as grown)
##   GRASS_LOOK_LIGHT    JSON of lighting_controller.gd variables to try, e.g.
##                       {"fill":1.2,"gold_band":[0.1,0.42]} (arrays of two or three become
##                       vectors); {"weather":[0.7]} gives every day the same cloud cover
##   GRASS_LOOK_LEAF     JSON of leaf material uniforms to try, e.g. {"translucency":0.5}
##   GRASS_LOOK_BARK     JSON of bark material uniforms to try
##   GRASS_LOOK_GROUND   JSON of ground material uniforms to try
##   GRASS_LOOK_CUBE     a colour cube (assets/looks/lut_<name>.png) for the look's day
##   GRASS_LOOK_BUSHES   "gallery": every bush kind's three variants in a row, a row per
##                       kind (x 181 to 189; squat at z -30, waist-high at -8, wispy at
##                       14, open meadow clear of trees), the planted bushes hidden, for
##                       the bushes-* views
##   GRASS_LOOK_TREES    "gallery": a row of every tree species grown in the open (z 74,
##                       oak at x 140 to fir at x 224) and a row grown in a stand behind
##                       it (z 90), for the trees-* views
##   GRASS_LOOK_CONFIGS  JSON list of grass_batch.gd settings to time against each other,
##                       e.g. [{"name":"base"},{"name":"no-shadow","cast_shadow":0}];
##                       arrays become Vector2/Vector3 (lod_bands: a list of pairs)
const VIEWS:={
	# A dry field east of the river at the closest zoom: oblique, low and steep.
	"meadow-close":{"target":Vector3(113,0,117),"distance":14.0,"yaw":0.28,"tilt":0.64},
	"meadow-low":{"target":Vector3(86,0,116),"distance":14.0,"yaw":0.9,"tilt":0.3},
	"meadow-top":{"target":Vector3(86,0,116),"distance":14.0,"yaw":0.3,"tilt":1.05},
	"meadow-mid":{"target":Vector3(100,0,110),"distance":35.0,"yaw":0.5,"tilt":0.7},
	# The game's opening camera, and wide views where grass is a few pixels tall.
	"strategy":{"target":Vector3(100,0,99),"distance":90.0,"yaw":0.3,"tilt":0.85},
	"overview":{"target":Vector3(50,0,105),"distance":180.0,"yaw":0.5,"tilt":0.7},
	"west-overview":{"target":Vector3(-60,0,150),"distance":110.0,"yaw":0.8,"tilt":0.75},
	# Turf at the water: the floodplain river, the exit cascade and the backswamp.
	"river-close":{"z":58.0,"distance":14.0,"yaw":0.9,"tilt":0.95},
	"west-cascade-low":{"target":Vector3(-87,0,196),"distance":18.0,"yaw":0.1,"tilt":0.2},
	"north-swamp":{"target":Vector3(120,0,-34),"distance":34.0,"yaw":0.45,"tilt":0.62},
	# Around buildings placed with GRASS_LOOK_PLACE="tent@54,49;storage@61,49;latrine@60,54".
	"camp-close":{"target":Vector3(116,0,104),"distance":16.0,"yaw":0.55,"tilt":0.62},
	"camp-mid":{"target":Vector3(116,0,104),"distance":40.0,"yaw":0.4,"tilt":0.85},
	# Trees: the GRASS_LOOK_TREES gallery, then real woods.
	"trees-row":{"target":Vector3(182,6,82),"distance":62.0,"yaw":3.26,"tilt":0.16},
	"trees-row-back":{"target":Vector3(182,6,82),"distance":62.0,"yaw":0.12,"tilt":0.16},
	"trees-top":{"target":Vector3(182,0,82),"distance":70.0,"yaw":0.4,"tilt":0.9},
	"trees-close":{"target":Vector3(147,5,74),"distance":26.0,"yaw":3.0,"tilt":0.2},
	# Crowns side on, at eye level: the oak and maple (near level), then the whole open row
	# from past the far level's range.
	"trees-side":{"target":Vector3(147,0,74),"distance":22.0,"yaw":3.14,"tilt":0.0,"look":6.0},
	"trees-side-birch":{"target":Vector3(175,0,74),"distance":22.0,"yaw":3.14,"tilt":0.0,"look":6.0},
	"trees-side-far":{"target":Vector3(182,0,74),"distance":70.0,"yaw":3.14,"tilt":0.0,"look":6.0},
	# The conifers at eye level: the open fir and spruce, near and from past the far level's range.
	"conifers-side":{"target":Vector3(217,0,74),"distance":26.0,"yaw":3.14,"tilt":0.0,"look":6.0},
	"conifers-far":{"target":Vector3(217,0,82),"distance":60.0,"yaw":3.14,"tilt":0.0,"look":6.0},
	"conifers-top":{"target":Vector3(220,0,82),"distance":45.0,"yaw":2.6,"tilt":0.9},
	# The bush gallery (GRASS_LOOK_BUSHES=gallery): each kind's row at eye height, and all
	# three rows from above.
	"bushes-squat":{"target":Vector3(185,0,-30),"distance":7.5,"yaw":3.14,"tilt":0.06,"look":0.45},
	"bushes-waist":{"target":Vector3(185,0,-8),"distance":7.5,"yaw":3.14,"tilt":0.06,"look":0.7},
	"bushes-wispy":{"target":Vector3(185,0,14),"distance":8.5,"yaw":3.14,"tilt":0.06,"look":1.1},
	"bushes-top":{"target":Vector3(185,0,-8),"distance":42.0,"yaw":2.9,"tilt":0.95},
	# A slow orbit round the maple and elm at eye level (does anything swim as it turns?).
	"orbit-0":{"target":Vector3(161,0,74),"distance":24.0,"yaw":2.84,"tilt":0.0,"look":6.0},
	"orbit-1":{"target":Vector3(161,0,74),"distance":24.0,"yaw":2.94,"tilt":0.0,"look":6.0},
	"orbit-2":{"target":Vector3(161,0,74),"distance":24.0,"yaw":3.04,"tilt":0.0,"look":6.0},
	"orbit-3":{"target":Vector3(161,0,74),"distance":24.0,"yaw":3.14,"tilt":0.0,"look":6.0},
	"orbit-4":{"target":Vector3(161,0,74),"distance":24.0,"yaw":3.24,"tilt":0.0,"look":6.0},
	"orbit-5":{"target":Vector3(161,0,74),"distance":24.0,"yaw":3.34,"tilt":0.0,"look":6.0},
	"orbit-6":{"target":Vector3(161,0,74),"distance":24.0,"yaw":3.44,"tilt":0.0,"look":6.0},
	"orbit-7":{"target":Vector3(161,0,74),"distance":24.0,"yaw":3.54,"tilt":0.0,"look":6.0},
	"woods-west":{"target":Vector3(24,0,110),"distance":60.0,"yaw":1.1,"tilt":0.55},
	"woods-north":{"target":Vector3(229,0,-26),"distance":60.0,"yaw":0.4,"tilt":0.7},
	# Wild flower drifts (grass_field.gd), each at its strongest in the open meadow.
	"flowers-daisy":{"target":Vector3(88,0,116),"distance":9.0,"yaw":0.5,"tilt":0.5},
	"flowers-campion":{"target":Vector3(78,0,104),"distance":9.0,"yaw":0.5,"tilt":0.5},
	"flowers-harebell":{"target":Vector3(180,0,84),"distance":9.0,"yaw":0.5,"tilt":0.5},
	"flowers-yarrow":{"target":Vector3(172,0,74),"distance":9.0,"yaw":0.5,"tilt":0.5},
	"flowers-trefoil":{"target":Vector3(82,0,98),"distance":9.0,"yaw":0.5,"tilt":0.5},
	"flowers-poppy":{"target":Vector3(72,0,106),"distance":9.0,"yaw":0.5,"tilt":0.5},
	"flowers-wide":{"target":Vector3(76,0,104),"distance":30.0,"yaw":0.9,"tilt":0.35},
	"flowers-willowherb":{"target":Vector3(160,0,104),"distance":9.0,"yaw":0.5,"tilt":0.35},
	"flowers-carrot":{"target":Vector3(84,0,116),"distance":9.0,"yaw":2.0,"tilt":0.4},
	"flowers-ragwort":{"target":Vector3(184,0,78),"distance":9.0,"yaw":0.5,"tilt":0.4},
	"flowers-hawkbit":{"target":Vector3(148,0,20),"distance":9.0,"yaw":0.5,"tilt":0.5},
	"ragwort-close":{"target":Vector3(183,0,81),"distance":3.5,"yaw":0.5,"tilt":0.5},
	"hawkbit-close":{"target":Vector3(151,0,23),"distance":3.5,"yaw":0.5,"tilt":0.5},
	# The tall flowers from the side, at eye height.
	"ragwort-low":{"target":Vector3(183,0.6,81),"distance":6.0,"yaw":0.5,"tilt":0.12},
	"willowherb-low":{"target":Vector3(160,0.6,104),"distance":6.0,"yaw":0.5,"tilt":0.12},
	# Low cameras looking far across the meadow: south over the map's edge to the hills,
	# east along the camp, and along a river bank.
	"low-south":{"target":Vector3(150,0,176),"distance":20.0,"yaw":3.14,"tilt":0.14},
	"low-east":{"target":Vector3(215,0,100),"distance":18.0,"yaw":-1.57,"tilt":0.12},
	# The low-south view's ground seen from above (up is south, as in that view): its
	# camera stands at z 156, the ground in its frame runs from about z 164 to the hills.
	"low-south-plan":{"target":Vector3(150,0,188),"distance":62.0,"yaw":3.14,"tilt":1.5},
	# The sky from the meadow, looking north: from the horizon to about 42 degrees up, and
	# from 25 to 67 degrees.
	"sky-up":{"target":Vector3(150,0,140),"distance":30.0,"yaw":0.0,"tilt":-0.37,"look":30.0},
	"sky-high":{"target":Vector3(150,0,140),"distance":30.0,"yaw":0.0,"tilt":-0.8,"look":30.0},
	# Eye height in the open meadow, looking at distant hills along clear sightlines: west
	# to the western upland (the map's edge 155 m off), and north-west from the annex's
	# corner (130 m off).
	"hill-far":{"target":Vector3(142,0,0),"distance":8.0,"yaw":1.57,"tilt":0.02,"look":1.7},
	"hill-far-nw":{"target":Vector3(-15.7,0,184.3),"distance":8.0,"yaw":0.785,"tilt":0.02,"look":1.7},
	"bank-low":{"z":120.0,"distance":12.0,"yaw":1.3,"tilt":0.25},
	# Toward the setting sun (west-north-west at 18:30) at eye height, through the western
	# woods' edge: backlit crowns, the sun's glow and any rays.
	"sunset-woods":{"target":Vector3(24,0,110),"distance":45.0,"yaw":1.33,"tilt":0.02,"look":7.0},
	# The steel mill (GRASS_LOOK_STEEL_MILL): "mill" is the aim from its hall's middle. From
	# the south-east, where the ventilation and the exhaust chimneys stand outside the east
	# wall; from the game's camera; at eye height from the east; at the east door; and
	# from the north-west.
	"mill-mid":{"mill":Vector3(2,0,0),"distance":50.0,"yaw":0.75,"tilt":0.48},
	"mill-strategy":{"mill":Vector3(0,0,0),"distance":90.0,"yaw":0.3,"tilt":0.85},
	"mill-low":{"mill":Vector3(6,0,2),"distance":34.0,"yaw":1.25,"tilt":0.1,"look":4.0},
	"mill-door":{"mill":Vector3(9,0,4),"distance":11.0,"yaw":1.2,"tilt":0.2,"look":1.8},
	"mill-north":{"mill":Vector3(0,0,-6),"distance":44.0,"yaw":3.75,"tilt":0.42},
	# The south wall's poster from the south, closer.
	"mill-south":{"mill":Vector3(2,0,15),"distance":24.0,"yaw":0.45,"tilt":0.22,"look":3.0},
	# The mid view drawn clear of the interface's left panel (GRASS_LOOK_UI).
	"mill-ui":{"mill":Vector3(-7,0,7),"distance":60.0,"yaw":0.75,"tilt":0.5},
}
## The middle of the steel mill's hall (GRASS_LOOK_STEEL_MILL), on the ground.
var mill_centre:=Vector3(81,0,67)
var app
var terrain
var probe_shaders:={}
func _init() -> void: run.call_deferred()
func env(key:String,fallback:String) -> String:
	var value:=OS.get_environment(key)
	return fallback if value.is_empty() else value
## Every clock that moves the picture is pinned, so two runs of the same code match.
func _freeze() -> void:
	app.view.rain_view.freeze(3.0)
	terrain.water_material.set_shader_parameter("motion_time",12.0)
	terrain.get_node("MeadowTufts").material_override.set_shader_parameter("motion_time",5.0)
	var foliage:=[load("res://shaders/foliage.gdshader"),load("res://shaders/tree_leaves.gdshader")]
	for child in app.view.find_children("*","MeshInstance3D",true,false):
		var mesh:Mesh=child.mesh
		if mesh==null: continue
		for i in range(mesh.get_surface_count()):
			var material:=mesh.surface_get_material(i)
			if material is ShaderMaterial and material.shader in foliage: material.set_shader_parameter("motion_time",5.0)
	for label in ["RiverReeds","LilyPads","LilyFlowers"]:
		var batch=terrain.get_node_or_null(label)
		if batch!=null: batch.material_override.set_shader_parameter("motion_time",5.0)
	var mist=terrain.get_node_or_null("RiverMist")
	if mist!=null: mist.material_override.set_shader_parameter("motion_time",40.0)
	var spray=terrain.get_node_or_null("RiverSpray")
	if spray!=null:
		for particles in spray.get_children():
			particles.speed_scale=0.0
			particles.restart()
func _aim(view_name:String) -> void:
	var v:Dictionary=VIEWS[view_name]
	# "look": metres above the ground the camera aims at (the rig aims at the ground). Only
	# the aim is raised: the camera itself keeps clear of the ground only, so it can look up.
	var look:float=v.get("look",0.0)
	var aim:Vector3=v.get("target",Vector3(terrain.river_details.center_at(v.get("z",100.0)),0,v.get("z",100.0)))
	if v.has("mill"): aim=mill_centre+v.mill
	app.camera_controller.height_sampler=func(point:Vector3) -> float: return app.state.walking_surface_height(point)+(look if Vector2(point.x-aim.x,point.z-aim.z).length()<0.5 else 0.0)
	app.camera_target=aim
	app.distance=v.distance
	app.yaw=v.yaw
	app.tilt=v.tilt
	app._update_camera()
	# Grass past the map's edge is built over a few frames once the camera comes near.
	var grass=terrain.get_node("MeadowTufts")
	for i in range(400):
		await process_frame
		if i>2 and not grass.building: break
func _sample(frames:int) -> float:
	for i in range(4): await process_frame; RenderingServer.force_draw(false)
	var start:=Time.get_ticks_usec()
	for i in range(frames):
		await process_frame
		RenderingServer.force_draw(false)
	return (Time.get_ticks_usec()-start)/1000.0/frames
## A benchmark setting from JSON: pairs and triples become vectors.
func _setting(value:Variant) -> Variant:
	if value is Array and not value.is_empty() and value[0] is Array: return value.map(func(v): return _setting(v))
	if value is Array and value.size()==2: return Vector2(value[0],value[1])
	if value is Array and value.size()==3: return Vector3(value[0],value[1],value[2])
	if value is float and value==floorf(value): return int(value)
	return value
var defaults:={}
func _configure(grass,config:Dictionary) -> void:
	if defaults.is_empty() and grass.has_method("configure"):
		for key in ["lod_bands","vanish_band","widen","shadow_lod","cast_shadow"]: defaults[key]=grass.get(key)
	var settings:=defaults.duplicate()
	_view_state(config)
	# unlit swaps in a flat shader (fill cost probe); shader swaps in another file.
	var code_path:String=config.get("shader","res://shaders/meadow.gdshader")
	var key:=code_path+("#unlit" if config.get("unlit",false) else "")
	if not probe_shaders.has(key):
		var probe:=Shader.new()
		probe.code=FileAccess.get_file_as_string(code_path)
		if config.get("unlit",false): probe.code=probe.code.replace("render_mode cull_disabled","render_mode cull_disabled, unshaded")
		probe_shaders[key]=probe
	grass.material_override.shader=probe_shaders[key]
	for name in config:
		if not name in ["name","render_scale","unlit","shader","msaa","taa","hide"]:
			var value:Variant=_setting(config[name])
			# JSON numbers for bool settings.
			if name in ["draw_near","draw_far"]: value=bool(value)
			settings[name]=value
	if grass.has_method("configure"): grass.call("configure",settings)
	terrain.update_detail_culling(app.view.get_viewport().get_camera_3d(),true)
## Tree settings a timing state asks for (GRASS_LOOK_SUBJECT=trees).
var leaf_shader:Shader
func _tree_state(config:Dictionary) -> void:
	var library:=load("res://scripts/tree_library.gd")
	var leaves:ShaderMaterial=library.materials()[1]
	if leaf_shader==null: leaf_shader=leaves.shader
	if config.get("leaf_unshaded",false):
		var flat:=Shader.new()
		flat.code=leaf_shader.code.replace("render_mode cull_disabled","render_mode cull_disabled, unshaded")
		leaves.shader=flat
	else: leaves.shader=leaf_shader
	if config.has("leaf_turn"): leaves.set_shader_parameter("turn_to_view",float(config.leaf_turn))
	for node in app.view.map_layer.get_node("Deposits").get_children():
		# Resource trees sit under their resource's node; gallery trees stand alone.
		var tree:MeshInstance3D=node as MeshInstance3D if node.get_node_or_null("Far")!=null else null
		if tree==null:
			if node.get_child_count()==0 or not node.get_child(0) is MeshInstance3D: continue
			tree=node.get_child(0)
		var far:=tree.get_node_or_null("Far") as MeshInstance3D
		var shade:=tree.get_node_or_null("Shade") as MeshInstance3D
		if far==null or shade==null: continue
		shade.visible=config.get("tree_shade",true)
		# tree_near_shadow: the full near mesh casts instead of the far one (diagnostics).
		if config.get("tree_near_shadow",false):
			shade.visible=false
			tree.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		var all_far:bool=config.get("tree_far",false)
		var reach:float=config.get("tree_range",45.0)
		tree.visibility_range_end=0.01 if all_far else reach
		far.visibility_range_begin=0.0 if all_far else reach
		var fade:=GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF if config.get("tree_fade",false) else GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
		tree.visibility_range_fade_mode=fade
		far.visibility_range_fade_mode=fade
## Render scale and anti-aliasing a timing state asks for (defaults: native, MSAA 2x).
func _view_state(config:Dictionary) -> void:
	root.scaling_3d_scale=float(config.get("render_scale",1.0))
	root.msaa_3d=int(config.get("msaa",Viewport.MSAA_2X))
	root.use_taa=bool(config.get("taa",false))
func _fastest(values:Array) -> float:
	return values.min()
func _median(values:Array) -> float:
	var sorted:=values.duplicate(); sorted.sort()
	var n:=sorted.size()
	return sorted[n/2] if n%2 else (sorted[n/2-1]+sorted[n/2])*0.5
func run() -> void:
	# Timing must not wait for the display: vsync rounds every sample to whole refreshes.
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps=0
	var out:="res://test-results/grass-look/"+env("GRASS_LOOK_OUT","current")
	DirAccess.make_dir_recursive_absolute(out)
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	# The rig pans and turns on the physical W/A/S/D/Q/E keys every frame: typing elsewhere
	# while a capture window has focus would move the camera.
	app.camera_controller.input_blocked=true
	# How far leaf cards turn toward the viewer (radians; 0 leaves them as grown).
	if not env("GRASS_LOOK_LEAF_TURN","").is_empty(): load("res://scripts/tree_library.gd").materials()[1].set_shader_parameter("turn_to_view",float(env("GRASS_LOOK_LEAF_TURN","0")))
	app.speed=0
	if env("GRASS_LOOK_UI","")!="1": app.ui.hide()
	var world=app.simulation._world
	var start_day:=float(env("GRASS_LOOK_DAY","0"))*86400.0
	world.elapsed=start_day+float(env("GRASS_LOOK_HOUR","10"))*3600.0
	for entry in env("GRASS_LOOK_PLACE","").split(";",false):
		var parts:=entry.split("@")
		var at:=parts[1].split(",")
		var tile:=Vector2i(int(at[0]),int(at[1]))
		var turns:=int(at[2]) if at.size()>2 else 0
		if world.place_building(parts[0],tile,turns,true)==null: print("GRASS_LOOK_PLACE failed ",entry," ",world.placement_error(parts[0],tile,turns,-1,true))
	if env("GRASS_LOOK_STEEL_MILL","")=="1":
		world.research.cheat_unlock_all=true
		world.apply_research()
		print("GRASS_LOOK_STEEL_MILL ",load("res://scripts/cheats.gd").execute(world,"steel mill"))
		if not world.enclosures.is_empty():
			var Enclosures:=load("res://scripts/enclosures.gd")
			var hall:Rect2i=Enclosures.rect(world.enclosures[-1])
			mill_centre=Vector3(hall.position.x+hall.size.x*0.5,0,hall.position.y+hall.size.y*0.5)*2.0
			if env("GRASS_LOOK_POSTERS","")=="1":
				for place in [["roof",Vector2i.RIGHT],["wall",Vector2i.DOWN]]:
					var slots:Array=Enclosures.poster_slots(world,world.enclosures[-1],place[0],place[1])
					if not slots.is_empty(): print("GRASS_LOOK_POSTER ",place[0]," at ",slots[0]," ",world.place_poster(int(world.enclosures[-1].id),{"face":place[0],"side":[place[1].x,place[1].y],"at":slots[0]}))
	app.simulation.publish()
	app._sync_snapshot()
	if not env("GRASS_LOOK_PLACE","").is_empty() or env("GRASS_LOOK_STEEL_MILL","")=="1": app.view.refresh_buildings()
	if env("GRASS_LOOK_ROOFS","")=="hidden": app._set_roofs(false)
	if env("GRASS_LOOK_TREES_SHOWN","")=="0": app._set_trees(false)
	if env("GRASS_LOOK_UI","")=="1": app.view_menu.set_open(true)
	# GRASS_LOOK_RUN: let the settlement live for a while (paths wear where settlers walk).
	var hours:=float(env("GRASS_LOOK_RUN","0"))
	if hours>0.0:
		var end:float=world.elapsed+hours*3600.0
		while world.elapsed<end: world.advance(600.0)
		world.elapsed=start_day+float(env("GRASS_LOOK_HOUR","10"))*3600.0+floorf(hours/24.0)*86400.0
		app.simulation.publish()
		app._sync_snapshot()
	if env("GRASS_LOOK_BUSHES","")=="gallery":
		var bush_library:=load("res://scripts/bush_library.gd")
		var holder:=Node3D.new()
		holder.name="BushGallery"
		app.view.map_layer.add_child(holder)
		for i in range(9):
			var bush:=MeshInstance3D.new()
			bush.mesh=bush_library.mesh(i/3,i%3,0)
			var at:=Vector3(181.0+4.0*(i%3),0.0,-30.0+22.0*(i/3))
			at.y=app.view.state.walking_surface_height(at)-0.03
			bush.position=at
			bush.rotation.y=float(i)*1.3
			holder.add_child(bush)
		var planted=app.view.map_layer.get_node("Terrain").get_node_or_null("Bushes")
		if planted!=null: planted.visible=false
	if env("GRASS_LOOK_TREES","")=="gallery":
		var factory:=load("res://scripts/tree_factory.gd")
		var deposits:Node3D=app.view.map_layer.get_node("Deposits")
		for form in range(2):
			for species in range(7):
				var at:=Vector3(140.0+14.0*species+7.0*form,0.0,74.0+16.0*form)
				at.y=app.view.state.walking_surface_height(at)
				var tree:MeshInstance3D=factory.create(900+species,species,form)
				tree.rotation.y=0.0
				tree.scale=Vector3.ONE
				tree.position=at
				deposits.add_child(tree)
				# Gallery trees shade the ground as the valley's do (canopy_map.gd).
				app.view.canopy.set_crown(tree.get_instance_id(),app.view.CanopyMap.crown_of(tree),true)
	if env("GRASS_LOOK_TREES","")=="gallery": app.view.canopy.refresh()
	app.view.update_lighting(1)
	# Default graphics settings, with the chosen lighting look.
	app.shadow_settings=app.ShadowSettings.new()
	app.shadow_settings.lighting_look=env("GRASS_LOOK_LIGHTING",load("res://scripts/lighting_looks.gd").DEFAULT)
	app.shadow_settings.apply_to(app.view,30)
	# The weather: a fixed seed, and dry unless GRASS_LOOK_RAIN asks for rain.
	app.view.lighting.weather_seed=int(env("GRASS_LOOK_WEATHER_SEED","0"))
	app.view.lighting.rain_override=-1.0 if env("GRASS_LOOK_RAIN","0")=="weather" else float(env("GRASS_LOOK_RAIN","0"))
	app.view.lighting.last_hour=-1.0
	# Lighting and foliage trials (GRASS_LOOK_LIGHT, GRASS_LOOK_LEAF, GRASS_LOOK_BARK).
	if not env("GRASS_LOOK_LIGHT","").is_empty():
		var knobs:Dictionary=JSON.parse_string(env("GRASS_LOOK_LIGHT",""))
		for key in knobs: app.view.lighting.set(key,_setting(knobs[key]))
		app.view.lighting.last_hour=-1.0
	# GRASS_LOOK_CUBE=name: the look's day colour cube from assets/looks/lut_<name>.png.
	if not env("GRASS_LOOK_CUBE","").is_empty():
		app.view.lighting.cubes["pristine"]=load("res://assets/looks/lut_%s.png"%env("GRASS_LOOK_CUBE",""))
		app.view.lighting.last_hour=-1.0
	# GRASS_LOOK_GROUND: JSON of ground material uniforms to try.
	if not env("GRASS_LOOK_GROUND","").is_empty():
		var ground_uniforms:Dictionary=JSON.parse_string(env("GRASS_LOOK_GROUND",""))
		for key in ground_uniforms: app.view.map_layer.get_node("Terrain").ground_material.set_shader_parameter(key,_setting(ground_uniforms[key]))
	for pair in [["GRASS_LOOK_LEAF",1],["GRASS_LOOK_BARK",0]]:
		if env(pair[0],"").is_empty(): continue
		var uniforms:Dictionary=JSON.parse_string(env(pair[0],""))
		var material:ShaderMaterial=load("res://scripts/tree_library.gd").materials()[pair[1]]
		for key in uniforms: material.set_shader_parameter(key,_setting(uniforms[key]))
	app.view.update_lighting(1)
	terrain=app.view.map_layer.get_node("Terrain")
	if not env("GRASS_LOOK_SEASON","").is_empty():
		var season:=env("GRASS_LOOK_SEASON","").split(",")
		load("res://scripts/tree_library.gd").set_season(float(season[0]),float(season[1]) if season.size()>1 else 0.0)
	if not env("GRASS_LOOK_ENV","").is_empty():
		var switches:Dictionary=JSON.parse_string(env("GRASS_LOOK_ENV",""))
		var environment:Environment=app.view.environment_settings
		if switches.has("ssao"): environment.ssao_enabled=bool(switches.ssao)
		if switches.has("ssil"): environment.ssil_enabled=bool(switches.ssil)
		if switches.has("msaa"): root.msaa_3d=int(switches.msaa)
		if switches.has("taa"): root.use_taa=bool(switches.taa)
		if switches.has("soft_shadows"): RenderingServer.directional_soft_shadow_filter_set_quality(int(switches.soft_shadows))
		if switches.has("sun_shadows"): app.view.sunlight.shadow_enabled=bool(switches.sun_shadows)
		if switches.has("sun_energy"): app.view.sunlight.light_energy=float(switches.sun_energy)
		if switches.has("cloud_overlay"):
			var shade:=load("res://scripts/cloud_shade.gd")
			shade.allowed=bool(switches.cloud_overlay)
			shade.set_enabled(shade.allowed)
		for label in switches.get("hide",[]):
			var node:=terrain.get_node_or_null(str(label)) as Node3D
			if node!=null: node.visible=false
		for label in switches.get("no_cast",[]):
			var node:Node=terrain.get_node_or_null(str(label))
			if node is GeometryInstance3D and (node as GeometryInstance3D).cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY: (node as Node3D).visible=false
			elif node!=null and "cast_shadow" in node: node.set("cast_shadow",GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
		var debug_views:={"pssm_splits":Viewport.DEBUG_DRAW_PSSM_SPLITS,"lighting":Viewport.DEBUG_DRAW_LIGHTING,"ssao":Viewport.DEBUG_DRAW_SSAO,"unshaded":Viewport.DEBUG_DRAW_UNSHADED}
		if switches.has("debug_draw"): root.debug_draw=debug_views[str(switches.debug_draw)]
	_freeze()
	var grass=terrain.get_node("MeadowTufts")
	# GRASS_LOOK_SET: one JSON config (as in GRASS_LOOK_CONFIGS) applied before capturing.
	if not env("GRASS_LOOK_SET","").is_empty():
		var chosen:Dictionary=JSON.parse_string(env("GRASS_LOOK_SET",""))
		_configure(grass,chosen)
		# Tree settings (as GRASS_LOOK_SUBJECT=trees takes them) apply too.
		for key in ["tree_shade","tree_far","tree_range","tree_fade","leaf_unshaded","leaf_turn","tree_near_shadow"]:
			if chosen.has(key):
				_tree_state(chosen)
				break
	var timing:=env("GRASS_LOOK_TIMING","0")=="1"
	var results:Array=[]
	print("GRASS_LOOK_SETUP renderer=",RenderingServer.get_current_rendering_method()," adapter=",RenderingServer.get_video_adapter_name()," frame=",root.get_texture().get_image().get_size())
	for view_name in env("GRASS_LOOK_VIEWS",",".join(VIEWS.keys())).split(","):
		await _aim(view_name)
		for i in range(6): await process_frame
		RenderingServer.force_draw(false)
		root.get_texture().get_image().save_png(out+"/"+view_name+".png")
		var stats:Dictionary=grass.stats()
		var line:="GRASS_LOOK view=%s active_instances=%d triangles=%d levels=%s"%[view_name,stats.active_instances,stats.triangles,str(stats.get("levels",[]))]
		if timing:
			var subject_name:=env("GRASS_LOOK_SUBJECT","grass")
			var subject:Node3D=grass if subject_name=="grass" else (terrain.get_node("Bushes") if subject_name=="bushes" else app.view.map_layer.get_node("Deposits"))
			var configs:Array=JSON.parse_string(env("GRASS_LOOK_CONFIGS","[{\"name\":\"base\"}]"))
			var baseline:={}
			for config in configs:
				for key in config:
					if key!="name" and not baseline.has(key): baseline[key]=grass.get(key)
			var samples:={"off":[]}
			for config in configs: samples[config.name]=[]
			var states:Array=configs.duplicate()
			states.append({"name":"off"})
			for state in states:
				if state.name=="off" or state.get("hide",false):
					subject.visible=false
					_view_state(state)
				else:
					subject.visible=true
					if subject==grass: _configure(grass,state)
					else: _tree_state(state)
				await _sample(int(env("GRASS_LOOK_WARMUP","40"))) # compile and warm every state
			for r in range(int(env("GRASS_LOOK_ROUNDS","6"))):
				var order:=states.duplicate()
				if r%2==1: order.reverse()
				for state in order:
					if state.name=="off" or state.get("hide",false):
						subject.visible=false
						_view_state(state)
					else:
						subject.visible=true
						if subject==grass: _configure(grass,state)
						else: _tree_state(state)
					samples[state.name].append(await _sample(int(env("GRASS_LOOK_FRAMES","30"))))
			subject.visible=true
			if grass.has_method("configure"): grass.call("configure",baseline)
			terrain.update_detail_culling(app.view.get_viewport().get_camera_3d(),true)
			# Other programs sharing the GPU only ever add time: the fastest sample is the
			# best estimate of a state's own cost; medians are shown alongside.
			var off:=_fastest(samples.off)
			line+=" off=%.2f(med %.2f)"%[off,_median(samples.off)]
			for config in configs: line+=" %s=%+.2f(med %+.2f)"%[config.name,_fastest(samples[config.name])-off,_median(samples[config.name])-_median(samples.off)]
			results.append({"view":view_name,"samples":samples,"stats":stats})
		# GRASS_LOOK_HOLD=seconds: hold each state at GRASS_LOOK_FPS forced frames per
		# second and print its wall-clock window; tools/gpu_utilization_sampler.py records
		# the GPU's busy share meanwhile. Busy share x frame interval = GPU time per frame.
		if float(env("GRASS_LOOK_HOLD","0"))>0.0:
			var configs:Array=JSON.parse_string(env("GRASS_LOOK_CONFIGS","[{\"name\":\"base\"}]"))
			var states:Array=configs.duplicate()
			states.append({"name":"off"})
			var interval:=1.0/float(env("GRASS_LOOK_FPS","20"))
			for r in range(int(env("GRASS_LOOK_ROUNDS","3"))):
				var order:=states.duplicate()
				if r%2==1: order.reverse()
				for state in order:
					if state.name=="off" or state.get("hide",false):
						grass.visible=false
						_view_state(state)
					else:
						grass.visible=true
						_configure(grass,state)
					await _sample(20)
					var start:=Time.get_unix_time_from_system()
					var frames:=0
					while Time.get_unix_time_from_system()-start<float(env("GRASS_LOOK_HOLD","4")):
						var t0:=Time.get_ticks_usec()
						RenderingServer.force_draw(false)
						frames+=1
						OS.delay_usec(maxi(0,int(interval*1e6)-(Time.get_ticks_usec()-t0)))
					var end:=Time.get_unix_time_from_system()
					print("GRASS_HOLD view=%s state=%s start=%.3f end=%.3f fps=%.1f"%[view_name,state.name,start,end,frames/(end-start)])
			grass.visible=true
		print(line)
	if timing and not env("GRASS_LOOK_JSON","").is_empty():
		var file:=FileAccess.open(env("GRASS_LOOK_JSON",""),FileAccess.WRITE)
		file.store_string(JSON.stringify(results,"\t"))
	DebugLog.flush_engine_errors()
	var errors:=0
	for entry in DebugLog.recent:
		if entry.begins_with("ERROR"): errors+=1; print(entry)
	print("GRASS_LOOK_DONE errors=",errors)
	quit(errors)
