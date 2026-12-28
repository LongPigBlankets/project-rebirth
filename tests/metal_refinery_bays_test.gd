extends SceneTree

const Casting=preload("res://scripts/refinery_casting.gd")
const Bays=preload("res://scripts/manufacturing_bays.gd")
const View=preload("res://scripts/craft_works_view.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const Terrain=preload("res://scripts/terrain_layer.gd")
const COUNTS={"smelting":18,"steelmaking":58,"wet_refining":13,"electrolysis":5}
var failures:=0

func check(ok:bool,message:String) -> void:
	if not ok:
		failures+=1
		push_error(message)

func _init() -> void:
	run.call_deferred()

func run() -> void:
	for k in Definitions.METAL_REFINERIES:
		var ids:Array=Definitions.BUILDING_TYPES[k].allowed_recipes
		check(ids.size()==46,"One job per liquid metal and grade")
		var seen:Dictionary={}
		for kind in [k]+Definitions.METAL_ATTACHMENTS:
			for id in Definitions.BUILDING_TYPES[kind].allowed_recipes:
				var recipe:Dictionary=Definitions.RECIPES[id]
				check(not seen.has(id) and Bays.matches(recipe,kind),"Unique specialist "+id)
				seen[id]=true
				if kind==k:
					check(recipe.consumes[0].good.begins_with("molten_") and recipe.consumes[0].max_grade==recipe.produces[0].grade,"Grade-preserving casting "+id)
				elif recipe.product_family.ends_with("_alloy") or recipe.product_family in ["ferrochrome","ferromanganese","molten_steel"]:
					check(kind=="steelmaking","Alloying Chamber "+id)
		var host:=Node3D.new()
		var core:=BuildingData.new()
		core.kind=k
		View.build(host,core)
		var sample:=WorldState.new()
		core.id=1
		sample.buildings.append(core)
		for bay in Definitions.Catalog.METAL_BAYS:
			var kind:String=Definitions.Catalog.METAL_BAYS[bay]
			var d:Dictionary=Definitions.BUILDING_TYPES[kind]
			check(d.grade==1 and d.tech_level==4 and not d.placeable and d.allowed_recipes.size()==COUNTS[kind],"Attachment catalogue "+kind)
			var b:=BuildingData.new()
			b.kind=kind
			b.stats.bay=bay
			var unit:=Node3D.new()
			b.stats.refinery_core=core.id
			View.build(unit,b,sample)
			var edge:="west" if bay[0]=="W" else "east"
			var end:="north" if bay[1]=="N" else "south"
			var station:Node3D=host.find_child("Station_"+edge+"_"+end,true,false)
			var ports:=unit.find_children("Port_*","Node3D",true,false)
			var hot:bool=kind in Casting.HOT_BAYS
			check(ports.size()==(6 if hot else 5),"Fittings "+kind)
			if hot:
				var electric:bool=k=="metal_refinery_g2"
				check(unit.find_children("TwinEAFshell*","MeshInstance3D",true,false).size()==(2 if electric else 0),"Twin shells "+kind)
				check(unit.find_children("Blastfurnacetaperedstack*","MeshInstance3D",true,false).size()==(0 if electric else 1),"Blast furnace "+kind)
				var chamber:="LDconvertertiltingshell*" if electric else "Blowstandtiltingvessel*"
				check(unit.find_children(chamber,"MeshInstance3D",true,false).size()==(1 if kind=="steelmaking" else 0),"Process chamber only on alloying")
			b.id=2
			sample.buildings.append(b)
			var fitted:=Node3D.new()
			for turn in 4:
				core.quarter_turns=turn
				var site:=Bays.layout(core,bay)
				b.tile=site.tile
				b.quarter_turns=site.rotation
				if turn==0:
					View.build(fitted,core,sample)
					check(fitted.has_meta("casting")==hot,"Wing selection "+kind)
					check(fitted.find_children("Coolingbath*","MeshInstance3D",true,false).size()==(2 if hot else 0),"Cooling baths "+kind)
					check(fitted.find_children("Casterblank*","MeshInstance3D",true,false).is_empty()==hot,"Open conveyor doors")
					check(fitted.find_children("Cascaderollers*","MeshInstance3D",true,false).size()==(2 if hot else 0),"Both lanes reach cross transfer")
					if hot:
						var dock:Node3D=fitted.find_child("Roller_dispatch",true,false)
						var expected:=Vector3(-7.98,1.22,-59.64) if k=="metal_refinery_g1" else Vector3(0,1.22,-42.28)
						check(dock!=null and dock.position.is_equal_approx(expected),"Roller dispatch position "+k)
					var old:="Furnace*" if k=="metal_refinery_g1" else "EAFcradle*"
					check(fitted.find_children(old,"MeshInstance3D",true,false).is_empty()==hot,"Switch process equipment "+kind)
					check(fitted.find_children("Cellbank*","MeshInstance3D",true,false).size()==6,"Copper banks retained")
				for port in ports:
					var i:=2 if port.name=="Port_molten" else int(str(port.name).right(1))
					var at:Vector3=port.get_parent().transform*port.position
					var actual:=b.world_position()+Contract.rotate_position(at,b.quarter_turns)
					var target:=core.world_position()+Contract.rotate_position(station.position+Vector3.FORWARD*(i-2)*1.057,turn)
					if port.name=="Port_return":
						var receptor:Node3D=fitted.find_child("Station_cast_"+bay,true,false)
						check(Casting.port(core,b)==bay and at.is_equal_approx(Casting.RETURN),"Outlet pose "+bay)
						check(receptor.position.is_equal_approx(Casting.INPUTS[bay]),"Casting inlet "+bay)
						target=core.world_position()+Contract.rotate_position(receptor.position,turn)
					check(actual.distance_to(target)<.002,"%s %s turn %d"%[kind,port.name,turn])
				if kind=="steelmaking":
					var well:=Terrain.receiving_well(b)
					check(well.get_area()==60 and well.has_point(b.local_tile(14,15)) and not well.has_point(b.local_tile(17,15)),"Excavation "+str(turn))
			b.operation_working=true
			View.sync(unit,b,1.)
			var parts:Dictionary=unit.get_meta("mechanisms")
			if hot:
				check(parts.LiquidMetal.visible and parts.TapPour.visible,"Active furnace tap")
				check(unit.find_children("Ladlecarriage","MeshInstance3D",true,false).size()==1,"One lift")
				var low:float=parts.Ladlecarriage.position.y
				check(low < -3 and not parts.LiftPour.visible,"Filling at low stop")
				var charge:Vector3=parts.Chargeload.position
				View.sync(unit,b,6.4)
				check(not parts.Chargeload.position.is_equal_approx(charge),"Conveyor advances")
				check(is_zero_approx(parts.Ladlecarriage.position.y) and parts.LiftPour.visible and not parts.TapPour.visible,"Pour at high stop")
				check(parts.LiftBath.position==parts.Ladlecarriage.position,"Bath follows lift")
				check(parts.has("ChamberFeed")==(kind=="steelmaking"),"Process chamber only for Alloying")
				View.sync(unit,b,6.2)
				check(is_equal_approx(parts.Ladlecarriage.position.y,low),"Return to low stop")
				if parts.has("SecondTapPour"): check(parts.SecondTapPour.visible and not parts.TapPour.visible,"Alternating taps")
			if kind=="wet_refining": check(absf(parts.Slurrysweep.rotation.y)>.01,"Running rake")
			if kind=="electrolysis": check(parts.Platingbathsurface.visible,"Active plating")
			var advanced:bool=k=="metal_refinery_g2"
			if kind=="wet_refining":
				for key in ["Thickenerliquor","Settlerliquor"]:
					var fluid:MeshInstance3D=parts[key]
					var liquid:=fluid.material_override as ShaderMaterial
					check(liquid.shader==preload("res://shaders/refinery_liquid.gdshader"),"Dedicated liquid surface "+key)
					check(liquid.get_shader_parameter("thickener")==(key=="Thickenerliquor"),"Rake wake only in thickener")
				check(parts.has("PressheadWest")==advanced,"Wet refining grade "+k)
				if advanced:
					check(parts.PressheadWest.position.x>.7 and is_zero_approx(parts.PressheadEast.position.x),"West press opens alone")
					View.sync(unit,b,1.8)
					check(parts.PressheadEast.position.x>.7 and is_zero_approx(parts.PressheadWest.position.x),"East press opens alone")
			if kind=="electrolysis":
				check(parts.has("Robothandler0")==advanced,"Electrolysis grade "+k)
				if advanced:
					View.sync(unit,b,5.3)
					var moving:=0
					for key in parts:
						if key.begins_with("CathodeNorth") or key.begins_with("CathodeSouth"):
							moving+=1
							check(is_equal_approx(parts[key].position.z,-6.79 if key.begins_with("CathodeNorth") else 6.79),"Travel "+key)
					check(moving==6 and absf(parts.Robothandler0.rotation.y)>.1,"Both gantries and handling arms")
			var pose:Dictionary={}
			if not hot:
				for key in parts: pose[key]=parts[key].transform
			b.operation_working=false
			View.sync(unit,b,1.)
			for key in pose: check(parts[key].transform==pose[key],"Idle "+key)
			if kind=="electrolysis": check(not parts.Platingbathsurface.visible,"Plating stops")
			if hot:
				check(not parts.LiquidMetal.visible and not parts.TapPour.visible and not parts.LiftPour.visible and not parts.LiftBath.visible,"Idle transfer")
			sample.buildings.pop_back()
			fitted.free()
			unit.free()
		host.free()
		simulate(k)
	paid_build()
	print("Metal refinery bays · failures ",failures)
	quit(int(failures>0))

func simulate(k:String) -> void:
	var w:=WorldState.new()
	w.research.cheat_unlock_all=true
	w.needs_enabled=false
	var core:=w.place_building(k,Vector2i(69,110),0,true)
	check(core!=null,"Place core "+k)
	if not core: return
	var sites:=[core]
	for bay in Definitions.Catalog.METAL_BAYS:
		var site:=Bays.layout(core,bay)
		var kind:String=Definitions.Catalog.METAL_BAYS[bay]
		var wrong:="steelmaking" if kind!="steelmaking" else "wet_refining"
		check(not w.placement_error(wrong,site.tile,site.rotation,-1,true).is_empty(),"Reject wrong bay")
		check(not w.placement_error(Definitions.MACHINING,site.tile,site.rotation,-1,true).is_empty(),"Reject non-metal bay")
		check(not w.placement_error(kind,site.tile,(site.rotation+1)%4,-1,true).is_empty(),"Reject wrong orientation")
		var block:=w.place_building(kind,site.tile,site.rotation,true)
		check(block!=null,kind+" placement "+(w.placement_error(kind,site.tile,site.rotation,-1,true) if not block else ""))
		if not block: return
		check(block.stats.refinery_core==core.id and block.stats.bay==bay,"Mount "+kind)
		check(Bays.matches(Definitions.RECIPES[block.current_recipe],kind),"Specialist default "+kind)
		sites.append(block)
	check(Bays.blocks(w,core.id).size()==4,"Four blocks")
	for b in sites:
		for j in 2:
			var s:=SettlerData.new()
			s.id=w.next_id
			w.next_id+=1
			s.job="Work"
			s.workplace_id=b.id
			s.inside_building=b.id
			for domain in Bays.Skills.DOMAINS: s.skills[domain]=4
			w.settlers.append(s)
	for b in sites:
		for id in Definitions.BUILDING_TYPES[b.kind].allowed_recipes:
			var recipe:Dictionary=Definitions.RECIPES[id]
			core.inventory_buffers.clear()
			check(w.set_recipe(b,id) and Bays.select_second(w,b,id),"Select both orders "+id)
			w.stock={}
			w.production_state.clear()
			for item in w.Production.required(recipe,b,w):
				w.Inventory.add(b.inventory_buffers if item.good=="heat" else w.production_state if item.good in w.Production.FLOWS else w.stock,item.good,2*item.qty,item.min_grade)
			b.progress=0.
			b.stats.second_progress=0.
			w._production_tick(b)
			var speed:=1.5*float(Definitions.BUILDING_TYPES[k].grade)
			var expected:float=Definitions.TICK*Bays.Skills.crew_speed([w.settlers.back()],"metallurgy")*speed
			check(is_equal_approx(b.progress,expected) and is_equal_approx(b.progress,b.stats.second_progress),"%s %s %s"%[b.kind,id,b.status])
			var count:int=b.batches
			b.progress=recipe.duration-1
			b.stats.second_progress=recipe.duration-1
			w._production_tick(b)
			check(b.batches==count+2,"Complete two batches "+b.kind+" "+id+" "+b.status)
	chain(w,core,sites[1],sites[2])
	core.inventory_buffers.clear()
	# Run all five sites against one stock pool on the same simulation tick.
	w.stock={}
	w.production_state.clear()
	var before:=0
	for b in sites:
		before+=b.batches
		var jobs:Array=Definitions.BUILDING_TYPES[b.kind].allowed_recipes
		check(w.set_recipe(b,jobs[0]) and Bays.select_second(w,b,jobs[1]),"Choose distinct jobs")
		for id in jobs.slice(0,2):
			for item in w.Production.required(Definitions.RECIPES[id],b,w):
				w.Inventory.add(b.inventory_buffers if item.good=="heat" else w.production_state if item.good in w.Production.FLOWS else w.stock,item.good,item.qty,item.min_grade)
		b.progress=Definitions.RECIPES[jobs[0]].duration-1
		b.stats.second_progress=Definitions.RECIPES[jobs[1]].duration-1
	w._tick()
	var completed:=-before
	for b in sites: completed+=b.batches
	check(completed==10,"Ten jobs on one tick, completed "+str(completed))
	check_docks(w,core)
	core.enabled=false
	w._production_tick(sites[1])
	check(not sites[1].operation_working and sites[1].status.contains("refinery"),"Offline core")

func check_docks(w,core) -> void:
	const cast="order_refinery_cast_steel_2"
	var docks:Dictionary={"loading":6} if core.kind=="metal_refinery_g1" else {"pickup":8,"lorry":11}
	check(not Bays.Dispatch.select(w,core,"belt_out_1"),"No external conveyor on the metal works")
	for key in docks:
		check(Bays.Dispatch.select(w,core,key),"Select dock "+key)
		w.ground_goods.clear()
		core.inventory_buffers={"molten_steel@2":1}
		w.production_state={}
		w.stock={"water":1}
		var dock:Vector2i=core.local_tile(docks[key],-1)
		w.navigation.set_point_solid(dock,true)
		w._production_tick(core)
		check(core.status.contains("blocked") and core.inventory_buffers["molten_steel@2"]==1 and w.stock.water==1,"Blocked dock preserves inputs")
		w.navigation.set_point_solid(dock,false)
		finish(w,core,cast)
		check(w.ground_goods.size()==1 and not w.stock.has("steel@2"),"Single dock delivery "+key)
		if not w.ground_goods.is_empty():
			var pile:Dictionary=w.ground_goods[0]
			check(pile.good=="steel" and pile.grade==2 and pile.quantity==1 and pile.cell==core.local_tile(docks[key],-1),"Graded steel at "+key)
			const Trucks=preload("res://scripts/cart_logistics.gd")
			var driver:=SettlerData.new()
			driver.id=w.next_id
			w.next_id+=1
			driver.position=Definitions.tile_center(core.entrance_tile())
			w.settlers.append(driver)
			var cart:=Trucks.create(w,core.entrance_tile(),"pickup" if key=="loading" else key)
			cart.driver=driver.id
			cart.fuel_metres=500
			driver.cart_id=cart.id
			driver.driving=true
			check(Trucks.assign_load(w,driver,0,true),"Reach "+key)
			driver.path.clear()
			driver.position=Definitions.tile_center(dock)
			Trucks.collect(w,cart,driver)
			check(cart.cargo.get("steel@2")==1 and pile.quantity==0,"Load from "+key)
	check(Bays.Dispatch.select(w,core,"stock"),"Restore stock dispatch")

func finish(w,b,id:String) -> void:
	check(w.set_recipe(b,id) and Bays.select_second(w,b,""),"Choose "+id)
	var count:int=b.batches
	b.progress=Definitions.RECIPES[id].duration-1
	w._production_tick(b)
	check(b.batches==count+1,"Batch "+id+" "+b.status)

func chain(w,core,smelter,chamber) -> void:
	const iron="order_molten_hematite_1_96e7948b5706"
	const steel="order_molten_steel_2_84304d518512"
	const cast="order_refinery_cast_steel_2"
	check(not w.set_recipe(core,steel) and not Bays.select_second(w,core,iron),"No melt jobs on core")
	check(not w.set_recipe(smelter,steel) and not Bays.select_second(w,chamber,iron),"Separate single and multi-metal jobs")
	check(not w.set_recipe(chamber,cast) and not Bays.select_second(w,smelter,cast),"Core alone casts")
	core.inventory_buffers={}
	smelter.under_construction=true
	chamber.under_construction=true
	check(Casting.links(w,core).is_empty(),"Unbuilt bays do not replace original wing")
	chamber.under_construction=false
	check(Casting.links(w,core)=={"ES":chamber.id},"Alloying alone")
	smelter.under_construction=false
	check(Casting.links(w,core).size()==2,"Both returns")
	chamber.hp=0
	check(Casting.links(w,core)=={"WS":smelter.id},"Smelting alone")
	chamber.hp=100
	w.stock={"hematite":12,"charcoal":1,"oxygen":1,"limestone":0.05}
	if core.kind=="metal_refinery_g2": w.production_state={"electricity":.7}
	else:
		smelter.inventory_buffers["heat@2"]=2.; chamber.inventory_buffers["heat@2"]=1.; chamber.inventory_buffers["heat@3"]=1.
	smelter.tile+=Vector2i.LEFT
	check(w.set_recipe(smelter,iron),"Choose smelting")
	smelter.progress=Definitions.RECIPES[iron].duration-1
	w._production_tick(smelter)
	check(smelter.status.contains("disconnected") and w.stock.hematite==12 and core.inventory_buffers.is_empty(),"Detached outlet cannot supply or spend")
	smelter.tile-=Vector2i.LEFT
	finish(w,smelter,iron)
	check(core.inventory_buffers.molten_hematite==12 and not w.production_state.has("molten_hematite"),"Keep iron local")
	finish(w,chamber,steel)
	check(core.inventory_buffers.molten_hematite==11 and core.inventory_buffers["molten_steel@2"]==1,"Use liquid iron directly")
	check(Bays.melt_summary(w,chamber)==Bays.melt_summary(w,core),"Shared readout")
	var other:=BuildingData.new()
	other.kind=core.kind
	check(not w.Production.pool_for(w,other).has("molten_steel@2"),"Separate works cannot drain the ladle")
	var session:=SimulationSession.new(w)
	session.publish()
	var model:=Node3D.new()
	var snapshot=session.snapshot.get_building(core.id)
	View.build(model,snapshot,session.snapshot)
	View.sync(model,snapshot,.5,session.snapshot)
	var parts:Dictionary=model.get_meta("mechanisms")
	check(parts.ReturnWS.visible and parts.ReturnES.visible and parts.IronFeed.visible and not parts.LiquidMetal.visible,"Both returns and iron bypass")
	check(Bays.melt_summary(session.snapshot,session.snapshot.get_building(chamber.id))==Bays.melt_summary(w,core),"Live inspector sees ladle contents")
	check(not w.Production.plan(w,core,Definitions.RECIPES[cast]).ok,"Steel requires water")
	w.stock.water=2
	w.stock.molten_steel=1
	check(not w.Production.plan(w,core,Definitions.RECIPES.order_refinery_cast_steel_1).ok,"Do not downgrade steel")
	w.stock.erase("molten_steel")
	check(w.set_recipe(core,cast) and Bays.select_second(w,core,cast),"Competing casting jobs")
	core.progress=Definitions.RECIPES[cast].duration-1
	core.stats.second_progress=core.progress
	w._production_tick(core)
	View.sync(model,core,.5,w)
	check(parts.PourWS.visible and not parts.PourES.visible,"Light only the working caster")
	model.free()
	check(w.stock.get("steel@2")==1 and w.stock.water==1 and core.inventory_buffers["molten_steel@2"]==0,"Charge the ladle and water once")
	if core.kind=="metal_refinery_g2": w.production_state.electricity=2.15
	w.stock.copper_ore=24; smelter.inventory_buffers["heat@2"]=2.
	for i in 2: finish(w,smelter,"order_copper_2_19cd0602ba42")
	finish(w,core,"order_refinery_cast_copper_2")
	w.stock.zinc=1
	chamber.inventory_buffers["heat@3"]=1.
	finish(w,chamber,"order_flexible_alloy_1_0f900a015a57")
	finish(w,core,"order_refinery_cast_flexible_alloy_1")
	if core.kind=="metal_refinery_g2": check(is_zero_approx(w.production_state.electricity),"Three arc heats, no imported heat")
	check(w.stock.get("flexible_alloy")==1 and w.stock["copper@2"]==7 and w.stock.zinc==0,"Copper to finished alloy")

func paid_build() -> void:
	var w:=WorldState.new()
	w.research.cheat_unlock_all=true
	var core:=w.place_building("metal_refinery_g1",Vector2i(69,110),0,true)
	var session:=SimulationSession.new(w)
	for bay in Definitions.Catalog.METAL_BAYS:
		var site:=Bays.layout(core,bay)
		site.kind=Definitions.Catalog.METAL_BAYS[bay]
		w.stock=Bays.Construction.cost(site.kind)
		session.publish()
		var issue:=session.snapshot.placement_error(site.kind,site.tile,site.rotation)
		check(issue.is_empty(),"Preview "+site.kind+" "+issue)
		var result:=session.submit("place_building",site)
		check(result.ok,"Purchase "+site.kind)
		if not result.ok: continue
		check(w.get_building(result.id).under_construction and w.stock.get("steel",0)==0,"Paid "+site.kind)
		check(session.snapshot.get_building(result.id).stats.refinery_core==core.id,"Snapshot "+site.kind)
		check(not w.placement_error(site.kind,site.tile,site.rotation).is_empty(),"Reject duplicate")
