extends SceneTree
const Bays=preload("res://scripts/manufacturing_bays.gd")
const Row=preload("res://scripts/recipe_row.gd")
const View=preload("res://scripts/craft_works_view.gd")
const Recovery=Definitions.POLYMER_HEAT
var failures:=0

func check(ok:bool,msg:String) -> void:
	if not ok:
		failures+=1
		push_error(msg)

func _init() -> void:
	run.call_deferred()

func run() -> void:
	for r in Definitions.RECIPES.values():
		if r.get("production",{}).is_empty(): continue
		var watts:=0.
		for t in r.consumes:
			if t.good=="electricity": watts+=t.qty*3600000./r.duration
		var graphite:bool=r.id.begins_with("order_carbon_4_") or r.id=="order_heat_4_3976177b9842"
		check(watts==1000. if graphite else watts<=800.,r.id+" power band")
		if watts>=700.: check(not r.consumes.any(func(t): return t.good=="heat"),r.id+" internal heat included")
	for kind in Definitions.POLYMER_WORKS:
		var w:=WorldState.new()
		w.research.cheat_unlock_all=true
		w.needs_enabled=false
		var core:=w.place_building(kind,Vector2i(69,110),0,true)
		var site:=Bays.layout(core,"WN")
		var bay:=w.place_building(Recovery,site.tile,site.rotation,true)
		check(bay!=null and Bays.recovery(w,core)==bay,"Mounted recovery")
		site=Bays.layout(core,"WS")
		check(not w.placement_error(Recovery,site.tile,site.rotation,-1,true).is_empty(),"Only one per core")
		var line:=w.place_building(Definitions.EXTRUSION,site.tile,site.rotation,true)
		var ids:Array=Definitions.BUILDING_TYPES[kind].allowed_recipes
		check(ids.size()==18 and not w.set_recipe(bay,ids[0]) and not Bays.select_second(w,bay,ids[0]),"No utility jobs")
		var machine:=Node3D.new()
		View.build(machine,bay,w)
		check(machine.find_children("Port_service_*","Node3D",true,false).size()==5,"Service flanges")
		var g2:bool=kind=="polymer_works_g2"
		var grade:=2 if g2 else 1
		check(machine.get_child(0).scene_file_path=="res://assets/buildings/polymer_heat_recovery/polymer_heat_recovery_g%d.glb"%grade,"Installed recovery on "+kind)
		var shafts:=machine.find_children("Pumpcoupling*","MeshInstance3D",true,false)
		var fans:=machine.find_children("Aircoolerrotor*","MeshInstance3D",true,false)
		check(shafts.size()==(3 if g2 else 2),"Pump count "+kind)
		check(fans.size()==(4 if g2 else 0),"Fan count "+kind)
		bay.tile+=Vector2i.LEFT
		check(w.Production.Energy.recovery(w,line)==null,"Disconnected recovery")
		bay.tile-=Vector2i.LEFT
		var heated:=0
		for id in ids:
			var r:Dictionary=Definitions.RECIPES[id]
			var orig:Array=r.consumes.duplicate(true)
			check(orig.any(func(t): return t.good=="electricity" and t.qty>0 and t.qty<=.24),id)
			if orig.any(func(t): return t.good=="heat" and t.min_grade==1): heated+=1
			for host in [core,line]:
				var terms:Array=w.Production.Energy.inputs(w,host,r)
				for i in terms.size():
					var factor:=.75 if terms[i].good in ["heat","electricity"] else 1.
					check(is_equal_approx(terms[i].qty,orig[i].qty*factor),"Correct metering "+id)
				bay.enabled=false
				check(w.Production.Energy.inputs(w,host,r)==orig,"Disable recovery")
				bay.enabled=true
				check(r.consumes==orig,"Catalogue stays unchanged")
		check(heated==16,"Two all-electric dry lines")
		var recipe:Dictionary=Definitions.RECIPES.order_polymer_works_thermoplastic_1_82b7a1106756
		w.stock={}
		w.production_state={}
		for host in [line,core]:
			check(w.set_recipe(host,recipe.id) and Bays.select_second(w,host,recipe.id),"Both lines")
			for i in 2:
				var s:=SettlerData.new()
				s.id=w.next_id
				w.next_id+=1
				s.job="Work"
				s.workplace_id=host.id
				s.inside_building=host.id
				for domain in Bays.Skills.DOMAINS: s.skills[domain]=4
				w.settlers.append(s)
			host.progress=recipe.duration-1
			host.stats.second_progress=host.progress
		for t in recipe.consumes:
			if t.good=="electricity": continue
			if t.good=="heat":
				for host in [line,core]: w.Inventory.add(host.inventory_buffers,t.good,1.5*t.qty,t.min_grade)
			else: w.Inventory.add(w.stock,t.good,4*t.qty,t.min_grade)
		check(is_equal_approx(w.Production.supply_power(w,100.),.24),"Four jobs at 60 kW")
		var shown:=Row.availability(w,line,recipe)
		check(shown.ready and is_equal_approx(shown.inputs[-1].need,.06),"Inspector shows actual charge")
		var row:=Row.new()
		root.add_child(row)
		row.refresh(w,line)
		check(row.quantities[-1].text=="60 kW","Inspector shows discounted base draw")
		bay.enabled=false
		row.refresh(w,line)
		check(row.quantities[-1].text=="80 kW","Restore full price")
		bay.enabled=true
		row.free()
		w.advance(Definitions.TICK)
		check(core.batches+line.batches==4 and bay.operation_working,"Four simultaneous completions and pump signal")
		check(is_zero_approx(w.production_state.electricity) and is_zero_approx(core.inventory_buffers.heat+line.inventory_buffers.heat),"Charge discounted utilities once")
		View.sync(machine,bay,.1,w)
		for shaft in shafts:
			check(absf(shaft.rotation.x if g2 else shaft.rotation.z)>.01,"Coupling rotates "+kind)
		for fan in fans:
			check(absf(fan.rotation.y)>.01,"Fans run on recovery signal")
		var parts:=shafts+fans
		var pose:=func():return parts.map(func(part):return part.transform)
		var active:Array=pose.call()
		w.advance(Definitions.TICK)
		check(not bay.operation_working,"Idle")
		View.sync(machine,bay,.1,w)
		check(pose.call()==active,"Idle stops recovery "+kind)
		machine.free()
	print("Polymer recovery failures ",failures)
	quit(int(failures>0))
