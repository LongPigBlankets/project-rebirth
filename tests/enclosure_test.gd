extends SceneTree
## Halls (enclosures.gd): a steel hall round the documented steelworks
## (docs/graded-tools-and-steelworks.md, chamber at 40,30) with the ventilation and the
## rudimentary exhaust left outside. Checks placement rules, doors, the openings ports pass
## through, walls in navigation and in each step, work stands cut off by walls, cost and
## refund, commands, the snapshot, save and load, the "steel mill" cheat, the hall's
## meshes (enclosure_builder.gd) and its view (enclosure_view.gd), and posters: where they
## may hang, what they show (STEEL for the mill), and their boards and lettering.
const BuildingHeight=preload("res://scripts/building_height.gd")
const Enclosures=preload("res://scripts/enclosures.gd")
var checks:=0
var failures:=0
func _init() -> void: run.call_deferred()
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)

## No Process Chamber fits under a hall roof any more, so a low stand-in with the grade 2 plot and ports takes its place.
const LOW:="low_test_chamber"
const LOW_HEAT:="low_test_heat" # And so does the Heat Source, 9 m tall.
const LOW_FAN:="low_test_fan" # And the Ventilation, 11 m tall.
const LOW_CAST:="low_test_cast" # And the Casting Mould, 10 m tall.
const LOW_COOL:="low_test_cooling" # And Cooling, 9 m tall.
const MILL:={LOW:Vector2i(40,30),LOW_HEAT:Vector2i(37,31),
	LOW_FAN:Vector2i(45,31),LOW_CAST:Vector2i(41,35),LOW_COOL:Vector2i(41,38),"exhaust_tower":Vector2i(45,28)}
const HALL:=Rect2i(36,26,9,15)

# The open-ground fixture predates the hypermarket, whose south edge now
# overlaps the documented steelworks. Keep the real placement checks intact.
func open_ground() -> WorldState:
	var world:=WorldState.new()
	world.frontier.omitted_houses.append(world.Frontier.Hypermarket.ID)
	return world

func steelworks() -> WorldState:
	var w:=open_ground()
	w.research.cheat_unlock_all=true
	for kind in MILL: check(w.place_building(kind,MILL[kind],0,true)!=null,"%s placed"%kind)
	building(w,LOW_COOL).current_recipe="cool_steel_g1"
	w.industry.rebuild(w)
	return w

func building(w:WorldState,kind:String) -> BuildingData:
	for b in w.buildings:
		if b.kind==kind: return b
	return null

