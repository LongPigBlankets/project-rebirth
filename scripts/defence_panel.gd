extends RefCounted
const TurretSlot = preload("res://scripts/data/g4_turret_slot.gd")
const Combat=preload("res://scripts/combat_system.gd")
static func person(ui,s) -> void:
	# Combat HP is a chip in the settler's facts row; weapon, armour and reach are on hover.
	var chip: Button=ui._fact(ui.inspector.find_child("SettlerFacts",true,false),"combat"); chip.name="CombatDetails"
	var gear:=OptionButton.new(); gear.name="CombatEquipment"
	gear.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	gear.add_item("Unequip weapons and armour"); gear.set_item_metadata(0,{"good":"","grade":1})
	for good in ["melee_weapons","ranged_weapons","armour"]:
		for grade in Combat.equipment_grades(good):
			var count: float=ui.state.Inventory.quantity(ui.state.stock,good,grade,grade)
			if count<1: continue
			gear.add_item(preload("res://scripts/oxide.gd").grades("%s G%d · %.0f in Storage"%[Definitions.GOODS[good].name,grade,count])); gear.set_item_metadata(gear.item_count-1,{"good":good,"grade":grade})
	ui.inspector.add_child(gear)
	ui._button(ui.inspector,"Collect equipment at Armoury",func():
		var request: Dictionary=gear.get_item_metadata(gear.selected).duplicate(); request.settler=s.id
		ui.message(ui._command("equip_combat",request).message))
	ui._hint(ui.inspector,"Secondary-click a spotted attacker to pursue it. Settlers defend themselves when enemies enter weapon reach. Move or reassign to cancel pursuit. All valid attacks hit; armour reduces damage.")
	refresh(ui)
static func building(ui,b) -> void:
	if TurretSlot.supports(b.kind) and not b.under_construction:
		var installed := TurretSlot.occupied(b)
		ui._label(ui.inspector, "ROOF SLOT   ·   %d / 1" % int(installed), 13, ui.GOLD)
		var manned: bool = b.kind == TurretSlot.MANNED_TOWER
		var text := ("Remove " if installed else "Place ") + ("manned turret" if manned else "automated turret")
		var button: Button = ui._button(ui.inspector, text, func():
			var action := "remove_turret" if installed else "place_turret"
			var result: Dictionary = ui._command(action, {"building": b.id})
			if not result.ok:
				ui.message(result.message)
				return
			ui._show_building(ui.state.get_building(b.id)))
		button.name = "TurretAction"
		button.tooltip_text = "One tower worker appears on the roof when staffed. Visual only." if manned else "One automated turret per bunker. Free to place and remove. Visual only."
	if Definitions.ARMOURY_HEIGHTS.has(b.kind): ui._hint(ui.inspector,"Select a settler and choose equipment in their Combat section. They collect it here from Storage. No workers required.")
	if Definitions.visitor_slots(b.kind)>0:
		var text=ui._paragraph(ui.inspector,"",ui.GOLD); text.name="ServiceDetails"
	if b.kind in Definitions.MEDICAL_STATIONS:
		var text=ui._paragraph(ui.inspector,"",ui.GOLD); text.name="ServiceDetails"
		ui._hint(ui.inspector,"Injured settlers come here on their own when there is staff, a free bed and Medicine. Treating a settler uses 1 Medicine, which lasts them until midnight. Jonah (settler 4) starts with Medical.")
	if b.kind=="watchtower_g4":
		ui._hint(ui.inspector,"Automated lookout with a fixed cosmetic turret. No workers required. Does not attract refugees.")
	elif b.kind in Definitions.WATCHTOWERS:
		var text=ui._paragraph(ui.inspector,"",ui.GOLD); text.name="ServiceDetails"
		ui._hint(ui.inspector,"Must have an operator present. Reveals all caches and attackers within 200m. Within 50m of a usable tent, attracts 3–5 refugees per three staffed days; multiple towers do not multiply arrivals.")
	if b.kind in Definitions.TRAPS: ui._button(ui.inspector,"Re-arm trap",func(): ui._command("rearm_trap",{"building":b.id}))
