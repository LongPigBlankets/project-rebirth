extends SceneTree
## A ladder as a set (docs/asset-roadmap/02-grade-ladders.md section 2.5), driven by
## data/catalog/ladders.json, the previewed candidates and their metrics: every rung exists, grades rise,
## tech_level never falls, type names differ, and the strategy-camera silhouettes of adjacent previewed
## rungs differ enough that a rung is not a re-dressed copy. The three authoring cues (hero growth,
## material era, accent count) are reported per step and warn when fewer than two change.
## Contract equality is checked offline by tools/validate_specs.py, which asset-build runs first.
## Arguments after "--": --spec candidates.json [--captures DIR]
const Tokens=preload("res://scripts/style_tokens.gd")
const Catalog=preload("res://scripts/data/catalog.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func arg(name:String) -> String:
	var args:=OS.get_cmdline_user_args()
	var index:=args.find("--"+name)
	return args[index+1] if index>=0 and index+1<args.size() else ""
## The mask cropped to its bounding box and scaled to 64 x 64, so rungs compare by shape, not by size on screen.
func silhouette(path:String) -> Image:
	var mask:=Image.load_from_file(path)
	if mask==null: return null
	var used:=Rect2i()
	var first:=true
	for y in range(mask.get_height()):
		for x in range(mask.get_width()):
			if mask.get_pixel(x,y).r<.5: continue
			used=Rect2i(x,y,1,1) if first else used.expand(Vector2i(x,y)); first=false
	if first or used.size.x<8 or used.size.y<8: return null
	var cropped:=mask.get_region(used.grow(1).intersection(Rect2i(Vector2i.ZERO,mask.get_size())))
	cropped.resize(64,64,Image.INTERPOLATE_BILINEAR)
	return cropped
func xor_share(a:Image,b:Image) -> float:
	var different:=0; var either:=0
	for y in range(64):
		for x in range(64):
			var in_a:=a.get_pixel(x,y).r>=.5; var in_b:=b.get_pixel(x,y).r>=.5
			if in_a or in_b: either+=1
			if in_a!=in_b: different+=1
	return float(different)/maxf(1,either)
func _init() -> void:
	var parsed=JSON.parse_string(FileAccess.get_file_as_string(arg("spec")))
	expect(parsed is Array and not parsed.is_empty(),"Ladder test needs --spec candidates.json")
	if not (parsed is Array): quit(1); return
	var captures:=arg("captures")
	var through:=arg("through")
	var endpoint_found:=through.is_empty()
	var staged:={}
	for c in parsed: staged[str(c.id)]=c
	var registry:Variant=Catalog.document("ladders")
	var ladders:Array=registry.get("ladders",[]) if registry is Dictionary else []
	expect(not ladders.is_empty(),"data/catalog/ladders.json loads")
	var rules:=Tokens.section("legibility")
	var tested:=0
	for ladder in ladders:
		var touched:=false
		for rung in ladder.rungs: touched=touched or staged.has(str(rung.building))
		if not touched: continue
		var max_grade:=2147483647
		if not through.is_empty():
			for rung in ladder.rungs:
				if str(rung.building)==through:
					max_grade=int(rung.grade); endpoint_found=true
			expect(max_grade!=2147483647,"Scoped endpoint belongs to every previewed ladder")
			if max_grade==2147483647: continue
			print("LADDER_SCOPE: contiguous prefix through "+through+"; later uninstalled rungs deferred")
		tested+=1
		var id:=str(ladder.id); var previous:Dictionary={}; var previous_metrics:Dictionary={}; var previous_shape:Image=null
		var names:={}
		for rung in ladder.rungs:
			var building:=str(rung.building)
			if int(rung.grade)>max_grade:
				expect(not Catalog.index("buildings").has(building) and not staged.has(building),"A later installed/staged rung cannot be deferred: "+building)
				continue
			if not through.is_empty(): expect(staged.has(building),"Scoped ladder needs every predecessor staged: "+building)
			expect(staged.has(building) or Catalog.index("buildings").has(building),"%s G%d %s is a catalog building or a previewed candidate"%[id,int(rung.grade),building])
			expect(not names.has(str(rung.type_name)),"%s type name '%s' is used once"%[id,rung.type_name]); names[str(rung.type_name)]=true
			if rung.has("alternative_to"): continue
			if not previous.is_empty():
				expect(int(rung.grade)>int(previous.grade),"%s grade rises at %s"%[id,building])
				expect(int(rung.tech_level)>=int(previous.tech_level),"%s tech_level does not fall at %s"%[id,building])
			var metrics:Dictionary={}
			if staged.has(building):
				var c:Dictionary=staged[building]
				expect(str(c.get("ladder",""))==id and int(c.get("grade",0))==int(rung.grade) and int(c.get("tech_level",0))==int(rung.tech_level),"%s spec agrees with the registry on ladder, grade and tech_level"%building)
				var label:="%s G%d · %s"%[ladder.name,int(rung.grade),rung.type_name]
				if str(c.get("name",""))!=label: push_warning("LADDER %s is named '%s'; the ladder pattern is '%s'"%[building,c.get("name",""),label])
				var loaded:Variant=JSON.parse_string(FileAccess.get_file_as_string(str(c.get("metrics","")))) if FileAccess.file_exists(str(c.get("metrics",""))) else null
				if loaded is Dictionary: metrics=loaded
			else:
				var installed:Dictionary=Catalog.index("buildings").get(building,{})
				var path:=str(installed.get("metrics",""))
				if not path.is_empty() and FileAccess.file_exists(path):
					var loaded:Variant=JSON.parse_string(FileAccess.get_file_as_string(path))
					if loaded is Dictionary: metrics=loaded
			if not previous.is_empty() and staged.get(building,{}).get("acceptance",{}).get("legibility","report")=="strict":
				expect(not metrics.is_empty() and not previous_metrics.is_empty(),"Strict ladder comparison needs metrics for both rungs: "+building)
			var shape:=silhouette("%s/%s-strategy-mask.png"%[captures,building]) if not captures.is_empty() else null
			if not previous.is_empty() and not metrics.is_empty() and not previous_metrics.is_empty():
				# Two of three cues should change on every step up (section 2.3).
				var design:Dictionary=metrics.get("design",{}); var prior:Dictionary=previous_metrics.get("design",{})
				var measurable:=design.has("hero") and prior.has("hero") and design.get("accent_count")!=null and prior.get("accent_count")!=null
				var strict:bool=staged.get(building,{}).get("acceptance",{}).get("legibility","strict")=="strict"
				if not measurable:
					if strict: expect(false,"Ladder needs measured hero bounds and named accent assemblies: "+building)
					else: push_warning("LADDER unmeasured design cues: "+building+"; overall height is not hero size")
				else:
					var top:=float(design.hero.measure_m); var before:=float(prior.hero.measure_m)
					var hero:=top>=before*(1.0+float(rules.hero_growth_min))
					var era:=int(rung.tech_level)>int(previous.tech_level)
					var accents:=int(design.accent_count)>int(prior.accent_count)
					print("LADDER %s -> %s: measured hero %.2f -> %.2f m, accent assemblies %d -> %d"%[previous.building,building,before,top,int(prior.accent_count),int(design.accent_count)])
					if strict: expect(int(hero)+int(era)+int(accents)>=2,"Ladder needs two measured design cues: "+building)
					elif int(hero)+int(era)+int(accents)<2: push_warning("LADDER fewer than two measured cues: "+building)
			if staged.get(building,{}).get("acceptance",{}).get("legibility","report")=="strict":
				expect(shape!=null,"Missing strategy mask: "+building)
				if not previous.is_empty(): expect(previous_shape!=null,"Missing previous rung strategy mask: "+str(previous.building))
			if shape!=null and previous_shape!=null:
				var share:=xor_share(previous_shape,shape)
				print("LADDER %s %s -> %s: silhouettes differ by %.0f %%"%[id,previous.building,building,share*100])
				expect(share>=float(rules.silhouette_xor_min_adjacent_rungs),"%s silhouette differs from %s by %.0f %% (minimum %.0f %%)"%[building,previous.building,share*100,float(rules.silhouette_xor_min_adjacent_rungs)*100])
			previous=rung; previous_metrics=metrics; previous_shape=shape
	expect(endpoint_found,"Unknown scoped ladder endpoint: "+through)
	expect(tested>0,"at least one previewed candidate belongs to a ladder")
	print("LADDER_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