func run() -> void:
	var low:Dictionary=Definitions.BUILDING_TYPES.process_chamber_g2.duplicate(true); low.id=LOW
	Definitions.BUILDING_TYPES[LOW]=low; Definitions.BUILDINGS[LOW]=Definitions.BUILDINGS.process_chamber_g2.duplicate(true)
	var fire:Dictionary=Definitions.BUILDING_TYPES.heat_source.duplicate(true); fire.id=LOW_HEAT; fire.footprint=[3,3]; fire.ports=[{"id":"heat_e","offset":[2,1],"direction":"east","kind":"out","transport_class":"heat","height":1.05}]
	Definitions.BUILDING_TYPES[LOW_HEAT]=fire; Definitions.BUILDINGS[LOW_HEAT]=Definitions.BUILDINGS.heat_source.duplicate(true); Definitions.BUILDINGS[LOW_HEAT].size=Vector2i(3,3)
	var fan:Dictionary=Definitions.BUILDING_TYPES.rudimentary_ventilation.duplicate(true); fan.id=LOW_FAN; fan.footprint=[3,3]; fan.worker_slots=2
	fan.ports[0].merge({"offset":[0,1],"direction":"west"},true); fan.ports[1].merge({"offset":[1,0]},true)
	Definitions.BUILDING_TYPES[LOW_FAN]=fan; Definitions.BUILDINGS[LOW_FAN]=Definitions.BUILDINGS.rudimentary_ventilation.duplicate(true); Definitions.BUILDINGS[LOW_FAN].size=Vector2i(3,3)
	var cast:Dictionary=Definitions.BUILDING_TYPES.casting_mould.duplicate(true); cast.id=LOW_CAST; cast.footprint=[3,3]; cast.ports[0].merge({"offset":[1,0],"direction":"north"},true); cast.ports[1].merge({"offset":[1,2]},true)
	Definitions.BUILDING_TYPES[LOW_CAST]=cast; Definitions.BUILDINGS[LOW_CAST]=Definitions.BUILDINGS.casting_mould.duplicate(true); Definitions.BUILDINGS[LOW_CAST].size=Vector2i(3,3)
	var cool:Dictionary=Definitions.BUILDING_TYPES.cooling.duplicate(true); cool.id=LOW_COOL; cool.inherits="cooling"; cool.footprint=[3,3]; cool.ports[0].merge({"offset":[1,0]},true); cool.ports[1].merge({"offset":[1,2]},true); cool.ports[2].merge({"offset":[2,1]},true); cool.ports[3].merge({"offset":[0,1]},true)
	Definitions.BUILDING_TYPES[LOW_COOL]=cool; Definitions.BUILDINGS[LOW_COOL]=Definitions.BUILDINGS.cooling.duplicate(true); Definitions.BUILDINGS[LOW_COOL].size=Vector2i(3,3)
	for kind in ["process_chamber","casting_mould","cooling","process_chamber_g2","carbon_feeder","injection_lance","heat_source","rudimentary_ventilation"]: check(BuildingHeight.of(kind)>5.2,kind+" is too tall for the steel hall")
	placement_checks()
	hall_checks()
	command_checks()
	cheat_checks()
	builder_checks()
	await view_checks()
	await poster_checks()
	print("ENCLOSURE_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)

func placement_checks() -> void:
	var w:=steelworks()
	check(w.enclosure_error("steel_hall",HALL,true).is_empty(),"The hall fits round the process modules: %s"%w.enclosure_error("steel_hall",HALL,true))
	check("across the wall" in w.enclosure_error("steel_hall",Rect2i(36,26,7,15),true),"A wall may not cut through the chamber")
	check("too tall" in w.enclosure_error("steel_hall",Rect2i(36,26,12,15),true),"The rudimentary exhaust are too tall to roof over")
	check("at least" in w.enclosure_error("steel_hall",Rect2i(36,26,2,5),true),"A hall is at least 3 tiles a side")
	check("at most" in w.enclosure_error("steel_hall",Rect2i(0,0,25,10),true),"A hall is at most 24 tiles a side")
	check("Unknown" in w.enclosure_error("no_such_hall",HALL,true),"Only catalogued halls can be built")
	w.research.cheat_unlock_all=false
	check("Research" in w.enclosure_error("steel_hall",HALL,true),"The steel hall needs Steelmaking")
	w.research.cheat_unlock_all=true
	check("materials" in w.enclosure_error("steel_hall",HALL),"Without materials a hall cannot be paid for")

func hall_checks() -> void:
	var w:=steelworks()
	var prior_walls:=w.navigation.walls.duplicate()
	var id:=w.build_enclosure("steel_hall",HALL,true)
	check(id>=0,"The hall stands")
	var hall:=Enclosures.get_hall(w,id)
	var doors:=Enclosures.doors(hall)
	check(doors.size()==4,"A door in each side (%d)"%doors.size())
	var expected:=[[Vector2i(40,26),Vector2i.UP],[Vector2i(44,35),Vector2i.RIGHT],[Vector2i(40,40),Vector2i.DOWN],[Vector2i(36,33),Vector2i.LEFT]]
	for want in expected: check(want in doors,"A door at %s facing %s"%[want[0],want[1]])
	# Ports through the walls: the chamber's air from the ventilation, and the cooled steel out.
	var openings:=Enclosures.openings(w,HALL)
	var found:={}
	for o in openings: found[o.transport]=o
	check(openings.size()==2,"Two ports pass through the walls (%d)"%openings.size())
	check(found.has("air") and found.air.tile==Vector2i(44,32) and found.air.direction==Vector2i.RIGHT and is_equal_approx(found.air.height,1.05),"The air duct passes the east wall at 1.05 m")
	check(found.has("palletized") and found.palletized.tile==Vector2i(42,40) and found.palletized.direction==Vector2i.DOWN and is_equal_approx(found.palletized.height,0.8),"The steel outlet passes the south wall at 0.8 m")
	for want in expected: check(not Enclosures.edge_key(want[0],want[0]+want[1]) in [Enclosures.edge_key(Vector2i(44,32),Vector2i(45,32)),Enclosures.edge_key(Vector2i(42,40),Vector2i(42,41))],"No door where a port passes")
	# Walls in navigation: the way in is through a door.
	var path:=w.navigation.get_id_path(Vector2i(30,33),Vector2i(38,28))
	check(not path.is_empty(),"Settlers can walk in from outside")
	var crossed:=false
	var through_door:=false
	for i in range(1,path.size()):
		if w.navigation.crosses_wall(path[i-1],path[i]): crossed=true
		for d in doors:
			if Enclosures.edge_key(path[i-1],path[i])==Enclosures.edge_key(d[0],d[0]+d[1]): through_door=true
	check(not crossed and through_door,"The way in goes through a door, never a wall")
	check(not w.terrain_edge_allowed(Vector2i(36,30),Vector2i(35,30)),"A step through the west wall is refused")
	check(w.terrain_edge_allowed(Vector2i(36,33),Vector2i(35,33)),"A step through the west door is allowed")
	check(not w.terrain_edge_allowed(Vector2i(36,30),Vector2i(35,31)),"A diagonal step past a wall's corner is refused")
	# Without doors the hall is closed.
	var kept:Array=hall.doors.duplicate(true)
	hall.doors=[]
	w.rebuild_navigation()
	check(w.navigation.get_id_path(Vector2i(30,33),Vector2i(38,28)).is_empty(),"Without doors no one gets in")
	hall.doors=kept
	w.rebuild_navigation()
	# Work stands across a wall belong to the other side.
	var chamber:=building(w,LOW)
	var ventilation:=building(w,LOW_FAN)
	check(Vector2i(45,30) in chamber.stands() and not Vector2i(45,30) in chamber.work_tiles(),"The chamber's operators cannot stand outside its east wall")
	var inside_only:=true
	for t in chamber.work_tiles(): inside_only=inside_only and HALL.has_point(t)
	check(inside_only and chamber.work_tiles().size()>=2,"The chamber keeps its stands inside (%d)"%chamber.work_tiles().size())
	var outside_only:=true
	for t in ventilation.work_tiles(): outside_only=outside_only and not HALL.has_point(t)
	check(outside_only and ventilation.work_tiles().size()>=2,"Workers of a module outside stand outside (%d)"%ventilation.work_tiles().size())
	# Buildings and the walls.
	check("across" in w.placement_error("storage",Vector2i(43,23),0,-1,true) or "across" in w.placement_error("tent",Vector2i(35,36),0,-1,true),"A building may not stand across a wall")
	check("too tall" in Enclosures.building_error(w,"exhaust_tower",Rect2i(37,36,3,3)).to_lower(),"A tall building may not stand under the roof")
	check("doorways" in w.placement_error("tent",Vector2i(40,24),0,-1,true) and "doorways" in w.placement_error("tent",Vector2i(39,26),0,-1,true),"Nothing may stand in a doorway, inside or out")
	# An oven in the hall's south-west corner: its entrance must open inside the hall.
	var faced:=0
	for turns in range(4):
		var oven:=BuildingData.new()
		oven.kind="improvised_kitchen"
		oven.tile=Vector2i(36,39)
		oven.quarter_turns=turns
		var error:=Enclosures.building_error(w,"improvised_kitchen",Rect2i(oven.tile,oven.footprint()),oven)
		var outside:=not HALL.has_point(oven.entrance_tile())
		if outside: faced+=1
		check(("entrance" in error)==outside,"An oven turned %d: entrance %s, %s"%[turns,oven.entrance_tile(),error if not error.is_empty() else "allowed"])
	check(faced>0 and faced<4,"Some turns face the wall and some do not (%d)"%faced)
	# Save and load.
	var path_file:="user://enclosure_test_save.json"
	check(w.save_to(path_file)==OK,"Saved")
	var loaded:=WorldState.load_from(path_file)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path_file))
	check(loaded!=null and loaded.enclosures.size()==1,"The hall loads")
	if loaded!=null and loaded.enclosures.size()==1:
		check(Enclosures.rect(loaded.enclosures[0])==HALL and Enclosures.doors(loaded.enclosures[0]).size()==4,"With its rectangle and doors")
		check(loaded.navigation.walls.size()==w.navigation.walls.size(),"And its walls (%d)"%loaded.navigation.walls.size())
		check(loaded.next_id>id,"New ids follow the hall's")
	# The snapshot sees the halls, and its own navigation has the walls.
	var session:=SimulationSession.new(w)
	session.publish()
	check(session.snapshot.enclosures.size()==1 and session.snapshot.enclosure_revision==w.enclosure_revision,"The snapshot carries the hall")
	check(not session.snapshot.walkable(Vector2i(40,30)) and session.snapshot._query.navigation.crosses_wall(Vector2i(36,30),Vector2i(35,30)),"The snapshot's navigation has the walls")
	# Taking it down opens the walls.
	check(w.remove_enclosure(id) and w.enclosures.is_empty() and w.navigation.walls==prior_walls,"Removing the hall preserves existing neighbourhood fences and medians")
	check(Vector2i(45,30) in chamber.work_tiles(),"Then the chamber's east stands are usable again")

