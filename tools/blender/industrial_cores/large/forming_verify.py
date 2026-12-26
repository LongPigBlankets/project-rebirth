"""Verify the mounted animation, transfer opening and shelf contacts in saved Blender data."""
import bpy
import json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sc=bpy.context.scene
obj=sc.objects
assert sc['model']=='manufacturing_with_forming'
root=obj['West north']
port=obj['Port_transfer'].matrix_world.translation
assert (port-obj['Station_west_north'].matrix_world.translation).length<.0001

for good in ('wire','flexible_alloy'):
    stock=[o for o in root.children if o.get('catalog_good')==good]
    assert len(stock)==18 and len({o.data for o in stock})==1
    for ob in stock:
        assert ob.data.color_attributes.active_color
        pts=[ob.matrix_world@Vector(p) for p in ob.bound_box]
        assert all(-59.35<p.x<-52.16 and 0<p.y<42 for p in pts)
        z=min(p.z for p in pts)
        assert min(abs(z-d) for d in [.629,2.32])<.0001

def surface(ob):
    verts=[ob.matrix_world@v.co for v in ob.data.vertices]
    return BVHTree.FromPolygons(verts,[p.vertices[:] for p in ob.data.polygons])

# The roller tops touch the underside of a tray by design. Test the hollow
# through the frame with the real shaft meshes, including their widest collars.
station=surface(obj['Transfer station / west_north'])
run=surface(obj['Side transfer'])
guides=surface(obj['Discharge guides'])
end=[]
gap=100.
for frame in range(1,sc.frame_end+1):
    sc.frame_set(frame)
    a,b=[obj[f'Carrier {i}'].matrix_world.translation for i in range(2)]
    gap=min(gap,b.x-a.x-6.324)
    assert gap>.89
    for i,carrier in enumerate((a,b)):
        shaft=obj[f'Shop {i:02d} / Finished shaft']
        center=shaft.matrix_world.translation
        if frame>=(128 if i==0 else 89):
            assert (center-carrier-Vector((0,0,.804))).length<.0001
            moving=surface(shaft)
            for fixed in (station,run,guides):
                assert not moving.overlap(fixed),(frame,i)
    if frame==sc.frame_end:
        assert a.x+3.162<port.x<b.x<port.x+3.84-3.162
        end=[round(v.x-port.x,4) for v in (a,b)]
checks=dict(frames_checked=sc.frame_end,minimum_tray_separation_m=round(gap,4),
            final_tray_offsets_from_port_m=end,shelf_contacts=36,loaded_shaft_collisions=0)
print('Animation checks',checks)
Path(bpy.data.filepath).with_name('motion-checks.json').write_text(json.dumps(checks,indent=2)+'\n')
