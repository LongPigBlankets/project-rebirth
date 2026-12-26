extends SceneTree
## Rest from tents, housing and the open ground, with heating and habituation.
const Rest:=preload("res://scripts/accommodation.gd")
const Restoration:=preload("res://scripts/restoration.gd")
const DAY:=86400.0
var checks:=0
var failures:=0
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)
func near(a:float,b:float,label:String,margin:=1.0) -> void:
	check(absf(a-b)<=margin,"%s · %.3f, expected %.3f"%[label,a,b])

func _init() -> void:
	formula()
	well_rested()
	right_side()
	habituation()
	utilities()
	camp()
	print("ACCOMMODATION_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)

func settled() -> SettlerData:
	var s:=SettlerData.new()
	s.tent_novelty=0
	s.housing_novelty=0
	return s

func building(kind:String) -> BuildingData:
	var b:=BuildingData.new()
	b.kind=kind
	return b

func formula() -> void:
	var w:=WorldState.new()
	w.elapsed=10*DAY
	var s:=settled()
	var tent:=building("tent")
	var flats:=building("apartment_g1")
	var hours:=func(b,warm:=0.0): return Rest.gain(w,s,b,8*3600,warm)/DAY*8
	near(hours.call(null),1.12,"Eight hours outside",.001)
	near(hours.call(tent),3.136,"Tent, 0.56 x 0.7",.001)
	near(hours.call(flats),4.704,"Uninsulated G1, 0.7 x 0.84",.001)
	flats.stats.insulated=true
	near(hours.call(flats),5.488,"Insulated G1, 0.7 x 0.98",.001)
	near(hours.call(flats,8*3600),7.84,"Heated G1, 0.7 x 1.4",.001)
	near(hours.call(flats,4*3600),6.664,"Heated for half the night",.001)
	check(Rest.HOUSING=={1:.5,2:.7,3:.9,4:1.},"Quality by grade")
	s.work_history=[[8.5*DAY,8.9*DAY]]
	near(hours.call(tent),3.136,"Work two days ago does not count",.001)
	s.work_history.append([9.3*DAY,9.6*DAY])
	near(hours.call(tent),3.136/1.25,"A quarter more rest needed after work",.001)

## Six hours and a minute of Well Rested is enough, six hours is not.
func right_side() -> void:
	var w:=WorldState.new()
	w.elapsed=10*DAY+6*3600
	var s:=settled()
	w.settlers.append(s)
	s.sleep_seconds=DAY+6*3600
	Rest.rise(w,s)
	check(not Rest.right_side(s),"Exactly six hours")
	near(s.working_speed,1.05,"Only Well Rested",.0001)
	s.sleep_seconds+=60
	var crew:=preload("res://scripts/native_factory.gd").CrewInputs.new(building("tent"),0,[s],[])
	Rest.rise(w,s)
	near(s.working_speed,1.10,"Ten percent, not fifteen",.0001)
	check(not crew.values.size()>0 and crew.workers[0][8]!=Rest.speed(s),"Crew speed refreshed")
	check(SettlerData.from_dict(s.to_dict()).right_side_until==s.right_side_until,"Kept by a save")
	s.sleep_seconds=DAY+7200
	w.elapsed+=8*3600-60
	Rest.tick(w)
	near(s.working_speed,1.10,"Lasts the whole eight hours, whatever is left",.0001)
	w.elapsed+=60
	Rest.tick(w)
	near(s.working_speed,1.05,"Back to Well Rested",.0001)
	s.sleep_seconds=DAY
	near(s.working_speed,1.0,"Then to normal",.0001)
	# The real thing: a night in heated housing one grade up, then waking.
	var b:=w.place_building("tent",Vector2i(20,20),0,true)
	var type:Dictionary=Definitions.BUILDING_TYPES.apartment_g1.duplicate()
	var original:Dictionary=Definitions.BUILDING_TYPES.apartment_g1
	type.grade=2
	Definitions.BUILDING_TYPES.apartment_g1=type
	b.kind="apartment_g1"
	s.position=Definitions.tile_center(b.entrance_tile())
	s.sleep_seconds=10*3600
	s.need_task="sleep"
	s.inside_building=b.id
	s.sleep_progress=8*3600
	s.heated_seconds=8*3600
	s.scheduled_wake_at=w.elapsed
	w.Needs.service(w,s)
	check(s.inside_building<0 and Rest.right_side(s) and s.right_side_until==w.elapsed+8*3600,"Woke up on the right side of the bed · %.1f h"%(s.sleep_seconds/3600))
	Definitions.BUILDING_TYPES.apartment_g1=original

## Housing above G1 does not exist yet, so borrow the grade.
func well_rested() -> void:
	var w:=WorldState.new()
	w.elapsed=10*DAY
	var b:=building("apartment_g1")
	var type:Dictionary=Definitions.BUILDING_TYPES.apartment_g1
	var night:=8*3600.0
	for grade in [1,2,3,4]:
		if not type.is_read_only(): type.grade=grade
		else:
			type=type.duplicate()
			type.grade=grade
			Definitions.BUILDING_TYPES.apartment_g1=type
		var s:=settled()
		s.sleep_seconds=12*3600
		var before:=s.working_speed
		s.sleep_seconds=Rest.refill(w,s,b,night,night)
		check(Rest.well_rested(s)==(grade>1),"Heated G%d · %.2f h"%[grade,s.sleep_seconds/3600])
		if grade>1: near(s.sleep_seconds/3600,[24,32.928,42.336,47.04][grade-1],"Reserve after a heated night at G%d"%grade,.01)
		else: check(s.sleep_seconds<=DAY,"G1 stops at full")
		near(s.working_speed/before,1.05 if grade>1 else 1.0,"Work speed at G%d"%grade,.0001)
		if grade!=2: continue
		check(is_equal_approx(SettlerData.from_dict(s.to_dict()).sleep_seconds,s.sleep_seconds),"Kept by a save")
		# The native crew cache must notice when the bonus wears off.
		var crew:=preload("res://scripts/native_factory.gd").CrewInputs.new(b,0,[s],[])
		var full:=s.sleep_seconds
		check(crew.matches(b,0,[s]),"Crew speed cached")
		s.sleep_seconds=DAY
		check(not crew.matches(b,0,[s]),"Cache dropped with the bonus")
		s.sleep_seconds=full
		w.needs_enabled=true
		w.elapsed=10*DAY
		for i in 18:
			w.Needs.advance(w,s,1800)
			w.elapsed+=1800
			check(Rest.well_rested(s)==(i<17),"The extra drains first · %.2f h"%(s.sleep_seconds/3600))
			check(s.health_components.sleep==1.0 or i==17,"Health sees a full reserve")
		near(s.sleep_seconds,DAY-259.2,"Then the reserve itself")
		s.sleep_seconds=0
		s.work_history=[[9.6*DAY,9.9*DAY]]
		near(Rest.refill(w,s,b,night,night)/3600,24*1.372/1.25,"An exhausted worker fills up first and keeps less extra",.01)
		s=SettlerData.new()
		check(is_equal_approx(Rest.refill(w,s,building("tent"),night),DAY),"Habituation alone never makes anyone Well Rested")
	type.grade=1

func habituation() -> void:
	var w:=WorldState.new()
	var tent:=building("tent")
	var flats:=building("apartment_g1")
	var s:=SettlerData.new()
	near(Rest.bonus(s,tent),5,"Used to the open ground",.001)
	near(Rest.bonus(s,flats),3,"New to a house",.001)
	s.sleep_seconds=0
	near(Rest.refill(w,s,tent,8*3600),DAY,"A first night in a tent is a full rest and no more")
	var nights:=func(b,n):
		for i in n:
			w.elapsed+=DAY
			Rest.adjust(w,s,b)
			s.slept_at=w.elapsed
	nights.call(tent,60)
	near(Rest.bonus(s,tent),3,"Half way after 60 days",.001)
	near(Rest.bonus(s,flats),3,"A house is still new to a tent dweller",.001)
	nights.call(tent,60)
	near(Rest.bonus(s,tent),1,"Used to the tent after 120 days",.001)
	nights.call(flats,120)
	near(Rest.bonus(s,flats),1,"Used to the house after 120 days",.001)
	nights.call(null,1)
	near(Rest.bonus(s,tent),1+4/120.,"One rough night hardly counts",.001)
	nights.call(null,119)
	near(Rest.bonus(s,tent),5,"Four months outdoors bring it back",.001)
	var copy:=SettlerData.from_dict(JSON.parse_string(JSON.stringify(s.to_dict())))
	check(is_equal_approx(copy.tent_novelty,s.tent_novelty) and is_equal_approx(copy.housing_novelty,s.housing_novelty) and is_equal_approx(copy.slept_at,s.slept_at),"Saved")
	# A minute at a time outdoors adds up to the same.
	s=settled()
	w.elapsed=100*DAY
	s.slept_at=w.elapsed-16*3600
	for i in 480:
		if i>0: w.elapsed+=60
		Rest.adjust(w,s,null)
		s.slept_at=w.elapsed
	near(s.tent_novelty*120,1,"One day outdoors",.01)

## The mine's flats, repaired, with one resident asleep.
func utilities() -> void:
	var w:=WorldState.new()
	w.create_map(812)
	w.needs_enabled=true
	var session:=SimulationSession.new(w)
	var b=Restoration.modules(w,"apartments")[0]
	var order:={"building":b.id}
	check(not session.submit("heating",{"building":b.id,"source":"wood"}).ok and not session.submit("insulate",order).ok,"Not in a ruin")
	b.stats.erase("derelict")
	b.condition=1.
	w.rebuild_navigation()
	var tent:=w.place_building("tent",w.depot+Vector2i(8,8),0,true)
	if tent!=null: check(not session.submit("heating",{"building":tent.id,"source":"wood"}).ok,"Tents have no heating")
	w.stock.erase("insulation")
	check(not session.submit("insulate",order).ok and not b.stats.has("insulated"),"Insulation needed")
	w.stock["insulation@2"]=Rest.INSULATION+5
	check(session.submit("insulate",order).ok and b.stats.insulated and w.stock["insulation@2"]==5,"Insulated from Storage")
	check(not session.submit("insulate",order).ok,"Only once")
	check(not session.submit("heating",{"building":b.id,"source":"scrap"}).ok,"Scrap does not burn")
	check(session.submit("heating",{"building":b.id,"source":"wood"}).ok,"Wood heating")
	w.stock.wood=8
	w.elapsed=5*DAY
	Rest.tick(w)
	check(w.stock.wood==8,"Nothing burns in an empty block")
	var s:=w.settlers[0]
	s.inside_building=b.id
	s.need_task="sleep"
	for i in 180:
		w.elapsed+=60
		Rest.tick(w)
	check(w.stock.wood==0 and b.stats.heat_short,"Two hours of wood, then none · %s"%w.stock.wood)
	near(s.heated_seconds,2*3600,"Two heated hours",120)
	# Electricity: a generator is asked for the next hour, and the block uses it.
	check(session.submit("heating",{"building":b.id,"source":"electricity"}).ok,"Electric heating")
	near(w.Production.supply_power(w,1.0),0.005,"Generators see the demand",1e-6)
	s.heated_seconds=0
	for i in 60:
		w.elapsed+=60
		Rest.tick(w)
	near(s.heated_seconds,3600,"Electric heat",60)
	near(w.production_state.electricity,0,"Power used",1e-6)
	check(session.submit("heating",{"building":b.id,"source":""}).ok and Rest.power_demand(b)==0,"Off")

## A working settlement over four days: tent dwellers keep to one night's sleep
## a day however poor it is, and anyone without a bed sleeps once a day at most.
func camp() -> void:
	var w:=WorldState.new()
	for x in [0,8]: w.place_building("tent",Vector2i(x,10),0,true)
	w.elapsed=6*3600
	for i in 12:
		var s:=settled()
		s.id=i+1
		s.position=Definitions.tile_center(Vector2i(2+i%6,16+i/6))
		w.settlers.append(s)
	var asleep:={}
	var daytime:={}
	for hour in 96:
		w.advance(3600)
		for s in w.settlers:
			s.food_seconds=DAY
			s.water_seconds=s.water_capacity
			if s.inside_building<0: continue
			asleep[s.id]=asleep.get(s.id,0)+1
			if w.hour_of_day()>7 and w.hour_of_day()<22: daytime[s.id]=daytime.get(s.id,0)+1
	for s in w.settlers:
		check(asleep.get(s.id,0)>=28 and asleep.get(s.id,0)<=33,"%d hours asleep in four nights"%asleep.get(s.id,0))
		check(not daytime.has(s.id),"Awake all day, however tired · %d h"%daytime.get(s.id,0))
		near(s.sleep_seconds/3600,9.4,"Wakes with two fifths of a day's rest, gone by the afternoon",.2)
	# A missed night still sends people to bed the next morning.
	var s:=w.settlers[0]
	s.slept_at=w.elapsed-1.5*DAY
	s.sleep_seconds=0
	s.food_seconds=DAY
	w.advance(3600)
	check(w.hour_of_day()>6 and w.hour_of_day()<22 and s.need_task=="sleep","A missed night is made up · %s at %.1f h"%[s.activity,w.hour_of_day()])
