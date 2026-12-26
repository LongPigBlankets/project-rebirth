extends RefCounted
## Only productive work counts. Rates use actual hours, never output multipliers.
const Manuals=preload("res://scripts/workshop_manuals.gd")
const Fields=preload("res://scripts/skill_domains.gd")
const HOURS:=[160.0,320.0,480.0,800.0,1200.0]
const MODES:=["solo","peer","mentor","senior","expert"]
const DOMAINS=Fields.ALL
const RECIPE_DOMAINS={"kiln":"digging","workshop":"metallurgy","pump":"mechanical","boiler":"mechanical","repair_tools":"mechanical","make_tools":"metallurgy","make_bottles":"glassmaking","bottle_water":"gathering","sort_glass":"glassmaking","melt_glass":"glassmaking","smelt_scrap":"metallurgy","melt_scrap":"metallurgy","melt_hematite":"metallurgy","preheat_hematite":"metallurgy","cast_hematite":"metallurgy","dismantle_car":"mechanical","inspect_engine":"mechanical","build_cart":"mechanical","dig":"digging","mine_hematite":"mining"}
static func level(s,domain: String) -> int:
	return maxi(0,int(DataSchema.number(s.skills.get(domain,s.skills.get(domain.capitalize())))))
# Shared by a lieutenant, an expedition leader or the manager of a temporary site.
static func command_rate(leader) -> float:
	if leader==null or leader.combat.hp<=0: return 1.0
	return 1.0+0.05*clampi(level(leader,"leadership"),0,5)

static func can_negotiate(person,difficulty:int) -> bool:
	return person!=null and person.combat.hp>0 and difficulty>0 and level(person,"negotiation")>=difficulty

# Successful encounters promote immediately. A recruit keeps their initial rank.
const SUCCESSES:=[1,1,2,4,8]
static func successes(s) -> int:
	return int(s.skill_practice.get("negotiation",{}).get("successes",0))

static func negotiation_success(s) -> void:
	var rank:=level(s,"negotiation")
	if rank>=5 or s.combat.hp<=0: return
	var count:=successes(s)+1
	if count>=SUCCESSES[rank]:
		s.skills.negotiation=rank+1
		s.changed_data()
		count=0
	s.skill_practice.negotiation={"successes":count}
	s.changed_practice()

static func cooperation(s) -> float:
	var rank:=clampi(level(s,"negotiation"),0,5)
	return 0.0 if rank==0 else 30.0+17.5*(rank-1)

static func cooperation_label(s) -> String:
	return str(cooperation(s)).trim_suffix(".0")+"%"

static func expedition_practice(person,domain:String,mentor_rank:int,seconds:float) -> void:
	if domain not in ["survival","leadership"] or seconds<=0: return
	var rank:=level(person,domain)
	if rank>=5 or mentor_rank<=rank: return
	credit(person,{"domain":domain,"seconds":seconds},MODES[mini(4,mentor_rank-rank+1)])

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
	return Fields.PRODUCTIVITY[mini(5,level(s,domain))] if not domain.is_empty() else 1.0
## A Tool in hand adds 5% to whatever its owner makes (owner, 2026-12-24). Mining Equipment is frontier.gd's.
const TOOL_BONUS:=0.05
static func speed(s,domain: String) -> float: return s.working_speed*multiplier(s,domain)*(1.0+TOOL_BONUS if s.basic_tool else 1.0)
## The strongest present operator sets a building's pace. Others give no bonus (owner, 2026-12-24): they keep it
## running while the first eats or sleeps.
static func crew_speed(people: Array,domain: String) -> float:
	var lead:=0.0
	for s in people: lead=maxf(lead,speed(s,domain))
	return lead
## In a pit everyone digs their own share.
static func shared_speed(people: Array,domain: String) -> float:
	var total:=0.0
	for s in people: total+=speed(s,domain)
	return total
## A kit of Mining Equipment set up at a Digsite adds 10% per grade (owner, 2026-12-24).
const EQUIPMENT_BONUS:=0.1
static func equipment_grade(b) -> int:
	for token in b.inventory_buffers:
		if str(token).get_slice("@",0)=="mining_equipment" and float(b.inventory_buffers[token])>=1.: return maxi(1,int(str(token).get_slice("@",1)))
	return 0
static func outfit(b) -> float: return 1.0+EQUIPMENT_BONUS*equipment_grade(b)
static func site_speed(b,people: Array,domain: String) -> float:
	return shared_speed(people,domain)*outfit(b) if b.kind=="digsite" else crew_speed(people,domain)
static func active_domain(world,s) -> String:
	if s.driving: return "logistics"
	if s.workplace_id>=0:
		var building=world.get_building(s.workplace_id)
		if building!=null and building.under_construction: return "mechanical" if building.stats.has("yard") else "construction"
		if building!=null: return "mechanical" if building.kind=="rudimentary_ventilation" else recipe_domain(building.current_recipe)
	if s.job in ["wood","fish","meat","clay","coal","scrap","broken_glass","hematite","berries","mushrooms","vegetables","water"]: return gathering_domain(s.job)
	return ""
static func record(world,s,domain: String,seconds: float) -> void:
	if domain not in Manuals.SPECIAL_ROLES and not domain.is_empty() and seconds>0: world.practice_jobs[s.id]={"domain":domain,"seconds":seconds}
static func hours(s,domain:String) -> float:
	var log:=DataSchema.dictionary(s.skill_practice.get(domain))
	var total:=DataSchema.number(log.get("credit"))
	for mode in Fields.PRACTICE: total+=DataSchema.number(log.get(mode))*Fields.PRACTICE[mode]
	return total

