extends SceneTree
## The three Mixers as installed: they fill their plots, their ports are where the pipes end, they move without leaving the plot, and
## they mix concrete at the owner's pace. The wheel pan takes no process liquids other than water.
const Factory:=preload("res://scripts/power_factory.gd")
const Routes:=preload("res://scripts/module_routes.gd")
const Contract:=preload("res://scripts/asset_contract.gd")
const Lines:=preload("res://scripts/process_lines.gd")
const Orders:=preload("res://scripts/production_orders.gd")
const CONCRETE:="order_concrete_1_6165371c65d1"
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func bounds(node:Node3D,root_node:Node3D,level:="_near") -> AABB:
	var out:=AABB(); var first:=true
	for m in ([node] if node is MeshInstance3D else [])+node.find_children("*"+level,"MeshInstance3D",true,false):
		var to:=Transform3D.IDENTITY; var n:Node=m
		while n!=root_node: to=n.transform*to; n=n.get_parent()
		var box:AABB=to*m.get_aabb(); out=box if first else out.merge(box); first=false
	return out
func models() -> void:
	for kind in Definitions.MIXERS:
		var row:=Routes.row(kind); var model:=Factory.create(kind); expect(model!=null and model.has_method("run"),kind+" moves")
		if model==null: continue
		expect(row.footprint==[8,10] or row.footprint==[8.,10.],kind+" stands on 16 by 20 m")
		for level in ["_near","_medium","_far"]:
			var box:=bounds(model,model,level); expect(box.position.x>=-8.01 and box.end.x<=8.01 and box.position.z>=-10.01 and box.end.z<=10.01,"%s%s stays on its plot %s"%[kind,level,box])
			expect(box.size.x>15.7 and box.size.z>19.7 and box.end.y<=row.hit_height+.01 and box.end.y>row.hit_height-.8,"%s%s fills it, %.1f m tall"%[kind,level,box.end.y])
		for port in row.ports:
			var mark:=model.find_child("Port_"+port.id,true,false) as Node3D
			expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.01,kind+" "+port.id)
		model.free()
	var pan:=Factory.create("mixer_g1")
	expect(not pan.node("Fresh").visible,"An idle pan is empty")
	# The beam lies along x at rest, so its box gives the true length that then goes round.
	var rotor:Node3D=pan.node("Rotor"); var still:=bounds(rotor,pan); var reach:=maxf(still.end.x-rotor.position.x,rotor.position.x-still.position.x)
	expect(reach>4.8 and absf(rotor.position.x)+reach<8. and absf(rotor.position.z)+reach<10. and still.position.y>.4,"The beam stays over the plot, reach %.2f"%reach)
	for i in 30: pan.run(.5,true)
	expect(pan.node("Fresh").visible and is_equal_approx(pan.node("WheelA").rotation.x,-pan.node("WheelB").rotation.x) and pan.angle>10.,"The wheels roll")
	var pot:=Factory.create("mixer_g2"); var leant:=0.; var poured:=false; var hoist:=0.
	expect(pot.node("Mix").visible and is_equal_approx(pot.node("Mix").position.y,pot.FULL),"A pot that stands still shows its mix")
	for i in int(pot.period()*4.):
		pot.pose(i*.25,true); var lean:float=pot.node("Pot").rotation.x; var mix:Node3D=pot.node("Mix"); leant=maxf(leant,lean); poured=poured or pot.node("Fall").visible; hoist=maxf(hoist,pot.node("Skip").position.y)
		if pot.node("Fall").visible: expect(pot.node("Gate").position.x>.2,"It pours only when its mouth is open")
		if lean>.01:
			expect(is_equal_approx(pot.node("Chute").rotation.x,deg_to_rad(43.)) and is_equal_approx(pot.node("Arm").rotation.y,deg_to_rad(39.5)) and pot.node("Skip").position.y<1.45,"Chute, arm and skip are out of the way at %.1f"%(i*.25))
			if mix.visible: expect(mix.position.y+4.9*tan(lean)*mix.scale.x<2.38,"Nothing spills over the rim at %.1f"%(i*.25))
		expect(bounds(pot,pot).end.y<=Routes.row("mixer_g2").hit_height+.01,"The pot stays under its height")
		var rope:Node3D=pot.node("Rope"); expect(absf(rope.position.y-rope.scale.y-(pot.node("Skip").position.y+.56*pot.BIG))<.02,"The rope reaches the skip at %.1f"%(i*.25))
	expect(absf(leant-deg_to_rad(30.))<.001 and poured and hoist>14.,"The skip climbs, the pot pours and leans 30 degrees")
	for i in int(pot.period()*4.): pot.pose(i*.25,false); expect(pot.node("Pot").rotation.x==0. and not pot.node("Stream").visible and not pot.node("Fall").visible,"A liquid never tips the pot")
	pot.clock=pot.LOAD+pot.STIR+pot.CLEAR+pot.POUR+pot.TIP; pot.speed=1.; pot.pose(pot.clock,true)
	for i in 400: pot.run(.2,false)
	expect(is_zero_approx(pot.node("Pot").rotation.x) and pot.speed<=0.,"A stopped pot swings back upright and rests")
	var tower:=Factory.create("mixer_g3")
	for i in 20: tower.run(.2,true,true)
	expect(tower.node("Shaft").rotation.x>1. and tower.node("Arms").rotation.y==0. and tower.node("Belt").visible,"Concrete turns the drum and leaves by belt")
	var shaft:float=tower.node("Shaft").rotation.x
	for i in 20: tower.run(.2,true,false)
	expect(tower.node("Shaft").rotation.x==shaft and tower.node("Arms").rotation.y>1. and not tower.node("Belt").visible,"A liquid turns the arms of the vat")
	pan.free(); pot.free(); tower.free()