func command_checks() -> void:
	var w:=steelworks()
	w.stock["brick"]=100.0
	w.stock["iron"]=100.0
	var bill:=Enclosures.cost("steel_hall",HALL)
	check(bill.get("brick",0)==48 and bill.get("iron",0)==58,"The hall costs 48 brick and 58 iron (%s)"%str(bill))
	var session:=SimulationSession.new(w)
	var result:=session.submit("build_enclosure",{"kind":"steel_hall","rect":[HALL.position.x,HALL.position.y,HALL.size.x,HALL.size.y]})
	check(result.ok and result.id>=0,"The build command raises the hall: %s"%result.message)
	check(is_equal_approx(w.stock.brick,52.0) and is_equal_approx(w.stock.iron,42.0),"It is paid for from storage (brick %.0f, iron %.0f)"%[w.stock.brick,w.stock.iron])
	var refused:=session.submit("build_enclosure",{"kind":"steel_hall","rect":[HALL.position.x+2,HALL.position.y,3,3]})
	check(not refused.ok and not refused.message.is_empty(),"An overlapping hall is refused with a reason: %s"%refused.message)
	var removed:=session.submit("remove_enclosure",{"id":result.id})
	check(removed.ok and is_equal_approx(w.stock.brick,100.0) and is_equal_approx(w.stock.iron,100.0),"Taking it down refunds it")

