extends SceneTree
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	for i in range(400):
		var s:=SettlerData.new()
		s.id=i+1
		s.position=Vector3((i%20)*8,0,floori(i/20.0)*8)
		w.settlers.append(s)
	var index=w.movement_index
	index.rebuild(w.settlers)
	for s in w.settlers:
		var actual:Array=index.nearby(s.position,2.45)
		var expected:Array=[]
		for other in w.settlers:
			if s.position.distance_to(other.position)<=2.45: expected.append(other)
		expect(actual==expected,"Spatial query exactly matches brute-force oracle")
	expect(index.candidate_checks<4000,"Sparse 400-settler scene avoids 160000 all-pairs candidate checks")
	var sparse_checks:int=index.candidate_checks
	var s:=w.settlers[0]
	var before:=s.position
	s.position=Vector3(-0.1,0,-0.1)
	index.moved(s,before)
	expect(index.nearby(s.position,0.01)==[s],"Negative coordinates and bucket crossing are handled")
	s.inside_building=3
	index.rebuild(w.settlers)
	expect(index.nearby(s.position,0.01).is_empty(),"Sleeping settlers excluded")
	var movement=w.Movement
	expect(is_equal_approx(movement.detection_radius(0.06,0.06),1.5),"Walkers inspect at least 1.5m")
	expect(is_equal_approx(movement.detection_radius(0.3,0.3),2.45),"Two fast carts inspect 2.45m ahead")
	expect(movement.detection_radius(0.3,0.06)>movement.detection_radius(0.06,0.06),"Faster travel expands detection radius")
	# Swept check rejects a crossing even if its endpoint has passed the other person.
	s.inside_building=-1
	s.position=Vector3(11,0,11)
	var other:=w.settlers[1]
	other.position=Vector3(12,0,11)
	var neighbours:Array[SettlerData]=[other]
	expect(not movement.clear_move(w,s,Vector3(13,0,11),neighbours),"Swept collision prevents tunnelling")
	print("SPATIAL_INDEX_TESTS: %d checks, %d failures; sparse candidates %d"%[checks,failures,sparse_checks])
	quit(1 if failures else 0)
