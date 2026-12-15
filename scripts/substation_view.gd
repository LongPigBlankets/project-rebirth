extends Node3D
## Gameplay preview using the existing mill switchgear, cable reels and stock.
const Station=preload("res://scripts/substation.gd")
var marker:Label3D
var equipment:Array[Node3D]=[]
var deliveries:Dictionary={}
var work_light:OmniLight3D

func prop(source:Node3D,part:String,at:Vector3,scale_factor:=1.0) -> Node3D:
	var display:=Node3D.new()
	add_child(display)
	display.position=at
	var model:=source.get_node(part).duplicate() as Node3D
	display.add_child(model)
	var bounds:AABB=model.get_node(part+"_near").get_aabb()
	var base:=bounds.get_center()
	base.y=bounds.position.y
	model.position=-base
	display.scale=Vector3.ONE*scale_factor
	return display

func build(layer,scene:PackedScene) -> void:
	var view=layer.view
	position=Station.centre(view.state.frontier.station)
	position.y=view.state.walking_surface_height(position)
	view._collider(self,Vector3(20,4,10),Vector3(0,2,0),"substation",0)
	marker=layer.label(self,"",Vector3(0,6.1,-3.4))
	marker.visibility_range_end=155
	marker.no_depth_test=true
	marker.font_size=41
	# Reuse the existing control room and switchgear until the bespoke art is approved.
	# Keep the source scenes outside the live tree. Cloud shadow callbacks only
	# belong on the individual props retained below.
	var source:=Node3D.new()
	var mill:Node3D=layer._mount(source,scene)
	var refinery:Node3D=layer._mount(source,layer.RUIN_SCENES[view.state.Frontier.Refinery.ID])
	var floor_model:Node3D=layer._mount(source,layer.RUIN_SCENES[25])
	var paving:=Node3D.new()
	add_child(paving)
	paving.scale=Vector3(1.245,1,.71)
	for detail in ["near","medium","far"]:
		paving.add_child(floor_model.get_node("Shell_"+detail).duplicate())
	paving.position.y=-.04
	prop(refinery,"Control",Vector3(-4.95,.2,-.36),.402)
	for i in 2:
		var x:float=2.05+5.17*i
		view.box(self,Vector3(4.4,.4,3.1),Vector3(x,.4,-1.9),Color("969389"))
		equipment.append(prop(mill,"Switch1",Vector3(x,.6,-1.9),1.77))
		for j in 2:
			prop(mill,"Switch2",Vector3(x-1.14+2.28*j,.2,.74),.94)
	for i in 3:
		var reel:=prop(mill,"Reel1",Vector3(1.32+i*2.28,.2,3.43))
		deliveries[reel]=["wire",50*i]
	deliveries[prop(mill,"Crates2",Vector3(-6.58,.2,4.18),.64)]=["electrical_components",0]
	deliveries[prop(mill,"Spares1",Vector3(7.47,.2,2.93))]=["steel_parts",0]
	source.free()
	work_light=OmniLight3D.new()
	work_light.light_color=Color("ffd898")
	work_light.omni_range=10
	work_light.position=Vector3(0,4,0)
	add_child(work_light)
	update_status(view.state.frontier.station)

func update_status(st:Dictionary) -> void:
	var complete:bool=st.seconds>=Station.DURATION
	var status:="CLAIMED" if st.claimed else ("READY TO CLAIM" if complete else ("REPAIRS %d%%"%int(100*st.seconds/Station.DURATION) if Station.ready(st) else "PARTS REQUIRED"))
	marker.text="SOUTHWEST SUBSTATION · "+status
	marker.modulate=Color("a4efbd") if complete else Color("ffe3a6")
	work_light.visible=complete
	for i in equipment.size():
		equipment[i].rotation.z=0 if st.seconds>=(i+1)*Station.DURATION/2. else (.1 if i==0 else -.15)
	for item in deliveries:
		var spec:Array=deliveries[item]
		item.visible=not complete and st.delivered.get(spec[0],0)>spec[1]
