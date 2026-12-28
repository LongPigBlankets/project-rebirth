extends SceneTree
## Verify the installed Salts & Alkalis attachment with the gameplay animation clock.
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
	building.kind=Definitions.SALTS_ALKALIS
	var unit:=Node3D.new()
	root.add_child(unit)
	View.build(unit,building)
	var players:=unit.find_children("*","AnimationPlayer",true,false)
	if players.size()!=1 or players[0].get_animation_list().is_empty():
		push_error("Missing mixer work cycle")
		unit.free()
		quit(1)
		return
	var player:=players[0] as AnimationPlayer
	var clip=player.get_animation(&"Scene")
	check(is_equal_approx(clip.length,4.),"Four-second work cycle")
	print("Tracks ",clip.get_track_count()," length ",clip.length)
	var packed:=0
	for item in unit.find_children("*","MeshInstance3D",true,false):
		if item.name=="WindowPane":continue
		var arrays=item.mesh.surface_get_arrays(0)
		check(arrays[Mesh.ARRAY_COLOR]!=null,"No colour "+item.name)
		if not String(item.name).contains("ISO"):
			check(View._has_finish(item),"No finish "+item.name)
			packed+=1
	var rotor:=unit.find_child("Agitator",true,false) as Node3D
	var slurry:=unit.find_child("Slurryvortex",true,false) as Node3D
	var grain:=unit.find_child("PowderGrain10",true,false) as Node3D
	var feed:=unit.find_children("Powder*","MeshInstance3D",true,false)
	check(feed.size()==33,"32 grain batches and the impact ripples")
	var home:=[rotor.transform,slurry.transform,grain.transform]
	check(unit.find_child("WindowPane",true,false).material_override==View.glass,"Inset windows")
	View.sync(unit,building,.2)
	check(home==[rotor.transform,slurry.transform,grain.transform],"Idle before production")
	for part in feed: check(not part.visible,"No feed while idle")
	building.operation_working=true
	View.sync(unit,building,.125)
	for part in feed: check(part.visible,"Working feed")
	check(not home[0].is_equal_approx(rotor.transform),"Agitator rotates")
	check(not home[1].is_equal_approx(slurry.transform),"Surface moves")
	check(grain.position.x>home[2].origin.x and grain.position.y<home[2].origin.y,"Feed runs downhill")
	for flag in ["operation_working","enabled","condition","hp","mode","under_construction"]:
		var pose:=[rotor.transform,slurry.transform,grain.transform]
		var original=building.get(flag)
		building.set(flag,{"operation_working":false,"enabled":false,"condition":0.,"hp":0.,"mode":"off","under_construction":true}[flag])
		View.sync(unit,building,1.)
		for part in feed: check(not part.visible,"Feed stops "+flag)
		check(pose==[rotor.transform,slurry.transform,grain.transform],"Work pauses "+flag)
		building.set(flag,original)
		View.sync(unit,building,.125)
		check(feed[0].visible,"Resumes "+flag)
	View.sync(unit,building,3.125)
	check(home[0].is_equal_approx(rotor.transform) and home[1].is_equal_approx(slurry.transform) and home[2].is_equal_approx(grain.transform),"Cycle wraps")
	for frame in 480:
		View.sync(unit,building,1./120.)
		var dropping:=0
		for item in feed:
			if not String(item.name).begins_with("PowderGrain"): continue
			if item.scale.y<.001: continue
			if item.position.y>11.34 and item.position.y<13.33:
				check(absf(item.position.x+2.9)<.32,"Inside the drop zone %d %s %s %s"%[frame,item.name,item.position,item.scale])
				dropping+=1
		check(dropping>=5,"Continuous powder stream")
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
				b.kind=Definitions.SALTS_ALKALIS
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
