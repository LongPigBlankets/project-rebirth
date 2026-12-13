extends Node3D
## Live excavation, ruin, vehicle and crucible-link presentation.
var view: WorldView
var patch_root=Node3D.new()
var cart_nodes: Dictionary={}
var links=Node3D.new()
var revision: int=-1
var patch_label: Label3D
var link_signature: String=""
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
	add_child(links)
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
	patch_label = label(self,"EXCAVATION",Vector3(143,2,105))
	view._collider(self,Vector3(10,0.1,10),Vector3(143,0,105),"excavation",0)
	var ruin=Node3D.new()
	ruin.position=Definitions.tile_center(view.state.Frontier.RUIN)
	add_child(ruin)
	view.box(ruin,Vector3(5.8,0.15,5.8),Vector3.ZERO,Color("67625a"))
	for x in [-2.5,2.5]:
		for z in [-2.5,0,2.5]:
			var wall=view.box(ruin,Vector3(0.4,2.4+z*0.25,1.9),Vector3(x,1.0,z),Color("898172"))
			wall.rotation.z=x*0.015
	for i in range(8):
		var rubble=view.box(ruin,Vector3(0.7,0.45,0.8),Vector3(sin(i*3)*2,0.2,cos(i*7)*2),Color("797366"))
		rubble.rotation.y=i*0.7
	view.box(ruin,Vector3(1.4,0.8,0.9),Vector3(0,0.6,0),Color("435152"))
	label(ruin,"RUINED GARAGE · SURVIVAL",Vector3(0,4,0))
	view._collider(ruin,Vector3(6,3,6),Vector3(0,1.5,0),"ruin",0)
	update_live()

func update_live() -> void:
	patch_label.text = "EXCAVATION · HEMATITE" if view.state.frontier.iron_identified() else "EXCAVATION"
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
			if cart.get("vehicle_kind")=="lorry":
				node.add_child(preload("res://assets/vehicles/trailer_trucks/flatbed_regular.glb").instantiate())
			elif cart.get("vehicle_kind")!="pickup":
				var model := preload("res://assets/vehicles/motorised_cart/motorised_cart_g1.glb").instantiate() as Node3D
				model.name = "MotorisedCartVisual"
				model.rotation.y = PI
				node.add_child(model)
			label(node,view.state.Carts.display_name(cart).to_upper(),Vector3(0,2.7,0))
			view._collider(node,Vector3(2,2,4.6 if cart.get("vehicle_kind")=="pickup" else 3),Vector3(0,1,0),"cart",int(cart.id))
			cart_nodes[cart.id]=node
		var node: Node3D=cart_nodes[cart.id]
		if cart.get("vehicle_kind")=="pickup":
			preload("res://scripts/pickup_view.gd").update(node,cart)
		node.position=view.state.Carts.position(cart)
		for s in view.state.settlers:
			if s.id==int(cart.driver) and s.driving and s.need_task.is_empty():
				node.position=s.position
				if not s.path.is_empty():
					var direction: Vector3=s.path[0]-s.position
					if direction.length()>0.001: node.rotation.y=atan2(-direction.x,-direction.z)
		node.position.y=view.state.walking_surface_height(node.position)
		var forward:=Vector3(-sin(node.rotation.y),0,-cos(node.rotation.y))
		var right:=Vector3(cos(node.rotation.y),0,-sin(node.rotation.y))
		node.rotation.x=atan2(view.state.walking_surface_height(node.position+forward)-view.state.walking_surface_height(node.position-forward),2.0)
		node.rotation.z=atan2(view.state.walking_surface_height(node.position+right*0.8)-view.state.walking_surface_height(node.position-right*0.8),1.6)
	var signature: String=""
	for b in view.state.buildings:
		if b.kind=="crucible": signature+=str(b.stats)
	if signature!=link_signature:
		link_signature=signature
		for child in links.get_children():
			links.remove_child(child)
			child.queue_free()
		for b in view.state.buildings:
			if b.kind!="crucible": continue
			for id in [b.stats.get("source",-1),b.stats.get("destination",-1)]:
				var furnace=view.state.get_building(int(id))
				if furnace==null: continue
				var start=b.world_position()+Vector3.UP*0.6
				var end=furnace.world_position()+Vector3.UP*0.6
				start.y+=view.state.walking_surface_height(start)
				end.y+=view.state.walking_surface_height(end)
				var trough=view.box(links,Vector3(0.35,0.25,start.distance_to(end)),(start+end)/2,Color("ab6f40"))
				trough.look_at(end)

func quad(surface: SurfaceTool,points: Array) -> void:
	for i in [0,1,2,0,2,3]: surface.add_vertex(points[i])
