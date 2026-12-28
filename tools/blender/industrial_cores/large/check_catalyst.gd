extends SceneTree
## Verify the installed catalyst attachment with the gameplay animation clock.
const View=preload("res://scripts/craft_works_view.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const Bays=preload("res://scripts/manufacturing_bays.gd")
var failures:=0
func check(ok:bool,label:String) -> void:
	if not ok:
		failures+=1
		push_error(label)

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var building:=BuildingData.new()
	building.kind=Definitions.CATALYST_PREPARATION
	var unit:=Node3D.new()
	root.add_child(unit)
	View.build(unit,building)
	var players:=unit.find_children("*","AnimationPlayer",true,false)
	if players.size()!=1 or players[0].get_animation_list().is_empty():
		push_error("Missing catalyst work cycle")
		unit.free()
		quit(1)
		return
	var player:=players[0] as AnimationPlayer
	var clip=player.get_animation(&"Scene")
	check(clip.get_track_count()==3 and is_equal_approx(clip.length,10.),"Ten-second work cycle")
	var goods=unit.find_children("Goods*","MeshInstance3D",true,false)
	print("Stock ",goods.size()," tracks ",clip.get_track_count()," length ",clip.length)
	check(goods.size()==10,"Eight shelf groups and two ISO tanks")
	var tanks:Array[AABB]=[]
	for item in goods:
		if String(item.name).contains("ISO"):
			tanks.append(item.transform*item.get_aabb())
	check(tanks.size()==2,"Two ISO frames")
	if tanks.size()==2:
		for bounds in tanks:
			check(absf(bounds.position.y-.11)<.001,"Both tanks rest on the paving")
		var diff:=tanks[0].get_center()-tanks[1].get_center()
		var gap:=absf(diff.x)-(tanks[0].size.x+tanks[1].size.x)/2.
		check(absf(diff.z)<.001 and absf(gap-.46)<.001,"End-to-end tank spacing")
	var rack:=unit.find_child("Storagepalletbeams",true,false) as MeshInstance3D
	check(rack!=null,"Pallet beams present")
	if rack:
		# Index the four deck surfaces on each of five levels in both banks.
		var positions:Dictionary={}
		var vertices:PackedVector3Array=rack.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		for point in vertices:
			var level:=roundi((point.y-.5)/1.94)
			if level<0 or level>=5 or absf(point.y-(.5+1.94*level))>.001: continue
			# Outer corners of the 2.96 × 1.79 m steel pallet decks.
			var bay:=roundi((point.x-6.07)/3.26)
			if bay<0 or bay>=4 or absf(absf(point.x-(6.07+3.26*bay))-1.48)>.001: continue
			for bank in [14.43,20.18]:
				if absf(absf(point.z-bank)-.895)<.001:
					positions[Vector3i(bay,level,roundi(bank))]=true
		check(positions.size()==40,"Two five-level banks with four pallet positions per level")
		print("Pallet positions ",positions.size())
	var packed:=0
	for item in unit.find_children("*","MeshInstance3D",true,false):
		if item.name=="WindowPane":continue
		var arrays=item.mesh.surface_get_arrays(0)
		check(arrays[Mesh.ARRAY_COLOR]!=null,"No colour "+item.name)
		if not String(item.name).contains("ISO"):
			check(View._has_finish(item),"No finish "+item.name)
			packed+=1
	var rotor:=unit.find_child("Calcinerrotor",true,false) as Node3D
	var a:=unit.find_child("Sizingscreen0",true,false) as Node3D
	var b_screen:=unit.find_child("Sizingscreen1",true,false) as Node3D
	var home:=[rotor.transform,a.transform,b_screen.transform]
	check(unit.find_child("WindowPane",true,false).material_override==View.glass,"Clear windows and bins")
	View.sync(unit,building,.2)
	check(home==[rotor.transform,a.transform,b_screen.transform],"Idle before production")
	building.operation_working=true
	View.sync(unit,building,.125)
	check(not home[0].is_equal_approx(rotor.transform),"Calciner rotates")
	check(not home[1].is_equal_approx(a.transform) and not home[2].is_equal_approx(b_screen.transform),"Both screens vibrate")
	for flag in ["operation_working","enabled","condition","hp","mode","under_construction"]:
		var pose:=[rotor.transform,a.transform,b_screen.transform]
		var original=building.get(flag)
		building.set(flag,{"operation_working":false,"enabled":false,"condition":0.,"hp":0.,"mode":"off","under_construction":true}[flag])
		View.sync(unit,building,1.)
		check(pose==[rotor.transform,a.transform,b_screen.transform],"Work pauses "+flag)
		building.set(flag,original)
	View.sync(unit,building,9.875)
	check(home[0].is_equal_approx(rotor.transform) and home[1].is_equal_approx(a.transform) and home[2].is_equal_approx(b_screen.transform),"Cycle wraps")
	var count:=0
	var worst:=0.
	for kind in Definitions.CHEMICAL_PLANTS:
		var core:=BuildingData.new()
		core.kind=kind
		core.tile=Vector2i(84,120)
		var plant:=Node3D.new()
		View.build(plant,core)
		for bay in Bays.Bays.BAYS:
			var station:Node3D=plant.find_child("Station_"+("west" if bay[0]=="W" else "east")+("_north" if bay[1]=="N" else "_south"),true,false)
			for turn in 4:
				core.quarter_turns=turn
				var layout:=Bays.layout(core,bay)
				var b:=BuildingData.new()
				b.kind=Definitions.CATALYST_PREPARATION
				b.tile=layout.tile
				b.quarter_turns=layout.rotation
				for j in 5:
					var marker:Node3D=unit.find_child("Port_service_"+str(j),true,false)
					var pos=marker.global_position
					if bay[0]=="E":pos=Basis.FLIP_Z*pos
					var point:Vector3=b.world_position()+Contract.rotate_position(pos,b.quarter_turns)
					var target:=core.world_position()+Contract.rotate_position(station.position+Vector3.FORWARD*(j-2)*1.057,turn)
					worst=maxf(worst,target.distance_to(point))
					check(target.distance_to(point)<.001,"%s %s turn %d port %d"%[kind,bay,turn,j])
					count+=1
		plant.free()
	unit.free()
	print("Installed model ",packed," finishes, ",count," positions, max error mm ",worst*1000," failures ",failures)
	quit(int(failures>0))
