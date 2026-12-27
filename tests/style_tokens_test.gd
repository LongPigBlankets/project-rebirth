extends SceneTree
## data/catalog/style_tokens.json through scripts/style_tokens.gd: sections load, material names resolve
## for every factory, and every catalog port sits on a height tier of its class.
const Tokens=preload("res://scripts/style_tokens.gd")
const Finish=preload("res://scripts/building_finish.gd")
const Catalog=preload("res://scripts/data/catalog.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	expect(not Tokens.document().is_empty(),"style_tokens.json loads")
	for industry in ["metallurgy","manufacturing","chemistry","power","agriculture","civic"]:
		expect(Tokens.has_industry(industry),"industry "+industry)
	expect(Tokens.paint("no_such_industry")==Tokens.paint(Tokens.default_industry()),"unknown industry falls back to the default paint")
	# The game reads its paint, industries, metal polish and port colours from the tokens.
	for pair in [["water_wheel","power"],["alloy_retort","chemistry"],["advanced_workshop","manufacturing"],["burner_g3","metallurgy"],["kiln","metallurgy"],["no_such_kind","metallurgy"]]:
		expect(Finish.industry(pair[0])==pair[1],"%s is painted as %s"%pair)
	var shell:=StandardMaterial3D.new(); shell.resource_name="Power_Blue"
	Finish.paint_accent(shell,"power")
	expect(shell.albedo_color.is_equal_approx(Tokens.paint("power")),"the shell takes the power paint from the tokens")
	var shown:=shell.albedo_color.srgb_to_linear()*float(Tokens.material("Shared_BlueShell").shell_mean_linear)
	expect(Color(shown.r,shown.g,shown.b).linear_to_srgb().is_equal_approx(Tokens.paint_color("power")),"tint times the neutral shell's mean is the paint colour as written")
	expect(Tokens.paint_color("chemistry").h>100.0/360.0 and Tokens.paint_color("chemistry").h<165.0/360.0,"chemistry is green")
	for kind in ["process_column_g1","process_column_g4","contactor_g3","fractionating_tray_g2","condenser_g3","flow_heater_g1"]:
		var hue:=Tokens.kind_color(kind,"chemistry").h*360.
		expect(hue>255. and hue<300.,kind+" is petrochemical purple")
	var legacy:=StandardMaterial3D.new(); legacy.resource_name="Chamber_BlueShell_Legacy"
	Finish.paint_accent(legacy,"chemistry")
	expect(legacy.albedo_color.is_equal_approx(Tokens.paint("chemistry")),"older Blue-named shells still take the paint")
	var iron:=StandardMaterial3D.new(); iron.resource_name="Power_Iron"; iron.roughness=1.0; iron.metallic=0.55
	Finish.paint_accent(iron,"power"); Finish.polish_metal(iron)
	expect(iron.albedo_color==Color.WHITE and is_equal_approx(iron.roughness,0.32) and is_equal_approx(iron.metallic_specular,0.9),"iron is polished, never painted")
	var brick:=StandardMaterial3D.new(); brick.resource_name="Power_Brick"; brick.roughness=1.0
	Finish.polish_metal(brick)
	expect(is_equal_approx(brick.roughness,1.0),"brick is not polished")
	var old_metal:=StandardMaterial3D.new(); old_metal.resource_name="Condenser_Satin_Steel"; old_metal.roughness=1.0; old_metal.metallic=1.0
	Finish.polish_metal(old_metal)
	expect(is_equal_approx(old_metal.roughness,0.32),"per-asset metals outside the tokens still polish by their metallic value")
	for pair in [["heat","ed9753"],["mechanical","c5a367"],["electricity","f1d966"],["steam","dce9ec"],["palletized","b3c4cb"]]:
		expect(Tokens.port_color(pair[0]).is_equal_approx(Color(pair[1])),"%s pad colour %s"%pair)
	expect(Tokens.port_color("no_such_class")==Color.WHITE,"unknown port class falls back to white")
	for pair in [["Power_Iron","Shared_Iron"],["Retort_Fittings","Shared_Iron"],["Workshop_Paint","Shared_BlueShell"],["Power_Blue.001","Shared_BlueShell"],["Shared_Glass","Shared_Glass"],["Power_Unlisted",""]]:
		expect(Tokens.token_for(pair[0])==pair[1],"%s resolves to '%s'"%pair)
	expect(Tokens.paintable("Power_Blue") and not Tokens.paintable("Power_Iron"),"only the shell is paintable")
	expect(Tokens.is_metal("Power_Stainless") and not Tokens.is_metal("Power_Brick"),"metal flag")
	expect(Tokens.accent_id("Accent_Brass")=="brass" and Tokens.accent_id("Emissive_LedTeal")=="led_teal" and Tokens.accent_id("Shared_Iron")=="","accent ids")
	expect(Tokens.allowed_at("Accent_Brass",2) and not Tokens.allowed_at("Accent_Brass",4) and not Tokens.allowed_at("Shared_Stainless",2),"technology-level ranges")
	for level in range(1,7): expect(Tokens.tech_level(level).has("accent_share"),"TL%d row"%level)
	var ports:=0
	for building in Catalog.rows("buildings"):
		for port in building.get("ports",[]):
			ports+=1
			var transport:=str(port.transport_class)
			expect(Tokens.has_port(transport),"%s port %s has a token class"%[building.id,port.id])
			var on_tier:=false
			for height in Tokens.port_heights(transport): on_tier=on_tier or is_equal_approx(float(height),float(port.height))
			expect(on_tier,"%s port %s height %.2f is a %s tier"%[building.id,port.id,float(port.height),transport])
	expect(ports>80,"catalog ports were checked")
	print("STYLE_TOKENS_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