func pace() -> void:
	for i in 3:
		var kind:String=Definitions.MIXERS[i]; var types:Dictionary=Definitions.BUILDING_TYPES[kind]; var w:=WorldState.new(false); w.research.cheat_unlock_all=true
		var b:=BuildingData.new(); b.kind=kind; b.id=1; w.buildings.append(b)
		expect(CONCRETE in types.allowed_recipes and w.set_recipe(b,CONCRETE),kind+" mixes concrete")
		var recipe:Dictionary=Definitions.RECIPES[CONCRETE]; var hourly:float=Lines.rate(w,b,recipe.production)*3600./recipe.duration*recipe.produces[0].qty
		expect(hourly==[12.,24.,48.][i],"%s mixes %s an hour"%[kind,hourly]); expect(types.tech_level==[1,3,5][i],kind+" Tech Level")
	for id in Definitions.BUILDING_TYPES.mixer_g1.allowed_recipes: expect(Definitions.RECIPES[id].product_family in ["concrete","fertiliser"],"Wheel pan recipe scope "+id)
	expect("order_concrete_2_6cc1944e40c7" in Definitions.BUILDING_TYPES.mixer_g1.half_speed,"The wheel pan makes Concrete G2 at half speed")
	for id in ["order_paint_1_0f6c15142435","order_lubricant_3_09c27ef8a3b5"]: expect(id in Definitions.BUILDING_TYPES.mixer_g2.allowed_recipes and id in Definitions.BUILDING_TYPES.mixer_g3.allowed_recipes,"Mixers G2 and G3 take "+id)
	for kind in Definitions.BUILDING_TYPES:
		if kind.begins_with("press_"): expect(CONCRETE not in Definitions.BUILDING_TYPES[kind].allowed_recipes,kind+" shapes concrete and no longer mixes it")
	expect(Lines.names(["mixer_g2","mixer_g3"])=="Mixer G2–G3" and Lines.names(["settling_tank_g1","settling_tank_g2"])=="Settling Tank G1–G2","Names of partners")
func _init() -> void:
	models(); pace()
	print("MIXER_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