func cheat_checks() -> void:
	var cheats:=load("res://scripts/cheats.gd")
	var w:=open_ground()
	check(cheats.execute(w,"steel mill").begins_with("Error"),"The steel mill cheat needs Steelmaking")
	check(w.buildings.is_empty() and w.enclosures.is_empty(),"And builds nothing without it")
	w.research.cheat_unlock_all=true
	w.apply_research()
	var reply: String=cheats.execute(w,"steel mill")
	check(reply.begins_with("Built a steel mill"),"The cheat builds the mill: "+reply)
	check(w.enclosures.is_empty() and w.buildings.size()==19,"In the open: the nineteen modules of the 80 by 80 m plan (%d, %d)"%[w.enclosures.size(),w.buildings.size()])
	var cooler:=building(w,"cooling"); check(w.Industry.Coolant.source(w,cooler)==building(w,"coolant_tank_g1") and w.industry.connected(w,building(w,"casting_mould"),"casting")==cooler,"The wheel and the tank join Cooling without a pipe between"); check(w.industry.connected(w,building(w,"coolant_tank_g1"),"liquid_in")==building(w,"liquid_storage_g1"),"And the Liquid Storage joins the tank")
	var again: String=cheats.execute(w,"steel mill")
	check(again.begins_with("Built") and w.buildings.size()==38,"A second mill finds its own ground: "+again)
	var fresh:=open_ground(); fresh.research.cheat_unlock_all=true; fresh.apply_research() # Three works do not fit near one camp.
	var session:=SimulationSession.new(fresh)
	var ran:=session.submit("cheat",{"command":"steel mill"}); check(ran.ok,"The terminal runs it: %s"%[ran])

