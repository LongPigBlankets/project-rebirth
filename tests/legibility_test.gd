extends SceneTree
## Legibility of previewed candidates, measured on the real game captures (tools/asset-preview):
## body luminance inside the token band and away from the ground around it, industry-hue pixels and
## accent share at the strategy camera, and colour difference between the modules of one lineup.
## Masks come from tests/asset_preview_capture.gd (<id>-<view>-mask.png). Thresholds are
## style_tokens.json "legibility". They are proposed targets, so a family opts in with
## "legibility_enforcement": "strict" in its spec file; for the others every miss is a warning;
## the industry paint table (normal and deuteranopia) is always printed and only warns, because the
## paint trials are an owner decision (docs/asset-roadmap/03-visual-language.md section 3.4).
## Arguments after "--": --spec candidates.json --captures DIR
const Tokens=preload("res://scripts/style_tokens.gd")
const DEUTERANOPIA:=[Vector3(0.367322,0.860646,-0.227968),Vector3(0.280085,0.672501,0.047413),Vector3(-0.011820,0.042940,0.968881)]
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func rule(ok:bool,strict:bool,label:String) -> void:
	if strict: expect(ok,label)
	elif not ok: push_warning("LEGIBILITY "+label)
func arg(name:String) -> String:
	var args:=OS.get_cmdline_user_args()
	var index:=args.find("--"+name)
	return args[index+1] if index>=0 and index+1<args.size() else ""
static func lab(c:Color) -> Vector3:
	var l:=c.srgb_to_linear()
	var x:=(0.4124*l.r+0.3576*l.g+0.1805*l.b)/0.95047; var y:=0.2126*l.r+0.7152*l.g+0.0722*l.b; var z:=(0.0193*l.r+0.1192*l.g+0.9505*l.b)/1.08883
	var f:=func(t:float) -> float: return pow(t,1.0/3.0) if t>0.008856 else 7.787*t+16.0/116.0
	return Vector3(116.0*f.call(y)-16.0,500.0*(f.call(x)-f.call(y)),200.0*(f.call(y)-f.call(z)))
static func delta_e(a:Color,b:Color) -> float:
	return lab(a).distance_to(lab(b))
static func deuteranopia(c:Color) -> Color:
	var l:=c.srgb_to_linear(); var v:=Vector3(l.r,l.g,l.b)
	return Color(clampf(DEUTERANOPIA[0].dot(v),0,1),clampf(DEUTERANOPIA[1].dot(v),0,1),clampf(DEUTERANOPIA[2].dot(v),0,1)).linear_to_srgb()
static func luminance(c:Color) -> float:
	return 0.2126*c.r+0.7152*c.g+0.0722*c.b
static func in_window(hue_deg:float,window:Array) -> bool:
	var low:=float(window[0]); var high:=float(window[1])
	return hue_deg>=low and hue_deg<=high if low<=high else hue_deg>=low or hue_deg<=high
## Mean colour, luminance, hue share and surrounding ground luminance of the masked building.
func measure(image_path:String,mask_path:String,window:Array) -> Dictionary:
	var image:=Image.load_from_file(image_path); var mask:=Image.load_from_file(mask_path)
	if image==null or mask==null: return {}
	var rules:=Tokens.section("legibility")
	var sum:=Vector3.ZERO; var count:=0; var hue:=0
	var lo:=Vector2i(1<<20,1<<20); var hi:=Vector2i(-1,-1)
	for y in range(mask.get_height()):
		for x in range(mask.get_width()):
			if mask.get_pixel(x,y).r<.5: continue
			var c:=image.get_pixel(x,y)
			sum+=Vector3(c.r,c.g,c.b); count+=1
			lo=lo.min(Vector2i(x,y)); hi=hi.max(Vector2i(x,y))
			if c.s>=float(rules.hue_min_saturation) and c.v>=float(rules.hue_min_value) and in_window(c.h*360.0,window): hue+=1
	if count==0: return {"pixels":0}
	var grow:=Vector2i((hi-lo)*.25)
	var ground:=0.0; var ground_count:=0
	for y in range(maxi(0,lo.y-grow.y),mini(image.get_height(),hi.y+grow.y+1)):
		for x in range(maxi(0,lo.x-grow.x),mini(image.get_width(),hi.x+grow.x+1)):
			if mask.get_pixel(x,y).r>=.5: continue
			ground+=luminance(image.get_pixel(x,y)); ground_count+=1
	var mean:=sum/float(count)
	return {"pixels":count,"mean":Color(mean.x,mean.y,mean.z),"luminance":luminance(Color(mean.x,mean.y,mean.z)),"hue_share":float(hue)/count,"ground":ground/maxf(1,ground_count)}
