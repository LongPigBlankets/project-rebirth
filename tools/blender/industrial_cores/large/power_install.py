"""Game exports and four removable returns. The host file stays independent of bay occupancy."""
import runpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from turbine_block import *
from check_turbine_block import tree,ring

def bridge(m,sign,north,level=EXIT):
    y0=30 if north else -30
    y=ROWS[1 if north else 0]
    high=(17.97 if level==EXIT else 22.65) if sign<0 else level
    join(m,20*sign,y0,level,-sign)
    if north:
        # Long runs stay outside the tanks. The west run climbs before crossing
        # the two original turbine ducts and the chimney inspection platform.
        x=17.71*sign
        m.roundpipe([(19.9*sign,30,level),(x,30,level),(x,24,level),
                     (x,9,high),(x,y,high),(10.7+2.02*sign,y,high)],R,'silver',2.45)
        for v in (26,23,20,17,14,11,8,5):
            h=level+max(0,min(1,(24-v)/15))*(high-level)
            if high==level or v in (26,5):
                m.ring(x,v,h,R+.018,.052,'steel','Y',36)
        for v in (25.5,6.5):
            h=level if v>20 else high
            for d in SIDES:
                u=x+1.53*d+(.4*sign if sign<0 else 0)
                if level==EXIT: m.box(u,v,.11,.576,.676,.323,'concrete')
                base=.421 if level==EXIT else (EXIT if v>20 or sign>0 else 17.97)-R-.17
                m.box(u,v,base,.215,.24,h-R-base-.19,'gun')
                m.beam((u,v,h-R-2.4),(x+d*.46,v,h-R-.24),.176,.17,'steel')
            m.box(x,v,h-R-.238,3.53,.394,.264,'steel')
            m.ring(x,v,h,R+.017,.075,'gun','Y',36)
    else:
        m.rod((-19.9,-30,level),(-19.46,-30,level),R,'silver',48)
        swept(m,(-19.46,-30,level),(-12.78,y,level))
        swept(m,(-12.78,y,level),(-2.23,y,high),True)
        m.rod((-2.23,y,high),(8.69,y,high),R,'silver',48)
    if sign<0:
        for u in [-13.2,-10,-7,-4,-1,2,5]:
            if north or u>=-1:
                m.rod((u-.06,y,high),(u+.06,y,high),R+.064,'steel',40)
        # Frame bears on the original steel bent over the gap between trains.
        for d in SIDES:
            base=9.46 if level==EXIT else 17.97-R-.34
            m.box(-3,y+1.74*d,base,.291,.291,high-R-base-.23,'graphite')
            m.beam((-3,y+d*1.74,high-R-1.97),(-3,y+d*.51,high-R-.28),.143,.143,'gun')
        m.box(-3,y,high-R-.357,.423,4.01,.361,'steel')
    # Form the mouth into the vertical shell, under a lagged joint.
    end=10.7+sign*2.28
    m.rod((end,y,high),(10.7+sign*1.33,y,high),R,'silver',48)
    m.rod((end,y,high),(end+sign*.138,y,high),R+.124,'gun',48)

def returns():
    PLAN.append(dict(id='returns',grades=[[3]],plot=[40,120,40],motion='Fixed'))
    m=Studio('returns',1)
    adapter(m)
    for key in ['Return / raised offset','Return / stack saddle']:
        src=m.parts.pop(key)
        m.group('ReturnES')
        offset=len(m.m.vertices)
        m.m.vertices.extend(src.vertices)
        m.m.faces.extend(tuple(offset+i for i in f) for f in src.faces)
        m.m.finishes.extend(src.finishes)
    for name,sign,north in [('EN',1,True),('WN',-1,True),('WS',-1,False)]:
        m.group('Return'+name)
        bridge(m,sign,north)
    m.finish()
    sc=bpy.context.scene
    sc['model']='returns'
    save(OUT/'returns.blend')
    host=library(CORE,lambda n:True)
    bank=library(BLOCK,lambda n:n in ('Block / utility station','Block / exhaust outlet'))
    routes={}
    for name in ('ES','EN','WS','WN'):
        sign=1 if name[0]=='E' else -1
        y=-30 if name[1]=='S' else 30
        station='Transfer station / '+('east' if sign>0 else 'west')+('_south' if y<0 else '_north')
        ob=sc.objects['Return'+name]
        matrix=Matrix.Translation(Vector((40*sign,y,0)))@Matrix.Rotation(0 if sign>0 else pi,4,'Z')
        for i in range(-2,4):
            exhaust=i==3
            p=Vector((20*sign,y if exhaust else y+i*1.057,EXIT if exhaust else 1.52))
            r,n=(R+.179,48) if exhaust else (.296,24)
            face=ob if exhaust else next(o for o in host if o.name==station)
            a=ring(face,Matrix.Identity(4),p,r,n,sign)
            partner=next(o for o in bank if o.name==('Block / exhaust outlet' if exhaust else 'Block / utility station'))
            b=ring(partner,matrix,p,r,n,-1)
            assert max(min((u-v).length for v in b) for u in a)<.0001
        routes[name]=tree(ob)
    touches={name:set() for name in routes}
    for item in host:
        if item.type!='MESH' or item.name=='Ground': continue
        t=tree(item)
        for name,route in routes.items():
            if route.overlap(t):
                touches[name].add(item.name)
    for name,route in routes.items():
        y='1.3' if name.endswith('N') else '-34.2'
        expected={'Exhaust chimney '+y}
        if name.startswith('W'): expected.add('Exhaust transition -8.4 '+y)
        assert touches[name]==expected,(name,touches[name])
        for peer,t in routes.items():
            if name!=peer: assert not route.overlap(t),(name,peer)
    print('Verified 24 flange pairs and four separate exhaust routes')

def export(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    runpy.run_path(str(Path(__file__).resolve().with_name('export_core.py')))

def expanded():
    bpy.ops.wm.open_mainfile(filepath=str(ASSEMBLY))
    sc=bpy.context.scene
    source=sc.objects['East south block']
    for x,y in [(-40,-30),(-40,30),(40,30)]:
        obj=source.copy()
        sc.collection.objects.link(obj)
        obj.location=(x,y,0)
        if x<0: obj.rotation_euler.z=pi
    for obj in library(OUT/'returns.blend',lambda n:n in ('ReturnWN','ReturnWS','ReturnEN')):
        sc.collection.objects.link(obj)
    view(sc,'expanded',(0,0,5),(.53,-1,1.57),179,(2340,2030))
    sc.cycles.samples=6
    sc.render.filepath=str(OUT/'expanded.png')
    bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    if 'expanded' in sys.argv:
        expanded()
    elif 'export' in sys.argv:
        for path in (CORE,BLOCK,OUT/'returns.blend'):
            export(path)
    else:
        build()
        returns()
