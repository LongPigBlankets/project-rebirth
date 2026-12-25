extends RefCounted
## The retort owns the gas until an adjacent receiver finishes a batch.
## Each machine has its own crew and clock. Only the outlet can be tapped.
const CAPACITY:=8.0
const RETORTS:=["retort","brick_retort","alloy_retort"]
const CONDENSERS:=["condenser","condenser_g2","condenser_g3"]
const BURNERS:=["burner_g1","burner_g2","burner_g3","burner_g4"]

static func inlet(kind:String) -> String:
	if kind in CONDENSERS: return "gas_in"
	if kind in BURNERS: return "fuel_in"
	return ""

static func peer(world,b,port:String):
	# Snapshots have no mutable connection cache. Also handle placement previews.
	if world is WorldSnapshot:
		var link:Dictionary=world.Industry.port_matches(world,b).get(port,{})
		if link.is_empty(): return null
		return world.get_building(link.building)
	if world.industry.dirty: world.industry.rebuild(world)
	return world.get_building(int(world.industry.links.get(b.id,{}).get(port,-1)))

static func source(world,b):
	var port:=inlet(b.kind)
	if port.is_empty(): return null
	var other=peer(world,b,port)
	if other==null or other.kind not in RETORTS: return null
	if not world.usable_building(other) or other.mode!="production": return null
	return other

static func amount(b) -> float:
	return float(b.inventory_buffers.get("retort_gas",0)) if b!=null else 0.0

static func issue(world,b,recipe:Dictionary) -> String:
	match recipe.production.get("retort",""):
		"produce":
			if amount(b)+recipe.produces[0].qty>CAPACITY:
				return "Retort gas full · connect and run a burner or condenser"
		"burn","condense":
			var retort=source(world,b)
			if retort==null: return "Connect %s to an active retort’s Gas Out"%inlet(b.kind).capitalize()
			if amount(retort)<recipe.consumes[0].qty:
				if retort.current_recipe!="order_retort_gas": return "Select Heat coal at the connected retort"
				return "Waiting for Retort Gas"
	return ""

static func summary(world,b) -> String:
	if b.kind in RETORTS:
		var target=peer(world,b,"gas_out")
		var route:="Connect Gas Out to Fuel In or Gas In"
		if target!=null and not inlet(target.kind).is_empty():
			var tag:Dictionary=Definitions.RECIPES.get(target.current_recipe,{}).get("production",{})
			route=target.display_name
			if not world.usable_building(target): route+=" · unavailable"
			elif target.stats.has("process_owner"): route+=" · busy on another line"
			elif tag.get("retort","") not in ["burn","condense"]:
				route+=" · select "+("Burn Retort Gas" if target.kind in BURNERS else "Condense Retort Gas")
			else: route+=" · "+target.status
		return "Retort Gas   %.0f / %.0f kg\n%s"%[amount(b),CAPACITY,route]
	var retort=source(world,b)
	if retort==null: return "Connect %s to an active retort’s Gas Out"%inlet(b.kind).capitalize()
	return "%s   %.0f / %.0f kg Retort Gas\n%s"%[retort.display_name,amount(retort),CAPACITY,retort.status]

# Use authored sockets, so all orientations land on exactly the same tile
# as a manual connection. Ordinary placement checks still decide validity.
static func receiver_site(retort,kind:String) -> BuildingData:
	var modules:=preload("res://scripts/industrial_modules.gd")
	var target:=BuildingData.new()
	target.kind=kind
	for outlet in modules.ports(retort):
		if outlet.id!="gas_out": continue
		for turn in 4:
			target.quarter_turns=turn
			for port in modules.ports(target):
				if port.id==inlet(kind) and port.direction==-outlet.direction:
					target.tile=outlet.cell+outlet.direction-port.cell
					return target
	return null
