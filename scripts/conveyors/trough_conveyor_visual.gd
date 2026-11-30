extends RefCounted
## Trough belts share the flat kit's loop shader, but accept only regular dry bulk.
const Belt=preload("res://scripts/conveyors/flat_conveyor_visual.gd")
static func contract()->Dictionary:
 return JSON.parse_string(FileAccess.get_file_as_string("res://data/catalog/trough_conveyor_visuals.json"))
static func allows_load(size_class:String,form:String)->bool:
 return size_class=="regular" and form in ["lumpy","granular","powder"]
static func load_candidate(path:String,lod:String="near")->Node3D:
 return Belt.load_candidate(path,lod)
static func set_travel(root:Node3D,travel_m:float)->bool:
 return Belt.set_travel(root,travel_m)
