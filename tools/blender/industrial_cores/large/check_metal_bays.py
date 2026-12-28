"""Reopen standalone files and both core grades after the metal_bays.py build."""
import json
from pathlib import Path

import bpy

OUT = Path(__file__).resolve().parents[4] / 'art_source/industrial_cores/large/metals/attachments-g1'
DETAILS = {
    'smelting': ['Regenerative air heater 0', 'Regenerative air heater 1', 'Air blower / hot blast'],
    'steelmaking': ['Blow stand / tilting vessel', 'Water jacket / lance guide', 'Receiving ladle',
                    'Gravity feed / refractory continuation', 'Molten stream / receiving'],
    'wet_refining': ['Mixer settler / stage 3', 'Precipitation / jacket 1', 'Filter cake / divided discharge'],
    'electrolysis': ['Plating bath / solution', 'Plating lift / suspended ring rack', 'Cathode bridge / power festoons'],
}


ELECTRIC = {
    'smelting': ['Preheater / supports', 'Ladle carriage'],
    'steelmaking': ['LD converter / tilting shell', 'Ladle carriage', 'Receiving ladle'],
}


G2 = {
    **ELECTRIC,
    'wet_refining': ['Press head West','Press head East','Residue skip East','Precipitation / column 2'],
    'electrolysis': ['Plating bath / solution','Robot handler 3','Cathode North / Travelling bridge 7.41',
                     'Cathode South / Travelling bridge -6.17','Pulse rectifier 10.14'],
}


def check_line(sc,grade):
    # Test the swept envelope of the solid load against the original
    # hall, support columns, filters, silos, doors and pipework.
    from mathutils.bvhtree import BVHTree
    row,x,end=(23.70,-7.98,58.9) if grade==1 else (22.62,0.,42.22)
    def sweep(x1,x2,y1,y2,top):
        corners=[(u,v,h) for u in [x1,x2] for v in [y1,y2] for h in [1.24,top]]
        sides=[(0,1,3,2),(4,5,7,6),(0,2,6,4),(1,3,7,5),(0,1,5,4),(2,3,7,6)]
        return BVHTree.FromPolygons(corners,sides)
    paths=[sweep(a-.69,a+.69,19.52,row-.52,2.2) for a in [6.6,12.38]]
    paths.extend([sweep(x-.69,13.07,row-.55,row+.55,1.59),sweep(x-.55,x+.55,row,end,1.91)])
    assert 'Roller_dispatch' in sc.objects and 'Roller_merge' in sc.objects
    collisions=[]
    for ob in sc.collection.children['Metal Refinery G%d'%grade].objects:
        if ob.type!='MESH' or ob.name.startswith('Dispatch / roller'):continue
        assert not ob.name.startswith('Caster blank')
        if max(v[1] for v in ob.bound_box)<18 or min(v[2] for v in ob.bound_box)>2.2:continue
        shape=BVHTree.FromObject(ob,bpy.context.evaluated_depsgraph_get())
        for i,path in enumerate(paths):
            if shape.overlap(path):
                hits=shape.overlap(path)
                mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
                coords=[tuple(round(t,2) for t in mesh.vertices[j].co) for index,_ in hits for j in mesh.polygons[index].vertices]
                print(ob.name,i,[(min(p),max(p)) for p in zip(*coords)],flush=True)
                collisions.append((i,ob.name))
    assert not collisions,collisions
    print('Clear ingot route G%d'%grade,flush=True)


def check_route(sc,data):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    routes=data['flow']['channels']
    for label,points in routes.items():
        assert all(a[2]>b[2] for a,b in zip(points,points[1:])),label
    assert routes['Ladle run out'][-1]==[20,0,6.27]
    assert ('Chamber inlet' in routes)==(sc['model'].startswith('steelmaking'))
    assert sum(o.name=='Ladle carriage' for o in sc.objects)==1
    moving=sc.objects['Ladle carriage']
    stroke=sc.objects['LadleStroke'].location.z
    assert abs(stroke-data['flow']['stroke'])<.0001
    # Test the actual moving geometry at both limits and 11 intermediate
    # positions. The guide shoes and the incoming pours intentionally touch.
    def bvh(o,dz):
        return BVHTree.FromPolygons([o.matrix_world@v.co+Vector((0,0,dz)) for v in o.data.vertices],
                                    [p.vertices[:] for p in o.data.polygons])
    paths=[bvh(moving,-stroke*j/12) for j in range(13)]
    for o in sc.objects:
        if o.type!='MESH' or not o.get('assembly') or o==moving:continue
        if o.name.startswith(('Lift guides','Lower pour','Upper pour')):continue
        shape=bvh(o,0)
        assert not any(path.overlap(shape) for path in paths),(sc['model'],o.name)
    print(sc['model'],'lift clear, return levels', [round(p[2],3) for p in routes['Ladle run out']],flush=True)


def check(key,grade=1):
    folder=OUT.with_name('attachments-g%d'%grade)
    bpy.ops.wm.open_mainfile(filepath=str(folder / (key + '.blend')))
    sc = bpy.context.scene
    assert not list(bpy.data.libraries)
    assert sc.camera and sc.camera.name == key
    ports = [o for o in sc.objects if o.name.startswith('Port_')]
    data = json.loads((folder / (key + '.json')).read_text())
    if key in DETAILS:
        assert sc['tech_level'] == grade+3 and sc['grade'] == grade
        assert len(ports) == (6 if key in ('smelting','steelmaking') else 5)
        assert json.loads(sc['ports']) == data['ports']
        parts = (G2 if grade==2 else DETAILS)[key]
        if key in ELECTRIC:
            check_route(sc,data)
            if grade==1:
                assert data['bounds'][2][1]==45
                # Check shell rings on the saved mesh, excluding the plinth and bands.
                hearth=sc.objects['Blast furnace / brick hearth']
                shaft=sc.objects['Blast furnace / tapered stack']
                def diameter(obj,z):
                    xs=[v.co.x for v in obj.data.vertices if abs(v.co.z-z)<.0001]
                    return max(xs)-min(xs)
                width=diameter(hearth,2.38)
                assert abs(width-(12.4 if key=='smelting' else 7.76))<.001,width
                assert abs(diameter(shaft,37.87)/width-.544)<.001
                assert 'Blast furnace / sealed charging bell' in sc.objects
            else:
                assert data['geometry']['arc_height_m']==15
                assert sum(o.name.startswith('Twin EAF / shell') for o in sc.objects)==2
                assert ('LD converter / tilting shell' in sc.objects)==(key=='steelmaking')
    else:
        assert json.loads(sc['verified_mouths']) == data
        assert set(data) == set(DETAILS)
        assert len(ports) == 22
        for bay,series in data.items():
            assert len(series) == (6 if bay in ('smelting','steelmaking') else 5)
            assert max(c['max_delta_mm'] for c in series.values()) < .02
        groups=DETAILS.copy()
        if key=='attached_g2':groups.update(G2)
        parts = [k for group in groups.values() for k in group] + ['Molten channel / station']
        check_line(sc,sc['core_grade'])
    for label in parts:
        assert label in sc.objects and not sc.objects[label].hide_render, (key, label)
    print('Reopened', key, len(ports), 'ports', flush=True)


if __name__ == '__main__':
    for name in G2:
        check(name,2)
    for name in [*DETAILS, 'attached', 'attached_g2']:
        check(name)
