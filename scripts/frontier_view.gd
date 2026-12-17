extends Node3D
## Live excavation, ruin and vehicle presentation.
const CargoVisual := preload("res://scripts/cargo_visual.gd")
const PICKUP = preload("res://scripts/pickup_view.gd")
const FLATBED := preload("res://assets/vehicles/trailer_trucks/flatbed_regular.glb")
const VEHICLE_BOUNDS := {"wheelbarrow": Vector3(0.86, 1.05, 1.72), "pickup": Vector3(2.45, 2.05, 5.4), "lorry": Vector3(3.4, 4.1, 16.2)}

const RUIN_SCENES := [
	preload("res://assets/buildings/ruins/ruined_garage.glb"),
	preload("res://assets/buildings/ruins/ruined_house_1.glb"),
	preload("res://assets/buildings/ruins/ruined_house_2.glb"),
	preload("res://assets/buildings/ruins/ruined_house_3.glb"),
	preload("res://assets/buildings/ruins/ruined_house_4.glb"),
	preload("res://assets/buildings/ruins/ruined_house_5.glb"),
	preload("res://assets/buildings/ruins/ruined_warehouse_1.glb"),
	preload("res://assets/buildings/ruins/ruined_warehouse_2.glb"),
	preload("res://assets/buildings/ruins/ruined_warehouse_3.glb"),
	preload("res://assets/buildings/ruins/ruined_warehouse_4.glb"),
	preload("res://assets/buildings/ruins/ruined_machine_shop.glb"),
	preload("res://assets/buildings/ruins/ruined_textile_mill.glb"),
	preload("res://assets/buildings/ruins/ruined_bottling_plant.glb"),
	preload("res://assets/buildings/ruins/ruined_foundry.glb"),
	preload("res://assets/buildings/ruins/ruined_assembly_works.glb"),
	preload("res://assets/buildings/ruins/ruined_refinery.glb"),
	preload("res://assets/buildings/ruins/ruined_chemical_store.glb"),
	preload("res://assets/buildings/ruins/ruined_solvent_plant.glb"),
	preload("res://assets/buildings/ruins/ruined_tank_farm.glb"),
	preload("res://assets/buildings/ruins/ruined_apartment.glb"),
	preload("res://assets/buildings/ruins/ruined_tower.glb"),
	preload("res://assets/buildings/ruins/ruined_garden_tower.glb"),
	preload("res://assets/buildings/ruins/ruined_grocery.glb"),
	preload("res://assets/buildings/ruins/ruined_supermarket.glb"),
	preload("res://assets/buildings/ruins/ruined_hypermarket.glb"),
	preload("res://assets/buildings/ruins/ruined_municipal_office.glb"),
	preload("res://assets/buildings/ruins/ruined_headquarters.glb"),
	preload("res://assets/buildings/ruins/ruined_office_tower.glb"),
]
const DAMAGE_SCENES := {
	25:[preload("res://assets/buildings/ruins/ruined_municipal_office_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_municipal_office_foundation.glb")],
	26:[preload("res://assets/buildings/ruins/ruined_headquarters_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_headquarters_foundation.glb")],
	27:[preload("res://assets/buildings/ruins/ruined_office_tower_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_office_tower_foundation.glb")],
	10:[preload("res://assets/buildings/ruins/ruined_machine_shop_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_machine_shop_foundation.glb")],
	11:[preload("res://assets/buildings/ruins/ruined_textile_mill_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_textile_mill_foundation.glb")],
	12:[preload("res://assets/buildings/ruins/ruined_bottling_plant_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_bottling_plant_foundation.glb")],
	13:[preload("res://assets/buildings/ruins/ruined_foundry_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_foundry_foundation.glb")],
	14:[preload("res://assets/buildings/ruins/ruined_assembly_works_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_assembly_works_foundation.glb")],
	15:[preload("res://assets/buildings/ruins/ruined_refinery_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_refinery_foundation.glb")],
	16:[preload("res://assets/buildings/ruins/ruined_chemical_store_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_chemical_store_foundation.glb")],
	17:[preload("res://assets/buildings/ruins/ruined_solvent_plant_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_solvent_plant_foundation.glb")],
	18:[preload("res://assets/buildings/ruins/ruined_tank_farm_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_tank_farm_foundation.glb")],
	19:[preload("res://assets/buildings/ruins/ruined_apartment_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_apartment_foundation.glb")],
	20:[preload("res://assets/buildings/ruins/ruined_tower_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_tower_foundation.glb")],
	21:[preload("res://assets/buildings/ruins/ruined_garden_tower_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_garden_tower_foundation.glb")],
	22:[preload("res://assets/buildings/ruins/ruined_grocery_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_grocery_foundation.glb")],
	23:[preload("res://assets/buildings/ruins/ruined_supermarket_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_supermarket_foundation.glb")],
	24:[preload("res://assets/buildings/ruins/ruined_hypermarket_damaged.glb"),
		preload("res://assets/buildings/ruins/ruined_hypermarket_foundation.glb")],
}
var factory_models := {}
var damage_levels := {}
var growth_levels := {}
var last_stock := {}
const DETAIL_RANGES := {"near": Vector2(0,45), "medium": Vector2(45,110), "far": Vector2(110,0)}

