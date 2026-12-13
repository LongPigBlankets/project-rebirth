extends SceneTree
const W=preload("res://scripts/water/surface_water.gd")
const D=preload("res://scripts/water/river_dams.gd")
const H=preload("res://scripts/water/hydro_power.gd")
const S=preload("res://scripts/water/water_supply.gd")
var checks:=0
var failures:=0
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok:failures+=1;push_error(label)
func _init() -> void:run.call_deferred()
static func fixture():
	var world:=WorldState.new();world.needs_enabled=false;world.research.cheat_unlock_all=true
	world.surface_water=W.new(20,100,2)
	var sim=world.surface_water
	sim.bed.fill(0)
	# One bank-mounted direct outlet: west reservoir, east tailwater strip.
	for z in range(20,25):
		for x in range(4,9):sim.bed[sim.index(x,z)]=4
	for z in range(21,24):
		for x in range(4,9):
			var i:int=sim.index(x,z);sim.bed[i]=-2;sim.depth[i]=3.5 if x<8 else .2
	for z in range(24,100):sim.bed[sim.index(8,z)]=-2;sim.depth[sim.index(8,z)]=.2
	sim.drains[sim.index(8,99)]=-2
	sim.seal_initial_state()
	for good in ["wood","scrap","brick","steel","concrete","parts"]:world.stock[good]=10000
	world.GameWater.sync_bed(world);world.GameWater.sync_wet(world);world.rebuild_navigation()
	return world
