extends SceneTree
## Finds moving parts that pass through fixed parts or through each other. Called by module.py clearance; arguments: MODEL.glb SCRIPT.gd PREFIX CYCLE_SECONDS MOMENTS.
## Edges of every moving part are tested against the triangles of the rest, at moments spread over the cycle. Contacts are listed by place, with how many
## moments they last: a bearing or slide touches in all of them, a real clash usually in a few. Places are in Godot's axes, metres from the plot's middle.
func to(n:Node,top:Node) -> Transform3D:
	var t:=Transform3D.IDENTITY
	while n!=top: t=n.transform*t; n=n.get_parent()
	return t
func edges(faces:PackedVector3Array) -> Array:
	var e:={}
	for i in range(0,faces.size(),3):
		for j in 3:
			var a:=faces[i+j]; var b:=faces[i+(j+1)%3]
			if a.distance_to(b)>.05: e[[a,b] if str(a)<str(b) else [b,a]]=1
	return e.keys()
func _init() -> void: run.call_deferred()
func run() -> void:
	create_timer(100).timeout.connect(func(): print("TIMED OUT"); quit(1))
	var a:=OS.get_cmdline_user_args(); var m:Node3D=load(a[0]).instantiate(); var prefix:=a[2]; var cycle:=float(a[3]); var moments:=int(a[4])
	if a[1]!="-": m.set_script(load(a[1]))
	root.add_child(m)
	if m.has_method("fit"): m.fit()
	# Each group is one moving part, or "fixed" for all that never moves: its meshes, its edges and its triangles in its own space.
	var groups:={}
	for n in m.find_children("*_near","MeshInstance3D",true,false):
		var p:Node=n; var owner_:Node=m
		while p!=m:
			if str(p.name).begins_with(prefix): owner_=p; break
			p=p.get_parent()
		var id:="fixed" if owner_==m else str(owner_.name)
		if not groups.has(id): groups[id]={"node":owner_,"faces":PackedVector3Array()}
		var t:=to(owner_,m).affine_inverse()*to(n,m)
		for v in n.mesh.get_faces(): groups[id].faces.append(t*v)
	for id in groups:
		var g:Dictionary=groups[id]; g.tris=TriangleMesh.new(); g.tris.create_from_faces(g.faces); g.edges=edges(g.faces) if id!="fixed" else []
		var box:=AABB(g.faces[0],Vector3.ZERO)
		for v in g.faces: box=box.expand(v)
		g.box=box
	print("PARTS ",groups.keys())
	var hits:={}
	for i in moments:
		if m.has_method("run"): m.run(cycle/moments,true)
		elif m.has_method("pose"): m.pose(cycle*i/moments)
		for id in groups:
			if id=="fixed" or not groups[id].node.is_visible_in_tree(): continue
			for other in groups:
				# A pair of moving parts is tested once; a part and the one it hangs from are joined on purpose.
				if other==id or (other!="fixed" and (other<id or not groups[other].node.is_visible_in_tree())): continue
				if other!="fixed" and (groups[id].node.is_ancestor_of(groups[other].node) or groups[other].node.is_ancestor_of(groups[id].node)): continue
				var place:=to(groups[other].node,m) if other!="fixed" else Transform3D.IDENTITY
				var t:Transform3D=place.affine_inverse()*to(groups[id].node,m)
				if not (t*groups[id].box).intersects(groups[other].box): continue
				for e in groups[id].edges:
					var p:Vector3=t*e[0]; var q:Vector3=t*e[1]
					if not groups[other].box.intersects_segment(p,q): continue
					var h:Dictionary=groups[other].tris.intersect_segment(p,q)
					if h.is_empty(): continue
					var key:="%s | %s"%[id,other]; var at:=str((place*h.position).snapped(Vector3(.5,.25,.5)))
					if not hits.has(key): hits[key]={}
					if not hits[key].has(at): hits[key][at]={}
					hits[key][at][i]=1
	for key in hits: print("TOUCH ",key," | ","; ".join(hits[key].keys().map(func(at): return "%s x%d"%[at,hits[key][at].size()])))
	print("CLEARANCE ",moments," moments, ",hits.size()," pairs touch"); quit()