var view: WorldView
var station:=preload("res://scripts/substation_view.gd").new()
var ruin_salvage := {}
var ruin_vegetation := {}
var ruin_labels := {}
var wreck_colliders:Dictionary={}
const Shop = preload("res://scripts/machine_shop.gd")
const Mill = preload("res://scripts/textile_mill.gd")
const Factory = preload("res://scripts/factory_salvage.gd")
var mill_model: Node3D
var mill_count := -1
var mill_surveys := -1
var shop_model: Node3D
var shop_count := -1
var shop_surveys := -1
var patch_root=Node3D.new()
var cart_nodes: Dictionary={}
var revision: int=-1
var soil_material: ShaderMaterial
var focus_outline=MeshInstance3D.new()

func label(parent: Node3D,text: String,point: Vector3) -> Label3D:
	var node=Label3D.new()
	node.text=text
	node.position=point
	node.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	node.font_size=30
	node.pixel_size=0.012
	parent.add_child(node)
	return node

func build(owner_view: WorldView) -> void:
	view=owner_view
	add_child(patch_root)
	add_child(focus_outline)
	var focus_material:=StandardMaterial3D.new()
	focus_material.albedo_color=Color("ffd166")
	focus_material.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	focus_material.cull_mode=BaseMaterial3D.CULL_DISABLED
	focus_outline.material_override=focus_material
	focus_outline.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	soil_material=ShaderMaterial.new()
	soil_material.shader=preload("res://shaders/excavation.gdshader")
	var terrain=view.map_layer.get_node("Terrain")
	soil_material.set_shader_parameter("soil_color",terrain.material_textures.soil_color)
	soil_material.set_shader_parameter("rock_color",terrain.material_textures.rock_color)
	label(self,"EXCAVATION · HEMATITE AT 2m",Vector3(143,2,105))
	view._collider(self,Vector3(10,0.1,10),Vector3(143,0,105),"excavation",0)
	_build_ruins()
	add_child(station)
	station.build(self)
	update_live()

func select_wings(center: Vector3, size: Vector2, depth: float, east := false) -> void:
	var root := view.selection
	root.visible = true
	root.position = center
	root.position.y = view.state.walking_surface_height(center)
	for child in root.get_children():
		root.remove_child(child)
		child.queue_free()
	var corners := PackedVector2Array([Vector2.ZERO,Vector2(size.x,0),Vector2(size.x,depth),
		Vector2(depth,depth),Vector2(depth,size.y),Vector2(0,size.y)])
	if east:
		corners[2]=Vector2(size.x,size.y)
		corners.insert(3,Vector2(size.x-depth,size.y))
		corners.insert(4,Vector2(size.x-depth,depth))
	for i in corners.size():
		var mid := (corners[i]+corners[i-1]-size)*0.5
		var span := (corners[i]-corners[i-1]).abs()
		view.box(root,Vector3(maxf(span.x,.09),.08,maxf(span.y,.09)),Vector3(mid.x,.1,mid.y),Color("f4d99a"))

