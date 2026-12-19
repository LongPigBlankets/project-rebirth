extends RefCounted
## Only productive work counts. Rates use actual hours, never output multipliers.
const HOURS={"solo":480.0,"peer":360.0,"mentor":180.0}
const DOMAINS=["medical","cooking","metallurgy","glassmaking","fishing","woodcutting","gathering","hunting","digging","mining","mechanical","survival","exploration","weaponry"]
const RECIPE_DOMAINS={"kiln":"digging","workshop":"metallurgy","pump":"mechanical","boiler":"mechanical","repair_tools":"mechanical","make_tools":"metallurgy","make_bottles":"glassmaking","bottle_water":"gathering","sort_glass":"glassmaking","melt_glass":"glassmaking","smelt_scrap":"metallurgy","melt_scrap":"metallurgy","melt_hematite":"metallurgy","preheat_hematite":"metallurgy","cast_hematite":"metallurgy","dismantle_car":"mechanical","inspect_engine":"mechanical","build_cart":"mechanical","dig":"digging","mine_hematite":"mining"}
static func level(s,domain: String) -> int:
	return maxi(0,int(DataSchema.number(s.skills.get(domain,s.skills.get(domain.capitalize())))))
static func recipe_domain(id: String) -> String:
	return preload("res://scripts/data/catalog.gd").index("recipes").get(id,{}).get("knowledge_domain","")
static func gathering_domain(good: String) -> String:
	match good:
		"wood": return "woodcutting"
		"fish": return "fishing"
		"meat": return "hunting"
		"clay": return "digging"
		"coal","scrap","broken_glass","hematite": return "mining"
		_: return "gathering"
static func decorate(recipes: Dictionary) -> Dictionary:
	for id in recipes:
		var domain:=recipe_domain(id)
		if domain.is_empty(): continue
		# Level zero is a genuine beginner requirement, keeping learning possible.
		var minimum:=1 if id in ["repair_tools","preheat_hematite","cast_hematite"] else 0
		recipes[id].knowledge_domain=domain
		recipes[id].labour=[{"role":"labourer","count":1,"domain":domain,"min_skill":minimum}]
	return recipes
static func qualified(s,recipe: Dictionary) -> bool:
	for need in recipe.labour:
		if not need.domain.is_empty() and level(s,need.domain)<need.min_skill: return false
	return true
static func multiplier(s,domain: String) -> float:
	return 1.1 if not domain.is_empty() and level(s,domain)>=1 else 1.0
static func speed(s,domain: String) -> float: return s.working_speed*multiplier(s,domain)
static func crew_speed(people: Array,domain: String) -> float:
	# The strongest present operator leads; assistants contribute 25% each.
	# Order-independent, and adding a less healthy worker never slows the crew.
	var total:=0.0
	var lead:=0.0
	for s in people:
		var rate:=speed(s,domain)
		total+=rate
		lead=maxf(lead,rate)
	return lead+0.25*(total-lead)
static func active_domain(world,s) -> String:
	if s.workplace_id>=0:
		var building=world.get_building(s.workplace_id)
		if building!=null: return "mechanical" if building.kind=="rudimentary_ventilation" else recipe_domain(building.current_recipe)
	if s.job in ["wood","fish","meat","clay","coal","scrap","broken_glass","hematite","berries","mushrooms","vegetables","water"]: return gathering_domain(s.job)
	return ""
static func record(world,s,domain: String,seconds: float) -> void:
	if not domain.is_empty() and seconds>0: world.practice_jobs[s.id]={"domain":domain,"seconds":seconds}
static func progress(s,domain: String) -> float:
	var log:=DataSchema.dictionary(s.skill_practice.get(domain))
	var result:=0.0
	for mode in HOURS: result+=DataSchema.number(log.get(mode))/HOURS[mode]
	return clampf(result,0,1)
static func finish_tick(world) -> void:
	# Resolve every rate before granting levels so iteration order cannot create mentors.
	var awards:=[]
	for s in world.settlers:
		if not world.practice_jobs.has(s.id): continue
		var work: Dictionary=world.practice_jobs[s.id]
		var domain: String=work.domain
		if level(s,domain)>=1: continue
		var mode: String="solo"
		for other in world.settlers:
			if other==s or not world.practice_jobs.has(other.id) or s.position.distance_squared_to(other.position)>100: continue
			if world.practice_jobs[other.id].domain!=domain: continue
			if level(other,domain)>level(s,domain): mode="mentor"; break
			if level(other,domain)==level(s,domain): mode="peer"
		var log:=DataSchema.dictionary(s.skill_practice.get(domain)).duplicate()
		log[mode]=DataSchema.number(log.get(mode))+work.seconds/3600.0
		s.skill_practice[domain]=log
		s.practice_mode[domain]=mode
		if progress(s,domain)>=1.0-0.00000001: awards.append([s,domain])
	for award in awards: award[0].skills[award[1]]=1
	world.practice_jobs.clear()
static func describe(s) -> String:
	var lines:=PackedStringArray(["SKILLS · practical learning caps at level 1"])
	var domains:=DOMAINS.duplicate()
	for key in s.skills:
		if key not in domains: domains.append(key)
	for domain in domains:
		var rank:=level(s,domain)
		if rank>=1:
			lines.append("%s · L%d · +10%% relevant work speed"%[str(domain).capitalize(),rank])
		else:
			var mode: String=s.practice_mode.get(domain,"solo")
			var target: float=HOURS.get(mode,480.0)
			lines.append("%s · L0 · %.1f / %.0f credited h (%s)"%[str(domain).capitalize(),progress(s,domain)*target,target,mode])
	return "\n".join(lines)
## How skills are learnt and what they unlock: for the inspector's ⓘ, not its visible text.
const NOTES:="Skills: solo 480h · peers 360h · mentor 180h. Only active colleagues within 10m count. Mixed work retains proportional credit. Metallurgy: advanced furnace recipes. Survival: recover ruins. Exploration: reveal caches. Weaponry: doubles weapon and unarmed damage. Medical: 30 HP/hour treatment instead of 10."