func builder_checks() -> void:
	var w:=steelworks()
	var id:=w.build_enclosure("steel_hall",HALL,true)
	var hall:=Enclosures.get_hall(w,id)
	var ground:=w.walking_surface_height(Definitions.tile_center(Vector2i(40,33)))
	var built:Dictionary=load("res://scripts/enclosure_builder.gd").build(hall,Enclosures.kit("steel_hall"),Enclosures.openings(w,HALL),func(point: Vector3) -> float: return w.walking_surface_height(point))
	var walls:ArrayMesh=built.walls
	var roof:ArrayMesh=built.roof
	check(walls.get_surface_count()==1 and roof.get_surface_count()==1,"The walls and the roof are one surface each")
	var box:=walls.get_aabb()
	check(box.position.x<HALL.position.x*2.0-0.1 and box.end.x>HALL.end.x*2.0+0.1 and box.position.z<HALL.position.y*2.0-0.1 and box.end.z>HALL.end.y*2.0+0.1,"The walls stand on the hall's outline (%s)"%box)
	check(is_equal_approx(float(built.eave),ground+5.6) and is_equal_approx(float(built.cut),ground+1.25),"Eaves at 5.6 m, cut away down to the 1.2 m plinth (%.2f, %.2f)"%[built.eave,built.cut])
	var top:=roof.get_aabb().end.y
	check(top>float(built.eave)+1.5 and top<float(built.eave)+4.0,"A low-pitched roof and its ridge vent rise %.2f m above the eaves"%(top-float(built.eave)))
	var roof_box:=roof.get_aabb()
	check(roof_box.position.x<HALL.position.x*2.0 and roof_box.end.z>HALL.end.y*2.0,"The roof overhangs the walls")

func view_checks() -> void:
	var w:=steelworks()
	var id:=w.build_enclosure("steel_hall",HALL,true)
	var session:=SimulationSession.new(w)
	session.publish()
	var view=load("res://scripts/enclosure_view.gd").new()
	root.add_child(view)
	view.refresh(session.snapshot)
	check(view.halls.size()==1 and view.halls.has(id),"The view builds the hall")
	var node: Node3D=view.halls[id].node
	var pickers:=node.find_children("*","StaticBody3D",true,false)
	check(pickers.size()==5 and pickers.all(func(body): return body.get_meta("category")=="enclosure" and int(body.get_meta("entity_id"))==id),"It is picked as the hall, by its volume and its plinth (%d bodies)"%pickers.size())
	view.refresh(session.snapshot)
	check(view.halls[id].node==node,"Nothing is rebuilt when nothing changed")
	view.set_open({id:true})
	check(not view.halls[id].roof.visible and view.halls[id].volume.disabled and is_equal_approx(float(view.halls[id].walls.get_instance_shader_parameter("cut_height")),float(view.halls[id].cut)),"Cut away: no roof, walls down to the plinth, and what is inside can be picked")
	view.set_open({})
	check(view.halls[id].roof.visible and not view.halls[id].volume.disabled and float(view.halls[id].walls.get_instance_shader_parameter("cut_height"))>1000.0,"Closed again")
	w.remove_enclosure(id)
	session.publish()
	view.refresh(session.snapshot)
	await process_frame
	check(view.halls.is_empty() and not is_instance_valid(node),"Taken down, it leaves the world")
	view.queue_free()

