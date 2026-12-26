"""Use the in-game goods meshes on the workshop fixtures, linked once per SKU."""
from collections import Counter
from math import pi
from pathlib import Path
import bpy
from mathutils import Vector

PROPS=Path(__file__).resolve().parents[4]/'assets/goods/props'

def place(m,good,x,y,z,width,depth,height,turn=0):
    """Fit a display unit uniformly within a fixture's clear space above its deck."""
    m.stock.append((good,x,y,z,width,depth,height,turn))

def install(m):
    meshes={}
    counts=Counter()
    triangles=0
    envelopes=[]
    for good,x,y,z,w,d,h,turn in m.stock:
        if good not in meshes:
            file='flexible_alloy_lod0' if good=='flexible_alloy' else 'loose_'+good
            bpy.ops.import_scene.gltf(filepath=str(PROPS/(file+'.glb')))
            ob,=bpy.context.selected_objects
            assert ob.type=='MESH' and ob.data.color_attributes.active_color
            meshes[good]=ob.data
            ob.data.name='Stock_'+good
        else:
            ob=bpy.data.objects.new(good,meshes[good])
            bpy.context.scene.collection.objects.link(ob)
        counts[good]+=1
        ob.name=f'Goods_{good}_{counts[good]:02}'
        ob['assembly']=True
        ob['catalog_good']=good
        # Imported cargo is ground aligned. Turn the long axis along the rack.
        assert abs(min(p[2] for p in ob.bound_box))<.001
        a,b,c=ob.dimensions
        if turn%2:a,b=b,a
        scale=min(w/a,d/b,h/c)
        ob.scale=(scale,)*3
        ob.rotation_mode='XYZ'
        ob.rotation_euler=(0,0,turn*pi/2)
        ob.location=(x,y,z)
        envelopes.append((ob,w,d,h))
        triangles+=len(ob.data.loop_triangles)
    bpy.context.view_layer.update()
    for ob,w,d,h in envelopes:
        for corner in ob.bound_box:
            p=ob.matrix_world.to_3x3() @ Vector(corner)
            assert abs(p.x)<=w/2+.001 and abs(p.y)<=d/2+.001 and -.001<=p.z<=h+.001,ob.name
    return triangles,dict(counts)