func run() -> void:
	# Analytic steady Manning discharge at two integrator steps and cell sizes.
	for cell_size in [1.0,2.0]:
		for step in [.05,.1,.2]:
			var sim:=W.new(2,1,cell_size);sim.depth[0]=1.001;sim.depth[1]=1;sim.dt=step
			var rate:=0.0
			for k in 20000:rate=sim._face_rate(0,1,-INF,rate)
			var expected:float=cell_size/sim.roughness*pow(1.001,5.0/3.0)*sqrt(.001/cell_size)
			check(absf(rate-expected)/expected<.001,"steady discharge converges without timestep-dependent cap")
	var Visual=preload("res://scripts/hydro_connection_visual.gd")
	var mesh=Visual.tube("Test3D",[Vector3.ZERO,Vector3(0,0,2),Vector3(0,-2,3)])
	var vertices:PackedVector3Array=mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	for k in 32:check(absf(vertices[k].length()-.69)<.00001,"3D outlet rings remain circular")
	var world=fixture();var sim=world.surface_water
	var before:float=sim.volume()
	var args:Dictionary={"tile":Vector2i(23,21),"east":true,"widths":[1,1,2,2],"grade":2,"height":4}
	check(D.place(world,args).is_empty(),"build mixed-width costed dam")
	check(sim.dams.size()==1 and sim.half_barriers.size()==3,"six metres seal three two-metre faces")
	check(absf(sim.volume()-before)<1e-10,"construction preserves water")
	check(not world.GameWater.edit(world,Vector2i(23,22),-.5),"cannot excavate an installed dam footing")
	var stock:Dictionary=world.stock.duplicate()
	check(not D.place(world,args).is_empty() and stock==world.stock,"overlap rejected without spending")
	var d:Dictionary=sim.dams[0].duplicate(true)
	check(D.change(world,1,"upgrade").is_empty(),"upgrade dam material")
	check(sim.dams[0].height==d.height and sim.dams[0].datum==d.datum and sim.volume()==before,"upgrade preserves height datum and water")
	check(not D.change(world,1,"height",11).is_empty(),"out-of-range crest rejected")
	check(D.change(world,1,"height",5).is_empty(),"explicit raised crest")
	# Face halves never silently seal an uncovered metre.
	var tiny:=W.new(2,1,2);tiny.depth[0]=1;tiny.seal_initial_state()
	tiny.half_barriers={"0:1":[2,null]};tiny.advance(1,10)
	check(tiny.depth[1]>0,"open metre flows beside one-metre segment")
	tiny=W.new(2,1,2);tiny.depth[0]=1;tiny.seal_initial_state();tiny.half_barriers={"0:1":[2,2]};tiny.advance(1,10)
	check(tiny.depth[1]==0,"two one-metre segments seal face")
	# All orientations identify the same inlet face adjacency contract.
	for rotation in 4:
		var b:=BuildingData.new();b.kind="hydro_turbine";b.tile=Vector2i(24,21);b.quarter_turns=rotation
		var pair:=H.cells(b)
		check((pair[0]-pair[1]).length_squared()==1,"rotated inlet always adjacent")
	var b:=BuildingData.new();b.id=1;b.kind="hydro_turbine";b.tile=Vector2i(24,21);b.current_recipe="hydro_power";world.buildings.append(b)
	H.defaults(world,b)
	check(H.connection_error(world,b).is_empty(),"direct dam mount and default committed heights")
	H.prepare(world);check(sim.turbine_routes.size()==1,"turbine creates physical outlet route")
	sim.advance(.2,1)
	check(sim.deliveries[1].volume>0 and sim.deliveries[1].energy_kj>0,"actual transfer generates measured hydraulic energy")
	check(absf(sim.balance_error())<1e-8,"direct turbine conserves water")
	var old_connections:Dictionary=b.hydro_connections.duplicate(true)
	var old_volume:float=sim.volume()
	check(H.upgrade(world,b).is_empty(),"G2 to G3 upgrade succeeds at same site")
	check(b.kind=="kaplan_turbine" and b.hydro_connections==old_connections and sim.volume()==old_volume,"upgrade preserves settings and water")
	check(H.kw(2,5,1,.84)>=H.kw(2,5,1,.72),"G3 preserves or improves equal-flow output")
	check(H.kw(2,1,5,.8)==0 and H.kw(0,5,1,.8)==0,"no output from reverse head or no flow")
	var session:=SimulationSession.new(world);session.publish()
	check(not session.submit("hydro_heights",{"building":1,"input":1,"output":2}).ok and b.hydro_connections==old_connections,"invalid elevation edit atomic")
	# Dry/paused routes cannot continue using a stale last delivery.
	b.enabled=false;H.prepare(world);check(sim.turbine_routes.is_empty(),"paused turbine does not withdraw")
	# Two turbine outlets share exactly the same donor budget with natural flow.
	tiny=W.new(2,1,2);tiny.depth[0]=.2;tiny.seal_initial_state();tiny.set_barrier(0,0,true,10)
	for id in [1,2]:tiny.turbine_routes.append({"id":id,"a":0,"b":1,"inlet":0.0,"outlet":0.0,"capacity":100.0,"efficiency":.8})
	tiny.advance(.2,1)
	check(absf(tiny.deliveries[1].volume-tiny.deliveries[2].volume)<1e-10 and tiny.depth[0]>=0,"parallel turbines share donor equally")
	check(absf(tiny.balance_error())<1e-10,"parallel outlets conserve water")
	# Live flow membership changes even if every wet cell stays wet.
	var P=preload("res://scripts/power_network.gd")
	var index:int=sim.index(8,22);sim.flow_z[index]=1
	check(P.flowing_cells(world).has(Vector2i(24,22)),"live flow includes disconnected simulated reservoir")
	sim.flow_z[index]=0;sim.flow_x[index]=0
	check(not P.flowing_cells(world).has(Vector2i(24,22)),"same wet mask stops qualifying when flow stops")
	# Pump quantities use catalogue litres and finite groundwater.
	var pump:=BuildingData.new();pump.id=2;pump.kind="pump";pump.tile=Vector2i(25,22);pump.stats.water_source="river"
	var volume:float=sim.volume()
	check(S.pump(world,pump,4,true),"river pump extracts")
	check(absf(volume-sim.volume()-.004)<1e-9 and absf(sim.balance_error())<1e-8,"four litres withdraws .004 m³")
	pump.stats.water_source="groundwater";var key:=S.parcel(pump.tile)
	check(S.pump(world,pump,4,true) and absf(world.groundwater_used[key]-.004)<1e-12,"groundwater extraction tracked")
	world.groundwater_used[key]=S.AQUIFER_M3
	check(not S.pump(world,pump,1,true),"depleted aquifer cannot create water")
	# Pollution is independent of natural sediment and conserved by flow/withdrawal.
	tiny=W.new(3,1);tiny.depth[0]=1;tiny.seal_initial_state();tiny.quality.pollute(0,.2);tiny.advance(2,20)
	check(tiny.quality.pollutant[2]>0 and absf(tiny.quality.pollution_balance())<1e-10,"pollution advects conservatively")
	check(tiny.quality.mass()==0,"pollution does not become natural sediment")
	tiny.withdraw(2,.01);check(absf(tiny.quality.pollution_balance())<1e-10,"pollution withdrawal accounted")
	var restored=W.from_dict(JSON.parse_string(tiny.to_json()))
	check(restored!=null and absf(restored.quality.pollution_balance())<1e-10,"pollution and withdrawal budgets roundtrip")
	check(S.emit(world,Vector2i(24,22),1),"factory effluent enters water field")
	for z in [21,22,23]: S.emit(world,Vector2i(24,z),1)
	check(not S.can_drink(world,Vector2i(25,22)),"polluted source rejected for untreated drinking")
	world.save_to("/tmp/water-gameplay-save.json")
	var loaded:=WorldState.load_from("/tmp/water-gameplay-save.json")
	check(loaded!=null,"gameplay save restores")
	if loaded!=null:
		check(loaded.surface_water.dams.size()==1 and loaded.surface_water.half_barriers==sim.half_barriers,"dam coverage restores")
		check(loaded.groundwater_used==world.groundwater_used,"aquifer depletion persists")
		check(loaded.buildings[0].hydro_connections==b.hydro_connections,"turbine connection survives save")
	var malformed:Dictionary=sim.to_dict();malformed.dams[0].widths=[3]
	check(W.from_dict(malformed)==null,"corrupt dam save rejected")
	before=sim.volume();check(D.change(world,1,"remove").is_empty() and sim.half_barriers.is_empty() and sim.volume()==before,"removing dam opens faces without deleting water")
	print("WATER_GAMEPLAY_TEST: %d checks, %d failures"%[checks,failures]);quit(1 if failures else 0)
