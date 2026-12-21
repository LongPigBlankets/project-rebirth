extends SceneTree

const Land=preload("res://scripts/world_extent.gd")
const Spurs=preload("res://scripts/ridge_spurs.gd")
const Elevation=preload("res://scripts/terrain_elevation.gd")
var errors:=0
var checks:=0

func check(ok:bool,label:String) -> void:
	checks+=1
	if ok: return
	if errors<15: push_error(label)
	errors+=1

# A pickup must also clear the wall while turning at a waypoint.
func turning_room(site:Dictionary,route:Array[Vector2i]) -> bool:
	var walls:PackedFloat32Array=site.walls
	for tile in route:
		var p:=Vector2(tile)*2.+Vector2.ONE
		for i in range(0,walls.size(),8):
			var a:=Vector2(walls[i],walls[i+1])
			var b:=Vector2(walls[i+2],walls[i+3])
			if p.distance_to(Geometry2D.get_closest_point_to_segment(p,a,b))<Vector2(2.7,1.225).length()+.2: return false
	return true

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var w:=WorldState.new()
	w.create_map(42)
	w.needs_enabled=false
	var nav:=w.navigation
	var traveller:SettlerData=w.settlers[0]
	var pads:={}
	var buildable:={}
	var maximum:=0.
	for t:Vector2i in Land.trails:
		var item:=Land.trails[t]
		if item.y&Land.PASS: continue
		var p:=Definitions.tile_center(t)
		var h:=Land.level(t)
		maximum=maxf(maximum,absf(Spurs.surface(p,h)-h))
		check(w.walkable(t),"Blocked track "+str(t))
		if item.y&Land.PAD:
			var site:Dictionary=Spurs.Trails.sites[item.z]
			var id:=item.z
			if item.y&Land.FORK:
				id+=Land.heads.size()
				site=site.fork
			pads[id]=pads.get(id,0)+1
			if not buildable.has(id) and w.placement_error("storage",t,0,-1,true).is_empty():
				buildable[id]=true
			check(absf(site.level-h)<.001,"Landing slope")
		for side in [Vector2i.RIGHT,Vector2i.UP,Vector2i.LEFT,Vector2i.DOWN]:
			if not item.y&Land.MOUTH and not Land.trails.has(t+side):
				check(not w.terrain_edge_allowed(t,t+side),"Escaped cut "+str(t))
	print("Surface max deviation ",maximum)
	check(maximum<.001,"Graphics and walking surface diverge")
	for i in Spurs.Trails.sites.size():
		var site:Dictionary=Spurs.Trails.sites[i]
		var start:Vector2i=Land.heads[i]
		var goal:Vector2i=(site.goal-Vector2i.ONE)/2
		var title:String=site.name
		var area:int=site.area
		check(area==[500,350,400,300,450,350][i],title+" terrace size")
		# Centre sampling and the inside margin lose a few cells along the rim.
		check(absf(pads[i]*4.-area)<area*.1,title+" usable landing area")
		check(buildable.has(i),title+" room for a store and its apron")
		var fork:Dictionary=site.fork
		if not fork.is_empty():
			var id:=i+Land.heads.size()
			var dest:Vector2i=(fork.goal-Vector2i.ONE)/2
			var origin:=goal if fork.from_pad else start
			var spur:=nav.get_id_path(origin,dest)
			check(absf(pads.get(id,0)*4.-fork.area)<fork.area*.1,fork.name+" area")
			check(buildable.has(id),fork.name+" buildable")
			check(fork.level!=site.level and (not fork.from_pad or (site.pickup and fork.level>site.level)),fork.name+" rise")
			check(not spur.is_empty() and not nav.get_id_path(dest,origin).is_empty(),fork.name+" footpath")
			check(nav.get_id_path(origin,dest,false,Land.Access.LIGHT).is_empty(),fork.name+" no driving")
			check(not nav.get_id_path(w.depot,dest).is_empty(),fork.name+" depot")
			var closest:=INF
			for t in spur:
				closest=minf(closest,fork.junction.distance_to(Vector2(t)*2.+Vector2.ONE))
			check(closest<5.,fork.name+" via junction")
			traveller.driving=false
			traveller.pushing=false
			traveller.cart_id=-1
			var parked:Dictionary={}
			if fork.from_pad:
				check(w.teleport(traveller,Definitions.tile_center(start)),fork.name+" pickup setup")
				parked=w.Carts.create(w,start,"pickup")
				parked.driver=traveller.id
				parked.fuel_metres=5000.
				traveller.driving=true
				traveller.cart_id=parked.id
				check(w.Carts.order(w,parked,origin,false),fork.name+" drive up")
				for minute in 150:
					w.Movement.advance(w,60.)
					if traveller.path.is_empty(): break
				check(Definitions.world_tile(traveller.position)==origin,fork.name+" park at the landing")
				w.Carts.release(w,parked)
			else:
				check(w.teleport(traveller,Definitions.tile_center(origin)),fork.name+" departure")
			check(w.command_move(traveller,dest,false),fork.name+" walking order")
			var duration:=ceili(spur.size()*2.83/(traveller.walking_speed()*.5*60.))+2
			for minute in duration:
				w.Movement.advance(w,60.)
				if traveller.path.is_empty(): break
			check(Definitions.world_tile(traveller.position)==dest,fork.name+" arrival")
			if not parked.is_empty():
				check(Definitions.world_tile(w.Carts.position(parked))==origin,fork.name+" pickup stays behind")
				w.frontier.carts.erase(parked)
			print(fork.name," signature ",hash(spur))
		var firs:=0
		var rocks:=0
		for prop:Vector4 in site.props:
			var anchor:=Vector2(prop.x,prop.z)
			var cut:=Spurs.Trails.field(anchor,i)
			check(cut.b<.01 and cut.a>.02,title+" gravel and landing clear")
			check(absf(Spurs.cut_height(anchor,cut)-prop.y)<.002,title+" anchored to the cut")
			if prop.w>0.: firs+=1
			else: rocks+=1
		check(firs>0 and rocks>0,title+" firs and boulders")
		check(site.walls.size()>0 and Land.same_climb(start,goal),title+" endpoints")
		var point:=Definitions.tile_center(goal)
		var pick=Elevation.raycast({},point+Vector3.UP*400.,Vector3.DOWN,Spurs.surface)
		check(pick!=null and absf(pick.y-site.level)<.02,title+" pick")
		var route:=nav.get_id_path(start,goal)
		check(route.size()>site.metres/3.5 and route.front()==start and route.back()==goal,title+" length")
		check(not nav.get_id_path(goal,start).is_empty(),title+" return")
		check(nav.get_id_path(start,goal,false,Land.Access.HEAVY).is_empty(),title+" lorry")
		var drive:=nav.get_id_path(start,goal,false,Land.Access.LIGHT)
		check(drive.is_empty()!=site.pickup,title+" pickup")
		if site.pickup:
			var descent:=nav.get_id_path(goal,start,false,Land.Access.LIGHT)
			check(not descent.is_empty() and turning_room(site,drive) and turning_room(site,descent),title+" turning clearance")
			print(title," pickup signature ",hash([drive,descent]))
		for j in range(1,route.size()):
			check(Land.same_climb(start,route[j]) and w.terrain_edge_allowed(route[j-1],route[j]),title+" step")
		# Closing a tile near the centre of a pad leaves room to go around.
		if route.size()>2:
			var obstacle:=route[-2]
			var mode:=Land.Access.LIGHT if site.pickup else Land.Access.FOOT
			var alternate:=nav.detour(start,goal,[obstacle],mode)
			check(not alternate.is_empty() and not alternate.has(obstacle) and w.walkable(obstacle),title+" temporary obstacle")
			check(nav.detour(start,goal,[obstacle],Land.Access.HEAVY).is_empty(),title+" lorry detour")
		var approach:=nav.get_id_path(w.depot,goal)
		check(not approach.is_empty() and approach.has(start) and approach.back()==goal,title+" route from depot")
		var back:=nav.get_id_path(goal,w.depot)
		check(not back.is_empty() and back.has(start) and back.back()==w.depot,title+" route back to depot")
		print(title," steps ",route.size()," depot ",approach.size()," signature ",hash([route,approach,back]))
		for kind in ["foot","wheelbarrow","pickup","cart","lorry"]:
			traveller.driving=false
			traveller.pushing=false
			traveller.cart_id=-1
			check(w.teleport(traveller,Definitions.tile_center(start)),title+" setup")
			var cart:Dictionary={}
			var permitted:bool=kind in ["foot","wheelbarrow"] or (site.pickup and kind!="lorry")
			if kind!="foot":
				cart=w.Carts.create(w,start,kind)
				traveller.cart_id=cart.id
				traveller.driving=true
				traveller.pushing=kind=="wheelbarrow"
				cart.driver=traveller.id
				cart.fuel_metres=5000.
				check(w.Carts.order(w,cart,goal,false)==permitted,title+" order "+kind)
			else:
				check(w.command_move(traveller,goal,false),title+" walking order")
			if permitted:
				for dest in [goal,start]:
					if dest==start: check(w.command_move(traveller,start,false),title+" descent "+kind)
					var limit:=ceili(route.size()*2.83/(traveller.walking_speed()*.5*60.))+2
					for minute in limit:
						w.Movement.advance(w,60.)
						if traveller.path.is_empty(): break
					check(traveller.path.is_empty() and Definitions.world_tile(traveller.position)==dest,title+" "+kind+" failed to reach "+str(dest)+" from "+str(traveller.position))
			else:
				check(not w.command_move(traveller,goal,false),title+" rejected "+kind)
			if not cart.is_empty(): w.frontier.carts.erase(cart)
	print("TRAILS ",checks," checks, ",errors," failures, native searches ",nav.native_searches)
	quit(1 if errors else 0)
