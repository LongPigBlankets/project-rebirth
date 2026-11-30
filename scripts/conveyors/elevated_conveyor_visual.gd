extends RefCounted
## Candidate elevated decks retain the same explicit belt phase control.
const Belt=preload("res://scripts/conveyors/flat_conveyor_visual.gd")
static func contract()->Dictionary:
 return JSON.parse_string(FileAccess.get_file_as_string("res://data/catalog/elevated_conveyor_visuals.json"))
static func valid(family:String,variant:String,grade:int,height:int)->bool:
 return grade in [1,2,3,4] and height in [2,4,6] and (family+"_"+variant) in contract().variants
static func load_candidate(folder:String,family:String,variant:String,grade:int,height:int,lod:String="near")->Node3D:
 if not valid(family,variant,grade,height):return null
 return Belt.load_candidate(folder+"/%s_conveyor_g%d_%s_%dm.glb"%[family,grade,variant,height],lod)
static func set_travel(root:Node3D,travel_m:float)->bool:
 return Belt.set_travel(root,travel_m)
