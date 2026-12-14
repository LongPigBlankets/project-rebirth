extends SceneTree

const Menu = preload("res://scripts/build_catalog.gd")
const Defence = preload("res://scripts/defence_view.gd")
const Limits = {"near": 10000, "medium": 2500, "far": 750}
var checks := 0
var failures := 0

func expect(ok: bool, label: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(label)

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var old := BuildingData.from_dict({"kind":"armoury", "name":"East Store", "tile":[21,28], "hp":73})
	expect(old.kind == "armoury" and old.display_name == "East Store" and old.hp == 73, "Legacy save and custom name")
	expect(old.footprint() == Vector2i(3,2), "Existing sites stay compact")
	expect(Definitions.Catalog.index("buildings").armoury_g3.get("tech_level")==4, "G3 tech level")
	expect(Definitions.Catalog.index("buildings").armoury_g4.get("tech_level")==5, "G4 tech level")
	for kind in ["armoury", "armoury_g2", "armoury_g3", "armoury_g4"]:
		expect(Menu.grouped_buildings().defence.count(kind)==1, kind+" offered once")
		for turn in 4:
			check_grade(kind, turn)
	print("ARMOURY_TEST: %d checks, %d failures" % [checks,failures])
	quit(1 if failures else 0)

func check_grade(kind: String, turn: int) -> void:
	var w := WorldState.new()
	w.needs_enabled = false
	var size := Vector2i(6,4)
	if kind=="armoury": size = Vector2i(3,2)
	if kind=="armoury_g4": size = Vector2i(8,5)
	var cost := w.Construction.cost(kind)
	for good in cost: w.stock[good] = cost[good]
	var b := w.place_building(kind,Vector2i(33,30),turn)
	expect(b!=null,kind+" places")
	if b==null: return
	for good in cost: expect(w.stock[good]==0,kind+" charges "+good)
	expect(b.footprint()==(size if turn%2==0 else Vector2i(size.y,size.x)),kind+" rotation")
	expect(b.under_construction and b.work_tiles().size()==2,kind+" two builder stands")
	for i in 2:
		var s := SettlerData.new()
		s.id = w.next_id
		w.next_id += 1
		w.settlers.append(s)
		s.position = Definitions.tile_center(b.work_tiles()[i])
		expect(w.assign(s,"Work",b.id),kind+" assign builder")
		s.position = Definitions.tile_center(s.work_tile)
	w.Construction.tick(w,b,w.Construction.duration(kind))
	expect(not b.under_construction and b.worker_capacity()==0,kind+" completed and unstaffed")
	expect(w.support.building_tick(w,b) and b.status.contains("Equipment collection"),kind+" status")
	for cell in b.entry_tiles(): expect(w.walkable(cell),kind+" clear approach")
	if kind!="armoury":
		var approaches := [Vector2i(2,4),Vector2i(-1,2),Vector2i(3,-1),Vector2i(4,3)]
		if kind=="armoury_g4": approaches = [Vector2i(3,5),Vector2i(-1,3),Vector2i(4,-1),Vector2i(5,4)]
		expect(b.entrance_tile()==b.tile+approaches[turn],kind+" door alignment")
	var visitor: SettlerData = w.settlers[0]
	w.stock.armour = 1
	expect(w.support.request_equipment(w,visitor,"armour",1),kind+" accepts collection trip")
	expect(visitor.need_target in b.entry_tiles() and w.stock.armour==1,kind+" collection awaits arrival")
	visitor.position = Definitions.tile_center(visitor.need_target)
	w.support.service(w,visitor,1)
	expect(w.stock.armour==0 and visitor.combat.armour_grade==1,kind+" visit completes")
	var restored := BuildingData.from_dict(JSON.parse_string(JSON.stringify(b.to_dict())))
	expect(restored.kind==kind and restored.entrance_tile()==b.entrance_tile(),kind+" save round trip")
	var visual := Node3D.new()
	var view := WorldView.new()
	Defence.build(view,visual,b,0,0)
	var meshes := visual.find_children("*","MeshInstance3D",true,false)
	expect(meshes.size()==3,kind+" all detail levels")
	for mesh in meshes:
		var level := str(mesh.name).get_slice("_",1)
		var range_pair := Vector2(mesh.visibility_range_begin,mesh.visibility_range_end)
		expect(range_pair==Defence.ARMOURY_RANGES[level],kind+" detail range")
		var box: AABB = mesh.get_aabb()
		expect(box.position.x>=-size.x and box.end.x<=size.x and box.position.z>=-size.y and box.end.z<=size.y,kind+" footprint")
		expect(box.position.y>=-.01 and box.end.y<=Definitions.ARMOURY_HEIGHTS[kind],kind+" elevation")
		expect(mesh.mesh.get_surface_count()<=3 and mesh.mesh.get_faces().size()<=3*Limits[level],kind+" render budget")
		if kind=="armoury_g4" and turn==0:
			check_landing_zone(mesh.mesh,level)
	visual.free()
	view.operations.free()
	view.free()

# The empty seven-metre circle is visible at all three camera distances.
func check_landing_zone(mesh: Mesh, level: String) -> void:
	var clear := true
	var marked := [false,false,false,false]
	for v in mesh.get_faces():
		var offset := Vector2(v.x+1.5,v.z)
		var radius := offset.length()
		if v.y>8.05 and radius<3.5: clear = false
		if absf(v.y-8.012)<.003 and absf(radius-3.5)<.01:
			marked[(1 if offset.x>0 else 0)+(2 if offset.y>0 else 0)] = true
	expect(clear,level+" roof exit clear of landing zone")
	expect(not marked.has(false),level+" landing ring in every quadrant")
