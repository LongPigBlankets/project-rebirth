extends SceneTree
const Cable=preload("res://scripts/cables/cable_visual.gd")
var checks:=0
var failures:Array[String]=[]
func expect(ok:bool,label:String)->void:
	checks+=1
	if not ok:failures.append(label);push_error(label)
func support(grade:int,position:Vector3=Vector3.ZERO,angle:float=0)->Dictionary:
	return {"grade":grade,"transform":Transform3D(Basis(Vector3.UP,angle),position)}
func triangles(root:Node3D)->int:
	var total:=0
	for node in root.get_children():
		if node is MeshInstance3D:
			for i in node.mesh.get_surface_count():total+=node.mesh.surface_get_arrays(i)[Mesh.ARRAY_INDEX].size()/3
	return total
func _init()->void:
	for kv in [.001,10.0,99.999]:
		expect(Cable.underground_error(kv).is_empty(),"Underground accepts below 100kV")
		var route:=Cable.create_underground([Vector3(0,-1,0),Vector3(5,-1,0),Vector3(5,-1,5)],kv)
		expect(route!=null,"Create low voltage underground")
		if route:
			expect(not route.visible,"Overlay hidden by default")
			expect(route.get_meta("route_points")[1]==Vector3(5,-1,0),"Sharp vertex retained")
			expect(route.get_child(0).get_aabb().position.y<-.97,"Underground depth retained")
			expect(route.get_child(0).material_override.emission_enabled,"Underground light thread")
			route.free()
	for kv in [100.0,100.001,400.0,800.0,0.0,-1.0,INF,NAN]:
		expect(not Cable.underground_error(kv).is_empty(),"Invalid or high voltage denied")
		expect(Cable.create_underground([Vector3(0,-1,0),Vector3(2,-1,0)],kv)==null,"Cannot construct forbidden route")
	for points in [[],[Vector3.ZERO],[Vector3.ZERO,Vector3.ZERO],[Vector3.ZERO,Vector3(NAN,0,0)],[Vector3.ZERO,"bad"]]:
		expect(Cable.create_underground(points,10)==null,"Malformed route denied")
	for grade in [1,2,3,4]:
		for rotation in range(4):
			var angle:=rotation*PI/2;var start:=Vector3(5,0,8)
			var end:=start+Vector3(0,2,36).rotated(Vector3.UP,angle)
			var a:=support(grade,start,angle);var b:=support(grade,end,angle)
			var previous:=9999999
			for lod in ["near","medium","far"]:
				var result:=Cable.create_overhead(a,b,lod)
				expect(result!=null,"Create overhead %s G%d"%[lod,grade])
				if result==null:continue
				var anchors:Array=Cable.contract().pylons[str(grade)].anchors
				expect(result.get_meta("wire_count")==anchors.size(),"One wire per anchor")
				var paths:Array=result.get_meta("paths")
				for i in paths.size():
					var path:Array=paths[i].points;var p:Array=anchors[i].position_m;var local:=Vector3(p[0],p[1],p[2])
					expect(path[0].distance_to(a.transform*local)<.0001,"Exact start clamp")
					expect(path[-1].distance_to(b.transform*local)<.0001,"Exact end clamp")
					var middle:int=path.size()/2;var t:=float(middle)/(path.size()-1)
					expect(path[middle].y<path[0].lerp(path[-1],t).y,"Downward sag")
					var clear:=true
					for point in path:
						if not point.is_finite() or point.y<1:clear=false
					expect(clear,"Example ground clearance and finite samples")
				for i in paths.size():
					for j in range(i+1,paths.size()):
						var separate:=true
						for k in paths[i].points.size():
							if paths[i].points[k].distance_to(paths[j].points[k])<=paths[i].radius+paths[j].radius:separate=false
						expect(separate,"Parallel wires do not touch")
				var count:=triangles(result);expect(count<previous,"LOD reduction");previous=count
				expect(result.get_child_count()<=2,"Batched cable geometry")
				expect(not result.get_child(0).material_override.emission_enabled,"Overhead black without glow")
				for node in result.get_children():
					var arrays:Array=node.mesh.surface_get_arrays(0);var all_finite:=true
					for v in arrays[Mesh.ARRAY_VERTEX]:
						if not v.is_finite():all_finite=false
					expect(all_finite,"Finite mesh vertices")
					expect(arrays[Mesh.ARRAY_TEX_UV].size()==arrays[Mesh.ARRAY_VERTEX].size(),"UVs for every vertex")
				result.free()
	for pair in [[support(1),support(2,Vector3(0,0,30))],[support(2),support(2,Vector3(20,0,30))],[support(2),support(2,Vector3(0,0,30),PI)],[support(2),support(2)], [{},support(2)]]:
		expect(not Cable.overhead_error(pair[0],pair[1]).is_empty(),"Invalid support route rejected")
		expect(Cable.create_overhead(pair[0],pair[1])==null,"Invalid route cannot produce geometry")
	var scaled:=support(2,Vector3(0,0,30));scaled.transform.basis=Basis.IDENTITY.scaled(Vector3(2,2,2))
	expect(Cable.create_overhead(support(2),scaled)==null,"Scaled supports denied")
	var report:={"checks":checks,"failures":failures,"scope":"Visual helper, endpoint and route validation; electricity simulation and player placement are not wired yet."}
	var args:=OS.get_cmdline_user_args()
	if not args.is_empty():
		DirAccess.make_dir_recursive_absolute(args[0].get_base_dir())
		var f:=FileAccess.open(args[0],FileAccess.WRITE);f.store_string(JSON.stringify(report,"  "))
	print("CABLE_TEST ",checks," checks; ",failures.size()," failures");quit(0 if failures.is_empty() else 1)