func industry_table() -> void:
	# The painted shell as the game shows it: mean of the shell colour map times the industry multiplier.
	var shell_path:="res://"+str(Tokens.material("Shared_BlueShell").get("texture_set",""))+"_color.png"
	var texture:=load(shell_path) as Texture2D
	if texture==null: push_warning("LEGIBILITY shell colour map not found: "+shell_path); return
	var image:=texture.get_image(); image.decompress(); image.resize(32,32,Image.INTERPOLATE_BILINEAR)
	var mean:=Vector3.ZERO
	for y in range(32):
		for x in range(32):
			var l:=image.get_pixel(x,y).srgb_to_linear(); mean+=Vector3(l.r,l.g,l.b)
	mean/=1024.0
	var swatches:={}
	for industry in Tokens.section("industries"):
		if Tokens.section("industries")[industry].has("status"): continue
		var paint:=Tokens.paint(industry).srgb_to_linear()   # albedo tints are sRGB-encoded; the shader decodes them
		swatches[industry]=Color(clampf(mean.x*paint.r,0,1),clampf(mean.y*paint.g,0,1),clampf(mean.z*paint.b,0,1)).linear_to_srgb()
	var rules:=Tokens.section("legibility"); var names:=swatches.keys()
	for i in range(names.size()):
		print("LEGIBILITY swatch %s #%s luminance %.2f (target %s)"%[names[i],swatches[names[i]].to_html(false),luminance(swatches[names[i]]),Tokens.section("industries")[names[i]].luminance_band])
		for j in range(i+1,names.size()):
			var normal:=delta_e(swatches[names[i]],swatches[names[j]]); var cvd:=delta_e(deuteranopia(swatches[names[i]]),deuteranopia(swatches[names[j]]))
			var gap:=absf(luminance(swatches[names[i]])-luminance(swatches[names[j]]))
			print("LEGIBILITY paint %s / %s: dE %.1f, deuteranopia dE %.1f, luminance gap %.2f"%[names[i],names[j],normal,cvd,gap])
			if normal<float(rules.industry_pairwise_delta_e_min) or cvd<float(rules.industry_pairwise_delta_e_min) or gap<float(rules.industry_pairwise_luminance_min):
				push_warning("LEGIBILITY industry paints %s and %s are closer than the token thresholds"%[names[i],names[j]])
func _init() -> void:
	var parsed=JSON.parse_string(FileAccess.get_file_as_string(arg("spec")))
	var captures:=arg("captures")
	expect(parsed is Array and not parsed.is_empty() and not captures.is_empty(),"Legibility test needs --spec and --captures")
	if not (parsed is Array): quit(1); return
	var rules:=Tokens.section("legibility")
	var band:Array=rules.body_luminance_band_srgb
	var means:={}
	for c in parsed:
		var id:=str(c.id); var strict:=str(c.get("legibility_enforcement","report"))=="strict"
		var level:=int(c.get("tech_level",0)); var industry:=str(c.get("industry",Tokens.default_industry()))
		var window:Array=Tokens.section("industries").get(industry,{}).get("hue_window_deg",[0,360])
		var loaded:Variant=JSON.parse_string(FileAccess.get_file_as_string(str(c.get("metrics","")))) if FileAccess.file_exists(str(c.get("metrics",""))) else null
		var summary:Dictionary=loaded.get("coverage",{}).get("summary",{}) if loaded is Dictionary else {}
		for view in ["sw","strategy"]:
			var m:=measure("%s/%s-%s.png"%[captures,id,view],"%s/%s-%s-mask.png"%[captures,id,view],window)
			expect(int(m.get("pixels",0))>400,"%s %s capture and mask isolate the building (%d px)"%[id,view,int(m.get("pixels",0))])
			if int(m.get("pixels",0))<=400: continue
			print("LEGIBILITY %s %s: %d px, mean #%s, luminance %.2f, ground %.2f, %s hue %.1f %%"%[id,view,m.pixels,m.mean.to_html(false),m.luminance,m.ground,industry,m.hue_share*100])
			if view!="strategy": continue
			means[id]=m.mean
			rule(m.luminance>=float(band[0]) and m.luminance<=float(band[1]),strict,"%s body luminance %.2f inside %.2f-%.2f at the strategy camera"%[id,m.luminance,float(band[0]),float(band[1])])
			rule(absf(m.luminance-m.ground)>=float(rules.ground_contrast_min),strict,"%s stands %.2f away from the ground luminance (minimum %.2f)"%[id,absf(m.luminance-m.ground),float(rules.ground_contrast_min)])
			# Paint has to survive tint, light and distance wherever the model is measurably painted.
			if float(summary.get("strategy_paint",0))>=float(rules.industry_hue_pixels_strategy_min):
				rule(m.hue_share>=float(rules.industry_hue_pixels_strategy_min),strict,"%s shows %.1f %% %s-hue pixels at the strategy camera (minimum %.0f %%)"%[id,m.hue_share*100,industry,float(rules.industry_hue_pixels_strategy_min)*100])
			var accent_min:=float(rules.accent_pixels_strategy_min.get(str(level),0))
			if accent_min>0 and not summary.is_empty():
				rule(float(summary.strategy_accent)>=accent_min,strict,"%s accents cover %.1f %% at the strategy camera (minimum %.0f %% at TL%d)"%[id,float(summary.strategy_accent)*100,accent_min*100,level])
	var ids:=means.keys()
	for i in range(ids.size()):
		for j in range(i+1,ids.size()):
			var difference:=delta_e(means[ids[i]],means[ids[j]])
			print("LEGIBILITY lineup %s / %s: dE %.1f"%[ids[i],ids[j],difference])
			if difference<float(rules.lineup_pairwise_delta_e_min): push_warning("LEGIBILITY %s and %s differ by dE %.1f in mean colour (target %.0f)"%[ids[i],ids[j],difference,float(rules.lineup_pairwise_delta_e_min)])
	industry_table()
	print("LEGIBILITY_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
