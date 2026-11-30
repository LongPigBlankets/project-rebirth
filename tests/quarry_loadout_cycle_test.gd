extends "res://tests/pit_sorter_connection_test.gd"
const Lift=preload("res://scripts/quarry_lift.gd")
const Cut=preload("res://scripts/quarry_excavation.gd")
const Yard=preload("res://scripts/quarry_collection.gd")
const LOADOUT="haulage_loadout_g1"

func align(a,id: String,kind: String,inlet_id: String) -> Vector2i:
	var peer=building(kind,Vector2i.ZERO,a.quarter_turns)
	for p in Industry.ports(a):
		if p.id!=id: continue
		for q in Industry.ports(peer):
			if q.id==inlet_id: return p.cell+p.direction-q.cell
	return Vector2i.ZERO

func staff(w,b,id: int):
	var s:=SettlerData.new()
	s.id=id
	for t in b.work_tiles():
		if w.walkable(t):
			s.position=Definitions.tile_center(t)
			break
	w.settlers.append(s)
	check(w.assign(s,"Work",b.id),"Operator assigned to "+b.kind)
	return s

func advance(w,minutes: int) -> void:
	for i in range(minutes): w.advance(Definitions.TICK)

func run() -> void:
	for turn in range(4):
		var w:=WorldState.new()
		w.needs_enabled=false
		var q=w.place_building(Cut.ID,Vector2i(39,39),turn,true)
		var d=w.place_building(Lift.DERRICK,align(q,"face_out",Lift.DERRICK,"face_in"),turn,true)
		var y=w.place_building(LOADOUT,align(d,"cradle_out",LOADOUT,"cradle_in"),turn,true)
		check(y!=null,"Loadout fits beside connected quarry and derrick")
		if y==null: continue
		staff(w,q,11)
		staff(w,d,12)
		advance(w,320)
		check(d.stats.lift_step==100 and q.stats.cut_index==1 and Cut.ready(q),"Second cut waits with first block on occupied cradle")
		check(not y.stats.has("blocks_received"),"Unstaffed yard cannot clear cradle")
		d.enabled=false
		staff(w,y,13)
		advance(w,3)
		check(not d.stats.has("collection_minutes"),"Disabled derrick cannot hand off")
		d.enabled=true
		advance(w,5)
		check(int(d.stats.collection_minutes)==5,"Transfer underway")
		y.enabled=false
		advance(w,3)
		check(int(d.stats.collection_minutes)==5,"Stopped yard holds its load")
		var temp:=OS.get_environment("TMPDIR")
		var path:=(temp if not temp.is_empty() else OS.get_user_data_dir()).path_join("quarry-cycle-test-%d.json"%OS.get_process_id())
		check(w.save_to(path)==OK,"Save mid-transfer")
		w=WorldState.load_from(path)
		DirAccess.remove_absolute(path)
		q=w.get_building(q.id)
		d=w.get_building(d.id)
		y=w.get_building(y.id)
		y.enabled=true
		advance(w,7)
		check(int(y.inventory_buffers.get(Yard.GOOD,0))==1 and d.stats.returning,"Exactly one block on dock")
		advance(w,25)
		d.enabled=false
		advance(w,1)
		var face=Factory.create(Cut.ID)
		var mount:=Node3D.new()
		var rig=Factory.create(Lift.DERRICK)
		root.add_child(face)
		root.add_child(mount)
		mount.add_child(rig)
		face.position=q.world_position()
		mount.position=d.world_position()
		face.rotation.y=-turn*PI/2
		mount.rotation.y=face.rotation.y
		Lift.pose(rig,d)
		Lift.face_pose(face,q)
		var next: Node3D=face.get_node("FaceStone")
		var hook: Node3D=rig.get_node("Jib/HookBlock/QuarryStone")
		check(next.global_transform.is_equal_approx(hook.global_transform),"Slings meet second stone at advanced face")
		check(Cut.offset(1).length()>2.8 and is_equal_approx(w.walking_surface_height(next.global_position),next.global_position.y),"Advanced face rests on excavated second floor")
		d.enabled=true
		advance(w,25)
		check(d.stats.pick_index==1 and d.stats.lift_step==100 and q.stats.block_taken,"Next block from second seat reaches cradle")
		advance(w,24)
		check(w.stock.get(Yard.GOOD)==2 and int(y.stats.blocks_dispatched)==2 and y.inventory_buffers.get(Yard.GOOD,0)==0,"Two cuts give exactly two dispatched inventory units")
		advance(w,115)
		check(int(q.stats.cut_index)>=3 and int(y.stats.blocks_dispatched)>=3,"Crew continues mining the lower course")
		face.free()
		mount.free()
	print("Recurring quarry, blocked cradle, saved handoff, offset pickup, dispatch and lower course: ",failures," failures")
	quit(1 if failures else 0)