static func progress(s,domain:String) -> float:
	var rank:=level(s,domain)
	if rank>=5: return 1.0
	if domain=="negotiation": return float(successes(s))/SUCCESSES[rank]
	return clampf(hours(s,domain)/HOURS[rank],0,1)

static func _cell(point:Vector3) -> Vector2i:
	return Vector2i(floori(point.x/10.0),floori(point.z/10.0))

static func _practice_mode(s,rank:int,group:Dictionary) -> String:
	var cell:=_cell(s.position)
	var best:=-1
	# Only include actual colleagues, never the learner as their own peer.
	if s.workplace_id>=0:
		for other in group.get(s.workplace_id,[]):
			if other[0]!=s: best=maxi(best,other[1])
	for x in range(-1,2):
		for y in range(-1,2):
			for other in group.get(cell+Vector2i(x,y),[]):
				if other[1]<=best or other[0]==s: continue
				if s.position.distance_squared_to(other[0].position)<=100: best=other[1]
				if best>=rank+3: return "expert"
	return MODES[clampi(best-rank+1,0,4)]

static func finish_tick(world) -> void:
	if world.practice_jobs.is_empty(): return
	var groups:={}
	var active:=[]
	for s in world.settlers:
		var work:Dictionary=world.practice_jobs.get(s.id,{})
		if work.is_empty(): continue
		var domain:String=work.domain
		var rank:=level(s,domain)
		var actor:=[s,rank,work]
		if rank<5: active.append(actor)
		if not groups.has(domain): groups[domain]={}
		var group:Dictionary=groups[domain]
		var cell:=_cell(s.position)
		if not group.has(cell): group[cell]=[]
		group[cell].append(actor)
		if s.workplace_id>=0:
			if not group.has(s.workplace_id): group[s.workplace_id]=[]
			group[s.workplace_id].append(actor)
	for actor in active:
		var s:SettlerData=actor[0]
		var work:Dictionary=actor[2]
		var mode:=_practice_mode(s,actor[1],groups[work.domain])
		credit(s,work,mode,Manuals.applies(world,s.position,work.domain,actor[1]+1))
	world.practice_jobs.clear()

static func credit(s:SettlerData,work:Dictionary,mode:String,manual:bool=false) -> void:
	var domain:String=work.domain
	var log:=DataSchema.dictionary(s.skill_practice.get(domain)).duplicate()
	var actual:float=work.seconds/3600.0
	log[mode]=DataSchema.number(log.get(mode))+actual
	# Keep actual hours separate. A manual saves 40% of time only while in range.
	if manual:
		log.credit=DataSchema.number(log.get("credit"))+actual*Fields.PRACTICE[mode]*(1.0/Manuals.TIME_FACTOR-1.0)
	s.skill_practice[domain]=log
	s.changed_practice()
	if s.practice_mode.get(domain)!=mode:
		s.changed_data()
		s.practice_mode[domain]=mode

static func midnight(world) -> void:
	# Contexts were resolved at work time. Carry only the excess to the next rank.
	for s in world.settlers:
		for domain in s.skill_practice.keys():
			if domain=="negotiation": continue
			var rank:=level(s,domain)
			if rank>=5: continue
			var excess:float=hours(s,domain)-HOURS[rank]
			if excess< -0.000001: continue
			s.skills[domain]=rank+1
			s.practice_mode.erase(domain)
			if rank==4: s.skill_practice.erase(domain)
			else: s.skill_practice[domain]={"credit":maxf(0,excess)}
			s.changed_data()
			s.changed_practice()

static func describe(s,world=null) -> String:
	var lines:=PackedStringArray(["SKILLS · practice awards at midnight"])
	var domains:=DOMAINS.duplicate()
	for key in s.skills:
		if key not in domains: domains.append(key)
	for domain in domains:
		var rank:=level(s,domain)
		var line:="%s · L%d"%[Manuals.subject(domain),rank]
		if domain=="negotiation":
			if rank<5: line+=" · %d/%d successes"%[successes(s),SUCCESSES[rank]]
			line+=" · %s refugee chance"%cooperation_label(s)
		elif domain in ["leadership","survival"]:
			if rank<5: line+=" · %.1f%% to L%d · expedition mentor"%[100*progress(s,domain),rank+1]
		else:
			line+=" · %.0f%%"%[multiplier(s,domain)*100]
			if rank<5:
				var mode:String=s.practice_mode.get(domain,"solo")
				var manual:bool=world!=null and Manuals.applies(world,s.position,domain,rank+1)
				var target:float=HOURS[rank]/Fields.PRACTICE[mode]*(Manuals.TIME_FACTOR if manual else 1.0)
				line+=" · %.1f / %.1f credited h (%s%s)"%[progress(s,domain)*target,target,mode,", manual −40%" if manual else ""]
		lines.append(line)
	return "\n".join(lines)

const NOTES:="Solo hours per level · 160, 320, 480, 800, 1,200. Survival and Leadership require a higher-ranked teacher on the same expedition. Negotiation advances immediately on completed expeditions and peaceful resolutions. Only colleagues practising the same skill within 10 m or at the same workplace count. Peers teach at 1.33×, mentors one level ahead at 2.67×, two ahead at 3× and three or more ahead at 3.5×. The best rate wins. Hours show equivalent progress at the last rate and current manual coverage. Complete the next level’s manual set to cut training time by 40% within 20 m of its workshop. Recruit leaders and negotiators through staffed watchtowers."
