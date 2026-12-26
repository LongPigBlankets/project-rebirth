extends RefCounted
## One edition per target rank. Bit n-1 records volume n of that edition.
const SHOPS := ["workshop","advanced_workshop","modern_workshop","advanced_workshop_g4"]
const RADIUS := 20.0
const TIME_FACTOR := 0.60
const TARGET := 100
const SPECIAL_ROLES := ["leadership","negotiation","survival"]
static var SUBJECTS:Array=preload("res://scripts/skill_domains.gd").ALL.filter(func(key): return key not in SPECIAL_ROLES)
# Each subject has 15 distinct volumes distributed over eight different sites.
# Related subjects share candidate sites, but use separate seeded permutations.
const CACHES := [[1,5],[2,5],[2,4],[3,5],[3,4],[3,4],[4,5],[5]]
const SOURCES := [
	[["mechanical","mining","metallurgy","construction"],[0,7,8,10,11,12,13,14,15,34],"garages, factories and industrial depots"],
	[["chemistry","science","glassmaking"],[10,12,13,14,15,16,17,18,34],"process plants, chemical stores and factories"],
	[["electrical_engineering","electronics","logistics"],[4,7,8,9,14,34,37,38,81,82],"offices, freight depots and industrial sites"],
	[["medical","cooking","agriculture","gathering"],[9,19,21,22,23,24,33,35,36,39],"shops, distribution centres and apartments"],
	[["fishing","hunting","woodcutting","digging"],[1,2,3,4,5,40,42,45,48,51],"detached houses"],
	[["exploration","weaponry"],[19,20,21,25,26,27,30,80,81,82],"apartments and offices"],
]

static func subject(domain:String) -> String:
	return "Mechanics" if domain=="mechanical" else domain.capitalize()

static func sites(world,domain:String) -> Array:
	if domain not in SUBJECTS: return []
	var pool:=[]
	for group in SOURCES:
		if domain in group[0]:
			for id in group[1]:
				if id not in world.frontier.omitted_houses: pool.append(id)
			break
	# Older maps may have omitted buildings. Use still-present homes as backups.
	if pool.size()<CACHES.size():
		for id in range(40,60):
			if id not in pool and id not in world.frontier.omitted_houses: pool.append(id)
	var rng:=RandomNumberGenerator.new()
	rng.seed=hash([int(world.cache_seed),domain])
	for i in range(pool.size()-1,0,-1):
		var j:=rng.randi_range(0,i)
		var swap=pool[i]
		pool[i]=pool[j]
		pool[j]=swap
	return pool.slice(0,CACHES.size())

static func volumes(index:int) -> Dictionary:
	var result:={}
	for rank in CACHES[index]:
		var volume:=1
		for previous in index:
			if rank in CACHES[previous]: volume+=1
		result[str(rank)]=volume
	return result

static func count(entry:Dictionary) -> int:
	var total:=0
	for rank in range(1,6):
		var mask:=int(entry.get(str(rank),0))
		for bit in rank:
			if mask & (1<<bit): total+=1
	return total

static func active(b) -> bool:
	return b!=null and b.kind in SHOPS and not b.under_construction and b.enabled and b.hp>0 and b.condition>0

static func library(world) -> Dictionary:
	return world.production_state.get("manuals",{})

static func collect(world,id:int) -> void:
	if id<0 or id in world.frontier.omitted_houses: return
	var books:=library(world)
	for domain in SUBJECTS:
		var index:=sites(world,domain).find(id)
		if index<0: continue
		var entry:Dictionary=books.get(domain,{"host":-1})
		var found:=volumes(index)
		for rank in found:
			var volume:int=found[rank]
			entry[rank]=int(entry.get(rank,0)) | (1 << (volume-1))
		books[domain]=entry
	if not books.is_empty():
		world.production_state.manuals=books
		file_pending(world)

# Keep discoveries made before the first workshop and recover books if demolished.
static func file_pending(world) -> void:
	var books:=library(world)
	if books.is_empty(): return
	var preferred:=-1
	for entry in books.values():
		if int(entry.host)>=0 and world.get_building(int(entry.host))!=null: continue
		if preferred<0:
			for b in world.buildings:
				if active(b):
					preferred=b.id
					break
			if preferred<0: return
		entry.host=preferred

static func transfer(world,b,domain:String) -> bool:
	if domain not in SUBJECTS or not active(b) or not library(world).has(domain): return false
	library(world)[domain].host=b.id
	return true

static func manufactured(world,good:String,grade:int,qty:float) -> void:
	if good!="communications_equipment" or grade<3 or qty<=0: return
	var state:Dictionary=world.production_state
	state.manual_comms=minf(TARGET,state.get("manual_comms",0)+qty)

static func shared(world) -> bool:
	return world.production_state.get("manual_comms",0)>=TARGET

static func complete(entry:Dictionary,rank:int) -> bool:
	return rank>=1 and rank<=5 and int(entry.get(str(rank),0))==(1<<rank)-1

static func nearby(b,point:Vector3) -> bool:
	var delta:Vector3=b.world_position()-point
	return delta.x*delta.x+delta.z*delta.z<=RADIUS*RADIUS

static func applies(world,point:Vector3,domain:String,rank:int) -> bool:
	if domain in SPECIAL_ROLES: return false
	var entry:Dictionary=library(world).get(domain,{})
	if not complete(entry,rank): return false
	var host=world.get_building(int(entry.host))
	if active(host) and nearby(host,point): return true
	if shared(world):
		for b in world.buildings:
			if active(b) and nearby(b,point): return true
	return false

static func searched(world,id:int) -> bool:
	var f=world.frontier
	if id==0: return f.ruin_recovered
	if id in f.recovered_houses: return true
	var site:Dictionary=world.Frontier.FACTORIES.get(id,{})
	return not site.is_empty() and not f[site.surveys].is_empty()

static func restore(world) -> void:
	# Existing settlements may have already cleared the only copy of a volume.
	if not world.production_state.has("manuals"):
		for id in world.Frontier.RUINS:
			if searched(world,id): collect(world,id)
	for domain in SPECIAL_ROLES: library(world).erase(domain)
	# JSON represents all numbers as floats. Restore integer host IDs and masks.
	for entry in library(world).values():
		for key in entry: entry[key]=int(entry[key])
	file_pending(world)
