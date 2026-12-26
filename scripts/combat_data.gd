extends RefCounted
static func normalize(value: Variant) -> Dictionary:
	var d:=DataSchema.dictionary(value)
	var destination:=DataSchema.array(d.get("resume_destination"))
	if destination.size()!=3 or destination.any(func(v): return not (v is float or v is int) or not is_finite(float(v))): destination=[]
	# in_latrine marks anyone inside a latrine, toilet block or clinic.
	return {"bandit_rank":clampi(int(DataSchema.number(d.get("bandit_rank"))),0,5),"hp":clampf(DataSchema.number(d.get("hp"),100),0,100),"weapon":str(d.get("weapon")) if d.get("weapon") in ["melee_weapons","ranged_weapons"] else "","weapon_grade":maxi(1,int(DataSchema.number(d.get("weapon_grade"),1))),"armour_grade":clampi(int(DataSchema.number(d.get("armour_grade"))),0,2),"cooldown":maxf(0,DataSchema.number(d.get("cooldown"))),"target":int(DataSchema.number(d.get("target"),-1)),"engaged":d.get("engaged")==true,"resume_destination":destination.duplicate(),"seen":d.get("seen")==true,"last_latrine_day":int(DataSchema.number(d.get("last_latrine_day"),-1)),"last_care_day":int(DataSchema.number(d.get("last_care_day"),-1)),"visit_seconds":maxf(0,DataSchema.number(d.get("visit_seconds"))),"service_building":int(DataSchema.number(d.get("service_building"),-1)),"equipment_request":DataSchema.dictionary(d.get("equipment_request")).duplicate(),"in_latrine":d.get("in_latrine")==true}
