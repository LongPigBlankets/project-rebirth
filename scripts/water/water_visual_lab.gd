extends Node3D
const Lab=preload("res://scripts/water/water_lab.gd")
const Scenarios=preload("res://scripts/water/water_visual_scenarios.gd")
var lab
var dressing:=Node3D.new()
var record:Dictionary
var kind:=0
var status:=Label.new()
var paused:=false
var timer:=0.0
var outlet_on:=true
var choices:OptionButton
var controls_panel:PanelContainer
func _ready() -> void:
	lab=Lab.new(); add_child(lab); lab.paused=true; lab.show_arrows=false
	lab.panel.hide();lab.markers.hide();add_child(dressing)
	lab.camera_target=Vector3(18,0,31);lab.camera_distance=85;lab.camera.size=72;lab.yaw=-.55;lab.update_camera()
	var canvas:=CanvasLayer.new();add_child(canvas)
	var panel:=PanelContainer.new();controls_panel=panel;panel.position=Vector2(20,20);canvas.add_child(panel)
	var column:=VBoxContainer.new();panel.add_child(column)
	var title:=Label.new();title.text="WATER · APPEARANCE & FLOW";title.add_theme_font_size_override("font_size",24);column.add_child(title)
	choices=OptionButton.new()
	for label in Scenarios.NAMES: choices.add_item(label)
	choices.item_selected.connect(reset);column.add_child(choices)
	var controls:=HBoxContainer.new();column.add_child(controls)
	var pause:=Button.new();pause.text="Pause";pause.pressed.connect(func(): paused=not paused;pause.text="Resume" if paused else "Pause");controls.add_child(pause)
	var arrows:=CheckButton.new();arrows.text="Measured currents";arrows.toggled.connect(func(v): lab.show_arrows=v;lab.refresh_now());controls.add_child(arrows)
	var outlet:=Button.new();outlet.text="Stop / resume effluent";outlet.pressed.connect(toggle_outlet);controls.add_child(outlet)
	status.add_theme_font_size_override("font_size",15);column.add_child(status)
	reset(0)
func reset(value:int) -> void:
	kind=value;choices.select(kind);record=Scenarios.create(kind);lab.sim=record.sim
	lab.view.last_revision=-1;outlet_on=true;lab.view.reset_motion()
	lab.view.water_material.set_shader_parameter("pollution_colour",Scenarios.COLOURS[kind-3] if kind>=3 else Color("686c51"))
	Scenarios.decorate(record,dressing);lab.refresh_now();lab.view.barriers.visible=kind==1
func toggle_outlet() -> void:
	if kind<3: return
	outlet_on=not outlet_on
	record.outlet_on=outlet_on;Scenarios.decorate(record,dressing)
	var i:int=lab.sim.index(21,14)
	lab.sim.quality.source_pollution_concentration[i]=[.10,.22,.65][kind-3] if outlet_on else 0.0
func _process(delta:float) -> void:
	if lab==null:return
	if not paused: lab.sim.advance(delta,16)
	timer+=delta
	if timer>.15:
		timer=0;lab.refresh_now()
		status.text="%.1f s · water error %.8f m³ · pollutant error %.8f kg\n%s\nRight drag: orbit · Wheel: zoom"%[lab.sim.elapsed,lab.sim.balance_error(),lab.sim.quality.pollution_balance(),"Imaginary outlet: 150 L/s · %s · conserved tracer, illustrative colour"%("emitting" if outlet_on else "clean flushing") if kind>=3 else ("Rain over a closed basin · depth-dependent clarity · small wind ripples" if kind==2 else "Impounded water · subdued waves away from the spillway" if kind==1 else "Currents route around rock beds / fallen branch jam")]
