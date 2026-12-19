extends Node3D
const DETAIL_RANGES := {"near": Vector2(0,45), "medium": Vector2(45,110), "far": Vector2(110,0)}
const TurretSlot = preload("res://scripts/data/g4_turret_slot.gd")
## Lightweight shared-material shapes and labels. No extra lights or shadow maps.
var view: WorldView
var enemy_nodes: Dictionary={}
static func build(view,root,b,_width: float,_depth: float,ramparts: Dictionary = {}) -> void:
	if Definitions.FORTIFICATION_HEIGHTS.has(b.kind):
		var model: PackedScene = load(Definitions.BUILDING_TYPES[b.kind].asset)
		var instance := model.instantiate() as Node3D
		root.add_child(instance)
		if TurretSlot.supports(b.kind) and not b.under_construction:
			var slot := preload("res://scripts/g4_turret_view.gd").new()
			root.add_child(slot)
			slot.setup(view, b)
		if b.kind == "fortification" and view.map_layer != null:
			preload("res://scripts/rampart_view.gd").dress(instance, b, ramparts, view)
		return
	match b.kind:
		"latrine", "public_toilets", "public_toilets_g3":
			root.add_child(preload("res://scripts/latrine_factory.gd").create(b.kind))
		_ when b.kind in Definitions.WATCHTOWERS or Definitions.ARMOURY_HEIGHTS.has(b.kind) or b.kind in Definitions.MEDICAL_STATIONS or b.kind in Definitions.TRAPS:
			var scene: PackedScene = load(Definitions.BUILDING_TYPES[b.kind].asset)
			var model_root := scene.instantiate() as Node3D
			root.add_child(model_root)
			if b.kind in Definitions.TRAPS:
				if b.kind=="trap":
					var factor := Definitions.trap_width(b)/3.0
					model_root.scale=Vector3.ONE*factor
					model_root.position.y=-1.2*factor
				else:
					root.set_meta("field_lights",model_root.get_node("Lights"))
					add_halos(model_root)
					sync_lights(view,root,b)
			if b.kind == TurretSlot.MANNED_TOWER:
				model_root.name = "TurretSlot"
				model_root.get_node("MannedTurret").visible = TurretSlot.occupied(b)
			if b.kind=="medical_station_g3" and not b.under_construction:
				var ambulance := preload("res://assets/vehicles/pickups/ambulance.tscn").instantiate() as Node3D
				ambulance.position = Vector3(6.14, 0.121, 2.52)
				model_root.add_child(ambulance)
			for mesh in model_root.find_children("*", "MeshInstance3D", true, false):
				var level := str(mesh.name).rsplit("_", true, 1)[-1]
				var limits: Vector2 = DETAIL_RANGES[level]
				mesh.visibility_range_begin = limits.x
				mesh.visibility_range_end = limits.y
				mesh.visibility_range_begin_margin = 2 if limits.x > 0 else 0
				mesh.visibility_range_end_margin = 2 if limits.y > 0 else 0

# All five glows share one instanced surface. Anchor positions come from the GLB.
static func add_halos(model: Node3D) -> void:
	var markers := model.find_children("Glow*", "Node3D", false, false)
	var quad := QuadMesh.new()
	quad.size = Vector2.ONE*.85
	var mat := ShaderMaterial.new()
	mat.shader=preload("res://shaders/field_glow.gdshader")
	quad.material=mat
	var batch := MultiMesh.new()
	batch.transform_format=MultiMesh.TRANSFORM_3D
	batch.mesh=quad
	batch.instance_count=markers.size()
	for i in markers.size(): batch.set_instance_transform(i,markers[i].transform)
	var node := MultiMeshInstance3D.new()
	node.multimesh=batch
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visibility_range_end=110
	model.get_node("Lights").add_child(node)

static func sync_lights(view, visual: Node3D, b) -> void:
	var lamps: Node3D=visual.get_meta("field_lights")
	lamps.visible=view.state.usable_building(b) and not b.stats.get("sprung",false)

static func sync_slot(view, visual: Node3D, b) -> void:
	var slot := visual.get_node_or_null("TurretSlot")
	if slot == null: return
	if b.kind == TurretSlot.MANNED_TOWER:
		slot.get_node("MannedTurret").visible = TurretSlot.occupied(b)
	else:
		slot.sync(view, b)

