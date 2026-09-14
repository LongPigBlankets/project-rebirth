extends Node3D
## Lightweight shared-material shapes and labels. No extra lights or shadow maps.
var view: WorldView
var enemy_nodes: Dictionary={}
static func build(view,root,b,width: float,depth: float) -> void:
	var timber:=Color("695239"); var iron:=Color("667477")
	match b.kind:
		"trap":
			view.box(root,Vector3(1.5,0.1,1.5),Vector3(0,0.1,0),timber)
			for x in [-0.45,0,0.45]:
				var spike=view.cylinder(root,0.09,0.7,Vector3(x,0.45,0),iron,0.0)
				spike.rotation.x=0.3
		"palisade","fortification":
			for x in [-0.7,-0.35,0,0.35,0.7]: view.cylinder(root,0.2,2.7,Vector3(x,1.4,0),timber,0.02)
			for h in [0.6,1.9]: view.box(root,Vector3(1.9,0.17,0.18),Vector3(0,h,0.3),iron if b.kind=="fortification" else timber)
			if b.kind=="fortification": view.box(root,Vector3(1.8,1.1,0.7),Vector3(0,0.6,-0.15),Color("767c73"))
		"watchtower":
			for x in [-1.25,1.25]:
				for z in [-1.25,1.25]: view.box(root,Vector3(0.25,6.5,0.25),Vector3(x,3.3,z),timber)
			view.box(root,Vector3(3.2,0.25,3.2),Vector3(0,5.2,0),timber)
			view.cylinder(root,2.4,1.6,Vector3(0,7.2,0),Color("565c44"),0.0)
			for z in [-1.4,1.4]: view.box(root,Vector3(3,0.18,0.18),Vector3(0,6.1,z),timber)
			for i in range(12): view.box(root,Vector3(0.7,0.09,0.13),Vector3(0,float(i)*0.42+0.3,1.1),timber)
		"latrine":
			root.add_child(preload("res://scripts/latrine_factory.gd").create())
		"armoury","medical_station":
			for x in [-width*0.43,width*0.43]:
				for z in [-depth*0.43,depth*0.43]: view.box(root,Vector3(0.18,2.8,0.18),Vector3(x,1.4,z),timber)
			view.box(root,Vector3(width,0.15,depth),Vector3(0,2.8,0),Color("a7aa8c") if b.kind=="medical_station" else Color("68735d"))
			if b.kind=="medical_station":
				view.box(root,Vector3(2.8,0.65,1.1),Vector3(0,0.5,0),Color("beb9a1"))
				view.box(root,Vector3(0.9,0.2,0.15),Vector3(0,2,depth*0.44),Color("d5b662"))
				view.box(root,Vector3(0.2,0.9,0.15),Vector3(0,2,depth*0.44),Color("d5b662"))
			else:
				for x in [-1.5,-0.75,0,0.75,1.5]: view.box(root,Vector3(0.15,1.8,0.2),Vector3(x,1.1,0),iron)
func hp_label(parent: Node3D) -> Label3D:
	var label:=Label3D.new(); label.name="CombatHP"; label.position.y=2.7
	label.font_size=26; label.pixel_size=0.01; label.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	parent.add_child(label); return label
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
	for s in view.state.settlers:
		if not view.people_nodes.has(s.id): continue
		var node: Node3D=view.people_nodes[s.id]
		var signature: String="%s:%d:%d"%[s.combat.weapon,s.combat.weapon_grade,s.combat.armour_grade]
		if node.get_meta("combat_equipment","")!=signature:
			node.set_meta("combat_equipment",signature)
			var old=node.get_node_or_null("CombatEquipmentVisual")
			if old!=null: node.remove_child(old); old.queue_free()
			var gear:=Node3D.new(); gear.name="CombatEquipmentVisual"; node.add_child(gear)
			if not s.combat.weapon.is_empty():
				view.box(gear,Vector3(0.08,0.65,0.08),Vector3(0.48,0.95,-0.1),Color("826242"))
				view.box(gear,Vector3(0.35,0.2,0.18) if s.combat.weapon!="ranged_weapons" else Vector3(0.65,0.08,0.1),Vector3(0.48,1.28,-0.1),Color("a9b1ab"))
			if s.combat.armour_grade>0: view.box(gear,Vector3(0.56,0.48,0.11),Vector3(0,1.21,-0.23),Color("718180") if s.combat.armour_grade==1 else Color("a0b5c0"))
		var label: Label3D=node.get_node_or_null("CombatHP")
		if label==null: label=hp_label(node)
		label.visible=s.combat.hp<100 or s.combat.engaged
		label.text="%.0f / 100 HP"%s.combat.hp