func _build_ruins() -> void:
	for id in view.state.Frontier.RUINS:
		if id in view.state.frontier.omitted_houses: continue
		var site: Dictionary = view.state.Frontier.RUINS[id]
		if site.has("wreck"):
			var wreck:Node3D=view.map_layer.get_node("Terrain/OldStreets").wreck_nodes[id]
			var size:=Vector2(site.area.size)*Definitions.TILE_SIZE
			wreck_colliders[id]=view._collider(wreck,Vector3(size.x,site.height,size.y),Vector3.UP*site.height*.5,"ruin",id)
			ruin_labels[id]=label(wreck,"",Vector3.UP*(site.height+.55))
			ruin_labels[id].visibility_range_end=39
			_update_wreck(id)
			continue
		var ruin := Node3D.new()
		ruin.name = "RuinedGarage" if id == 0 else "RuinedHouse%d" % id
		if id == Shop.ID:
			ruin.name = "RuinedMachineShop"
		elif id == Mill.ID:
			ruin.name = "RuinedTextileMill"
		elif view.state.Frontier.FACTORIES.has(id):
			ruin.name = site.name.capitalize().replace(" ","")
		elif site.get("model",id) >= view.state.Frontier.FIRST_WAREHOUSE:
			ruin.name = "RuinedWarehouse%d" % (id-view.state.Frontier.FIRST_WAREHOUSE+1)
		ruin.position = view.state.Frontier.ruin_center(id,view.state.frontier.omitted_houses)
		ruin.position.y = view.state.walking_surface_height(ruin.position)
		add_child(ruin)
		var asset:int=site.get("model",id)
		if not DAMAGE_SCENES.has(asset):
			var model := _mount(ruin,RUIN_SCENES[asset])
			ruin_salvage[id] = model.get_node("Salvage")
			if site.get("overgrowth",false):
				ruin_vegetation[id] = model.get_node("Overgrowth")
		ruin_labels[id] = label(ruin, site.name.to_upper()+" · SURVIVAL", Vector3(0,site.height+0.6,0))
		if id>=view.state.Frontier.District.FIRST_FLAT: ruin_labels[id].visibility_range_end=47
		for block in view.state.Frontier.ruin_blocks(id,view.state.frontier.omitted_houses):
			var size := Vector2(block.size) * Definitions.TILE_SIZE
			var center := Vector2(block.position) * Definitions.TILE_SIZE + size * 0.5
			var offset := Vector3(center.x-ruin.position.x,site.height*0.5,center.y-ruin.position.z)
			view._collider(ruin, Vector3(size.x,site.height,size.y), offset, "ruin", id)
		if site.has("wing"):
			ruin_labels[id].position.z = (site.wing - site.area.size.y)*Definitions.TILE_SIZE*0.5

func _mount(ruin: Node3D, scene: PackedScene) -> Node3D:
	var model := scene.instantiate() as Node3D
	model.position.y = -0.08
	ruin.add_child(model)
	for mesh in model.find_children("*", "MeshInstance3D", true, false):
		var limits: Vector2 = DETAIL_RANGES[mesh.name.get_slice("_", 1)]
		mesh.visibility_range_begin = limits.x
		mesh.visibility_range_end = limits.y
		# Independent mesh centres can straddle a boundary on a large ruin.
		# Adjacent ranges must meet even on the first frame after a model swap.
		mesh.visibility_range_begin_margin = 0
		mesh.visibility_range_end_margin = 0
	return model

