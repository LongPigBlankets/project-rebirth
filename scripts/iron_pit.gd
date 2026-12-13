extends RefCounted
## The frontier hematite patch is shared by digsites and the industrial pit.
const CONTROL_RANGE:=50.0
const PIT_REACH:=12.0
const QUALITY:=[50,60,70,80,90,40]
const TONNE:=1000
const SORTED_KG:=200
const JIG_KG:=100
const CUT_MINUTES:=60.0
const JIG_MINUTES:=30
const INV=preload("res://scripts/graded_inventory.gd")
const SITE=preload("res://scripts/frontier.gd")

static func distance_to_patch(b) -> float:
	var p:Vector3=b.world_position()
	var pos:=Vector2(p.x,p.z)
	return pos.distance_to(pos.clamp(SITE.PATCH.position,SITE.PATCH.end))

static func office(b) -> bool:
	return b!=null and str(b.kind).begins_with("mine_control_g") and distance_to_patch(b)<=CONTROL_RANGE

static func set_seam(world,b,index:int,enabled:bool) -> bool:
	if world.frontier.iron_survey_grade < 2 or not office(b) or not world.usable_building(b) or index<0 or index>=QUALITY.size(): return false
	var bit:=1<<index
	if enabled: world.frontier.iron_seams|=bit
	else: world.frontier.iron_seams&=~bit
	return true

static func selected(mask:int) -> Array[int]:
	var result:Array[int]=[]
	for i in QUALITY.size():
		if mask & (1<<i): result.append(i)
	return result

static func in_service(world,pit) -> bool:
	if distance_to_patch(pit)>PIT_REACH:return false
	for control in world.buildings:
		if office(control) and world.usable_building(control) and control.mode=="production" and control.world_position().distance_to(pit.world_position())<=CONTROL_RANGE:return true
	return false

static func cut(frontier,seam:int) -> void:
	# Each 1 m ore cell of the legacy digsite contains ten recoverable kg.
	# Select the shallowest open plot in this seam and advance the same ledger.
	var plots:Array[int]=[]
	for i in range(100):
		if floori(float(i/10)*6/10)!=seam or (frontier.east_working_blocked and SITE.east_plot(i)):continue
		plots.append(i)
	var remaining:=SORTED_KG+JIG_KG
	while remaining>0:
		var at:=plots[0]
		for i in plots:
			if frontier.depths[i]<frontier.depths[at]:at=i
		frontier.depths[at]=maxi(2,frontier.depths[at])
		var take:=mini(remaining,frontier.ore_remaining(at))
		frontier.hematite_mined[at]+=take
		remaining-=take
		if frontier.hematite_mined[at]==SITE.HEMATITE_PER_BLOCK:
			frontier.hematite_mined[at]=0
			frontier.depths[at]+=1
	frontier.revision+=1

static func tick_pits(world,network,pits:Array) -> void:
	# Share the single deposit rate among crews using the same starting snapshot.
	var working:=0
	for b in pits:
		if world.usable_building(b) and b.mode=="production" and b.stats.workers_present>0 and not b.stats.has("iron_lot") and in_service(world,b):working+=1
	for b in pits:tick_pit(world,network,b,maxi(1,working))

static func tick_pit(world,network,b,crews:int) -> void:
	if not world.usable_building(b) or b.mode!="production":
		b.status="Pit stopped"
		return
	if b.stats.workers_present==0:
		b.status="Waiting for a pit worker"
		return
	if b.stats.has("iron_lot"):
		var sorter=network.connected_sorter(world,b,"raw_ore_out")
		if sorter==null or sorter.stats.has("mixed_feed"):
			b.status="One tonne waiting for the sorter"
			return
		sorter.stats.mixed_feed={"hematite":SORTED_KG,"waste_rock":TONNE-SORTED_KG}
		sorter.stats.iron_feed=b.stats.iron_lot
		b.stats.erase("iron_lot")
		b.status="Delivered one tonne of mixed ironstone"
		return
	if not in_service(world,b):
		b.status="Work beside the hematite deposit within range of Mine Control"
		return
	var seams:=selected(world.frontier.iron_seams)
	if seams.is_empty():
		b.status="Select a seam at Mine Control"
		return
	var rate:=(1.+.8*(seams.size()-1))/crews
	network.operate(world,b,"mining")
	b.progress+=rate
	b.status="Extracting mixed ironstone · %d / 1,000 kg"%mini(TONNE,int(TONNE*b.progress/CUT_MINUTES))
	if b.progress+.00001<CUT_MINUTES:return
	b.progress=maxf(0,b.progress-CUT_MINUTES)
	var seam:=seams[0]
	for n in range(6):
		var candidate:int=(world.frontier.iron_cursor+n)%6
		if candidate in seams:
			seam=candidate
			break
	world.frontier.iron_cursor=(seam+1)%6
	cut(world.frontier,seam)
	b.batches+=1
	b.stats.iron_lot={"source":"frontier_hematite","seam":seam+1}
	b.status="One tonne cut from seam %d"%(seam+1) if world.frontier.iron_survey_grade >= 2 else "One tonne cut from the working face"

