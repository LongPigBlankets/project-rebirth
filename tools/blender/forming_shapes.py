"""Hollow horizontal process drums with real transverse stock slots (Godot coordinates)."""
import math
import bpy
from curved_shapes import segments, smooth

def drum_segments(radius,lod):
    return 8*math.ceil(segments(radius,lod,8 if lod=='far' else 16)/8)

def slotted_drum(b,surface,name,center,inner,outer,length,slot_y,slot_height,slot_width,material):
    x,y,z=center;n=drum_segments(outer,b.lod)
    vertices=[(x+r*math.cos(i*math.tau/n),y+r*math.sin(i*math.tau/n),zz)
              for zz in (z-length/2,z+length/2) for r in (inner,outer) for i in range(n)]
    faces=[]
    for i in range(n):
        j=(i+1)%n
        faces.extend([(i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),
                      (i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)])
    ob=surface(b,name,vertices,faces,material,False)
    cutter=b.box('Internal_slot_cutter',(x,slot_y,z),(outer*2+.20,slot_height,slot_width),material)
    mod=ob.modifiers.new('Real_stock_openings','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
    bpy.context.view_layer.objects.active=ob
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
    smooth(ob)
    ob['hollow_inner_radius']=inner;ob['stock_slot_height']=slot_height;ob['stock_slot_width']=slot_width
    return ob

def drum_saddle(b,surface,name,x,y,z,radius,width,material):
    n=drum_segments(radius,b.lod)
    angles=[i*math.tau/n for i in range(5*n//8,7*n//8+1)]
    arc=[(x+radius*math.cos(t),y+radius*math.sin(t)) for t in angles]
    cross=[(arc[0][0],0)]+arc+[(arc[-1][0],0)];k=len(cross)
    points=[(xx,yy,zz) for zz in (z-width/2,z+width/2) for xx,yy in cross]
    faces=[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
    ob=surface(b,name,points,faces,material,False)
    ob['support_contract']='Concave saddle matches drum polygon profile; two axial support stations'
    return ob
