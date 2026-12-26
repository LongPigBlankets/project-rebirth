extends RefCounted
## Mixed rock stays ungraded. Only the simulation keeps the remaining mass
## of each mineral. The production ledger persists the parcels and depletion.
const TRACE := ["copper_ore","chromium_ore","tungsten_ore","nickel_ore","cobalt_ore",
	"gold_ore","zinc_ore","lithium_ore","manganese_ore","ilmenite","silver_ore",
	"molybdenum_ore","tantalum_ore","rare_earth_ore","platinum_group_ore",
	"vanadium_ore","magnesium_ore","carbon"]
const BASE := ["hematite","galena","bauxite","cassiterite"]
const HAND := [30,0,0,0]
const MECHANICAL := [42,8,0,0]
const BALANCED := [48,12,7,2]
const TIN := [41,10,6,4]

static func extract(world) -> void:
	var state:Dictionary=world.production_state
	var index:=int(state.get("vein_parcels",0))
	var parcel:={"hematite":55,"galena":15,"bauxite":10,"cassiterite":5,"spoil":15}
	# The first parcel is the 100 kg example. Later parcels vary the secondary
	# minerals deterministically. Extraction order cannot be reset by rebuilding.
	if index>0:
		var start:=posmod((index-1)*3+int(world.cache_seed),TRACE.size())
		for i in 3:
			parcel[TRACE[(start+i)%TRACE.size()]]=5
		parcel.hematite-=5
		parcel.galena-=5
		parcel.spoil-=5
	if not state.has("ore_parcels"): state.ore_parcels=[]
	state.ore_parcels.append(parcel)
	state.vein_parcels=index+1

static func separate(world,b,recipe:Dictionary) -> Dictionary:
	var lots:Array=world.production_state.get("ore_parcels",[])
	var target:String=recipe.product_family
	var level:=int(Definitions.BUILDING_TYPES[b.kind].grade)
	var profile:Array=[]
	if target=="hematite":
		profile=[HAND,MECHANICAL,BALANCED][level-1]
	elif target=="cassiterite" and level>=3:
		profile=TIN
	for parcel in lots:
		if parcel.get(target,0)<1: continue
		var recovered:={}
		if profile.is_empty():
			recovered[target]=mini(level*int(recipe.consumes[0].qty),int(parcel[target]))
		else:
			for i in BASE.size():
				var amount:=mini(int(parcel.get(BASE[i],0)),profile[i])
				if amount>0: recovered[BASE[i]]=amount
		var mass:=0
		var result:Array=[]
		for mineral in recovered:
			mass+=recovered[mineral]
			result.append({"good":mineral,"grade":recipe.produces[0].grade if mineral==target else 1,"qty":recovered[mineral]})
		for product in recipe.produces.slice(1): result.append(product)
		var left:=0
		for mineral in parcel:
			if mineral!="spoil": left+=int(parcel[mineral])
		var empty:=mass==left
		if empty:
			mass+=int(parcel.spoil)
			result.append({"good":"spoil","grade":1,"qty":parcel.spoil})
		return {"parcel":parcel,"products":result,"mass":mass,"recovered":recovered,"empty":empty}
	return {}

static func commit(world,cut:Dictionary) -> void:
	for key in cut.recovered: cut.parcel[key]-=cut.recovered[key]
	if cut.empty: world.production_state.ore_parcels.erase(cut.parcel)
