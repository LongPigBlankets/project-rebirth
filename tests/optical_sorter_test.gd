extends "res://tests/iron_pit_cycle_test.gd"
const OPTICAL="ore_sorter_g3"
const Software=preload("res://scripts/optical_sorter.gd")

func move_staffed_yard(w, yard, tile:Vector2i) -> void:
	yard.tile=tile
	w.rebuild_navigation()
	for worker in w.settlers:
		if worker.workplace_id!=yard.id:continue
		for stand in yard.work_tiles():
			if w.walkable(stand):
				worker.work_tile=stand
				worker.position=Definitions.tile_center(stand)
				worker.path.clear()
				break
	w.industry.rebuild(w)

func run() -> void:
	for turn in 4:
		var w:=WorldState.new()
		w.needs_enabled=false
		var s=w.place_building(OPTICAL,Vector2i(30,30),turn,true)
		var y=w.place_building(LOADOUT,mate(s,"primary_ore_out",LOADOUT,"bulk_in_3",turn),turn,true)
		var tip=w.place_building(Tip,mate(s,"reject_out",Tip,"rock_reject_in",turn),turn,true)
		check(s!=null and y!=null and tip!=null,"Full four-outlet site fits")
		if y==null or tip==null:continue
		w.industry.rebuild(w)
		var model:Node3D=Factory.create(OPTICAL)
		root.add_child(model)
		model.position=s.world_position()
		model.rotation.y=-turn*PI/2
		for endpoint in Industry.ports(s):
			var marker=model.find_child("Port_"+endpoint.id,true,false)
			check(marker!=null and marker.global_position.distance_to(endpoint.position)<.001,"Installed port "+endpoint.id+" at turn "+str(turn))
		for outlet in Software.OUTLETS:check(w.industry.connected(w,s,outlet)==y,"Three ore chutes meet three loadout cubbies")
		check(w.industry.connected(w,s,"reject_out")==tip,"Reject goes to dry tip")
		if turn!=0:
			model.free()
			continue
		staff(w,s,81);staff(w,y,82)
		# A known mixed feed exercises all four routes without changing any deposit's recoveries.
		var feed:={"hematite":203,"limestone":119,"limestone@2":67,"waste_rock":611}
		s.stats.mixed_feed=feed.duplicate()
		var opened:Dictionary={}
		for minute in range(1,31):
			w.advance(Definitions.TICK)
			Software.pose(model,s)
			for lane in ["A","B"]:
				var count:=0
				for gate in Software.DROPS.values():
					if is_equal_approx(model.get_node("Gate"+lane+gate).rotation.z,-deg_to_rad(62.0)):
						opened[lane+gate]=true;count+=1
				check(count<=1,"Single gate open per track")
			if minute==8:
				check(s.stats.optical_sorted.get("waste_rock")==305 and s.stats.optical_sorted.get("hematite")==101,"First metered charges follow the selected gates")
				var path:=OS.get_environment("TMPDIR").path_join("optical-sorter-%s.json"%OS.get_process_id())
				check(w.save_to(path)==OK,"Save during a metered batch")
				w=WorldState.load_from(path);DirAccess.remove_absolute(path)
				s=w.get_building(s.id);y=w.get_building(y.id);tip=w.get_building(tip.id)
		check(opened.size()==6,"Both lanes exercised all three working leaves")
		for token in feed:check(s.inventory_buffers.get(token)==feed[token],"All metered charges account for "+token)
		check(s.stats.ore_chutes=={"hematite":"primary_ore_out","limestone":"ore_2_out","limestone@2":"ore_3_out"},"Distinct accepted products have distinct routes")
		# Shift the destination south by two tiles so Ore 1 disconnects while 2 and 3 remain.
		var old_tile:Vector2i=y.tile
		move_staffed_yard(w,y,old_tile+Vector2i(0,2))
		advance(w,25)
		check(s.inventory_buffers.get("hematite")==203 and not s.inventory_buffers.has("limestone") and not s.inventory_buffers.has("limestone@2"),"Disconnected route holds only its own product")
		check(tip.inventory_buffers.get("waste_rock")==611,"Fourth route collects all rejects")
		move_staffed_yard(w,y,old_tile);advance(w,20)
		check(s.inventory_buffers.is_empty() and w.stock.get("hematite")==203,"Reconnected blocked route clears once")
		model.free()
	print("Twin-track G3 gate operation, four rotations, saved charges, independent outlets and reconnection: ", failures, " failures")
	quit(1 if failures else 0)