static func store_reject(tip,kg:int) -> void:
	# A private provenance ledger over the public waste-rock inventory. Compact
	# full-tonne counts and one remainder remain exact across batches and saves.
	INV.add(tip.inventory_buffers,"waste_rock",kg)
	var tag:Dictionary=tip.stats.get("waste_provenance",{}).get("frontier_hematite",{})
	var total:=int(tag.get("tonnes",0))*TONNE+int(tag.get("remainder_kg",0))+kg
	var tags:Dictionary=tip.stats.get("waste_provenance",{})
	tags.frontier_hematite={"tonnes":total/TONNE,"remainder_kg":total%TONNE}
	tip.stats.waste_provenance=tags

static func pass_reject(world,network,sorter,kg:int) -> bool:
	var sink=network.connected(world,sorter,"reject_out")
	if sink==null:return false
	if sink.kind=="mine_waste_handling_g1":store_reject(sink,kg)
	elif sink.kind=="concentrate_beneficiation_g1" and network.links.get(sink.id,{}).get("rough_reject_in")==sorter.id:
		if sink.stats.has("jig_lot") or not sink.inventory_buffers.is_empty():return false
		sink.stats.jig_lot=sorter.stats.iron_reject
		INV.add(sink.inventory_buffers,"waste_rock",kg)
	else:return false
	sorter.stats.erase("iron_reject")
	return true

static func to_yard(world,network,b,outlet:String,token:String,amount:float) -> bool:
	var yard=network.connected(world,b,outlet,"haulage_loadout_g1")
	if yard==null or yard.stats.has("bulk_consignment"):return false
	INV.add(yard.inventory_buffers,INV.good(token),amount,INV.grade(token))
	yard.stats.bulk_consignment={"token":token,"kg":amount}
	return true

static func tick_jig(world,network,b) -> void:
	if not world.usable_building(b) or b.mode!="production" or b.stats.workers_present==0:
		b.status="Jig paused · one operator required"
		return
	if not b.stats.has("jig_lot"):
		if b.inventory_buffers.has("hematite") and to_yard(world,network,b,"skip_out","hematite",b.inventory_buffers.hematite):
			b.inventory_buffers.erase("hematite")
		if b.inventory_buffers.has("waste_rock"):
			var tip=network.connected(world,b,"tailings_out","mine_waste_handling_g1")
			if tip!=null:
				store_reject(tip,int(b.inventory_buffers.waste_rock))
				b.inventory_buffers.erase("waste_rock")
		b.status="Waiting for ironstone from the sorter reject outlet" if b.inventory_buffers.is_empty() else "Waiting for concentrate or tailings collection"
		return
	network.operate(world,b,"mechanical")
	var elapsed:=int(b.stats.get("jig_minutes",0))+1
	b.stats.jig_minutes=elapsed
	b.status="Jigging 800 kg of sorter rejects · %d/%d"%[elapsed,JIG_MINUTES]
	if elapsed>=JIG_MINUTES:
		INV.add(b.inventory_buffers,"hematite",JIG_KG)
		INV.take(b.inventory_buffers,{"waste_rock":JIG_KG})
		b.stats.erase("jig_minutes")
		b.stats.erase("jig_lot")
		b.batches+=1
		b.status="100 kg concentrate and 700 kg tailings ready"
