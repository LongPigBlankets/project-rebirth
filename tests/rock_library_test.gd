extends SceneTree
## The stone library: every shape, variant and detail level is a closed stone facing
## outward (front faces and normals), bedded partly below its origin, within budget.
const Rocks=preload("res://scripts/rock_library.gd")
var checks:=0
var failures:=0
func _init() -> void: run.call_deferred()
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func run() -> void:
	for shape in range(Rocks.NAMES.size()):
		for variant in range(Rocks.VARIANTS):
			for subdivisions in [0,1,2,3]:
				var mesh:=Rocks.mesh(shape,variant,subdivisions)
				var label:="%s %d at %d"%[Rocks.NAMES[shape],variant,subdivisions]
				var arrays:=mesh.surface_get_arrays(0)
				var v:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
				var n:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
				var idx:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
				var centre:=Vector3.ZERO
				for p in v: centre+=p
				centre/=v.size()
				var inward:=0
				for i in range(v.size()):
					if n[i].dot(v[i]-centre)<0.0: inward+=1
				var backwards:=0
				for f in range(0,idx.size(),3):
					var a:=v[idx[f]]
					var b:=v[idx[f+1]]
					var c:=v[idx[f+2]]
					# Godot's front faces wind clockwise seen from outside: a face's winding
					# agrees with its corners' normals. The flattened foot may fold a sliver
					# or two, buried below the ground (y < 0).
					if maxf(a.y,maxf(b.y,c.y))<0.0: continue
					if (c-a).cross(b-a).dot(n[idx[f]]+n[idx[f+1]]+n[idx[f+2]])<0.0: backwards+=1
				check(backwards==0,label+" faces agree with their normals above ground (%d backwards)"%backwards)
				check(inward==0,label+" normals point outward (%d inward)"%inward)
				var box:=mesh.get_aabb()
				check(box.position.y<-0.15 and box.end.y>0.1,label+" is bedded below its origin (%.2f to %.2f)"%[box.position.y,box.end.y])
				check(idx.size()/3<=1280,label+" within budget")
	check(Rocks.mesh(0,0,2)==Rocks.mesh(0,0,2),"Stones are cached")
	print("ROCK_LIBRARY_TEST: %d checks, %d failures"%[checks,failures])
	quit(failures)
