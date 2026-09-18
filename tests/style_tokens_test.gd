extends SceneTree
## data/catalog/style_tokens.json through scripts/style_tokens.gd: sections load, material names resolve
## for every factory, and every catalog port sits on a height tier of its class.
const Tokens=preload("res://scripts/style_tokens.gd")
const Finish=preload("res://scripts/building_finish.gd")
const View=preload("res://scripts/industrial_view.gd")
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
	# Seed parity: the tokens hold the values the game code still carries.
	for industry in Finish.PAINT:
		expect(Tokens.paint(industry).is_equal_approx(Finish.PAINT[industry]),"paint for %s matches building_finish"%industry)
	for transport in View.COLORS:
		expect(Tokens.port_color(transport).is_equal_approx(View.COLORS[transport]),"port colour for %s matches industrial_view"%transport)
	expect(Tokens.port_color("mechanical").is_equal_approx(Color("c5a367")),"mechanical pad colour")
	expect(Tokens.port_color("electricity").is_equal_approx(Color("f1d966")),"electricity pad colour")
	expect(is_equal_approx(float(Tokens.section("metal_polish").roughness_max),Finish.METAL_ROUGHNESS),"metal polish roughness")
	expect(is_equal_approx(float(Tokens.section("metal_polish").metallic_specular),Finish.METAL_SPECULAR),"metal polish specular")
	for pair in [["Power_Iron","Shared_Iron"],["Retort_Fittings","Shared_Iron"],["Workshop_Paint","Shared_BlueShell"],["Power_Blue.001","Shared_BlueShell"],["Shared_Glass","Shared_Glass"],["Power_Unlisted",""]]:
		expect(Tokens.token_for(pair[0])==pair[1],"%s resolves to '%s'"%pair)
	expect(Tokens.paintable("Power_Blue") and not Tokens.paintable("Power_Iron"),"only the shell is paintable")
	expect(Tokens.is_metal("Power_Stainless") and not Tokens.is_metal("Power_Brick"),"metal flag")
	expect(Tokens.accent_id("Accent_Brass")=="brass" and Tokens.accent_id("Emissive_LedTeal")=="led_teal" and Tokens.accent_id("Shared_Iron")=="","accent ids")
	expect(Tokens.allowed_at("Accent_Brass",2) and not Tokens.allowed_at("Accent_Brass",4) and not Tokens.allowed_at("Shared_Stainless",2),"technology-level ranges")
	for level in range(1,6): expect(Tokens.tech_level(level).has("accent_share"),"TL%d row"%level)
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