func _update_factory(id: int, site: Dictionary) -> void:
	var f = view.state.frontier
	var level: int = f.factory_damage.get(str(id),0)
	if damage_levels.get(id,-1)!=level:
		var ruin: Node3D = ruin_labels[id].get_parent()
		if factory_models.has(id):
			var old: Node3D = factory_models[id]
			ruin.remove_child(old)
			old.queue_free()
		var asset:int=view.state.Frontier.RUINS[id].get("model",id)
		var scene: PackedScene = RUIN_SCENES[asset] if level==0 else DAMAGE_SCENES[asset][level-1]
		factory_models[id] = _mount(ruin,scene)
		damage_levels[id] = level
		last_stock.erase(id)
		growth_levels.erase(id)
		if id==Shop.ID:
			shop_model=factory_models[id]
			shop_count=-1
		elif id==Mill.ID:
			mill_model=factory_models[id]
			mill_count=-1
	var overgrown: bool = site.get("overgrowth",false) and f.ruin_overgrowth.get(str(id),true)
	if growth_levels.get(id)!=overgrown:
		growth_levels[id]=overgrown
		var ruin: Node3D = ruin_labels[id].get_parent()
		if site.get("overgrowth",false):
			factory_models[id].get_node("Overgrowth").visible=overgrown
		var h: float = view.state.Frontier.RUINS[id].height
		if level==2 or site.get("overgrowth",false):
			# Broken walls survive at different heights. Measure on model swap
			# so the label and selection volume still cover the tallest fragment.
			h=2.3
			for mesh in factory_models[id].find_children("*_near","MeshInstance3D",true,false):
				if mesh.get_parent().visible: h=maxf(h,mesh.get_aabb().end.y)
		elif level==1: h=minf(h,14.0)
		ruin_labels[id].position.y=h+.6
		for child in ruin.get_children():
			if child is StaticBody3D:
				for shape in child.get_children():
					if shape is CollisionShape3D and shape.shape is BoxShape3D:
						shape.position.y=h*.5
						shape.shape.size.y=h
	if level==0 and id==Shop.ID:
		_update_shop()
		return
	if level==0 and id==Mill.ID:
		_update_mill()
		return
	var stock := Factory.available(site,f)
	var left := Factory.total(stock)
	var surveyed: int = f[site.surveys].size()
	var state := Vector2i(left,surveyed)
	if last_stock.get(id)==state: return
	last_stock[id]=state
	var status := "SURVIVAL" if surveyed==0 else "%d LEFT" % left
	ruin_labels[id].text = view.state.Frontier.RUINS[id].name.to_upper()+" · "+("SALVAGED" if left==0 else status)
	var model: Node3D = factory_models[id]
	if level==2:
		var bay := 0
		var material := Factory.foundation_good(site)
		var prefix := "Blocks" if material=="concrete_block" else "Bricks"
		for section in site.stock:
			_stack(model,prefix+"%dPile"%bay,3,stock[section][material],Factory.foundation_limit(site,section))
			bay+=1
		return
	# Every bay has three material piles and two equipment groups. Where a
	# section contains only materials, all five groups follow that stock.
	var i := 0
	for key in site.stock:
		var bulk := Vector2i.ZERO
		var machines := Vector2i.ZERO
		for good in site.stock[key]:
			var count := Vector2i(stock[key][good],site.stock[key][good])
			if good in ["motor","compressor","engine","hydraulic_equipment","transformer"]:
				machines+=count
			else: bulk+=count
		if machines.y==0: machines=bulk
		_stack(model,"Bay%dA"%i,3,bulk.x,bulk.y)
		_stack(model,"Bay%dB"%i,2,machines.x,machines.y)
		i+=1
	if model.has_node("Line"):
		var has_line: bool = stock.filling_line.moving_parts+stock.filling_line.motor>0
		model.get_node("Line").visible = has_line
		if model.has_node("BayBottles1"):
			_stack(model,"BayBottles",3,stock.filling_line.bottles if has_line else 0,site.stock.filling_line.bottles)
	if model.has_node("Presses"): model.get_node("Presses").visible = Factory.total({"press":stock.press_hall,"belt":stock.conveyor_hall})>0

func _stack(model: Node3D, prefix: String, count: int, left: int, initial: int) -> void:
	for i in count:
		model.get_node(prefix+str(i+1)).visible = left*count > i*initial

