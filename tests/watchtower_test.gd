extends SceneTree
const Construction = preload("res://scripts/construction.gd")
const Menu = preload("res://scripts/build_catalog.gd")
const Slot = preload("res://scripts/data/g4_turret_slot.gd")
const View = preload("res://scripts/defence_view.gd")
var checks := 0
var failures := 0

func expect(ok: bool, label: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(label)

func _init() -> void:
	run.call_deferred()

func check_construction(kind: String) -> void:
	var w := WorldState.new()
	w.rebuild_navigation()
	var cost := Construction.cost(kind)
	var recipe: Dictionary = Definitions.Catalog.index("buildings")[kind].construction_cost
	expect(cost.size()==recipe.size() and not cost.is_empty(),kind+" recognised materials")
	for good in cost:
		w.Inventory.add(w.stock,good,cost[good])
	var site := w.place_building(kind,Vector2i(45,45),0)
	expect(site!=null and site.under_construction,kind+" funded site")
	if not site: return
	expect(not Slot.change(site,true).is_empty() and not Slot.change(site,false).is_empty(),kind+" no slot while building")
	expect(site not in w.combat.towers(w),kind+" not active during construction")
	for i in range(2):
		var person := SettlerData.new()
		person.id = w.next_id
		w.next_id += 1
		person.position = Definitions.tile_center(Vector2i(40+i,40))
		w.settlers.append(person)
		expect(w.assign(person,"Work",site.id),kind+" assigns builder")
		person.path.clear()
		person.position = Definitions.tile_center(person.work_tile)
	Construction.tick(w,site,Construction.duration(kind))
	expect(not site.under_construction,kind+" completed")
	expect(site in w.combat.towers(w),kind+" operational after construction")
	if kind=="watchtower_g4":
		for person in w.settlers:
			expect(person.job=="Idle","G4 releases builders")

func run() -> void:
	var menu := Menu.grouped_buildings()
	for i in Definitions.WATCHTOWERS.size():
		var kind: String = Definitions.WATCHTOWERS[i]
		var row: Dictionary = Definitions.Catalog.index("buildings")[kind]
		check_construction(kind)
		expect(menu.defence.count(kind)==1, kind+" menu")
		expect(row.grade==i+1 and row.tech_level==[1,3,4,5][i], kind+" grade")
		expect(row.worker_slots==(0 if i==3 else 2),kind+" slots")
		for turn in range(4):
			var w := WorldState.new()
			w.research.cheat_unlock_all = true
			w.rebuild_navigation()
			var b := w.place_building(kind,Vector2i(45,45),turn,true)
			expect(b!=null,kind+" placement")
			if b==null: continue
			expect(b.to_dict().kind==kind and b.footprint()==Vector2i(2,2),kind+" save and footprint")
			var visual := Node3D.new()
			root.add_child(visual)
			visual.position = b.world_position()
			visual.rotation.y = -turn*PI*.5
			View.build(null,visual,b,4,4)
			expect(b.entrance_tile()==Definitions.world_tile(visual.to_global(Vector3(1,0,3))),kind+" entry")
			expect(w.walkable(b.entrance_tile()),kind+" walkable")
			var model := visual.get_child(0) as Node3D
			expect(model.scene_file_path==row.asset,kind+" imported model")
			var bounds := AABB(Vector3(-2,0,-2),Vector3(4,row.hit_height,4)).grow(.003)
			var meshes := model.find_children("*","MeshInstance3D",true,false)
			expect(meshes.size()==(6 if kind=="watchtower_g3" else 3),kind+" LOD count")
			for mesh in meshes:
				var level: String = str(mesh.name).get_slice("_",1)
				var box: AABB = model.global_transform.affine_inverse()*mesh.global_transform*mesh.get_aabb()
				if mesh.name.begins_with("MannedTurret"):
					expect(bounds.encloses(box) and box.position.y>=14.60,kind+" turret bounds "+level)
				else:
					expect(bounds.encloses(box) and box.end.y>row.hit_height-.2 and absf(box.position.y)<.002,kind+" bounds "+level)
				expect(mesh.visibility_range_begin==View.DETAIL_RANGES[level].x and mesh.visibility_range_end==View.DETAIL_RANGES[level].y,kind+" ranges")
				for surface in mesh.mesh.get_surface_count():
					var mat = mesh.mesh.surface_get_material(surface)
					expect(mat!=null and (mat.emission_enabled or mat.albedo_texture!=null),kind+" material")
			if kind == "watchtower_g3":
				var pod := visual.get_node("TurretSlot/MannedTurret") as Node3D
				expect(pod.visible and Slot.occupied(b),"G3 fitted by default")
				var session := SimulationSession.new(w)
				var request := {"building": b.id}
				for fitted in [false,true]:
					var action := "place_turret" if fitted else "remove_turret"
					expect(session.submit(action,request).ok,action)
					View.sync_slot(null,visual,session.snapshot.get_building(b.id))
					expect(pod.visible==fitted,"G3 live slot refresh")
					expect(not session.submit(action,request).ok,"No duplicate "+action)
					expect(w.buildings.size()==1,"One building only")
				expect(not b.stats.has("automated_turret"),"No bunker attachment on G3")
			else:
				expect(not Slot.supports(kind),kind+" has no removable turret")
			visual.free()
			expect(b.worker_capacity()==row.worker_slots,kind+" staff limit")
			expect((b in w.combat.towers(w))==(i==3),kind+" empty tower")
			if i<3:
				var s := SettlerData.new()
				s.id = w.next_id
				w.next_id += 1
				s.position = Definitions.tile_center(Vector2i(38,39))
				w.settlers.append(s)
				expect(w.assign(s,"Work",b.id),kind+" assignment")
				s.path.clear()
				s.position = Definitions.tile_center(s.work_tile)
				expect(s.work_tile in b.work_tiles() and s.work_tile not in b.entry_tiles(),kind+" work tile")
				expect(w.walkable(s.work_tile),kind+" worker access")
			w.combat.watch_tick(w,60)
			expect(b in w.combat.towers(w),kind+" operational")
			b.enabled = false
			expect(b not in w.combat.towers(w),kind+" disabled")
	var town := WorldState.new()
	town.research.cheat_unlock_all = true
	town.rebuild_navigation()
	var ids := []
	for i in Definitions.WATCHTOWERS.size():
		var b := town.place_building(Definitions.WATCHTOWERS[i],Vector2i(38+6*i,40),i,true)
		ids.append(b.id)
	expect(Slot.change(town.get_building(ids[2]),false).is_empty(),"Remove before save")
	var save := ProjectSettings.globalize_path("res://.godot").path_join("rebirth-watchtowers-%d.json"%OS.get_process_id())
	expect(town.save_to(save)==OK,"Save tower family")
	var restored := WorldState.load_from(save)
	expect(restored!=null,"Load tower family")
	if restored:
		for i in ids.size():
			var b := restored.get_building(ids[i])
			expect(b!=null and b.kind==Definitions.WATCHTOWERS[i] and b.quarter_turns==i,"Restored tower %d"%i)
		expect(not Slot.occupied(restored.get_building(ids[2])),"Empty G3 slot survives reload")
		DirAccess.remove_absolute(save)
	print("WATCHTOWER_TEST: %d checks, %d failures"%[checks,failures])
	quit(int(failures>0))
