extends SceneTree
## Run headless for gameplay or with a renderer for the live salvage sequence.
const Factory := preload("res://scripts/factory_salvage.gd")
const Frontier := preload("res://scripts/frontier.gd")
const TOTALS := [2000,4000,5000,8000,16000,20118,2000,4000,8000,200,400,320,110,320,830]
const TOWERS := [Frontier.Apartment.TOWER_ID,Frontier.Apartment.GARDEN_ID]
const SAVE := "res://test-results/factories-test.json"
var checks := 0
var failures := 0
var app
var camera: Camera3D

func _init() -> void:
	run.call_deferred()

func expect(ok: bool, what: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(what)

func publish() -> void:
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()

func capture_site(id: int, level: int) -> void:
	var site: Dictionary=Frontier.RUINS[id]
	var span: float=site.area.size.x*Definitions.TILE_SIZE
	# The low comparison camera would otherwise be inside a neighbouring ruin.
	var hidden: Array[Node3D]=[]
	for other in app.view.frontier_view.ruin_labels:
		if other==id: continue
		var node: Node3D=app.view.frontier_view.ruin_labels[other].get_parent()
		if node.visible:
			node.hide()
			hidden.append(node)
	# For close comparisons, clear only the foreground trees. Restore them
	# before the map capture so the normal approach is visible.
	if id in TOWERS:
		for r in app.simulation._world.resources:
			if r.good!="wood" or r.cell.y<site.area.end.y: continue
			var tree: Node3D=app.view.resource_nodes[r.id]
			if tree.visible:
				tree.hide()
				hidden.append(tree)
	var height: float=site.height*[.49,.33,.12][level]
	if id==Frontier.Apartment.ID: height=[9.2,8.6,1.4][level]
	if id in TOWERS: height=[16.7,13.1,1.8][level]
	var focus:=Frontier.ruin_center(id)+Vector3.UP*height
	camera.size=span*[.86,.88,.9][level]
	camera.position=focus+Vector3(.43,[.38,.56,.93][level],1).normalized()*(span*.79+9)
	if id==Frontier.Apartment.ID:
		camera.size=25.5 if level<2 else 18.5
		camera.position=focus+Vector3(.34,.42 if level<2 else .93,1).normalized()*32
	if id in TOWERS:
		camera.size=[41.5,35.0,20.5][level]
		camera.position=focus+Vector3(.38 if level!=1 else .53,.39 if level<2 else .91,1).normalized()*34
	camera.look_at(focus)
	for i in 6: await process_frame
	RenderingServer.force_draw(false)
	var path:="res://test-results/factory_%d_%d.jpg"%[id,level]
	expect(root.get_texture().get_image().save_jpg(path,.94)==OK,"Capture "+path)
	if id in TOWERS and "--towers" in OS.get_cmdline_user_args():
		var toggle: CheckButton=app.inspector.get_node("ShopInventory/Overgrowth")
		toggle.button_pressed=false
		for frame in 4: await process_frame
		RenderingServer.force_draw(false)
		path="res://test-results/tower_bare_%d_%d.jpg"%[id,level]
		expect(root.get_texture().get_image().save_jpg(path,.94)==OK,"Capture "+path)
		toggle.button_pressed=true
	for node in hidden: node.show()
	if (id==Frontier.Apartment.ID and "--apartment" in OS.get_cmdline_user_args()) or (id in TOWERS and "--towers" in OS.get_cmdline_user_args()):
		# Normal orbit camera, with the neighbouring buildings back in view.
		camera.projection=Camera3D.PROJECTION_PERSPECTIVE
		camera.fov=42
		var target:=Frontier.ruin_center(id)
		camera.position=target+Vector3(sin(.3)*cos(.85),sin(.85),cos(.3)*cos(.85))*90
		camera.look_at(target)
		for frame in 5: await process_frame
		RenderingServer.force_draw(false)
		path="res://test-results/apartment_map_%d.jpg"%level if id==Frontier.Apartment.ID else "res://test-results/tower_map_%d_%d.jpg"%[id,level]
		expect(root.get_texture().get_image().save_jpg(path,.94)==OK,"Capture "+path)
		camera.projection=Camera3D.PROJECTION_ORTHOGONAL

func capture(id: int, level: int) -> void:
	if not camera: return
	for label in app.view.find_children("*","Label3D",true,false): label.visible=false
	app.view.selection.visible=false
	if id>=Frontier.ChemicalStore.ID:
		await capture_site(id,level)
		return
	var h: float=[2.58,3.1,5.52,9.8,5.7,10.4][id-10] if level==0 else 3.7 if level==1 and id>11 else .81 if level==2 else 2.73
	var center: Vector3 = Frontier.ruin_center(id)+Vector3.UP*h
	camera.size=[13.2,25.8,31.5,51.2,69.8,68.0][id-10]
	camera.position=center+Vector3(.38,.73 if level<2 else 1.05,1).normalized()*[25,33,34,36,39,52][id-10]
	if id==Frontier.Refinery.ID:
		camera.size=65 if level==2 else 60
		camera.position=center+Vector3(-.45,1.13,1).normalized()*51
	camera.look_at(center)
	for i in 6: await process_frame
	RenderingServer.force_draw(false)
	var path := "res://test-results/factory_%d_%d.jpg"%[id,level]
	expect(root.get_texture().get_image().save_jpg(path,.94)==OK,"Capture "+path)
	if level!=0 and id!=Frontier.Refinery.ID and "--factory" not in OS.get_cmdline_user_args(): return
	# A lower angle for comparison with the concept sheet. Neighbouring
	# buildings would otherwise obscure the mill and the assembly portal.
	var hidden: Array[Node3D]=[]
	for other in app.view.frontier_view.ruin_labels:
		if other==id: continue
		var neighbour: Node3D=app.view.frontier_view.ruin_labels[other].get_parent()
		if neighbour.visible:
			neighbour.hide()
			hidden.append(neighbour)
	# The isolated comparison also removes foreground tree crowns. The
	# first shot above shows the site and its surroundings as played.
	if id==Frontier.Refinery.ID or "--factory" in OS.get_cmdline_user_args():
		for resource in app.simulation._world.resources:
			if resource.good!="wood" or resource.cell.y<Frontier.ruin_area(id).position.y: continue
			var tree: Node3D=app.view.resource_nodes[resource.id]
			if tree.visible:
				tree.hide()
				hidden.append(tree)
	center.y=[3.35,4.07,6.93,10.61,7.1,10.8][id-10]
	camera.size=[11.25,21.42,25.35,44.8,51.2,48.8][id-10]
	camera.position=center+Vector3([.47,.36,.45,.71,.37,.64][id-10],.38,1).normalized()*[23,28,31,33,36,38][id-10]
	if id<Frontier.Refinery.ID and level>0:
		center.y=[2.82,3.7,4.4,4.1,5.1][id-10] if level==1 else [1.05,1.7,1.9,2.3,2.5][id-10]
		camera.size=[11.7,23.1,28.5,47.5,64.9][id-10] if level==1 else [11.9,23.8,29.1,49.2,75.0][id-10]
		camera.position=center+Vector3(.39,.63 if level==1 else .96,1).normalized()*[21,31,31,37,42][id-10]
	if id==Frontier.Refinery.ID:
		center.y=[9.9,5.8,1.3][level]
		camera.size=[50,51,53][level]
		camera.position=center+Vector3(.54,[.5,.68,1.02][level],1).normalized()*46
	camera.look_at(center)
	for i in 5: await process_frame
	RenderingServer.force_draw(false)
	path="res://test-results/factory_%d_%s.jpg"%[id,["front","damaged","foundation"][level]]
	expect(root.get_texture().get_image().save_jpg(path,.94)==OK,"Capture "+path)
	if (id==Frontier.Refinery.ID and "--refinery" in OS.get_cmdline_user_args()) or "--factory" in OS.get_cmdline_user_args():
		var toggle: CheckButton=app.inspector.get_node("ShopInventory/Overgrowth")
		toggle.button_pressed=false
		for frame in 5: await process_frame
		RenderingServer.force_draw(false)
		var bare_path:="res://test-results/refinery_bare_%d.jpg"%level if id==Frontier.Refinery.ID else "res://test-results/bare_%d_%d.jpg"%[id,level]
		expect(root.get_texture().get_image().save_jpg(bare_path,.94)==OK,"Capture "+bare_path)
		toggle.button_pressed=true
	for neighbour in hidden: neighbour.show()

func check_walkup_materials(model: Node3D, damage: int) -> void:
	for detail in ["near","medium","far"]:
		var surfaces: Dictionary={}
		var tinted_plaster:=false
		for part in model.find_children("*_"+detail,"MeshInstance3D",true,false):
			for i in part.mesh.get_surface_count():
				var mat:=part.get_active_material(i) as StandardMaterial3D
				if not mat: continue
				surfaces[mat.resource_name]=mat
				if mat.resource_name=="Apartment_plaster" and not tinted_plaster and mat.vertex_color_use_as_albedo:
					var colours: PackedColorArray=part.mesh.surface_get_arrays(i)[Mesh.ARRAY_COLOR]
					for colour in colours:
						if colour!=colours[0]:
							tinted_plaster=true
							break
		expect(tinted_plaster,"Walk-up plaster retains contact shading at "+detail)
		var keys:=["plaster","brick","bond","concrete","iron"]
		if damage<2: keys.append_array(["enamel","felt","wood"])
		for key in keys:
			var mat:=surfaces.get("Apartment_"+key) as StandardMaterial3D
			expect(mat!=null and mat.normal_enabled and mat.normal_texture!=null and mat.roughness_texture!=null,
				"Walk-up %d needs %s relief and roughness at %s"%[damage,key,detail])
		if detail=="near" and damage<2:
			expect(surfaces.has("Apartment_glass") and surfaces.Apartment_glass.roughness<.35,"Smooth broken glass")
			expect(surfaces.has("Apartment_iron") and surfaces.Apartment_iron.metallic>.5,"Exposed iron")

func check_tower_materials(model: Node3D, damage: int) -> void:
	for detail in ["near","medium","far"]:
		var surfaces: Dictionary={}
		var shaded:=false
		for part in model.find_children("*_"+detail,"MeshInstance3D",true,false):
			for i in part.mesh.get_surface_count():
				var mat:=part.get_active_material(i) as StandardMaterial3D
				if not mat: continue
				surfaces[mat.resource_name]=mat
				if mat.resource_name=="Tower_concrete" and mat.vertex_color_use_as_albedo and not shaded:
					var colours: PackedColorArray=part.mesh.surface_get_arrays(i)[Mesh.ARRAY_COLOR]
					for colour in colours:
						if colour!=colours[0]:
							shaded=true
							break
		expect(shaded,"Tower concrete retains contact shadows at "+detail)
		var required:=["concrete","block","iron","screen"]
		if damage<2: required.append_array(["panel","felt","wood"])
		for key in required:
			var mat:=surfaces.get("Tower_"+key) as StandardMaterial3D
			expect(mat!=null and mat.normal_enabled and mat.normal_texture!=null and mat.roughness_texture!=null,
				"Tower %d needs %s relief and roughness at %s"%[damage,key,detail])
		for key in ["wall","brick","bond","plaster"]:
			expect(not surfaces.has("Tower_"+key),"No house masonry on tower "+detail)
		if damage<2:
			expect(surfaces.has("Tower_glass") and surfaces.Tower_glass.roughness<.35,"Glazed lift shaft and balconies")

func check_mill_materials(model: Node3D, damage: int) -> void:
	var required:=["plaster","scale","concrete"]
	if damage<2: required.append_array(["zinc","wood","alloy","enamel","cotton"])
	else: required.append("brick")
	for detail in ["near","medium","far"]:
		var finishes: Dictionary={}
		for part in model.find_children("*_"+detail,"MeshInstance3D",true,false):
			for i in part.mesh.get_surface_count():
				var mat:=part.get_active_material(i) as StandardMaterial3D
				if mat: finishes[mat.resource_name]=mat
		for key in required:
			var mat:=finishes.get("TextileMill_"+key) as StandardMaterial3D
			expect(mat!=null and mat.vertex_color_use_as_albedo and mat.normal_enabled and mat.normal_texture!=null and mat.roughness_texture!=null,
				"Textile mill %d needs tinted %s, relief and roughness at %s"%[damage,key,detail])
		if damage==0 or (damage==1 and detail!="far"):
			expect(finishes.has("TextileMill_glass"),"Broken northlights at "+detail)
		if damage==2:
			expect(not finishes.has("TextileMill_cotton"),"No cloth on the mill foundation")
			if detail!="far": expect(finishes.has("TextileMill_zinc"),"Folded roof remnants")
		for group in ["WestPitch","CentrePitch","EastPitch","Services","Loom1","Loom2","Loom3","Fabric4"]:
			expect(model.has_node(group+"/"+group+"_"+detail)==(damage==0),"Textile mill %s at %s"%[group,detail])
		for group in ["Frames","BentRoof"]:
			expect(model.has_node(group+"/"+group+"_"+detail)==(damage==1),"Damaged mill %s at %s"%[group,detail])
		expect(model.has_node("Wreckage/Wreckage_"+detail)==(damage>0),"Mill wreckage at "+detail)

func check_shop_materials(model: Node3D, damage: int) -> void:
	var required:=["bond","wood","scale","concrete"]
	if damage<2: required.append_array(["clay","alloy","enamel"])
	else: required.append("brick")
	for detail in ["near","medium","far"]:
		var finishes: Dictionary={}
		for part in model.find_children("*_"+detail,"MeshInstance3D",true,false):
			for i in part.mesh.get_surface_count():
				var mat:=part.get_active_material(i) as StandardMaterial3D
				if mat: finishes[mat.resource_name]=mat
		for key in required:
			var mat:=finishes.get("MachineShop_"+key) as StandardMaterial3D
			expect(mat!=null and mat.vertex_color_use_as_albedo and mat.normal_enabled and mat.normal_texture!=null and mat.roughness_texture!=null,
				"Machine shop %d needs tinted %s, relief and roughness at %s"%[damage,key,detail])
		if damage==0 and detail!="far":
			expect(finishes.has("MachineShop_glass"),"Shop window at "+detail)
		if damage==2:
			expect(not finishes.has("MachineShop_enamel"),"No machine castings on the foundation")
		for group in ["Lathe","Drill"]:
			expect(model.has_node(group+"/"+group+"_"+detail)==(damage==0),"Shop %s at %s"%[group,detail])
		expect(model.has_node("Wreckage/Wreckage_"+detail)==(damage>0),"Shop wreckage at "+detail)

func check_works_materials(model: Node3D, damage: int) -> void:
	var required:=["yellow","enamel","oxide","concrete"]
	if damage<2: required.append_array(["sheet","alloy","wood"])
	else: required.append("brick")
	for detail in ["near","medium","far"]:
		var finishes: Dictionary={}
		for part in model.find_children("*_"+detail,"MeshInstance3D",true,false):
			for i in part.mesh.get_surface_count():
				var mat:=part.get_active_material(i) as StandardMaterial3D
				if mat: finishes[mat.resource_name]=mat
		for key in required:
			var mat:=finishes.get("AssemblyWorks_"+key) as StandardMaterial3D
			expect(mat!=null and mat.vertex_color_use_as_albedo and mat.normal_enabled and mat.normal_texture!=null and mat.roughness_texture!=null,
				"Assembly works %d needs tinted %s, relief and roughness at %s"%[damage,key,detail])
		for group in ["Presses","Trolley","Gantry","BentEast","BentWest","BentRear","EndFrames"]:
			expect(model.has_node(group+"/"+group+"_"+detail)==(damage<2),"Works %s at %s"%[group,detail])
		expect(model.has_node("Wreckage/Wreckage_"+detail)==(damage>0),"Collapsed hall remnants at "+detail)
		expect(model.has_node("Fracture/Fracture_"+detail)==(damage==1),"Broken crane at "+detail)
		expect(model.has_node("Pools/Pools_"+detail),"Weathered yard at "+detail)

func check_foundry_materials(model: Node3D, damage: int) -> void:
	var required:=["clinker","scale","brick","concrete"]
	if damage<2: required.append_array(["alloy","wood"])
	for detail in ["near","medium","far"]:
		var finishes: Dictionary={}
		for part in model.find_children("*_"+detail,"MeshInstance3D",true,false):
			for i in part.mesh.get_surface_count():
				var mat:=part.get_active_material(i) as StandardMaterial3D
				if mat: finishes[mat.resource_name]=mat
		for key in required:
			var mat:=finishes.get("Foundry_"+key) as StandardMaterial3D
			expect(mat!=null and mat.vertex_color_use_as_albedo and mat.normal_enabled and mat.normal_texture!=null and mat.roughness_texture!=null,
				"Foundry %d needs tinted %s, relief and roughness at %s"%[damage,key,detail])
		expect(finishes.has("Foundry_scale") and finishes.Foundry_scale.metallic>.3,"Weathered steel at "+detail)
		for group in ["Chimney","Furnace","Ladle"]:
			expect(model.has_node(group+"/"+group+"_"+detail)==(damage<2),"Foundry %s at %s"%[group,detail])
		expect(model.has_node("Wreckage/Wreckage_"+detail),"Fallen truss at "+detail)
		expect(model.has_node("Remains/Remains_"+detail)==(damage==2),"Foundry footing at "+detail)

func check_bottling_materials(model: Node3D, damage: int) -> void:
	var required:=["tile","concrete","alloy","iron"]
	if damage==0: required.append("felt")
	if damage<2: required.append_array(["steel","wood"])
	else: required.append("brick")
	for detail in ["near","medium","far"]:
		var finishes: Dictionary={}
		for part in model.find_children("*_"+detail,"MeshInstance3D",true,false):
			for index in part.mesh.get_surface_count():
				var mat:=part.get_active_material(index) as StandardMaterial3D
				if mat: finishes[mat.resource_name]=mat
		for key in required:
			var mat:=finishes.get("BottlingPlant_"+key) as StandardMaterial3D
			expect(mat!=null and mat.vertex_color_use_as_albedo and mat.normal_enabled and mat.normal_texture!=null and mat.roughness_texture!=null,
				"Bottling plant %d needs tinted %s, relief and roughness at %s"%[damage,key,detail])
		if damage<2:
			expect(finishes.has("BottlingPlant_steel") and finishes.BottlingPlant_steel.metallic>.6,"Rolled steel at "+detail)
			for i in range(3): expect(model.has_node("Vessel%d/Vessel%d_%s"%[i,i,detail]),"Tank %d at %s"%[i,detail])
		else:
			expect(model.has_node("Remains/Remains_"+detail) and not model.has_node("Line"),"Tank bases only at "+detail)

func check_refinery_materials(model: Node3D, damage: int) -> void:
	var required:=["alloy","paint","jacket","iron","asphalt","concrete"]
	required.append("brick" if damage==2 else "wood")
	for detail in ["near","medium","far"]:
		var finishes: Dictionary={}
		var shaded:=false
		for part in model.find_children("*_"+detail,"MeshInstance3D",true,false):
			for index in part.mesh.get_surface_count():
				var mat:=part.get_active_material(index) as StandardMaterial3D
				if not mat: continue
				finishes[mat.resource_name]=mat
				if mat.resource_name!="Refinery_alloy" or shaded or not mat.vertex_color_use_as_albedo: continue
				var tint: PackedColorArray=part.mesh.surface_get_arrays(index)[Mesh.ARRAY_COLOR]
				for colour in tint:
					if colour!=tint[0]:
						shaded=true
						break
		expect(shaded,"Refinery alloy retains contact shading at "+detail)
		for key in required:
			var mat:=finishes.get("Refinery_"+key) as StandardMaterial3D
			expect(mat!=null and mat.normal_enabled and mat.normal_texture!=null and mat.roughness_texture!=null,
				"Refinery %d needs %s relief and roughness at %s"%[damage,key,detail])
		expect(finishes.has("Refinery_alloy") and finishes.Refinery_alloy.metallic>.6,"Bare pipework at "+detail)
		if damage<2:
			expect(finishes.has("Refinery_glass") and finishes.Refinery_glass.roughness<.35,"Control room glazing")
		else:
			expect(model.has_node("Skirts/Skirts_"+detail),"Foundation retains torn tank skirts")

const CHEMICALS := [Frontier.ChemicalStore.ID, Frontier.SolventPlant.ID, Frontier.TankFarm.ID]

func check_chemical_materials(model: Node3D,id: int,damage: int) -> void:
	var surfaces := {
		Frontier.ChemicalStore.ID:["cloth","bond","sheet","enamel"],
		Frontier.SolventPlant.ID:["tile","alloy","enamel"],
		Frontier.TankFarm.ID:["jacket","yellow","alloy","sheet"]
	}
	for detail in ["near","medium","far"]:
		var finishes: Dictionary={}
		for part in model.find_children("*_"+detail,"MeshInstance3D",true,false):
			for i in part.mesh.get_surface_count():
				var mat:=part.get_active_material(i) as StandardMaterial3D
				if finishes.has(mat.resource_name): continue
				finishes[mat.resource_name]=mat
				var colors: PackedColorArray=part.mesh.surface_get_arrays(i)[Mesh.ARRAY_COLOR]
				expect(not colors.is_empty() and mat.vertex_color_use_as_albedo,"Chemical tint "+mat.resource_name)
		var required := ["concrete","brick"]
		if damage<2: required.append_array(surfaces[id])
		for k in required:
			var mat:=finishes.get("Chemical_"+k) as StandardMaterial3D
			expect(mat!=null and mat.normal_enabled and mat.normal_texture!=null and mat.roughness_texture!=null,
				"Site %d level %d needs %s relief and roughness at %s"%[id,damage,k,detail])
		expect(not finishes.has("Chemical_wall") and not finishes.has("Chemical_metal"),"Replace generic chemical finishes")
		if damage<2 and id!=Frontier.ChemicalStore.ID:
			expect(finishes.has("Chemical_alloy") and finishes.Chemical_alloy.metallic>.6,"Weathered alloy")
		if damage==2:
			expect(not finishes.has("Chemical_cloth") and not finishes.has("Chemical_paint"),"No loose stock in the foundation")

func inspect(w: WorldState, id: int) -> void:
	var site: Dictionary=Frontier.FACTORIES[id]
	var initial: int=TOTALS[id-10]
	var view=app.view.frontier_view
	app._select("ruin",id)
	var panel=app.inspector.get_node("ShopInventory")
	expect(app.live_details.text.contains(str(initial)),"Inspector quantity")
	expect(app.live_details.text.contains("0/%d"%site.stock.size()),"Survey count")
	expect(Factory.total(w.frontier[site.inventory])==initial,"Stock")
	if id==Frontier.Refinery.ID:
		expect(panel.goods.get_item_text(0)=="Stale diesel","Grade 1 diesel is explicitly stale")
		expect(not w.settlers[2].can_carry("diesel"),"Liquids require a vehicle")
		expect(w.resources.all(func(r): return not site.area.has_point(r.cell)),"No trees inside refinery")
		for y in range(site.area.position.y,site.area.end.y):
			for dx in range(12,18):
				expect(w.walkable(Vector2i(site.area.position.x+dx,y)),"Continuous north-south lane")
	if id>=Frontier.ChemicalStore.ID:
		for offset in site.lane.size.y:
			var centre: Vector2i=site.lane.position+Vector2i.DOWN*offset
			for dx in [-1,0,1]:
				expect(w.walkable(centre+Vector2i.RIGHT*dx),"Clear truck approach")
		for contents in site.stock.values():
			for good in contents:
				if Definitions.GOODS[Factory.Inventory.good(good)].unit=="L": expect(not w.settlers[2].can_carry(good),"Vehicle required for "+good)
	if Frontier.RUINS[id].has("wing"):
		expect(app.view.selection.get_child_count()==(8 if Frontier.RUINS[id].get("east",false) else 6),"Outline")
	for kind in ["lorry","pickup"]:
		var dock:=Factory.dock(site,{"vehicle_kind":kind})
		expect(not w.navigation.get_id_path(w.depot,dock).is_empty(),"Route from camp")
	for key in site.stock:
		expect(w.walkable(Factory.door(site,key)),"Approach "+key)
		for good in site.stock[key]:
			expect(Definitions.can_transport(Factory.Inventory.good(good),"cart"),"Haul "+good)
	for kind in ["lorry","cart","pickup"]:
		var tile:=Factory.dock(site,{"vehicle_kind":kind})
		expect(w.walkable(tile) and not w.frontier.placement_error(w,"tent",tile,0,-1).is_empty(),"Dock "+kind)
	for x in range(site.area.position.x,site.area.end.x):
		for y in range(site.area.position.y,site.area.end.y):
			var tile:=Vector2i(x,y)
			var blocked:=Frontier.ruin_blocks(id).any(func(block): return block.has_point(tile))
			expect(w.walkable(tile)!=blocked,"Footprint %s"%tile)
	for level in [0,1,2]:
		panel.damage.select(level)
		panel.damage.item_selected.emit(level)
		expect(view.damage_levels[id]==level,"Appearance")
		var model: Node3D=view.factory_models[id]
		if id==Frontier.Apartment.ID: check_walkup_materials(model,level)
		if id in TOWERS: check_tower_materials(model,level)
		if id==Frontier.Mill.ID: check_mill_materials(model,level)
		if id==Frontier.Shop.ID: check_shop_materials(model,level)
		if id==Frontier.Works.ID: check_works_materials(model,level)
		if id==Frontier.Foundry.ID: check_foundry_materials(model,level)
		if id==Frontier.Plant.ID: check_bottling_materials(model,level)
		if id==Frontier.Refinery.ID: check_refinery_materials(model,level)
		if id in CHEMICALS:
			expect(site.get("overgrowth",false),"Chemical ruins support clearing")
			check_chemical_materials(model,id,level)
		if site.get("overgrowth",false):
			var canopy: Node3D=model.get_node("Overgrowth")
			var toggle: CheckButton=panel.get_node("Overgrowth")
			expect(toggle.button_pressed and canopy.visible,"Ruin starts overgrown")
			if id in TOWERS:
				expect(w.resources.all(func(r): return not site.area.has_point(r.cell)),"Clear tower footprint")
				expect(view.ruin_labels[id].position.y>[30.0,24.0,3.0][level],"Tower height")
				if level==0:
					expect(model.has_node("East9") and not model.has_node("East10"),"Ten east floors")
					expect(model.has_node("West5") and model.has_node("West6")==(id==Frontier.Apartment.TOWER_ID),"Stepped garden wing")
			var groups:=["Vines","Ledges","Meadow","Understory"]
			if id in TOWERS and level<2: groups.append("Tendrils")
			if id==Frontier.Mill.ID:
				groups.append("Fringe")
				if level<2: groups.append_array(["Valleys","Seams"])
				if level==0: groups.append("Gables")
			if id==Frontier.Shop.ID:
				groups.append("Verges")
				if level==0: groups.append("RoofBeds")
			if id==Frontier.Works.ID:
				groups.append_array(["EastIvy","WestIvy","TracksGrass","ApronGrass","RearBank","JointGrass"])
				if level<2: groups.append_array(["CraneIvy","PortalIvy","RearIvy"])
				groups.append("ScrapIvy" if level else "SeamIvy")
				groups.append("Pioneers" if level else "Crests")
			if id==Frontier.Foundry.ID:
				groups.append_array(["Tendrils","Verges","Banks","Fringe"])
				if level<2: groups.append_array(["Returns","Nave","TrussIvy"])
				else: groups.append("Drifts")
			if id==Frontier.Refinery.ID:
				groups.append_array(["Pioneers","Roadside","Verges","Drifts"])
				if level==2: groups.append("Paving")
				else: groups.append_array(["Risers","FanHall","Dock","RoofBeds","Crowns"])
			for group in groups:
				for detail in ["near","medium","far"]:
					var part:=canopy.get_node_or_null(group+"_"+detail) as MeshInstance3D
					expect(part!=null and part.mesh!=null,"Ruin %d level %d needs %s_%s"%[id,level,group,detail])
					if not part or not part.mesh: continue
					expect(part.get_aabb().end.y<view.ruin_labels[id].position.y,"Label clears "+group+" at "+detail)
			for detail in ["near","medium","far"]:
				var vines:=canopy.get_node_or_null("Vines_"+detail) as MeshInstance3D
				if not vines or not vines.mesh: continue
				var textured:=false
				for surface in vines.mesh.get_surface_count():
					var mat:=vines.get_active_material(surface) as BaseMaterial3D
					if mat and mat.albedo_texture and mat.albedo_texture.resource_path.ends_with("leaf_atlas_color.png"):
						textured=mat.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
				expect(textured,"Shared cutout leaves at "+detail)
			toggle.button_pressed=false
			expect(not canopy.visible and model.visible,"Turn off foliage independently")
			expect(not Factory.available(site,w.frontier).is_empty(),"Changing foliage keeps the salvage")
			toggle.button_pressed=true
			expect(canopy.visible,"Restore vegetation")
			if id==Frontier.Refinery.ID:
				expect(view.ruin_labels[id].position.y>[28.0,12.0,5.0][level],"Label clears refinery")
				expect(model.has_node("Tank1")==(level<2),"Tank present only before foundation")
				if level<2:
					expect(model.has_node("Bay5A1") and model.has_node("Bay5B2"),"Dispatch pallets present")
			elif id<Frontier.Refinery.ID:
				if level==0:
					var equipment: String=["Lathe","Loom1","Line","Bay0A1","Presses"][id-10]
					expect(model.get_node(equipment).visible,"Original equipment visible")
				for mesh in canopy.get_children():
					expect(mesh.get_aabb().end.y<view.ruin_labels[id].position.y,"Factory label clears all growth")
			elif id>=Frontier.Grocery.ID:
				expect(w.resources.all(func(r): return not site.area.has_point(r.cell)),"No resources buried in shop")
				for i in site.stock.size():
					expect(model.has_node("Bay%dB2"%i)==(level<2),"Shop shelf or fixture follows damage")
					expect(model.has_node("Bricks%dPile3"%i)==(level==2),"Shop brick piles follow damage")
			elif id in CHEMICALS:
				for mesh in canopy.get_children():
					expect(mesh.get_aabb().end.y<view.ruin_labels[id].position.y,"Label clears chemical vegetation")
			else:
				expect(view.ruin_labels[id].position.y>(16.0 if level<2 else 2.3),"Label clears apartment")
				if level<2:
					expect(model.has_node("Bay2A1") and model.has_node("Bay2A2"),"Kitchen appliances present")
		for mesh in model.find_children("*","MeshInstance3D",true,false):
			var box: AABB=mesh.get_aabb()
			expect(box.position.x>=-site.area.size.x-.001 and box.end.x<=site.area.size.x+.001 and box.position.z>=-site.area.size.y-.001 and box.end.z<=site.area.size.y+.001,"Bounds "+str(mesh.name))
			expect(mesh.visibility_range_begin==view.DETAIL_RANGES[mesh.name.get_slice("_",1)].x,"LOD")
		await capture(id,level)
		expect(Factory.total(w.frontier[site.inventory])==initial,"Appearance preserves inventory")
		if level==2:
			var visible_stock:=Factory.available(site,w.frontier)
			var material: String="concrete_block" if id in TOWERS else "brick"
			var pile: String="Blocks0Pile1" if id in TOWERS else "Bricks0Pile1"
			expect(panel.damage.get_item_text(2).contains("concrete blocks" if id in TOWERS else "bricks"),"Correct foundation label")
			expect(panel.goods.item_count==1 and panel.goods.get_item_metadata(0)==material,"Inspector only offers "+material)
			expect(app.live_details.text.contains(str(Factory.total(visible_stock))),"Inspector reports foundation stock")
			for section in site.stock:
				expect(visible_stock[section].keys()==[material],"Only "+material+" in "+section)
			expect(not model.has_node("Bay0A1") and model.get_node(pile).visible,"Only masonry piles visible")
			var key: String=site.stock.keys()[0]
			w.frontier.foundation_bricks[str(id)]={key:0}
			publish()
			expect(not model.get_node(pile).visible,"Depleted masonry disappears")
			if id==Frontier.Refinery.ID:
				expect(not model.has_node("Bay5A1") and not model.has_node("Bay5B2"),"No refinery supplies in foundation")
			elif id==Frontier.Apartment.ID or id in TOWERS:
				expect(not model.has_node("Bay2A1") and not model.has_node("Bay2A2"),"No kitchen appliances in foundation")
			w.frontier.foundation_bricks.erase(str(id))
			continue
		if level==0 and id<12: continue
		var first: String=site.stock.keys()[0]
		var stock: Dictionary=w.frontier[site.inventory]
		if id==Frontier.Hypermarket.ID and level==0:
			stock.receiving.motor=0
			stock.receiving.compressor=0
			publish()
			expect(not model.get_node("Bay3B1").visible and model.get_node("Bay3A1").visible,"Dock machinery clears separately from crates")
			stock.receiving=site.stock.receiving.duplicate()
			publish()
		if id==Frontier.Plant.ID and level==0:
			var row:=model.get_node("BayBottles1") as Node3D
			expect(row.visible and model.get_node("BayBottles3").visible,"Full bottle run")
			stock[first].bottles=1
			publish()
			expect(row.visible and not model.get_node("BayBottles2").visible,"Last bottles on rollers")
			stock[first].bottles=0
			publish()
			expect(not row.visible and model.get_node("Line").visible,"Empty rollers remain")
			stock[first].bottles=site.stock[first].bottles
			stock[first].motor=0
			stock[first].moving_parts=0
			publish()
			expect(not row.visible and not model.get_node("Line").visible,"No floating bottles after stripping conveyor")
		for good in stock[first]: stock[first][good]=0
		publish()
		expect(not model.get_node("Bay0A1").visible and not model.get_node("Bay0B1").visible and model.get_node("Bay1A1").visible,"Deplete one bay")
		if site.get("overgrowth",false):
			expect(model.get_node("Overgrowth").visible,"Empty bay leaves foliage in place")
			panel.get_node("Overgrowth").button_pressed=false
			expect(not model.get_node("Bay0A1").visible,"Hiding ivy does not restore salvaged goods")
			panel.get_node("Overgrowth").button_pressed=true
		if id==Frontier.Works.ID:
			expect(model.get_node("Presses").visible,"Machine row remains until both halls are stripped")
			for good in stock.conveyor_hall: stock.conveyor_hall[good]=0
			publish()
			expect(not model.get_node("Presses").visible and model.get_node("Trolley").visible,"Stripped halls keep the crane")
			stock.conveyor_hall=site.stock.conveyor_hall.duplicate()
		stock[first]=site.stock[first].duplicate()
		publish()
		expect(model.get_node("Bay0A1").visible,"Restore test stock")
	if id<Frontier.Refinery.ID or id>=Frontier.Grocery.ID:
		var vegetation: CheckButton=panel.get_node("Overgrowth")
		vegetation.button_pressed=false
		for damage in [0,1,2]:
			panel.damage.select(damage)
			panel.damage.item_selected.emit(damage)
			expect(not view.factory_models[id].get_node("Overgrowth").visible,"Damage swap preserves bare ruin")
		vegetation.button_pressed=true
	panel.damage.select(0)
	panel.damage.item_selected.emit(0)

func test_foundation(site: Dictionary) -> void:
	var w:=WorldState.new()
	var f=w.frontier
	var first: String=site.stock.keys()[0]
	var id:=str(site.id)
	f.factory_damage[id]=2
	f[site.surveys].assign(site.stock.keys())
	var piles:=Factory.available(site,f)
	var initial:=Factory.total(piles)
	if site.id==Frontier.Refinery.ID: expect(initial==216,"Refinery has 36 bricks per section")
	var material: String="concrete_block" if Frontier.RUINS[site.id].get("model",site.id) in TOWERS or site.id in [81,82] else "brick"
	if Frontier.RUINS[site.id].get("model",site.id) in TOWERS:
		expect(initial==72,"Tower foundations have 24 kg of concrete blocks per section")
		for key in piles:
			expect(piles[key]=={"concrete_block":24},"Concrete blocks only")
		var legacy: Dictionary=JSON.parse_string(JSON.stringify(f.to_dict()))
		legacy.foundation_bricks[id]={first:7}
		f.restore(legacy)
		expect(Factory.available(site,f)[first]=={"concrete_block":7},"Preserve old tower depletion")
		f.foundation_bricks.erase(id)
	if site.id==Frontier.Apartment.ID:
		expect(initial==69,"Apartment foundations have 23 bricks per section")
	var worker:=SettlerData.new()
	worker.position=Definitions.tile_center(Factory.door(site,first))
	if Frontier.RUINS[site.id].get("model",site.id) in TOWERS:
		for banned in ["brick","rebar","concrete"]:
			expect(not Factory.collect(site,w,{"section":first,"good":banned},worker,{}).ok,"Reject "+banned)
	var args:={"section":first,"good":material}
	var hand:=Factory.collect(site,w,args,worker,{})
	expect(hand.ok and worker.carried_good==material and worker.carried_amount>0,"Collect masonry by hand")
	var driver:=SettlerData.new()
	driver.id=202
	w.settlers.append(driver)
	var cart:=w.Carts.create(w,Factory.dock(site,{"vehicle_kind":"lorry"}),"lorry")
	driver.cart_id=cart.id
	driver.driving=true
	cart.driver=driver.id
	args.cart=cart.id
	for section in site.stock:
		args.section=section
		for good in site.stock[section]:
			if good==material: continue
			args.good=good
			expect(not Factory.collect(site,w,args,null,cart).ok,"Reject foundation "+good)
	expect(w.Carts.count(cart)==0,"No hidden cargo")
	f.factory_damage[id]=0
	expect(Factory.available(site,f)[first].has(site.stock[first].keys()[0]),"Ordinary stock still accessible")
	f.factory_damage[id]=2
	var saved: Dictionary=JSON.parse_string(JSON.stringify(f.to_dict()))
	f.restore(saved)
	expect(Factory.total(Factory.available(site,f))==initial-hand.amount,"Partial masonry stock survives reload and swaps")
	cart=w.Carts.get_cart(w,driver.cart_id)
	args={"section":first,"cart":driver.cart_id,"all":true}
	var delivered: int=hand.amount
	for trip in 40:
		if site.id in f.recovered_houses: break
		var load_result:=Factory.collect(site,w,args,null,cart)
		expect(load_result.ok and cart.cargo.keys()==[material],"Foundation load contains only "+material)
		if not load_result.ok: break
		delivered+=int(cart.cargo[material])
		cart.cargo.clear()
	expect(delivered==initial and site.id in f.recovered_houses,"Exhaust finite masonry stock")
	f.restore(JSON.parse_string(JSON.stringify(f.to_dict())))
	expect(Factory.total(Factory.available(site,f))==0,"Empty foundation stays empty")
	f.factory_damage[id]=1
	expect(Factory.total(Factory.available(site,f))==0,"No second recovery after clearing site")

func travel(w: WorldState, cart: Dictionary, site: Dictionary) -> bool:
	for i in range(100):
		if Factory.parked(site,w,cart): return true
		w.Movement.advance(w,30)
		w.Carts.tick(w)
	return false

func test_round_trips(id: int, kind: String) -> void:
	var site: Dictionary=Frontier.FACTORIES[id]
	var w := WorldState.new()
	var stores: Dictionary={12:Vector2i(31,-7),13:Vector2i(93,87),14:Vector2i(112,34),15:Vector2i(101,-7)}
	w.needs_enabled=false
	if id>=Frontier.ChemicalStore.ID:
		w.create_map(812,false)
		stores[id]=site.area.position+Vector2i(0,site.area.size.y+3)
	# The tree west of the garden loading lane leaves space one tile farther west.
	if id in [Frontier.Apartment.GARDEN_ID,Frontier.Grocery.ID]: stores[id]+=Vector2i.LEFT
	var store:=w.place_building("storage",stores[id],0,true)
	if not store:
		expect(false,w.placement_error("storage",stores[id],0,-1,true))
		return
	var start:=store.entrance_tile()
	var cart:=w.Carts.create(w,start,kind)
	var driver:=SettlerData.new()
	driver.id=w.next_id
	w.next_id+=1
	driver.position=Definitions.tile_center(start)
	w.settlers.append(driver)
	w.stock["diesel@2"]=25
	var expected:=w.stock.duplicate()
	for group in site.stock.values():
		for good in group: expected[good]=expected.get(good,0)+group[good]
	expect(w.Carts.assign_driver(w,cart,driver),"Assign driver")
	w.Carts.tick(w)
	var args:={"cart":int(cart.id),"section":site.stock.keys()[0],"all":true}
	w.frontier[site.surveys].assign(site.stock.keys())
	w.frontier.dismantled[str(id)]=site.stock.keys()
	expect(not Factory.collect(site,w,args,null,cart).ok,"No remote loading")
	expect(w.Carts.order(w,cart,Factory.dock(site,cart),true),"Route to factory")
	var manifest:=preload("res://tests/salvage_manifest.gd").new(site.stock,kind)
	var trips:=0
	while Factory.total(w.frontier[site.inventory])>0 and trips<manifest.trips:
		if not travel(w,cart,site):
			expect(false,"Could not park "+kind+" mode "+str(cart.mode))
			return
		cart.fuel_metres=1000.0 # Isolate loading from fuel errands on long runs.
		var result:=Factory.collect(site,w,args,null,cart)
		expect(result.ok and manifest.accept(cart.cargo,result.amount),"Full or final load of one good")
		if not result.ok: return
		expect(not Factory.collect(site,w,args,null,cart).ok,"No double load")
		cart.mode="unload"
		expect(not Factory.parked(site,w,cart),"Cannot load during unload")
		if not travel(w,cart,site):
			expect(false,"Return trip failed for "+kind)
			return
		trips+=1
		expect(w.Carts.count(cart)==0,"Reaches storage and empties")
	expect(trips==manifest.trips and trips>=(1 if id>=Frontier.Apartment.ID else 2),"Trip count")
	for group in site.stock.values():
		for good in group:
			expect(w.stock[good]==expected[good],"Conserved "+good)
	print(site.title," ",kind," delivered all goods in ",trips," load" if trips==1 else " loads")

func surveys_and_saves(w: WorldState) -> void:
	var s:=w.settlers[2]
	for id in range(12,Frontier.VALLEY_RUINS.size()):
		var site: Dictionary=Frontier.FACTORIES[id]
		for key in site.stock:
			expect(w.frontier.recover_ruin(w,s,id,key),"Start survey "+key)
			for step in 500:
				w.Movement.advance(w,Definitions.TICK)
				w.frontier.tick(w)
				if key in w.frontier[site.surveys]: break
			expect(key in w.frontier[site.surveys],"Reach "+key)
		var section: String=site.stock.keys()[0]
		var good: String=site.stock[section].keys()[0]
		w.frontier[site.inventory][section][good]-=17
		app._command("factory_damage",{"ruin":id,"level":id%3})
	expect(app._command("ruin_overgrowth",{"ruin":Frontier.Apartment.ID,"enabled":false}).ok,"Change apartment appearance")
	expect(not app._command("ruin_overgrowth",{"ruin":0,"enabled":false}).ok,"Reject unsupported site")
	for id in CHEMICALS:
		expect(app._command("ruin_overgrowth",{"ruin":id,"enabled":id%2==1}).ok,"Set chemical vegetation")
	expect(app._command("ruin_overgrowth",{"ruin":Frontier.Apartment.TOWER_ID,"enabled":false}).ok,"Disable one tower")
	expect(app._command("ruin_overgrowth",{"ruin":Frontier.Refinery.ID,"enabled":false}).ok,"Disable refinery foliage")
	for id in range(Frontier.Shop.ID,Frontier.Refinery.ID):
		expect(app._command("ruin_overgrowth",{"ruin":id,"enabled":id%2==0}).ok,"Set factory vegetation")
	for id in [Frontier.Grocery.ID, Frontier.Supermarket.ID, Frontier.Hypermarket.ID]:
		expect(app._command("ruin_overgrowth",{"ruin":id,"enabled":false}).ok,"Disable shop vegetation")
	expect(w.save_to(SAVE)==OK,"Save")
	var restored:=WorldState.load_from(SAVE)
	expect(restored!=null,"Reload")
	if restored:
		for id in range(Frontier.Shop.ID,Frontier.Refinery.ID):
			expect(restored.frontier.ruin_overgrowth.get(str(id))==(id%2==0),"Independent factory vegetation persists")
		for id in CHEMICALS:
			expect(restored.frontier.ruin_overgrowth.get(str(id))==(id%2==1),"Independent chemical vegetation persists")
		expect(not restored.frontier.ruin_overgrowth.get(str(Frontier.Refinery.ID),true),"Refinery foliage setting persists")
		expect(restored.frontier.ruin_overgrowth.get(str(Frontier.Apartment.ID),true)==false,"Vegetation setting persists")
		expect(not restored.frontier.ruin_overgrowth.get(str(Frontier.Apartment.TOWER_ID),true),"Tower setting persists")
		expect(restored.frontier.ruin_overgrowth.get(str(Frontier.Apartment.GARDEN_ID),true),"Garden setting independent")
		for id in range(12,Frontier.VALLEY_RUINS.size()):
			var site: Dictionary=Frontier.FACTORIES[id]
			expect(Factory.total(restored.frontier[site.inventory])==TOTALS[id-10]-17,"Partial recovery")
			expect(restored.frontier[site.surveys].size()==site.stock.size(),"Retain surveys")
			expect(restored.frontier.factory_damage.get(str(id),0)==id%3,"Damage retained")
		for id in [Frontier.Grocery.ID, Frontier.Supermarket.ID, Frontier.Hypermarket.ID]:
			expect(not restored.frontier.ruin_overgrowth.get(str(id),true),"Shop vegetation setting persists")
			restored.settlers[0].position=Frontier.ruin_center(id)
			restored.frontier.preserve_occupied_sites(restored,Frontier.Grocery.ID)
			expect(id in restored.frontier.omitted_houses,"Occupied shop plot excluded on upgrade")
			restored.frontier.omitted_houses.clear()
		for tower_id in TOWERS:
			restored.settlers[0].position=Frontier.ruin_center(tower_id)
			restored.frontier.preserve_occupied_sites(restored,Frontier.Apartment.TOWER_ID)
			expect(tower_id in restored.frontier.omitted_houses,"Occupied tower plot excluded on upgrade")
			restored.frontier.omitted_houses.clear()
		restored.settlers[0].position=Frontier.ruin_center(Frontier.Apartment.ID)
		restored.frontier.preserve_occupied_sites(restored,Frontier.Apartment.ID)
		expect(Frontier.Apartment.ID in restored.frontier.omitted_houses,"Preserve an occupied apartment site on upgrade")
		restored.frontier.omitted_houses.clear()
		restored.settlers[0].position=Frontier.ruin_center(15)
		restored.frontier.preserve_occupied_sites(restored,15)
		expect(15 in restored.frontier.omitted_houses and 14 not in restored.frontier.omitted_houses,"Preserve occupied refinery site")
		restored.frontier.omitted_houses.clear()
		restored.settlers[0].position=Frontier.ruin_center(7)
		restored.frontier.preserve_occupied_sites(restored,12)
		expect(14 in restored.frontier.omitted_houses and 7 not in restored.frontier.omitted_houses,"Preserve occupied hangar site")
		restored.rebuild_navigation()
		expect(not restored.walkable(Frontier.OLD_HANGAR.position),"Legacy hangar remains")
		restored.frontier.omitted_houses.clear()
		restored.settlers[0].position=Definitions.tile_center(Frontier.OLD_HANGAR.position)
		restored.frontier.preserve_occupied_sites(restored,6)
		expect(14 in restored.frontier.omitted_houses and 7 in restored.frontier.omitted_houses,"Pre-warehouse settlement stays clear")
	DirAccess.remove_absolute(SAVE)

func test_refinery_migration() -> void:
	var w:=WorldState.new()
	w.create_map(813,false)
	var site=Frontier.Refinery
	expect(site.ID not in w.frontier.omitted_houses,"New map includes refinery")
	# Simulate trees on the old plot without changing their stock or identity.
	var moved: Array=[]
	for r in w.resources:
		if r.good!="wood" or r.cell.x<118 or r.cell.y>=-4: continue
		r.cell=site.AREA.position+Vector2i(moved.size(),0)
		moved.append([r.id,r.quantity])
		if moved.size()==10: break
	expect(moved.size()==10,"Found forest deposits")
	w.frontier.preserve_occupied_sites(w,site.ID)
	expect(site.ID not in w.frontier.omitted_houses,"Unoccupied old map accepts refinery")
	for old in moved:
		var r: Dictionary=w.resources[old[0]]
		expect(r.quantity==old[1] and not site.AREA.has_point(r.cell),"Tree moved with quantity and ID")
		expect(w.resources.filter(func(other):return other.cell==r.cell).size()==1,"Distinct destination")
	var occupied=w.resources[moved[0][0]]
	occupied.cell=site.AREA.position
	w.settlers[0].resource_id=occupied.id
	w.frontier.preserve_occupied_sites(w,site.ID)
	expect(site.ID in w.frontier.omitted_houses and occupied.cell==site.AREA.position,"Preserve active forestry")

func run() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results")
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	app.set_process(false)
	app.ui.hide()
	await process_frame
	var w: WorldState=app.simulation._world
	w.needs_enabled=false
	w.elapsed=10.25*Definitions.SECONDS_PER_HOUR
	var survivor:=w.settlers[2]
	w._empty_hands(survivor)
	publish()
	if DisplayServer.get_name()!="headless":
		app.view.update_lighting(1)
		camera=Camera3D.new()
		root.add_child(camera)
		camera.projection=Camera3D.PROJECTION_ORTHOGONAL
		camera.current=true
	var args:=OS.get_cmdline_user_args()
	var target:=args.find("--factory")
	if target>=0 and (target+1>=args.size() or args[target+1] not in ["10","11","12","13","14"]):
		push_error("Expected --factory followed by an ID from 10 to 14")
		quit(1)
		return
	for id in Frontier.VALLEY_FACTORIES:
		if camera and target>=0 and id!=int(args[target+1]): continue
		if camera and "--chemicals" in OS.get_cmdline_user_args() and id not in [Frontier.ChemicalStore.ID,Frontier.SolventPlant.ID,Frontier.TankFarm.ID]: continue
		if camera and "--towers" in OS.get_cmdline_user_args() and id not in TOWERS: continue
		if camera and "--apartment" in OS.get_cmdline_user_args() and id!=Frontier.Apartment.ID: continue
		if camera and "--refinery" in OS.get_cmdline_user_args() and id!=Frontier.Refinery.ID: continue
		await inspect(w,id)
	if camera: camera.queue_free()
	else:
		for site in Frontier.FACTORIES.values(): test_foundation(site)
		test_refinery_migration()
		surveys_and_saves(w)
		for id in range(12,Frontier.VALLEY_RUINS.size()):
			test_round_trips(id,"lorry")
			if w.Carts.capacity({"vehicle_kind":"pickup"})!=w.Carts.capacity({"vehicle_kind":"lorry"}):
				test_round_trips(id,"pickup")
	app.queue_free()
	for i in 8: await process_frame
	print("FACTORIES_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
