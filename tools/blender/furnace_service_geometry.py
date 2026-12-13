"""Joined service geometry, executed in the furnace builder's helper namespace.

Channels have one floor and a continuous inset rim, with only declared mouths
open. Pipe branches are unioned before bores are cut: no hidden end discs or
intersecting tube skins remain at a tee.
"""
def closed_mesh_check(ob):
 bm=bmesh.new();bm.from_mesh(ob.data)
 assert all(e.is_manifold for e in bm.edges),(ob.name,'Non-manifold service mesh',[(tuple(e.verts[0].co),len(e.link_faces)) for e in bm.edges if not e.is_manifold][:12])
 remaining=set(bm.verts);components=0
 while remaining:
  todo=[remaining.pop()];components+=1
  while todo:
   v=todo.pop()
   for e in v.link_edges:
    other=e.other_vert(v)
    if other in remaining:remaining.remove(other);todo.append(other)
 assert components==1,(ob.name,'Disconnected service mesh',components)
 bm.free()

def channel_network(b,name,outline,open_edges,height,m=None,wall=.065,rise=.32):
 from mathutils.geometry import tessellate_polygon
 # Orient the perimeter counter-clockwise in the horizontal X/Z plane.
 pts=[Vector((x,z)) for x,z in outline];n=len(pts)
 area=sum(pts[i].x*pts[(i+1)%n].y-pts[(i+1)%n].x*pts[i].y for i in range(n))
 assert area>0,(name,'Expected CCW perimeter')
 inner=[]
 for i,p in enumerate(pts):
  a=(p-pts[i-1]).normalized();d=(pts[(i+1)%n]-p).normalized()
  na=Vector((-a.y,a.x));nd=Vector((-d.y,d.x))
  wa=0 if (i-1)%n in open_edges else wall;wd=0 if i in open_edges else wall
  det=na.x*nd.y-na.y*nd.x
  if abs(det)<1e-6:offset=na*max(wa,wd)
  else:offset=Vector(((wa*nd.y-na.y*wd)/det,(na.x*wd-wa*nd.x)/det))
  inner.append(p+offset)
 verts=[];faces=[]
 def ring(points,dy):
  start=len(verts);verts.extend((p.x,height(p.x,p.y)+dy,p.y) for p in points);return start
 bottom=ring(pts,0);outer_top=ring(pts,rise);inner_top=ring(inner,rise);floor=ring(inner,.08)
 def fill(points,offset,reverse=False):
  flat=[Vector((p.x,p.y,0)) for p in points]
  for tri in tessellate_polygon([flat]):
   ids=[offset+(q if isinstance(q,int) else next(i for i,v in enumerate(flat) if (v-q).length<1e-7)) for q in tri]
   faces.append(tuple(reversed(ids)) if reverse else tuple(ids))
 fill(pts,bottom,True);fill(inner,floor)
 for i in range(n):
  j=(i+1)%n
  if i in open_edges:
   # Only the floor thickness closes the mouth; no wall across the waterway.
   faces.append((bottom+i,bottom+j,floor+j,floor+i))
   faces.extend([(bottom+i,floor+i,inner_top+i,outer_top+i),(bottom+j,outer_top+j,inner_top+j,floor+j)])
  else:
   faces.extend([(bottom+i,outer_top+i,outer_top+j,bottom+j),
                 (outer_top+i,inner_top+i,inner_top+j,outer_top+j),
                 (inner_top+i,floor+i,floor+j,inner_top+j)])
 ob=surface(b,name,verts,faces,m or refractory)
 # Tessellation preserves exact shared indices; weld the occasional collinear
 # mouth corner before checking a single, closed lining volume.
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6)
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(ob.data);bm.free()
 closed_mesh_check(ob)
 ob['service_geometry']='continuous open channel; welded floor and rim'
 check(True,name+' single manifold lining '+b.lod)
 return ob

def pipe_network(b,name,routes,r,m,hollow=False,bend=None,radii=None):
 """Routes meet on shared centrelines; each result is one joined component."""
 radii=radii or [r]*len(routes)
 bend=bend or max(r*3,.16)
 paths=[rounded_path(p,bend,lod_pick(b,6,3,2)) for p in routes]
 sides=lod_pick(b,16,12,8) if r>=.1 else lod_pick(b,12,8,6)
 def combine(objects,operation='UNION',base=None):
  result=base or objects.pop(0)
  for other in objects:
   bpy.context.view_layer.update();bpy.context.view_layer.objects.active=result
   mod=result.modifiers.new('Joined_service_'+operation,'BOOLEAN');mod.operation=operation;mod.solver='EXACT';mod.object=other;mod.use_self=True;mod.use_hole_tolerant=True
   bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(other,do_unlink=True)
  return result
 outer=combine([lean_tube(b,name if i==0 else name+'_join',p,radii[i],sides,m) for i,p in enumerate(paths)])
 if hollow:
  wall=max(.012,min(.04,r*.18));bores=[]
  for p in paths:
   p=[Vector(q) for q in p]
   # Extend only free mouths; at tees the extension stays inside the header.
   p[0]-=(p[1]-p[0]).normalized()*.015;p[-1]+=(p[-1]-p[-2]).normalized()*.015
   bores.append(lean_tube(b,name+'_bore',p,r-wall,sides,m))
  bore=combine(bores);combine([bore],'DIFFERENCE',outer)
 bm=bmesh.new();bm.from_mesh(outer.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(outer.data);bm.free()
 closed_mesh_check(outer)
 outer['service_geometry']='unioned branches'+('; continuous bore' if hollow else '')
 check(True,name+' connected manifold mesh '+b.lod)
 return outer
