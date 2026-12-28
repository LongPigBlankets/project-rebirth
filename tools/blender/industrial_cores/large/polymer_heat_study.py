"""Polymer recovery layout study using the power block's existing assemblies."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from oil_bays import *
import heat_recovery as hr
from oil_services import run
from oil_synthesis_site import instance
from build_polymer_recovery import verify

OUT=ROOT/'art_source/industrial_cores/large/polymer/heat-recovery'
KEY='polymer_heat_recovery_g1'

def accumulators(m):
    # Two temperature buffers take the place of the power station's flue bridges.
    for i,y in enumerate((11.6,22.7)):
        m.group('Buffer '+str(i+1))
        k='oxide' if i==0 else 'fuelblue'
        x=-13.91
        h=17.4 if not i else 21.55
        hr.plinth(m,x,y,8.71,8.71)
        m.cyl(x,y,.49,3.55,1.99,'frame',56)
        vessel(m,x,y,.49,3.87,h,'jacket',k,legs=1.37)
        for z in (4.32,h-3.07):
            m.cyl(x,y,z,3.916,.73,k,64)
        for z in (2.34,6.31,10.3,14.29):
            collar(m,x,y,z,3.91,'steel',.139,18)
        run(m,[(x,y,h+.19),(x,y,h+2.4),(-7.51,y,h+2.4),(-7.51,15.4+8*i,h+2.4),(-2.83,15.4+8*i,h+2.4)],.45,k)
        run(m,[(x+3.59,y,4.65),(-8.43,y,4.65),(-8.43,14.1+8*i,4.65),(-3,14.1+8*i,4.65)],.31,'steel')
        for j in range(2):
            u=x-1.11+j*2.22
            m.box(u,y-3.74,2.7,.19,.44,h-5,'gun')
        m.box(x,y-3.95,2.96,1.12,.35,1.84,'steel',.07)
        for j in range(2):hr.dial(m,x-.25+.5*j,y-4.21,4.13,.19)
    # Keep the hot and cold mains above the walkways before they reach the drum.
    m.group('Insulated drum downcomer')
    run(m,[(-2,15.4,30.53),(-6.75,15.4,30.53),(-6.75,7.85,30.53),
           (-6.75,7.85,17.46),(12.35,7.85,17.46),(12.35,7.85,3.55),
           (12.35,0,3.55),(16.25,0,3.55)],.167,'oxide')
    m.roundpipe([(-2,15.4,30.53),(-6.75,15.4,30.53),(-6.75,7.85,30.53),
                 (-6.75,7.85,17.46),(12.35,7.85,17.46),(12.35,7.85,4.3)],.45,'jacket',.83)
    for z in (19,23.3,27.64):
        collar(m,-6.75,7.85,z,.54,'oxide',.27)
        m.beam((-6.75,7.85,z),(-3.6,12.11,z),.24,.24,'frame')
        m.beam((-6.75,7.85,z),(-3.6,12.11,z-2.25),.19,.19,'frame')
    for x in (-4,2,8.5):
        m.box(x,9.03,16.72,.26,2.96,.3,'frame')
        m.beam((x,7.86,16.73),(x,10.41,14.18),.23,.23,'frame')
        m.rod((x-.12,7.85,17.46),(x+.12,7.85,17.46),.515,'oxide',32)
    for z in (6.3,10.45,14.6):
        collar(m,12.35,7.85,z,.51,'oxide',.18)
        m.beam((12.35,7.85,z),(12.6,12.11,z),.22,.22,'frame')
        m.beam((12.35,7.85,z),(12.6,12.11,z-1.77),.165,.165,'frame')

def preheaters(m):
    m.group('Closed circuit / shell and tube exchangers')
    hr.plinth(m,-14,-4.09,7.85,17.14)
    for i,x in enumerate((-15.92,-12.08)):
        k='oxide' if not i else 'fuelblue'
        z=2.89
        for y in (-8.5,.32):
            m.box(x,y,.49,2.4,.65,1.72,'frame',.12)
            m.box(x,y,.49,2.85,1,.28,'gun')
        for a,b,r,col in [(-10.49,2.31,1.17,'jacket'),(-11.3,-10.45,1.18,k),(2.31,3.14,1.18,k)]:
            m.rod((x,a,z),(x,b,z),r,col,48)
        for y in (-11.3,-10.48,-8.5,-4.09,.32,2.31,3.14):
            hr.flange(m,x,y,z,1.18,'steel')
        # Separate shell and tube circuits return to the same buffer.
        for j in range(2):
            v=11.6+11.1*j
            h=6.5+i*1.79
            run(m,[(x,2.71-j*13.59,3.88),(x,2.71-j*13.59,h),
                   (x+(-2.4 if not i else 2.4)*j,2.71-j*13.59,h),
                   (x+(-2.4 if not i else 2.4)*j,v,h),(-13.91,v,h)] if j else
                [(x,2.71,3.88),(x,2.71,h),(x,v,h)],.255,k if not j else 'fuelblue')
        u=x+(-2.4 if not i else 2.4)
        for y in (-10.86,-4,3,9,16,22):
            hr.column_leg(m,u,y,h-.24,.18)
            hr.flange(m,u,y,h,.252,'steel')
        for y in (-7,-3,1):
            m.cyl(x,y,4.01,.182,.5,'steel')
            collar(m,x,y,4.47,.23,'gun',.13)
    run(m,[(-15.92,-11.2,2.89),(-15.92,-13.43,2.89),(-12.08,-13.43,2.89),(-12.08,-11.2,2.89)],.36,'inox')
    run(m,[(-15.92,3,2.89),(-15.92,4.67,2.89),(-12.08,4.67,2.89),(-12.08,3,2.89)],.36,'inox')

def loop(m):
    station(m,False,exposed=True)
    m.group('Hot and cool transfer loops')
    for i,k in enumerate(('oxide','fuelblue')):
        v=1.057*(1+i)
        x=13.22+1.75*i
        z=5.44+1.05*i
        u=10.18+1.23*i
        y=5.23+1.21*i
        run(m,[(16.25,v,3.55),(x,v,3.55),(x,v,z),(x,y,z),(u,y,z),(u,14.29,z)],.167,k)
        for t in (y,9.14,12.7):
            hr.column_leg(m,u,t,z-.17,.16)
            hr.flange(m,u,t,z,.167,'gun')
    m.group('Warm return to deaerator')
    run(m,[(16.25,-1.057,3.55),(13.42,-1.057,3.55),(13.42,-12.02,3.55),
           (13.42,-12.02,6.77),(13.42,-16.48,6.77),(2.77,-16.48,6.77)],.167,'oxide')
    for v in (-3.7,-7.4,-11.1):
        hr.column_leg(m,13.42,v,3.38,.2)
        hr.flange(m,13.42,v,3.55,.167,'steel')
    for u in (7.72,12.72):
        hr.column_leg(m,u,-16.48,6.6,.21)
    for y in (2.8,6.74):
        hr.column_leg(m,12.35,y,3.38,.182)
        hr.flange(m,12.35,y,3.55,.167,'gun')
    # Reroute the old outside intake to the fifth coupling through a covered trench.
    m.group('Make up and buried service trench')
    run(m,[(16.25,-2.114,3.55),(15.16,-2.114,3.55),(15.16,-5,3.55),(15.16,-5,.21)],.167,'boilerblue')
    for x,y,w,d in ((15.16,-16.68,1,23.94),(-.92,-29.02,33.21,1.06)):
        m.box(x,y,.11,w,d,.138,'gun')
        count=round(max(w,d)/1.08)
        for i in range(count):
            t=(i+.5)/count-.5
            m.box(x+(t*w if w>d else 0),y+(t*d if d>w else 0),.248,
                  (w/count if w>d else w)-.037,(d/count if d>w else d)-.037,.09,'galv')
    m.box(-17,-29.23,.11,1.44,1.52,1.11,'gun',.12)
    m.box(-17,-29.2,1.22,1.49,1.55,.117,'boilerblue')

def picture(sc,name,focus,look,width,size):
    camera(sc,name,focus,look,width,size)
    sc.camera=sc.objects[name]
    sc.render.resolution_x,sc.render.resolution_y=size
    sc.render.resolution_percentage=55 if 'draft' in sys.argv else 100
    sc.cycles.samples=3 if 'draft' in sys.argv else 7
    sc.render.filepath=str(OUT/(name+'.png'))
    bpy.ops.render.render(write_still=True)

def layout():
    OUT.mkdir(parents=True,exist_ok=True)
    PLAN.append(dict(id=KEY,grades=[[4]],plot=[40,60,40],motion='Circulation'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    m=Studio(KEY,1)
    floor(m,False)
    hr.tower(m)
    hr.exchangers(m)
    hr.water(m)
    # Shaft sleeves rotate on the horizontal feed pump axes.
    for i,x in enumerate((-2.72,.64)):
        y,z=-22.58+.655*.762,.49+1.14*.762
        m.group('Pump coupling %d'%i,(x,y,z))
        for j in range(6):
            a=tau*j/6
            m.rod((x+.45*cos(a),y-.126,z+.45*sin(a)),
                  (x+.45*cos(a),y+.126,z+.45*sin(a)),.059,'steel',12)
    hr.control_house(m)
    accumulators(m)
    preheaters(m)
    loop(m)
    tris=m.finish()
    steel()
    finish()
    coatings()
    finish_materials()
    sc=stage(m)
    sc['model']=KEY
    for name,pt in ports(KEY).items():
        marker=bpy.data.objects.new('Port_'+name,None)
        sc.collection.objects.link(marker)
        marker.location=pt
    bpy.context.view_layer.update()
    bounds=hr.bounds([o for o in sc.objects if o.get('assembly')])
    print('Layout',bounds,tris,flush=True)
    assert bounds[:2]==[[-20,20],[-30,30]] and bounds[2][1]<=40
    sc['footprint_m']=[40,60]
    sc['triangles']=tris
    if 'export' in sys.argv:
        save(OUT/'study.blend')
        return
    picture(sc,'Study',(0,0,12),(.53,-1,.8),82,(1536,1450))
    picture(sc,'Side',(0,0,11),(-1,-.67,.87),87,(1620,1320))

    sc.camera=sc.objects['Study']
    source=OUT/'study.blend'
    save(source)
    for grade in (1,2):mounted(source,grade)

def mounted(source,grade):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    sc=stage(None)
    tag='polymer' if grade==1 else 'polymer_g2'
    core=instance(sc,OUT.parents[1]/tag/(tag+'.blend'),'Polymer Works',(0,0,0))
    bay=instance(sc,source,'Heat recovery',(-40,-30,0))
    print('Core couplings',verify(bay,core),flush=True)
    picture(sc,'Plant' if grade==1 else 'Plant-G2',(-18,-3,12),(-.57,-1,1.31),154,(1630,1540))

if __name__=='__main__':layout()
