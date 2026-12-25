extends Node3D
## Belts, the equipment shed and the marker of one repairable site.
## The modules themselves are drawn by WorldView like any other building.
const Restoration:=preload("res://scripts/restoration.gd")
const SHED:=preload("res://assets/buildings/ruins/ruined_garage.glb")
const RUIN:=preload("res://assets/buildings/ruins/ruined_apartment.glb")
const HOME:=preload("res://assets/buildings/ruins/restored_apartment.glb")
const RANGES:={"near":Vector2(0,48),"medium":Vector2(48,120),"far":Vector2(120,650)}
const BELT_HEIGHT:=.8
const BELT_SPEED:=.7
static var grime:ShaderMaterial
var key:String
var view
var marker:Label3D
var lines:=[] # Each belt: its start, direction, length and the crates it carries.
var worn:=[] # Meshes that stay rusted until the module feeding them works again.
var travelled:=0.0
var lots:={}

static func index(site:String) -> int:
	return Restoration.SITES.keys().find(site)

static func weathering() -> ShaderMaterial:
	if grime==null:
		grime=ShaderMaterial.new()
		grime.shader=preload("res://shaders/derelict.gdshader")
	return grime

## Headless runs draw nothing, and Godot's stand-in renderer rejects overlays.
static func stain(meshes:Array,on:bool) -> void:
	if DisplayServer.get_name()=="headless": return
	for mesh in meshes:
		mesh.material_overlay=weathering() if on else null

## The flats have a ruined model of their own.
static func apartment(broken:bool) -> Node3D:
	return (RUIN if broken else HOME).instantiate()

static func weather(root:Node3D) -> void:
	if DisplayServer.get_name()=="headless": return
	for mesh in root.find_children("*","MeshInstance3D",true,false):
		if mesh.has_meta("foliage") or mesh.has_meta("ruin_finish"): continue
		mesh.material_overlay=weathering()

func build(owner_view,site:String) -> void:
	view=owner_view
	key=site
	name=site.to_pascal_case()
	var spec:Dictionary=Restoration.SITES[key]
	position=Restoration.centre(key)
	position.y=view.state.walking_surface_height(position)
	if key=="valley_power":
		for bay in ["ring"]+Restoration.Valley.LOTS.keys():
			var ground:=preload("res://scripts/valley_station_view.gd").new()
			ground.setup(position,bay)
			add_child(ground)
			if bay!="ring": lots[bay]=ground
	var origin:=Vector3(spec.area.position.x,0,spec.area.position.y)*Definitions.TILE_SIZE-Vector3(position.x,0,position.z)
	for belt in spec.belts: _belt(belt,origin)
	if spec.has("shed"):
		var shed:=SHED.instantiate() as Node3D
		shed.position=origin+Vector3(spec.shed.tile.x+1.5,0,spec.shed.tile.y+1.5)*Definitions.TILE_SIZE
		add_child(shed)
		view._collider(self,Vector3(6,3.5,6),shed.position+Vector3.UP*1.75,"yard",index(key))
	var bay:=origin+Vector3(spec.dock.x+.5,0,spec.dock.y+.5)*Definitions.TILE_SIZE
	view.box(self,Vector3(5.6,.08,5.6),bay+Vector3.UP*.04,Color("77746a"))
	for side in [-2.6,2.6]: view.box(self,Vector3(.16,.05,5.4),bay+Vector3(side,.1,0),Color("c9a951"))
	view._collider(self,Vector3(5.6,.3,5.6),bay+Vector3.UP*.15,"yard",index(key))
	marker=Label3D.new()
	marker.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	marker.font_size=40
	marker.pixel_size=.014
	marker.position=Vector3(0,spec.get("height",11.0),0)
	marker.no_depth_test=true
	marker.visibility_range_end=260
	add_child(marker)
	update()

func _belt(belt:Dictionary,origin:Vector3) -> void:
	var double:bool="double" in belt.model
	const Runs:=preload("res://scripts/conveyor_runs.gd")
	var along:=Vector3(belt.along.x,0,belt.along.y)
	var across:=Vector3(absf(along.z),0,absf(along.x))
	var first:=origin+(Vector3(belt.start.x,0,belt.start.y)+across*(1. if double else .5))*Definitions.TILE_SIZE
	var parts:=[]
	var pieces:=Runs.parts(belt.sections,belt.get("merges",[]))
	for i in belt.sections:
		var section:=Runs.model(belt.model,pieces[i])
		section.position=first+along*(i*4.+2.)
		section.rotation.y=atan2(along.x,along.z)
		add_child(section)
		preload("res://scripts/shared_finish.gd").refine(section,belt.model)
		for mesh in section.find_children("*","MeshInstance3D",true,false):
			var limits:Vector2=RANGES[mesh.name.get_slice("_",mesh.name.get_slice_count("_")-1)]
			mesh.visibility_range_begin=limits.x
			mesh.visibility_range_end=limits.y
			parts.append(mesh)
		preload("res://scripts/detail_levels.gd").join(section)
	var size:=Vector3(4 if double else 2,1,belt.sections*4)
	if along.x!=0: size=Vector3(size.z,1,size.x)
	view._collider(self,size,first+along*belt.sections*2.+Vector3.UP*.5,"yard",index(key))
	var crates:=[]
	for i in belt.sections:
		var crate:Node3D=view.box(self,Vector3(.62,.46,.62),first,Color("9b7a4c"))
		crate.visible=false
		crates.append(crate)
	lines.append({"from":belt.from,"start":first+Vector3.UP*(BELT_HEIGHT+.27),"along":along,"length":belt.sections*4.,"crates":crates,"rusted":false})
	worn.append(parts)

func update(delta:float=0.) -> void:
	travelled+=delta*BELT_SPEED
	var modules:=Restoration.modules(view.state,key)
	if not lots.is_empty() and not modules.is_empty():
		var occupied:=preload("res://scripts/gas_turbine_bays.gd").blocks(view.state,modules[0])
		for bay in lots: lots[bay].visible=not occupied.has(bay)
	var left:=0
	for b in modules: if Restoration.broken(b): left+=1
	for i in lines.size():
		var line:Dictionary=lines[i]
		var b=modules[line.from]
		var rusted:=Restoration.broken(b)
		if line.rusted!=rusted:
			line.rusted=rusted
			stain(worn[i],rusted)
		var running:bool=not rusted and b.status.begins_with("Producing")
		for j in line.crates.size():
			var crate:Node3D=line.crates[j]
			crate.visible=running
			if running: crate.position=line.start+line.along*fposmod(travelled+j*4.,line.length)
	var state:Dictionary=view.state.frontier.yards[key]
	var text:String=Restoration.SITES[key].title.to_upper()
	if left>0 and modules.size()==1: text+=" · DAMAGED"
	elif left>0: text+=" · %d OF %d REPAIRED"%[modules.size()-left,modules.size()]
	elif not state.found: text+=" · SEARCH THE SHED"
	if marker.text!=text: marker.text=text
