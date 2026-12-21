extends SceneTree
## Burner, Process Chamber and Injection Lance rungs use the same port contract:
## Production menu, research gate, all four rotations with every catalogue port on its model marker,
## module links along the burner → chamber → lance line, honest status and save/load.
const Factory=preload("res://scripts/power_factory.gd")
const Finish=preload("res://scripts/building_finish.gd")
const Menu=preload("res://scripts/build_catalog.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func anchor_position(node:Node3D,root:Node3D) -> Vector3:
	var t:=node.transform; var parent:=node.get_parent()
	while parent!=null and parent!=root:
		if parent is Node3D: t=(parent as Node3D).transform*t
		parent=parent.get_parent()
	return t.origin
func rung(kind:String) -> void:
	var definition: Dictionary=Definitions.BUILDING_TYPES[kind]
	expect(kind in Menu.grouped_buildings().production,kind+" in Production menu")
	expect(Finish.industry(kind)=="metallurgy",kind+" painted as metallurgy")
	var passive:bool=kind in Factory.LANCES
	var idle:="Processing not configured" if passive else "Waiting for workers"
	expect((int(definition.worker_slots)==0)==passive,kind+" worker capacity")
	expect(definition.allowed_recipes.is_empty()==passive,kind+" production availability")
	var locked:=WorldState.new(); locked.needs_enabled=false
	for good in definition.construction_cost: locked.stock[good]=200
	expect(locked.placement_error(kind,Vector2i(40,30),0).contains("Research"),kind+" research gate")
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	var size:=DataSchema.vector2i_value(definition.footprint)
	for rotation in range(4):
		var b:=w.place_building(kind,Vector2i(40+rotation*8,30),rotation,true)
		expect(b!=null,"Place rotated %s %d"%[kind,rotation]); if b==null: continue
		expect(b.footprint()==(size if rotation%2==0 else Vector2i(size.y,size.x)),kind+" footprint rotates")
		var model:Node3D=Factory.create(kind)
		expect(model!=null,kind+" model builds"); if model==null: continue
		model.rotation.y=-rotation*PI*.5
		for port in Modules.ports(b):
			var marker=model.find_child("Port_"+str(port.id),true,false)
			expect(marker!=null,"%s marker Port_%s"%[kind,port.id]); if marker==null: continue
			var actual:Vector3=model.transform*anchor_position(marker,model)
			var expected:Vector3=Definitions.tile_center(port.cell)-b.world_position()+Vector3(port.direction.x,float(port.height),port.direction.y)
			expect(actual.distance_to(expected)<.005,"%s Port_%s on its edge tile at %.2f m, rotation %d"%[kind,port.id,float(port.height),rotation])
		model.free()
	var site:=w.place_building(kind,Vector2i(40,38),0,true)
	expect(site!=null,kind+" placed for status"); if site==null: return
	var stock: Dictionary=w.stock.duplicate(true)
	w.advance(Definitions.TICK)
	expect(site.status.contains(idle),kind+" unstaffed status")
	expect(w.stock==stock and site.batches==0 and site.progress==0,kind+" invents no conversions")
	site.stats={}; site.inventory_buffers={}; w.advance(Definitions.TICK)
	expect(site.status.contains(idle),kind+" empty stats and buffers safe")
	site.enabled=false; w.advance(Definitions.TICK)
	expect(site.status=="Unavailable",kind+" disabled stays unavailable")
	site.enabled=true
	var path:="/private/tmp/rebirth-%s-integration.json"%kind
	expect(w.save_to(path)==OK,kind+" saves")
	var loaded:=WorldState.load_from(path)
	expect(loaded!=null and loaded.get_building(site.id).kind==kind,kind+" loads")
	if loaded!=null:
		loaded.advance(Definitions.TICK)
		expect(loaded.get_building(site.id).status.contains(idle),kind+" status after load")
func line_up() -> void:
	# Every burner's east heat outlet meets every chamber's west heat inlet at 1.05 m, and the lance
	# blows west into the chamber's east air inlet, so the whole line docks on any rung.
	for burner in Factory.BURNERS:
		for chamber in Factory.CHAMBERS:
			var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
			var b:=w.place_building(burner,Vector2i(20,31),0,true)
			var c:=w.place_building(chamber,Vector2i(23,30),0,true)
			expect(b!=null and c!=null,"%s and %s placed side by side"%[burner,chamber])
			if b==null or c==null: continue
			w.advance(Definitions.TICK)
			expect(w.industry.connected(w,b,"heat_out")==c,"%s heat outlet joins %s"%[burner,chamber])
			expect(w.industry.connected(w,c,"heat")==b,"%s heat inlet joins %s"%[chamber,burner])
	for lance in Factory.LANCES:
		var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
		var c:=w.place_building("process_chamber_g2",Vector2i(20,30),0,true)
		var l:=w.place_building(lance,Vector2i(25,31),0,true)
		expect(c!=null and l!=null,lance+" placed east of the chamber")
		if c==null or l==null: continue
		w.advance(Definitions.TICK)
		expect(w.industry.connected(w,l,"lance_out")==c,lance+" outlet joins the chamber air inlet")
		expect(w.industry.connected(w,c,"air")==l,"Chamber air inlet joins "+lance)
func _init() -> void:
	for kind in Factory.PROTOTYPES: rung(kind)
	line_up()
	print("METALLURGY_LADDER_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
