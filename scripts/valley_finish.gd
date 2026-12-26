extends RefCounted
## Reuse the neighbourhood ruins' map sets on the shared plant geometry.
## Dimensions in metres. The original steelwork stays intact for repairs.
const MAPS:={
	"walkup_concrete":[4.3,.0,.84],
	"bungalow_brick":[1.56,.0,.66],
	"refinery_jacket":[4.8,.18,.68],
	"refinery_alloy":[3.6,.73,.54],
	"refinery_paint":[2.2,.32,.73],
	"works_sheet":[3.6,.41,.72],
}
static var finishes:={}

static func for_mesh(key:String,plant:bool) -> ShaderMaterial:
	var kind:="refinery_paint"
	var pad:=key in ["Expansionjointslab","Pavingandfalls"]
	var roll:=Vector3.ZERO # Local X, Z, radius. Only roll the vessel wall.
	if pad or key in ["Collapsedhall","Buckledbase","Fallenshaft","Shearedconcretechimney","Spallingandcracks","Exhaustchimney342"]:
		kind="walkup_concrete"
	elif key=="Masonrycourses": kind="bungalow_brick"
	elif key=="Buckledcladding": kind="works_sheet"
	elif key.begins_with("Waterstorage") or key=="Rupturedtank":
		kind="refinery_jacket"
		roll=Vector3(-9.2 if key.ends_with("92") else 3.1,-19.2,4.934)
	elif key.begins_with("Distillationcolumn") or key.begins_with("Hallflue") or key.begins_with("Tank4"):
		kind="refinery_jacket"
	elif key.begins_with("Exhausttransition") or key in ["Droppedexhaustpipe","Watermain","Watercirculation","Burstscrubberloop","Fluesupply","Productheaders","Gridtakeoff"]:
		kind="refinery_alloy"
	var depth:=120 if plant else 60
	var id:=[kind,roll,depth if pad else 0]
	if not finishes.has(id):
		var m:=ShaderMaterial.new()
		m.shader=preload("res://shaders/valley_finish.gdshader")
		var stem:="res://assets/buildings/ruins/"+kind
		for channel in ["color","normal","roughness"]:
			m.set_shader_parameter("map_"+channel,load(stem+"_"+channel+".png"))
		var spec:Array=MAPS[kind]
		m.set_shader_parameter("metres",spec[0])
		m.set_shader_parameter("metal",spec[1])
		m.set_shader_parameter("relief",spec[2])
		m.set_shader_parameter("roll",roll)
		m.set_shader_parameter("cladding",kind=="works_sheet")
		if pad:
			m.set_shader_parameter("pad_depth",float(depth))
			m.set_shader_parameter("contact",preload("res://assets/buildings/power/valley_power_contact.png") if plant else preload("res://assets/buildings/power/valley_scrubber_contact.png"))
		finishes[id]=m
	return finishes[id]
