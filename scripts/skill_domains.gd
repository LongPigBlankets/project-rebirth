extends RefCounted
## Canonical settler skill IDs, shared by the work scheduler and the inspector.
const PRODUCTIVITY := [1.0,1.10,1.20,1.30,1.60,2.00]
const PRACTICE := {"solo":1.0,"peer":4.0/3.0,"mentor":8.0/3.0,"senior":3.0,"expert":3.5}
const ALL := [
	"medical","cooking","metallurgy","glassmaking","fishing","woodcutting","gathering",
	"hunting","digging","mining","mechanical","survival","exploration","weaponry",
	"electrical_engineering","chemistry","electronics","construction","agriculture",
	"logistics","science","leadership","negotiation"
]
const REFUGEE_SPECIALISTS := [
	"leadership","negotiation","mechanical","electrical_engineering","chemistry",
	"electronics","construction","agriculture","logistics","science","mining","metallurgy"
]

static func definitions() -> Dictionary:
	var result:={}
	for key in ALL: result[key]={"id":key,"name":key.capitalize()}
	return result

# Keep acquired goods under their field skills. The product alone does not
# determine whether someone is manufacturing a device or recovering it.
static func recipe_skill(row:Dictionary) -> String:
	var previous:=str(row.get("knowledge_domain",""))
	var spec:Dictionary=row.get("production",{})
	if spec.get("field",false) or spec.get("repair",false) or spec.has("action"): return previous
	var product:=str(row.get("product_family",""))
	if row.id.begins_with("grow_"): return "agriculture" if previous!="" else ""
	if row.id in ["make_soap","leach_wood_ash","biofuel_ethanol","biofuel_methanol"]: return "chemistry"
	if row.id=="generate_electricity": return "electrical_engineering"
	if spec.is_empty(): return previous
	if product in ["electricity","wire","battery","transformer","motor","lighting","electrical_components","magnetic_core"]:
		return "electrical_engineering"
	if product in ["chips","computers","printed_circuit_board","integrated_electronics","communications_equipment","personal_electronics","home_appliances","compute"]:
		return "electronics"
	if product in ["silicon_wafer","ultrapure_water","semiconductor_gases","optics","diamond"] or product.begins_with("catalyst_"):
		return "science"
	if spec.get("group","") in ["Chemicals","Oil and gases","Water treatment"]: return "chemistry"
	if spec.get("station","") in ["Garden or field","Irrigated paddy","Pasture","Plantation","Trellis","Field"]: return "agriculture"
	return previous

# A specialist joins each watchtower group. The first group supplies both
# civic roles. Later waves rotate and include experienced practitioners.
static func recruit(wave:int,index:int) -> Dictionary:
	var slot:=(wave-1)*3+index
	if index>=3: return {}
	var field:String=REFUGEE_SPECIALISTS[slot%REFUGEE_SPECIALISTS.size()]
	var rank:=1+int(slot/REFUGEE_SPECIALISTS.size())%3
	if field in ["mechanical","mining","metallurgy"]: rank=3
	return {field:rank}
