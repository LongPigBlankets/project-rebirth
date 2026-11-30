extends "res://tests/pit_sorter_connection_test.gd"

const Survey = preload("res://scripts/mine_survey.gd")

func check_installed_layouts() -> void:
	for kind in ["survey_and_assay_g2", "survey_and_assay_g3"]:
		var wide: bool = kind.ends_with("g3")
		for turn in range(4):
			var world := WorldState.new()
			var station := world.place_building(kind,Vector2i(59,45),turn,true)
			var expected := Vector2i(3,2) if wide else Vector2i(2,2)
			if turn % 2: expected = Vector2i(expected.y,expected.x)
			check(station != null and station.footprint()==expected,"Installed reservation at rotation %d" % turn)
			if station==null: continue
			var corner := station.tile+expected-Vector2i.ONE
			check(not world.placement_error(Survey.ID,corner,0,-1,true).is_empty(),"Far corner is reserved")
		var model = Factory.create(kind)
		check(model.find_child("CoreScanner" if wide else "Seismographs",true,false)!=null,"Dedicated runtime equipment")
		model.free()
	# Mimic two pre-install stations, including one with a neighbour immediately behind it.
	var w := WorldState.new()
	var clear := w.place_building("survey_and_assay_g2",Vector2i(59,45),0,true)
	var tight := w.place_building("survey_and_assay_g3",Vector2i(64,50),0,true)
	for host in [clear,tight]: host.stats.survey_layout=1
	var neighbour := w.place_building(Survey.ID,tight.tile+Vector2i.DOWN,0,true)
	check(neighbour!=null,"Legacy neighbouring structure")
	var old := Survey.point(clear)
	var key := "%d,%d/2" % [old.x,old.y]
	w.frontier.survey_reports[key]={"centre":[old.x,old.y],"grade":2,"findings":[]}
	for host in [clear,tight]: host.stats.erase("survey_layout")
	var path:=OS.get_environment("TMPDIR").path_join("survey-layout-%d.json" % OS.get_process_id())
	check(w.save_to(path)==OK, "Save old layout fixture")
	w=WorldState.load_from(path)
	DirAccess.remove_absolute(path)
	clear=w.get_building(clear.id);tight=w.get_building(tight.id)
	check(clear.footprint()==Vector2i(2,2) and Survey.live_text(w,clear).contains("G2 survey"),"Clear legacy station expands and keeps its report")
	check(tight.footprint()==Vector2i(2,1) and w.get_building(neighbour.id)!=null,"Obstructed legacy station keeps its plot")
	check(w.relocate_building(tight,Vector2i(57,44),1).is_empty() and tight.footprint()==Vector2i(2,3),"Relocation adopts full rotated reservation")