static func refresh(ui) -> void:
	if ui.selected_kind=="settler":
		var s=ui.state.get_settler(ui.selected_id)
		var label=ui.inspector.find_child("CombatDetails",true,false)
		if s==null or label==null: return
		var stats:=Combat.weapon(s)
		label.text="%.1f / 100"%s.combat.hp
		label.tooltip_text=preload("res://scripts/oxide.gd").grades("Combat HP %.1f / 100 · %s · damage %.0f · %.0f attacks/min · reach %.1fm · armour G%d, %.0f%% reduction · daily latrine visit %s"%[s.combat.hp,"Unarmed" if s.combat.weapon.is_empty() else Definitions.GOODS[s.combat.weapon].name+" G"+str(s.combat.weapon_grade),float(stats.damage)*(2 if preload("res://scripts/skill_progression.gd").level(s,"weaponry")>=1 else 1),stats.attacks_per_minute,stats.range,s.combat.armour_grade,Combat.armour(s)*100,"done" if int(s.combat.last_latrine_day)>=ui.state.day_index() else "pending"])
	elif ui.selected_kind=="building":
		var b=ui.state.get_building(ui.selected_id)
		var label=ui.inspector.get_node_or_null("ServiceDetails")
		if b==null or label==null: return
		if Definitions.visitor_slots(b.kind)>0:
			var used := preload("res://scripts/settlement_support.gd").reserved(ui.state,b)
			label.text="VISITOR SLOTS · %d / %d reserved\nBIOWASTE · %.0f / %d\n%s" % [used,Definitions.visitor_slots(b.kind),DataSchema.number(b.inventory_buffers.get("biowaste")),Definitions.BUILDING_TYPES[b.kind].storage_capacity,b.status.get_slice(" · ",0)]
		if b.kind in Definitions.MEDICAL_STATIONS:
			var support:=preload("res://scripts/settlement_support.gd")
			label.text="TREATED TODAY · %d / %d\nBEDS · %d / %d taken\nMEDICINE IN STORAGE · %.0f\n%s"%[support.treated_today(ui.state,b),Definitions.care_limit(b.kind),support.patients(ui.state,b).size(),Definitions.care_beds(b.kind),ui.state.Inventory.quantity(ui.state.stock,"medicine"),support.care_status(ui.state,b,support.patients(ui.state,b).filter(func(s): return s.combat.in_latrine).size())]
		if b.kind in Definitions.WATCHTOWERS: label.text="Next refugee group: %.1f / 72 staffed hours\n%s"%[ui.state.refuge_seconds/3600.0,ui.state.last_refugees]
static func show_enemy(ui,id: int) -> void:
	ui._clear_inspector()
	ui._label(ui.inspector,"ATTACKER",18,ui.GOLD)
	ui.live_details=ui._label(ui.inspector,"",14)
	for s in ui.state.enemies:
		if s.id==id: ui.live_details.text="%s\nCombat HP %.1f / 100\nUnarmed · 1 damage · 1 attack/min\nSelect a settler, then secondary-click this attacker."%[s.display_name,s.combat.hp]
		if s.id!=id or s.combat.bandit_rank<1: continue
		var action:Button=ui._button(ui.inspector,"Negotiate withdrawal",func():
			var button:Button=ui.inspector.get_node("Negotiate")
			var reply:Dictionary=ui._command("negotiate_bandit",{"settler":button.get_meta("speaker",-1),"enemy":id})
			if reply.ok:
				ui.selected_kind=""
				ui.view.selection.visible=false
				ui._clear_inspector()
				ui._paragraph(ui.inspector,reply.message)
			ui.message(reply.message))
		action.name="Negotiate"
		ui._hint(ui.inspector,"Requires Negotiation L%d+ within 25 m. Success teaches the speaker, their expedition and witnesses within 10 m of the bandit."%s.combat.bandit_rank)
		refresh_talk(ui,s)

static func refresh_talk(ui,enemy) -> void:
	var action:=ui.inspector.get_node_or_null("Negotiate") as Button
	if action==null: return
	var closest:float=INF
	var speaker=null
	for person in ui.state.settlers:
		if not Combat.can_talk(person,enemy): continue
		var distance:float=person.position.distance_to(enemy.position)
		if distance<closest:
			closest=distance
			speaker=person
	action.disabled=speaker==null
	action.set_meta("speaker",speaker.id if speaker!=null else -1)
	action.text="No negotiator in range" if speaker==null else "Negotiate · "+speaker.display_name
