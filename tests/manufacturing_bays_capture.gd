extends SceneTree
const Works=preload("res://scripts/craft_works_view.gd")
const DIR="res://art_source/industrial_cores/large/manufacturing/mechanical-assembly/"

func _init() -> void:
	show_plant.call_deferred()

func show_plant() -> void:
	var camera:=Camera3D.new()
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.keep_aspect=Camera3D.KEEP_WIDTH
	root.add_child(camera)
	var sky:=WorldEnvironment.new()
	sky.environment=Environment.new()
	sky.environment.background_mode=Environment.BG_COLOR
	sky.environment.background_color=Color("d8d6d3")
	sky.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	sky.environment.ambient_light_color=Color("dddfe4")
	sky.environment.ambient_light_energy=.77
	root.add_child(sky)
	var sun:=DirectionalLight3D.new()
	sun.rotation=Vector3(-1.,-.51,0)
	sun.light_energy=1.81
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=370
	root.add_child(sun)
	var core:=BuildingData.new()
	core.kind=Definitions.MANUFACTURING_CORES[0]
	var buildings:=[core]
	var forming:="--forming" in OS.get_cmdline_user_args()
	var destination:=DIR.replace("mechanical-assembly","forming-and-drawing") if forming else DIR
	var electrical:="--electrical" in OS.get_cmdline_user_args()
	var robotics:="--robotics" in OS.get_cmdline_user_args()
	if robotics: destination=DIR.replace("mechanical-assembly","robotics-automation")
	var electronics:="--electronics" in OS.get_cmdline_user_args()
	if electronics: destination=DIR.replace("mechanical-assembly","electronics-assembly")
	if electrical: destination=DIR.replace("mechanical-assembly","power-electrics")
	for key in WorldState.Manufacturing.Bays.BAYS:
		var block:=BuildingData.new()
		block.kind=Definitions.MECHANICAL_ASSEMBLY if key.ends_with("N") else Definitions.MACHINING
		if forming and key=="WN": block.kind=Definitions.FORMING_DRAWING
		if electrical and key=="WN": block.kind=Definitions.POWER_ELECTRICS
		if electrical and key=="ES": block.kind=Definitions.FORMING_DRAWING
		if electronics or robotics:
			if key=="WN": block.kind=Definitions.ROBOTICS_AUTOMATION if robotics else Definitions.ELECTRONICS_ASSEMBLY
			if key=="WS": block.kind=Definitions.POWER_ELECTRICS
			if key=="ES": block.kind=Definitions.FORMING_DRAWING
		block.stats.manufacturing_core=core.id
		var site:=WorldState.Manufacturing.layout(core,key)
		block.tile=site.tile
		block.quarter_turns=site.rotation
		block.stats.bay=key
		buildings.append(block)
	var front_shop:Node3D
	for b in buildings:
		var base:=Node3D.new()
		root.add_child(base)
		base.position=b.world_position()-core.world_position()
		base.rotation.y=-PI*.5*b.quarter_turns
		if b.stats.get("bay","")=="WS": front_shop=base
		Works.build(base,b,{"buildings":buildings})
		b.operation_working=true
		Works.sync(base,b,2.17 if b.kind==Definitions.ROBOTICS_AUTOMATION else 2.14 if b.kind==Definitions.ELECTRONICS_ASSEMBLY else 3.7 if b.kind==Definitions.POWER_ELECTRICS else 4.55 if b.kind==Definitions.FORMING_DRAWING else .25)
	var shots:=[
		["game-yard",Vector3(-38,3,-23),Vector3(.21,.83,1),66.],
		["game-stock",Vector3(-38,1,-10),Vector3(.13,.69,1),36.],
		["game-full",Vector3(0,6,0),Vector3(.245,1.55,1),237.],
		["game-plan",Vector3(0,0,0),Vector3(0,1,.008),226.],
	]
	if forming:
		shots[0]=["game-yard",Vector3(-36,12.4,-30),Vector3(.18,.66,1),101.]
		shots[1]=["game-outfeed",Vector3(-36,2,-32),Vector3(-.16,1.7,1),35.]
	if electrical:
		shots[0]=["game-yard",Vector3(-38,9,-30),Vector3(.128,.68,1),103.]
		shots[1]=["game-port",Vector3(-23,3.5,-30),Vector3(-.87,.67,1),24.]
	if electronics:
		shots[0]=["game-yard",Vector3(-40,9,-30),Vector3(.17,.54,1),93.]
		shots[1]=["game-port",Vector3(-22,2.3,-30),Vector3(-.86,.67,1),16.]
	if robotics:
		shots[0]=["game-yard",Vector3(-40,15,-30),Vector3(.16,.69,1),126.]
		shots[1]=["game-port",Vector3(-23.2,2.3,-30),Vector3(-.76,.824,1),16.]
	for shot in shots:
		# Leave the adjacent bay open for the close-ups so its roof clears the shelves.
		front_shop.visible=shot[0] in ["game-full","game-plan"]
		camera.size=shot[3]
		camera.position=shot[1]+shot[2]*125
		camera.look_at(shot[1])
		await process_frame
		for i in 3: RenderingServer.force_draw(false)
		root.get_texture().get_image().save_png(destination+shot[0]+".png")
	quit()