func _update_shop() -> void:
	var stock: Dictionary = view.state.frontier.shop_stock
	var left := Shop.total(stock)
	var surveyed: int = view.state.frontier.shop_surveyed.size()
	if left==shop_count and surveyed==shop_surveys: return
	shop_count = left
	shop_surveys = surveyed
	var status := "SURVIVAL" if surveyed==0 else "%d LEFT" % left
	ruin_labels[Shop.ID].text = "RUINED MACHINE SHOP · "+("SALVAGED" if left==0 else status)
	var beds: Dictionary = stock.beds
	var bench: Dictionary = stock.bench
	_stack(shop_model,"Motor",6,beds.motor,6)
	_stack(shop_model,"Engine",2,beds.engine,2)
	_stack(shop_model,"Compressor",2,beds.compressor,2)
	_stack(shop_model,"Steel",3,stock.bin.steel,270)
	_stack(shop_model,"Wire",2,bench.wire,300)
	_stack(shop_model,"Tools",4,Shop.total({"tools":stock.tools}),400)
	_stack(shop_model,"Board",3,bench.printed_circuit_board+bench.electrical_components+bench.conductive_alloy,200)
	_stack(shop_model,"Alloy",3,beds.durable_alloy+beds.alloy_scrap,720)
	shop_model.get_node("Lathe").visible = beds.moving_parts>0 or beds.hydraulic_equipment>0
	shop_model.get_node("Drill").visible = beds.hydraulic_equipment>1

func _update_mill() -> void:
	var stock: Dictionary = view.state.frontier.mill_stock
	var left := Factory.total(stock)
	var surveyed: int = view.state.frontier.mill_surveyed.size()
	if left==mill_count and surveyed==mill_surveys: return
	mill_count = left
	mill_surveys = surveyed
	var status := "SURVIVAL" if surveyed==0 else "%d LEFT" % left
	ruin_labels[Mill.ID].text = "RUINED TEXTILE MILL · "+("SALVAGED" if left==0 else status)
	var stores: Dictionary = stock.stores
	var drives: Dictionary = stock.drives
	var switches: Dictionary = stock.switches
	var bay: Dictionary = stock.maintenance
	_stack(mill_model,"Fabric",4,stores.fabric,800)
	_stack(mill_model,"Bales",4,stores.wool+stores.thread,600)
	_stack(mill_model,"Drive",8,drives.motor,32)
	_stack(mill_model,"Compressor",4,drives.compressor,4)
	_stack(mill_model,"Loom",3,drives.moving_parts+drives.flexible_alloy+drives.steel_parts,964)
	_stack(mill_model,"Reel",4,switches.wire,650)
	_stack(mill_model,"Switch",2,switches.transformer,2)
	_stack(mill_model,"Engine",2,bay.engine,2)
	_stack(mill_model,"Spares",3,bay.alloy_scrap+bay.durable_alloy+bay.fastener,498)
	mill_model.get_node("Crates1").visible = stores.clothing>0
	mill_model.get_node("Crates2").visible = switches.electrical_components+switches.conductive_alloy+switches.printed_circuit_board>0

func _update_wreck(id:int) -> void:
	var site:Dictionary=view.state.Frontier.RUINS[id]
	var frontier=view.state.frontier
	var marker:Label3D=ruin_labels[id]
	var empty:bool=id in frontier.recovered_houses
	marker.get_parent().visible=not empty
	wreck_colliders[id].collision_layer=0 if empty else 1
	if empty: return
	var surveyed:=not Factory.surveys(site,frontier).is_empty()
	var status:="%d LEFT"%Factory.total(Factory.available(site,frontier)) if surveyed else "SURVIVAL"
	marker.text=site.name.to_upper()+" · "+status

# The digsite's single-wheel timber barrow. Local -Z points along the road.
func _wheelbarrow(node: Node3D) -> void:
	var timber:=Color("946439")
	var iron:=Color("404344")
	var wheel:=Node3D.new()
	wheel.name="Wheel"
	node.add_child(wheel)
	wheel.position=Vector3(0,.26,-.49)
	view.cylinder(wheel,.26,.12,Vector3.ZERO,iron).rotation.z=PI/2
	view.cylinder(wheel,.225,.13,Vector3.ZERO,timber).rotation.z=PI/2
	view.cylinder(wheel,.055,.78,Vector3.ZERO,iron).rotation.z=PI/2
	for side in [-1,1]:
		view.box(wheel,Vector3(.015,.41,.04),Vector3(side*.07,0,0),timber.darkened(.3))
		var x:float=side*.36
		view.box(node,Vector3(.065,.075,1.51),Vector3(x,.56,.18),timber.darkened(.2)).rotation.x=-.41
		view.box(node,Vector3(.08,.08,.24),Vector3(x,.825,.79),Color("684729")).rotation.x=-.41
		var leg:=Node3D.new()
		leg.name="LegL" if side<0 else "LegR"
		leg.position=Vector3(x,.59,.25)
		node.add_child(leg)
		view.box(leg,Vector3(.06,.59,.06),Vector3(0,-.295,0),iron)
		view.box(node,Vector3(.05,.28,.94),Vector3(x,.735,0),timber)
		view.box(node,Vector3(.69,.28,.05),Vector3(0,.735,side*.445),timber.lightened(.06))
		for z in [-.39,.39]:
			view.box(node,Vector3(.014,.29,.055),Vector3(side*.39,.735,z),iron)
	for i in 4:
		view.box(node,Vector3(.175,.055,.91),Vector3((i-1.5)*.18,.59,0),timber.lightened(i*.04))