func _show_operator(node: Node3D, s, taken: Dictionary) -> void:
	if not s.working or s.job != "Work" or taken.has(s.workplace_id) or not node.visible: return
	if not s.path.is_empty() or not s.need_task.is_empty() or s.eating or s.driving or s.combat.engaged: return
	var b = view.state.get_building(s.workplace_id)
	if b == null or b.kind != TurretSlot.MANNED_TOWER or not TurretSlot.occupied(b): return
	if b.mode != "production" or not view.state.usable_building(b) or not view.building_nodes.has(b.id): return
	var visual: Node3D = view.building_nodes[b.id].get_child(0)
	var stand := visual.get_node_or_null("TurretSlot/OperatorStand") as Node3D
	if stand == null: return
	# Move the existing actor only for this frame. Simulation positions stay on the map.
	taken[b.id] = true
	node.global_position = stand.global_position
	node.global_rotation.y = stand.global_rotation.y + PI
	node.get_node("Waist").rotation.x = -.09
	for arm in ["LeftArm","RightArm"]:
		node.get_node("Waist/"+arm).rotation.x = 1.28

func hp_label(parent: Node3D) -> Label3D:
	var label:=Label3D.new(); label.name="CombatHP"; label.position.y=2.7
	label.font_size=26; label.pixel_size=0.01; label.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	parent.add_child(label); return label
# The inventory mesh lies flat in a half-metre cargo slot. Sling it at full size
# across the moving torso, clear of the hands used for hauling.
static func sync_rifle(node: Node3D, equipped: bool) -> void:
	var waist: Node3D=node.get_node("Waist")
	var rifle:=waist.get_node_or_null("Rifle") as Node3D
	if equipped and rifle==null:
		rifle=preload("res://assets/goods/props/loose_ranged_weapons.glb").instantiate() as Node3D
		rifle.name="Rifle"
		rifle.basis=(Basis(Vector3.BACK,.92)*Basis(Vector3.RIGHT,PI/2)).scaled(Vector3.ONE*2.15)
		rifle.position=Vector3(.025,.335,.182)
		waist.add_child(rifle)
	elif not equipped and rifle!=null:
		waist.remove_child(rifle)
		rifle.queue_free()

func update_live() -> void:
	for id in enemy_nodes.keys():
		if not view.state.enemies.any(func(s): return s.id==id):
			remove_child(enemy_nodes[id]); enemy_nodes[id].queue_free(); enemy_nodes.erase(id)
	for s in view.state.enemies:
		if not s.combat.seen: continue
		if not enemy_nodes.has(s.id):
			var node:=Node3D.new(); add_child(node); enemy_nodes[s.id]=node
			view._settler_rig(node,Color("a24b3b")); view._collider(node,Vector3(0.8,2,0.8),Vector3.UP,"enemy",s.id); hp_label(node)
		var node: Node3D=enemy_nodes[s.id]
		node.position=s.position+Vector3.UP*view.state.walking_surface_height(s.position)
		node.get_node("CombatHP").text="ENEMY · %.0f HP"%s.combat.hp
		if not s.path.is_empty():
			var direction: Vector3=s.path[0]-s.position
			if direction.length_squared()>0.01: node.rotation.y=atan2(-direction.x,-direction.z)
		view._animate_settler(node,s)
		sync_rifle(node,s.combat.weapon=="ranged_weapons")
	var taken := {}
	for s in view.state.settlers:
		if not view.people_nodes.has(s.id): continue
		var node: Node3D=view.people_nodes[s.id]
		_show_operator(node,s,taken)
		var signature: String="%s:%d:%d"%[s.combat.weapon,s.combat.weapon_grade,s.combat.armour_grade]
		if node.get_meta("combat_equipment","")!=signature:
			node.set_meta("combat_equipment",signature)
			var old=node.get_node_or_null("CombatEquipmentVisual")
			if old!=null: node.remove_child(old); old.queue_free()
			var gear:=Node3D.new(); gear.name="CombatEquipmentVisual"; node.add_child(gear)
			sync_rifle(node,s.combat.weapon=="ranged_weapons")
			if s.combat.weapon=="melee_weapons":
				view.box(gear,Vector3(0.08,0.65,0.08),Vector3(0.48,0.95,-0.1),Color("826242"))
				view.box(gear,Vector3(0.35,0.2,0.18),Vector3(0.48,1.28,-0.1),Color("a9b1ab"))
			if s.combat.armour_grade>0: view.box(gear,Vector3(0.56,0.48,0.11),Vector3(0,1.21,-0.23),Color("718180") if s.combat.armour_grade==1 else Color("a0b5c0"))
		var label: Label3D=node.get_node_or_null("CombatHP")
		if label==null: label=hp_label(node)
		label.visible=s.combat.hp<100 or s.combat.engaged
		label.text="%.0f / 100 HP"%s.combat.hp
