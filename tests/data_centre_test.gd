extends SceneTree
const Site="data_centre_g1"
const Construction=preload("res://scripts/construction.gd")
const View=preload("res://scripts/craft_works_view.gd")
const Orders=preload("res://scripts/production_orders.gd")
var failures:=0
var checks:=0
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func _init() -> void:
	var w:=WorldState.new()
	w.research.cheat_unlock_all=true
	w.needs_enabled=false
	var r:=Definitions.recipe_for(Site)
	check(r.product_family=="compute" and not r.production.has("installed") and not r.production.has("temporary_host"),"Default Compute without second server bill")
	var menu:=preload("res://scripts/build_catalog.gd").grouped_buildings()
	check(Site in menu.manufacturing and Site in Definitions.CRAFT_WORKS,"Manufacturing menu and model")
	for kind in Definitions.BUILDING_TYPES:
		if r.id in Definitions.BUILDING_TYPES[kind].allowed_recipes: check(kind==Site,"Only Data Centre produces Compute")
	for id in Definitions.BUILDING_TYPES[Site].allowed_recipes:
		if id==r.id: continue
		var order:Dictionary=Definitions.RECIPES[id]
		check(order.product_family=="computers" and order.building_type!=Site,"Preserve independent server assembly")
	check(Definitions.BUILDING_TYPES[Site].allowed_recipes.size()==4,"Compute and three commissioning orders")
	w.stock={"computers@2":100,"computers@3":99,"construction_equipment@3":1,"electricity":0}
	check(not Construction.plan(w,Site).ok,"Insufficient G3 servers")
	w.stock["computers@4"]=1
	check(Construction.plan(w,Site).ok,"G4 substitutes for G3")
	var b:=w.place_building(Site,Vector2i(4,4),0)
	check(b!=null,"Paid placement")
	if b==null:quit(1);return
	check(b.footprint()==Vector2i(10,10) and b.current_recipe==r.id,"20 m × 20 m centre defaults to Compute")
	check(w.stock["computers@2"]==100 and w.stock["computers@3"]==0 and w.stock["computers@4"]==0,"100 installed servers")
	for tile in b.work_tiles():
		var s:=SettlerData.new()
		s.id=w.next_id
		w.next_id+=1
		s.workplace_id=b.id
		s.work_tile=tile
		s.job="Work"
		s.position=Definitions.tile_center(tile)
		w.settlers.append(s)
	b.construction_progress=Construction.duration(Site)-1
	w._production_tick(b)
	check(not b.under_construction and w.stock["construction_equipment@3"]==1,"Finish and return construction kit")
	for s in w.settlers: s.inside_building=b.id
	b.progress=r.duration-1
	w._production_tick(b)
	check(b.batches==0 and not w.production_state.has("compute"),"Needs electricity")
	w.production_state.electricity=.48
	for i in 2:
		b.progress=r.duration-1
		w.advance(Definitions.TICK)
		check(b.batches==i+1 and w.production_state.get("compute")==100*(i+1) and is_equal_approx(w.production_state.electricity,.24*(1-i)),"100 Compute per powered cycle "+b.status)
	check(not w.stock.has("compute") and w.stock["computers@2"]==100,"No freight or recurring server charge")
	w.elapsed+=r.duration
	check(Orders.pool_for(w,b).get("compute",0)==0,"Compute expires")
	var n:=Node3D.new()
	View.build(n,b)
	var parts:Dictionary=n.get_meta("mechanisms")
	check(parts.size()==27 and n.find_children("Rack*","MeshInstance3D",true,false).size()==10,"27 fans and 10 racks")
	var leds:ShaderMaterial=n.get_meta("rack_lights")
	b.operation_working=true
	View.sync(n,b,.15)
	check(leds.get_shader_parameter("activity")>0,"Rack activity")
	for fan in parts.values(): check(absf(fan.rotation.y)>.1,"Fan motion")
	b.operation_working=false
	View.sync(n,b,.15)
	check(leds.get_shader_parameter("activity")<0,"Idle indicators")
	n.free()
	print("DATA_CENTRE_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
