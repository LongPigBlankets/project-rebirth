extends SceneTree
## Belts laid end to end join into one run, and corners and merges meet their neighbours on the tile edge.
const Runs=preload("res://scripts/conveyor_runs.gd")
const Restoration=preload("res://scripts/restoration.gd")
const Routes=preload("res://scripts/module_routes.gd")
const Factory=preload("res://scripts/workshop_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func belt(id:int,kind:String,tile:Vector2i,turn:int=0) -> BuildingData:
	var b:=BuildingData.new(); b.id=id; b.kind=kind; b.tile=tile; b.quarter_turns=turn
	return b
func bounds(model:Node3D) -> AABB:
	var box:=AABB(); var first:=true
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		var one:AABB=mesh.transform*mesh.get_aabb()
		box=one if first else box.merge(one); first=false
	return box
func _init() -> void:
	expect(Runs.parts(1)==[""] and Runs.parts(2)==["start","end"] and Runs.parts(4)==["start","mid","mid","end"],"Parts along a run")
	expect(Runs.parts(5,[1,4])==["","merge","start","end","merge"],"A merge ends the run on both sides")
	joining()
	models()
	sites()
	print("CONVEYOR_PIECES_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
func joining() -> void:
	var g1:="flat_conveyor_g1_single"
	for turn in 4:
		# Goods travel toward +Z, then -X, -Z and +X as the belt is turned.
		var step:Vector2i=[Vector2i(0,2),Vector2i(-2,0),Vector2i(0,-2),Vector2i(2,0)][turn]
		var row:=[]
		for i in 3: row.append(belt(i+1,g1,Vector2i(20,20)+step*i,turn))
		expect(Runs.survey(row)=={1:"start",2:"mid",3:"end"},"Three belts in a row, turn %d"%turn)
		row[1].under_construction=true
		expect(Runs.survey(row).is_empty(),"An unfinished belt joins nothing")
	expect(Runs.survey([belt(1,g1,Vector2i(20,20),0),belt(2,g1,Vector2i(20,22),2)]).is_empty(),"Belts running against each other stay apart")
	expect(Runs.survey([belt(1,g1,Vector2i(20,20)),belt(2,"flat_conveyor_g2_single",Vector2i(20,22))]).is_empty(),"Grades do not share a belt")
	expect(Runs.survey([belt(1,g1,Vector2i(20,20)),belt(2,g1,Vector2i(21,20))]).is_empty(),"Belts side by side stay apart")
	expect(Runs.survey([belt(1,g1,Vector2i(20,20)),belt(2,g1+"_merge",Vector2i(20,22)),belt(3,g1,Vector2i(20,23))]).is_empty(),"A merge ends the run")
	expect(Runs.survey([belt(1,g1,Vector2i(20,20)),belt(2,g1+"_splitter",Vector2i(20,22)),belt(3,g1,Vector2i(20,23))]).is_empty(),"So does a splitter")
func models() -> void:
	var menu:Array=[]
	for section in JSON.parse_string(FileAccess.get_file_as_string("res://data/catalog/build_menu.json")): if section.id=="transport": menu=section.buildings
	var bills:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/catalog/production.json")).rules.module_bills
	var w:=WorldState.new(); w.create_map(); w.research.cheat_unlock_all=true
	for grade in range(1,5):
		for width in ["single","double"]:
			var kind:="flat_conveyor_g%d_%s"%[grade,width]; var half:=1. if width=="single" else 2.
			for part in ["start","mid","end"]:
				var model:=Runs.create(kind,part); var box:=bounds(model)
				expect(model.find_children("*","MeshInstance3D",true,false).size()==3,"One part, three levels "+kind+part)
				expect(absf(box.position.z+2.)<.002 and absf(box.end.z-2.)<.002,"Reaches both tile edges "+kind+part)
				model.free()
			for piece in ["corner","merge"]:
				var id:String=kind+"_"+piece; var row:Dictionary=Routes.row(id); var model:=Factory.create(id)
				expect((id in menu)==(piece=="merge"),"Merges are in the Transport menu; the route lays the bends "+id)
				expect(bills.has(id) and str(bills[id])==str(bills[kind]),"Needs the same equipment as a straight "+id)
				expect(model!=null,"Model "+id)
				if model==null: continue
				var box:=bounds(model); model.free()
				expect(box.position.x>=-half-.002 and box.end.x<=half+.002 and box.position.z>=-half-.002 and box.end.z<=half+.002,"Stays on its tiles "+id)
				expect(absf(box.position.z+half)<.002 and absf(box.end.x-half)<.002,"Meets the north and east edges "+id)
				for anchor in row.transport_contract.logical_anchors.values():
					expect(is_equal_approx(anchor[1],.8) and is_equal_approx(maxf(absf(anchor[0]),absf(anchor[2])),half),"Joins on an edge at belt height "+id)
				var placed:BuildingData=null
				for y in range(20,60,5):
					for x in range(30,90,5):
						if placed==null and w.placement_error(id,Vector2i(x,y),0,-1,true).is_empty(): placed=w.place_building(id,Vector2i(x,y),0,true)
				expect(placed!=null,"Can be placed "+id)
## Every belt that leaves another's side does so from a merge, square to its roller table.
func sites() -> void:
	var tables:=0
	for key in Restoration.SITES:
		for belt in Restoration.SITES[key].belts:
			for i in belt.get("merges",[]):
				expect(i<belt.sections,"Merge inside its belt")
				var at:Vector2i=belt.start+belt.along*i*2+Vector2i(2,0); var met:=0
				for side in Restoration.SITES[key].belts:
					if side.along==Vector2i.RIGHT and side.start.x==at.x and side.start.y>=at.y and side.start.y<at.y+2: met+=1
				expect(met==1,"A side belt starts at the table"); tables+=1
	expect(tables==3,"The works' three side belts")
