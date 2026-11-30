extends "res://tests/quarry_loadout_cycle_test.gd"
const Mine=preload("res://scripts/iron_pit.gd")
const Jig="concentrate_beneficiation_g1"
const Tip="mine_waste_handling_g1"

func mate(a,out_id:String,kind:String,id:String,turn:int)->Vector2i:
	var peer=building(kind,Vector2i.ZERO,turn)
	for p in Industry.ports(a):
		for endpoint in Industry.ports(peer):
			if p.id==out_id and endpoint.id==id:return p.cell+p.direction-endpoint.cell
	return Vector2i.ZERO

func run()->void:
	for sorter_id in [Sorter, "ore_sorter_g2"]:
		for with_jig in [false,true]:
			var w:=WorldState.new()
			w.needs_enabled=false
			var c=w.place_building("mine_control_g1",Vector2i(63,50),0,true)
			var pit=w.place_building(Pit,Vector2i(66,44),0,true)
			var s=w.place_building(sorter_id,mate(pit,"raw_ore_out",sorter_id,"mixed_in",0),0,true)
			var y=w.place_building(LOADOUT,mate(s,"primary_ore_out",LOADOUT,"bulk_in_1" if with_jig else "bulk_in_3",0),0,true)
			var jig:BuildingData
			var tip:BuildingData
			if with_jig:
				jig=w.place_building(Jig,mate(s,"reject_out",Jig,"rough_reject_in",3),3,true)
				tip=w.place_building(Tip,mate(jig,"tailings_out",Tip,"tailings_in",3),3,true)
			else:
				tip=w.place_building(Tip,mate(s,"reject_out",Tip,"rock_reject_in",0),0,true)
			check(c!=null and pit!=null and s!=null and y!=null and tip!=null,"Legal complete pit line")
			if tip==null or y==null:continue
			w.industry.rebuild(w)
			check(w.industry.connected_sorter(w,pit,"raw_ore_out")==s,"Pit delivers to "+sorter_id)
			check(w.industry.connected(w,s,"primary_ore_out")==y,"Primary chute connected to loadout")
			if not with_jig:
				check(w.industry.connected(w,s,"reject_out")==tip,"Dry rejects connected to waste handling")
			if with_jig:
				check(w.industry.connected(w,jig,"skip_out")==y,"Skip feeds the second cubby")
				check(w.industry.connected(w,jig,"tailings_out")==tip,"Wet rejects reach waste yard")
			var session:=SimulationSession.new(w)
			check(session.submit("set_iron_workings",{"building":c.id,"all":true}).ok,"Mine Control can work all available seams before a detailed survey")
			check(w.frontier.iron_seams==63 and Mine.QUALITY==[50,60,70,80,90,40],"All six accessible with fixed qualities")
			advance(w,20)
			check(pit.batches==0,"Unstaffed pit produces nothing")
			staff(w,pit,21);staff(w,s,22);staff(w,y,23)
			if with_jig:staff(w,jig,24)
			for minute in 100:
				w.advance(Definitions.TICK)
				if pit.batches==1 and not pit.stats.has("iron_lot"):break
			pit.enabled=false
			check(pit.batches==1 and s.stats.has("iron_feed"),"Real mixed tonne left pit")
			check(w.frontier.depths.max()>2,"Advances the existing hematite working")
			if with_jig:
				jig.enabled=false
				advance(w,55)
				check(s.inventory_buffers.get("waste_rock")==800 and w.stock.hematite==200,"Sorter-only mass balance while jig paused")
				jig.enabled=true
				advance(w,11)
			else:advance(w,15)
			var path:=OS.get_environment("TMPDIR").path_join("iron-pit-%d.json"%OS.get_process_id())
			check(w.save_to(path)==OK,"Save in-flight material")
			w=WorldState.load_from(path)
			DirAccess.remove_absolute(path)
			tip=w.get_building(tip.id);pit=w.get_building(pit.id)
			advance(w,90)
			var kg:=700 if with_jig else 800
			check(w.stock.hematite==1000-kg and tip.inventory_buffers.get("waste_rock")==kg,"Exactly one tonne accounted for")
			check(tip.stats.get("waste_provenance",{}).get("frontier_hematite",{}).get("remainder_kg")==kg,"Hidden provenance on residual mass")
			if not with_jig:
				print(sorter_id, " direct line: 1,000 kg in, ", w.stock.hematite, " kg hematite dispatched at loadout, ", tip.inventory_buffers.get("waste_rock"), " kg at dry tip")
			check(w.frontier.iron_seams==63,"Seam choices survive reloading")
			pit.enabled=true;advance(w,500)
			var tag:Dictionary=tip.stats.waste_provenance.frontier_hematite
			check(tag.tonnes>=1 and tag.tonnes*1000+tag.remainder_kg==tip.inventory_buffers.waste_rock,"Repeated tonnes compact with exact remainder")
	var w:=WorldState.new()
	for kind in ["pickup","lorry","cart"]:
		var vehicle=w.Carts.create(w,Vector2i(5,5),kind)
		var cap:int={"pickup":300,"lorry":1000,"cart":50}[kind]
		check(w.Carts.load_cargo(vehicle,"hematite",cap-12)==cap-12 and w.Carts.load_cargo(vehicle,"hematite",200)==12,"Partial load obeys "+kind+" payload")
	var restored=preload("res://scripts/frontier.gd").new()
	restored.restore(w.frontier.to_dict())
	for cart in restored.carts:check(w.Carts.count(cart)==w.Carts.capacity(cart),"Vehicle kind and full cargo survive load")
	check(w.Construction.duration("shaft_development_g1")==100*Definitions.DAY_SECONDS,"New shaft takes 100 active crew-days")
	print("Frontier iron pit, six seams, direct sorting, jig, provenance, saves, shaft and payloads: ",failures," failures")
	quit(1 if failures else 0)