func poster_checks() -> void:
	var w:=steelworks()
	var id:=w.build_enclosure("steel_hall",HALL,true)
	var hall:=Enclosures.get_hall(w,id)
	check(Enclosures.products(w,hall)==["steel"] and Enclosures.poster_text(w,hall)=="STEEL","The steel mill makes steel: the heat, carbon, molten and hot cast steel stay inside (%s)"%str(Enclosures.products(w,hall)))
	var wall:=func(side: Vector2i,at: int) -> Dictionary: return {"face":"wall","side":[side.x,side.y],"at":at}
	var roof:=func(side: Vector2i,at: int) -> Dictionary: return {"face":"roof","side":[side.x,side.y],"at":at}
	# The east wall: its door at tile 9 along it, the air duct at 6, the chimneys outside 2 to 4.
	check("doorway" in w.poster_error(id,wall.call(Vector2i.RIGHT,8)),"Not over a door")
	check("duct" in w.poster_error(id,wall.call(Vector2i.RIGHT,6)),"Not over a duct passing through")
	check("stands against" in w.poster_error(id,wall.call(Vector2i.RIGHT,4)),"Not behind the ventilation")
	check("stands against" in w.poster_error(id,wall.call(Vector2i.RIGHT,2)),"Not behind the rudimentary exhaust")
	check(w.poster_error(id,wall.call(Vector2i.RIGHT,0)).is_empty() and w.poster_error(id,wall.call(Vector2i.DOWN,1)).is_empty(),"Clear wall takes a poster")
	check("two tiles" in w.poster_error(id,wall.call(Vector2i.DOWN,8)),"Two tiles of wall are needed")
	# The roof's ridge runs north to south: its slopes face east and west.
	check(w.poster_error(id,roof.call(Vector2i.RIGHT,6)).is_empty(),"The east slope takes a poster over the ridge vent's bays")
	check("slopes" in w.poster_error(id,roof.call(Vector2i.UP,6)),"Only on a slope")
	var slots:=Enclosures.poster_slots(w,hall,"wall",Vector2i.DOWN)
	var sorted_slots:=slots.duplicate()
	sorted_slots.sort()
	check(sorted_slots==[0,1,2,7] and slots[0]==2 and slots[1]==1,"The south wall's slots, nearest the middle first (%s)"%str(slots))
	var session:=SimulationSession.new(w)
	check(session.submit("place_poster",{"hall":id,"face":"roof","side":[1,0],"at":6}).ok,"Hung on the roof")
	var refused:=session.submit("place_poster",{"hall":id,"face":"roof","side":[1,0],"at":7})
	check(not refused.ok and "Another poster" in refused.message,"Not over another: "+refused.message)
	check(session.submit("place_poster",{"hall":id,"face":"wall","side":[0,1],"at":1}).ok,"And on the south wall")
	check(hall.posters.size()==2,"The hall carries both")
	var small:=open_ground()
	small.research.cheat_unlock_all=true
	var little:=small.build_enclosure("steel_hall",Rect2i(36,26,5,3),true)
	check(little>=0 and "too small" in small.poster_error(little,roof.call(Vector2i.UP,0)),"A narrow hall's roof is too small for one")
	# Saved and loaded.
	var file:="user://enclosure_poster_save.json"
	w.save_to(file)
	var loaded:=WorldState.load_from(file)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(file))
	check(loaded!=null and str(loaded.enclosures[0].posters)==str(hall.posters),"Posters load with their hall")
	# Boards in the meshes, and the slot a ray meets.
	var Builder=load("res://scripts/enclosure_builder.gd")
	var built:Dictionary=Builder.build(hall,Enclosures.kit("steel_hall"),Enclosures.openings(w,HALL),func(point: Vector3) -> float: return w.walking_surface_height(point))
	check(built.posters.size()==2 and (built.walls as ArrayMesh).get_aabb().end.z>=HALL.end.y*2.0+Builder.MOUNT,"The south wall's board stands off the wall (%s)"%(built.walls as ArrayMesh).get_aabb())
	for poster in hall.posters:
		var spot:Transform3D=Builder.poster_transform(built.frame,poster)
		var hit:Dictionary=Builder.poster_hit(built.frame,spot.origin+spot.basis.z*30.0,-spot.basis.z)
		check(hit.get("face")==poster.face and str(hit.get("side"))==str(poster.side) and hit.get("at")==poster.at,"A ray at the %s finds its slot (%s)"%[Enclosures.poster_place(poster),str(hit)])
	# Lettering: on the roof with the roof, on the wall put away while the hall is open.
	var view=load("res://scripts/enclosure_view.gd").new()
	root.add_child(view)
	session.publish()
	view.refresh(session.snapshot)
	var letters: Array=view.halls[id].node.find_children("Lettering","MeshInstance3D",true,false)
	check(letters.size()==2 and letters.all(func(node): return (node.mesh as TextMesh).text=="STEEL"),"Both posters read STEEL (%d)"%letters.size())
	check(view.halls[id].roof.find_children("Lettering","MeshInstance3D",true,false).size()==1 and view.halls[id].signs.get_child_count()==1,"One with the roof, one on the wall")
	var lettering:TextMesh=letters[0].mesh
	var size:=lettering.get_aabb().size
	check(size.x<=3.31 and size.y<=2.91 and size.x>2.0,"The word fills the board inside its frame (%.2f × %.2f m)"%[size.x,size.y])
	view.set_open({id:true})
	check(not view.halls[id].signs.visible,"Cut away, the wall's lettering goes with the wall")
	view.queue_free()
	await process_frame
