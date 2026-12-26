"""Geometric tests of the saved manufacturing core."""
import json
from mathutils import Vector

def validate_imports(sc,data,objects,frame,crane,separate):
    """Verify landing levels, free paths for loaded trays and the four couplings."""
    assert data['imports']==json.loads(sc['imports'])
    def clear(origin,axis,length,skip=()):
        for ob in objects:
            if ob.name.startswith(skip):continue
            inv=ob.matrix_world.inverted()
            hit,point,_,_=ob.ray_cast(inv@Vector(origin),inv.to_3x3()@Vector(axis),distance=length)
            assert not hit,(origin,axis,ob.name,ob.matrix_world@point)
    for s in (-1,1):
        wall=sc.objects['Perimeter / %d'%s]
        assert abs(max(v.co.x*s for v in wall.data.vertices)-20)<.001
        for y in (-30,30):
            for dy in (-1,0,1):
                for z in (1.67,2.57,3.42):
                    clear((20.2*s,y+dy,z),(-s,0,0),4.16)
    for i,x in enumerate((4.71,9.08),1):
        key='infeed_%d'%i
        assert data['imports'][key]==[x,-60,1.03]
        for kind,y,z in [('Import',-60,1.03),('Upper stop',-56,17.41),('Receiver',14,17.41)]:
            assert (sc.objects[kind+' / '+key].location-Vector((x,y,z))).length<.001
        source=sc.objects['Import / infeed %d'%i]
        lip=[v.co for v in source.data.vertices if abs(v.co.y+60)<.0001 and abs(v.co.z-1.03)<.0001]
        assert len(lip)==2 and abs(sum(v.x for v in lip)/2-x)<.001
        cage=sc.objects['Lift / cage %d'%i]
        deck=sc.objects['Lift / platform %d'%i]
        belt=sc.objects['Overhead / belt %d'%i]
        for ob in (cage,deck,belt):
            separate(frame,ob)
            for moving in crane:separate(moving,ob)
        through=[p for p in belt.data.polygons if p.area>160 and p.normal.z>.99]
        assert len(through)==2 and abs(max(p.center.z for p in through)-17.41)<.001
        points=[deck.matrix_world@deck.data.vertices[k].co for p in deck.data.polygons
                if deck.data.materials[p.material_index].name=='inox' for k in p.vertices]
        assert abs(max(p.z for p in points)-(1.03 if i==1 else 17.41))<.001
        assert abs(min(p.y for p in points)+57.707)<.01 and abs(max(p.y for p in points)+54.293)<.01
        # Three traces across a 2 m tray. Ignore the moving decks and the
        # sample cargo already modelled along the upper belt.
        for dx in (-1,0,1):
            for dy in (-1.1,0,1.1):
                clear((x+dx,-56+dy,1.06),(0,0,1),17.21,('Lift / platform',))
            for dh in (.1,.54,.91):
                clear((x+dx,-60.01,1.03+dh),(0,1,0),4.02)
                clear((x+dx,-56,17.41+dh),(0,1,0),74.46,('Overhead / belt',))
    print('Verified twin infeed and lift paths, 17.41 m conveyors, receiver openings and four wall slots')