func update_live() -> void:
	station.update_status(view.state.frontier.station)
	for id in wreck_colliders: _update_wreck(id)
	for id in view.state.Frontier.FACTORIES:
		if ruin_labels.has(id): _update_factory(id,view.state.Frontier.FACTORIES[id])
	for id in ruin_vegetation:
		ruin_vegetation[id].visible = view.state.frontier.ruin_overgrowth.get(str(id),true)
	for id in ruin_salvage:
		var recovered: bool = view.state.frontier.ruin_recovered if id == 0 else id in view.state.frontier.recovered_houses
		if ruin_salvage[id].visible == recovered:
			ruin_salvage[id].visible = not recovered
			ruin_labels[id].text = view.state.Frontier.RUINS[id].name.to_upper() + (" · SALVAGED" if recovered else " · SURVIVAL")
	if revision!=view.state.frontier.revision:
		revision=view.state.frontier.revision
		# All selected outlines share one unshaded draw call; rebuild only on change.
		focus_outline.visible=not view.state.frontier.focused_plots.is_empty()
		if focus_outline.visible:
			var outlines:=SurfaceTool.new()
			outlines.begin(Mesh.PRIMITIVE_TRIANGLES)
			for i in view.state.frontier.focused_plots:
				var origin:=Vector3(138+i%10,-view.state.frontier.depths[i]+0.02,100+floori(i/10.0))
				for edge in [Rect2(0,0,1,0.035),Rect2(0,0.965,1,0.035),Rect2(0,0.035,0.035,0.93),Rect2(0.965,0.035,0.035,0.93)]:
					quad(outlines,[origin+Vector3(edge.position.x,0,edge.position.y),origin+Vector3(edge.end.x,0,edge.position.y),origin+Vector3(edge.end.x,0,edge.end.y),origin+Vector3(edge.position.x,0,edge.end.y)])
			outlines.generate_normals()
			focus_outline.mesh=outlines.commit()
		else: focus_outline.mesh=null
		for child in patch_root.get_children():
			patch_root.remove_child(child)
			child.queue_free()
		var surface=SurfaceTool.new()
		surface.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in range(100):
			var depth: int=view.state.frontier.depths[i]
			var p=Vector3(138.5+i%10,-depth-0.035,100.5+floori(i/10.0))
			quad(surface,[p+Vector3(-0.5,0,-0.5),p+Vector3(0.5,0,-0.5),p+Vector3(0.5,0,0.5),p+Vector3(-0.5,0,0.5)])
			for offset in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
				var neighbour: Vector2i=Vector2i(i%10,i/10)+offset
				var other_depth: int=view.state.frontier.depths[neighbour.y*10+neighbour.x] if Rect2i(0,0,10,10).has_point(neighbour) else 0
				if depth<=other_depth: continue
				var h: float=depth-other_depth
				var edge=p+Vector3(offset.x,0,offset.y)*0.5
				var side=Vector3(-offset.y,0,offset.x)*0.5
				quad(surface,[edge-side,edge+side,edge+side+Vector3.UP*h,edge-side+Vector3.UP*h])
		# A single batched mesh, not hundreds of per-plot draw calls.
		surface.generate_normals()
		var mesh=MeshInstance3D.new()
		mesh.mesh=surface.commit()
		mesh.material_override=soil_material
		patch_root.add_child(mesh)
	for id in cart_nodes.keys():
		if not view.state.frontier.carts.any(func(c): return int(c.id)==int(id)):
			remove_child(cart_nodes[id]); cart_nodes[id].queue_free(); cart_nodes.erase(id)
	for cart in view.state.frontier.carts:
		if not cart_nodes.has(cart.id):
			var node=Node3D.new()
			add_child(node)
			var kind: String = cart.get("vehicle_kind", "cart")
			if kind == "wheelbarrow":
				_wheelbarrow(node)
			elif kind == "pickup":
				PICKUP.build(node, cart.get("broken", false))
			elif kind == "lorry":
				var visual := FLATBED.instantiate() as Node3D
				visual.name = "LorryVisual"
				visual.rotation.y = PI
				# The fifth-wheel origin is forward of the vehicle's midpoint.
				visual.position.z = -4.35
				node.add_child(visual)
			else:
				view.box(node,Vector3(1.5,0.25,2.5),Vector3(0,0.65,0),Color("53635a"))
				view.box(node,Vector3(1.3,0.65,1.3),Vector3(0,0.95,0.5),Color("846a43"))
				view.box(node,Vector3(1.1,0.45,0.65),Vector3(0,0.9,-0.95),Color("596564"))
				for x in [-0.8,0.8]:
					for z in [-0.8,0.8]:
						var wheel=view.cylinder(node,0.38,0.2,Vector3(x,0.4,z),Color("282d2b"))
						wheel.rotation.z=PI/2
			var size: Vector3 = VEHICLE_BOUNDS.get(kind, Vector3(2, 2, 3))
			var title:=label(node, view.state.Carts.display_name(cart).to_upper(), Vector3.UP * (size.y + 0.7))
			if kind=="wheelbarrow":
				title.pixel_size=.0055
				title.position.z=-.25
			view._collider(node, size, Vector3.UP * size.y * 0.5, "cart", int(cart.id))
			cart_nodes[cart.id]=node
		var node: Node3D=cart_nodes[cart.id]
		CargoVisual.update_vehicle(node,cart)
		node.position=view.state.Carts.position(cart)
		var pushed:=false
		for s in view.state.settlers:
			if s.id==int(cart.driver) and s.driving and s.need_task.is_empty():
				node.position=s.position
				pushed=true
				if not s.path.is_empty():
					var direction: Vector3=s.path[0]-s.position
					if direction.length()>0.001: node.rotation.y=atan2(-direction.x,-direction.z)
		node.position.y=view.state.walking_surface_height(node.position)
		var forward:=Vector3(-sin(node.rotation.y),0,-cos(node.rotation.y))
		var right:=Vector3(cos(node.rotation.y),0,-sin(node.rotation.y))
		# Sample near the axles as the vehicle straddles a landing or crest.
		var reach := 5.95 if cart.get("vehicle_kind")=="lorry" else 1.65
		if view.state.Carts.hand_pushed(cart):
			reach=.5
			node.get_node("Wheel").rotation.x=-float(cart.distance_driven)/.26
			for leg in ["LegL","LegR"]:
				node.get_node(leg).rotation.x=.65 if pushed else 0.0
		var front := node.position+forward*reach
		var rear := node.position-forward*reach
		if view.state.on_graded_deck(front) or view.state.on_graded_deck(rear) or view.state.on_graded_deck(node.position):
			var a: float = view.state.walking_surface_height(front)
			var b: float = view.state.walking_surface_height(rear)
			node.rotation.x = atan2(a-b,2*reach)
			node.position.y = maxf(node.position.y-0.12,(a+b)*0.5)
		else:
			node.rotation.x=atan2(view.state.walking_surface_height(node.position+forward)-view.state.walking_surface_height(node.position-forward),2.0)
		node.rotation.z=atan2(view.state.walking_surface_height(node.position+right*0.8)-view.state.walking_surface_height(node.position-right*0.8),1.6)

func quad(surface: SurfaceTool,points: Array) -> void:
	for i in [0,1,2,0,2,3]: surface.add_vertex(points[i])
