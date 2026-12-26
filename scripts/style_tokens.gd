extends RefCounted
## data/catalog/style_tokens.json for the game: industry paint, the material library, technology-level
## rules and port classes. tools/blender/tokens.py reads the same file for the Blender kit, so a colour
## or rule changes in one place. No game state or renderer dependencies.
const Catalog=preload("res://scripts/data/catalog.gd")
static var names:Dictionary={}

static func document() -> Dictionary:
	var value:Variant=Catalog.document("style_tokens")
	return value if value is Dictionary else {}
static func section(key:String) -> Dictionary:
	var value:Variant=document().get(key,{})
	return value if value is Dictionary else {}

static func default_industry() -> String:
	return str(document().get("default_industry","metallurgy"))
static func has_industry(id:String) -> bool:
	return section("industries").has(id)
## The colour an industry's paint shows under neutral light (tokens: industries.<id>.paint_color).
static func paint_color(industry:String) -> Color:
	var industries:=section("industries")
	var row:Dictionary=industries.get(industry,industries.get(default_industry(),{}))
	return Color.html(str(row.get("paint_color","#808080")))
## Albedo tint for the paintable shell. The shell colour map is neutral grey with a known linear mean, so
## tint = paint colour / mean (in linear light) shows exactly the paint colour; components may exceed 1.
static func paint(industry:String) -> Color:
	return shell_tint(paint_color(industry))
## The same for one building kind: an industry with several accents gives each family its own.
static func kind_paint(kind:String,industry:String) -> Color:
	return shell_tint(kind_color(kind,industry))
static func kind_color(kind:String,industry:String) -> Color:
	var row:Dictionary=section("industries").get(industry,{})
	var grade:=kind.rfind("_g")
	var family:=kind.substr(0,grade) if grade>0 and kind.substr(grade+2).is_valid_int() else kind
	var accent:=str(row.get("family_accents",{}).get(family,""))
	return Color.html(str(row.accents[accent])) if not accent.is_empty() else paint_color(industry)
static func shell_tint(color:Color) -> Color:
	var mean:=float(material("Shared_BlueShell").get("shell_mean_linear",0.5))
	var target:=color.srgb_to_linear()
	return Color(target.r/mean,target.g/mean,target.b/mean).linear_to_srgb()

## Token for a token name or any factory material name ("Power_Iron" -> "Shared_Iron"); "" if unknown.
static func token_for(material_name:String) -> String:
	if names.is_empty():
		for group in ["materials","local_materials"]:
			var rows:=section(group)
			for token in rows:
				if not (rows[token] is Dictionary): continue
				names[token]=token
				for alias in (rows[token].get("factory_names",{}) as Dictionary).values(): names[str(alias)]=token
				# Family materials are named <Factory prefix>_<name> by the kit's paint() and glow().
				if group=="local_materials":
					for prefix in ["Power","Retort","Workshop"]: names[prefix+"_"+str(rows[token].name)]=token
	# Importers append ".001" to duplicate names.
	var base:=material_name
	var dot:=material_name.rfind(".")
	if dot>0 and material_name.substr(dot+1).is_valid_int(): base=material_name.substr(0,dot)
	return str(names.get(base,""))
static func material(token:String) -> Dictionary:
	var row:Variant=section("materials").get(token,section("local_materials").get(token,{}))
	return row if row is Dictionary else {}
static func paintable(material_name:String) -> bool:
	return bool(material(token_for(material_name)).get("paintable",false))
static func is_metal(material_name:String) -> bool:
	return bool(material(token_for(material_name)).get("metal",false))
static func accent_id(token:String) -> String:
	var row:=material(token)
	if row.has("accent"): return str(row.accent)
	var coverage:=str(row.get("coverage",""))
	return coverage.trim_prefix("accent.") if coverage.begins_with("accent.") else ""
static func allowed_at(token:String,tech_level:int) -> bool:
	var levels:Array=material(token).get("tech_levels",[1,5])
	return tech_level>=int(levels[0]) and tech_level<=int(levels[1])
static func tech_level(level:int) -> Dictionary:
	var row:Variant=section("tech_levels").get(str(level),{})
	return row if row is Dictionary else {}

static func has_port(transport:String) -> bool:
	return section("ports").get(transport) is Dictionary
static func port(transport:String) -> Dictionary:
	var row:Variant=section("ports").get(transport,{})
	return row if row is Dictionary else {}
static func port_color(transport:String) -> Color:
	var row:=port(transport)
	return Color(str(row.color)) if row.has("color") else Color.WHITE
static func port_heights(transport:String) -> Array:
	return port(transport).get("heights",[])