func run() -> void:
	check_installed_layouts()
	check(Survey.within_radius(Vector2(30,40), 50) and not Survey.within_radius(Vector2(30.01,40),50), "Inclusive horizontal survey boundary")
	check(Survey.within_radius(Vector2(62.5,0),62.5) and not Survey.within_radius(Vector2(62.51,0),62.5), "G3 boundary")
	for kind in Survey.STATIONS:
		check(kind in preload("res://scripts/build_catalog.gd").grouped_buildings().extraction, "Placeable " + kind)
		var model = Factory.create(kind)
		check(model != null and model.find_children("Port_*", "", true, false).is_empty(), "Port-free model " + kind)
		if model != null: model.free()
	for count in [1,2,3,6]:
		var qualities := []
		qualities.resize(count)
		qualities.fill(60)
		check(Survey.seam_details(qualities,1) == {"seam_band":str(count) if count <= 2 else "more than 2"}, "Coarse seam counts")
		var measured := Survey.seam_details(qualities,2)
		check(not measured.above_60 and not measured.below_60 and not measured.has("qualities"), "Exactly 60 is neither above nor below")
	for level in range(4):
		var world := WorldState.new()
		world.needs_enabled = false
		var office := world.place_building("mine_control_g1", Vector2i(63,50), 0, true)
		var host := office
		if level > 0: host = world.place_building(Survey.STATIONS[level-1], Vector2i(60,48), 0, true)
		var session := SimulationSession.new(world)
		if host == null or office == null: check(false,"Survey placement"); continue
		var extra := host.tile + Vector2i(29,0)
		world._add_resource("coal",extra,500)
		world._add_resource("clay",host.tile+Vector2i(0,8),200)
		world._add_resource("wood",host.tile+Vector2i(0,7),100)
		check(not session.submit("set_iron_seam",{"building":office.id,"seam":4,"enabled":true}).ok, "Unsurveyed seam details hidden")
		check(world.frontier.survey_reports.is_empty(),"No immediate findings")
		var issuer := host if level == 1 else office
		check(session.submit("start_mine_survey",{"building":issuer.id,"host":host.id}).ok, "Start survey from station or control")
		check(not session.submit("start_mine_survey",{"building":host.id}).ok,"Duplicate start leaves the original job intact")
		world.advance(Definitions.TICK)
		check(host.stats.survey_seconds == Definitions.TICK, "Normal world tick advances exactly one minute")
		host.enabled=false
		world.advance(Definitions.TICK)
		check(host.stats.survey_seconds == Definitions.TICK,"Disabled host pauses")
		host.enabled=true
		var path := OS.get_environment("TMPDIR").path_join("mine-survey-%d.json"%OS.get_process_id())
		check(world.save_to(path)==OK,"Save survey in progress")
		world=WorldState.load_from(path)
		session=SimulationSession.new(world)
		host=world.get_building(host.id)
		office=world.get_building(office.id)
		check(host.stats.survey_seconds==Definitions.TICK,"Progress survived reload")
		host.stats.survey_seconds = [120,90,60,45][level]*Definitions.DAY_SECONDS - 2*Definitions.TICK
		world.advance(Definitions.TICK)
		check(world.frontier.survey_reports.is_empty() and world.frontier.iron_survey_grade==-1,"No early disclosure")
		world.advance(Definitions.TICK)
		check(not host.stats.has("survey_seconds") and world.frontier.iron_survey_grade==level,"Completes exactly at level deadline")
		var report: Dictionary=world.frontier.survey_reports.values()[0]
		var goods: Array=report.findings.map(func(h): return h.good)
		check("clay" in goods and "wood" not in goods and ("coal" in goods)==(level==3), "Only geological resources inside grade radius")
		var ore: Dictionary=report.findings.filter(func(h):return h.good=="hematite")[0]
		check(ore.has("seam_band")==(level==1) and ore.has("seam_count")==(level>=2) and ore.has("qualities")==(level==3),"Only permitted fields for buried deposit")
		if level==1:check(ore.seam_band=="more than 2","G1 coarse report")
		if level>=2:check(ore.seam_count==6 and ore.above_60 and ore.below_60,"G2 threshold findings for actual deposit")
		if level==3:check(ore.qualities==[50,60,70,80,90,40],"Full geological assay in seam order")
		var published=session.submit("set_iron_seam",{"building":office.id,"seam":4,"enabled":true})
		check(published.ok==(level>=2),"Individual seam selection follows discovery")
		var snapshot=session.snapshot
		check(Survey.live_text(snapshot,snapshot.get_building(office.id)).contains("Hematite"), "Office reads actual survey report from published world")
		check(world.save_to(path)==OK,"Save completed report")
		var restored:=WorldState.load_from(path)
		check(restored.frontier.iron_survey_grade==level and restored.frontier.survey_reports.size()==1,"Completed knowledge persists")
		DirAccess.remove_absolute(path)
		if level==3:
			check(Survey.start(world,office,office),"Start overlapping geological survey")
			office.stats.survey_seconds=120*Definitions.DAY_SECONDS-Definitions.TICK
			world.advance(Definitions.TICK)
			check(world.frontier.iron_survey_grade==3 and world.frontier.survey_reports.size()==2,"Weaker survey preserves detailed report")
	var isolated := WorldState.new()
	var remote := isolated.place_building(Survey.ID,Vector2i(40,40),2,true)
	var far := isolated.place_building("mine_control_g1",Vector2i(82,65),0,true)
	check(not Survey.start(isolated,far,remote) and Survey.start(isolated,remote,remote), "Independent station and out-of-range dispatch")
	check(Industry.ports(remote).is_empty(), "Survey needs no transport connection")
	print("Surveys: grade deadlines, dispatch, range, report visibility, six seams, pause and saves. Failures: ", failures)
	quit(1 if failures else 0)
