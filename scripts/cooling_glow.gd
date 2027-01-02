extends RefCounted
## What is hot in a module, metal, fire or melt, glows while somebody works there and goes dark when the work stops, or in a ruin.
## Only the colour of the light fades: its strength belongs to the view, which raises it at night.
const COOLS:=8.       # seconds until the glow is gone
## The names of what glows, and the colour each has when it is cold. On a picture of hot metal the colour is a tint that makes it dark mill scale.
const COLD:={"Drawing_Heat":Color(.46,.72,1.5),"Saltworks_Fire":Color.BLACK,"Advanced_Melt":Color(.15,.14,.13)}
var heat:=1.          # 1 while it glows as it is drawn, 0 when it is cold
var shown:=1.
var own:={}           # this module's own copies: name -> [material, colour of its light, colour of its surface]
func _init(model:Node3D) -> void:
	for m in model.find_children("*","MeshInstance3D",true,false):
		for i in m.mesh.get_surface_count():
			var from:=m.get_active_material(i) as BaseMaterial3D
			if from==null or not COLD.has(str(from.resource_name)): continue
			var id:=str(from.resource_name)
			if not own.has(id): own[id]=[from.duplicate(),from.emission,from.albedo_color]
			m.set_surface_override_material(i,own[id][0])
## `fresh`: nobody has worked here yet.
func run(delta:float,working:bool,fresh:bool) -> void:
	heat=0. if fresh and not working else move_toward(heat,1. if working else 0.,delta/COOLS)
	if heat==shown: return
	shown=heat
	for id in own:
		own[id][0].emission=own[id][1]*heat; own[id][0].albedo_color=COLD[id].lerp(own[id][2],heat)
