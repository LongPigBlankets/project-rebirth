"""Fit the existing power and refinery equipment kits to 40 × 60 m bay foundations."""
import sys,runpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from turbine_block import *
from power_install import bridge
from heat_recovery import BRIDGES, OUT as HEAT, pad, control_house, column_leg
from equipment import column, drumfield, cooling, silo, ring_walk, fan
from check_turbine_block import bounds
from envelope import open_wall,flat_seams


OUT=CORE.parent/'extensions'
def port(m,x,z,r,k):
    m.rod((x,-30,z),(x,-29.94,z),r,'black',32)
    flange(m,x,-29.838,z,r,'steel')
    m.rod((x,-29.79,z),(x,-28.63,z),r+.043,k,32)
    m.box(x,-29.31,.11,.56,.42,z-r-.144,'gun')

def steam(m):
    floor(m)
    station(m)
    for x in TRAINS:
        bearings(m,x)
        generator(m,x)
        walk(m,x)
        m.group('Steam chest %g'%x)
        # High-pressure inlet and opposed, expanding low-pressure shells.
        for a,b,r,t,k in [(-19.8,-17,1.33,1.49,'navy'),(-17,-11,1.49,2.46,'ocean'),
                          (-11,-9.6,2.46,2.52,'steel'),(-9.6,-6.1,3.09,1.88,'casing'),
                          (-6.1,-3.2,1.88,3.09,'casing'),(-3.2,.4,3.09,3.09,'ocean'),
                          (.4,1.75,2.82,1.32,'steel')]:
            casing(m,x,0,a,b,r,t,k)
        for y in (-15.7,-13.36):
            m.roundpipe([(x,y,5),(x,y,9.21),(x+2.2,y,9.21),(x+2.2,-5.94,9.21),(x,-5.94,9.21),(x,-5.94,5.81)],.47,'silver',.84)
            collar(m,x,y,7.54,.61,'gun')
        m.roundpipe([(x,-25,3.08),(x,-21.65,3.08),(x,-21.65,H),(x,-19.37,H)],.55,'silver')
        for y in (-23.2,-20.62):
            flange(m,x,y,3.08 if y<-22 else H,.55,'steel')
        m.roundpipe([(x,-1.3,2.13),(x+.94,-1.3,1.26),(x+.94,-22.87,1.05),(x+.94,-23.6,1.05)],.295,'steel')
        cooling(m,x,23.73,2,2,6.61)
    m.group('Steam and condensate')
    port(m,-5,3.08,.53,'railred')
    port(m,5,1.05,.34,'returnorange')
    for y,z,x,a,b,r in [(-25,3.08,-5,TRAINS[0],TRAINS[1],.55),(-23.6,1.05,5,TRAINS[0]+.94,TRAINS[1]+.94,.295)]:
        m.rod((a,y,z),(b,y,z),r,'silver',36)
        m.rod((x,-29.45,z),(x,y,z),r,'silver',36)
        for u in (-5,0,5):
            column_leg(m,u,y,z-r,.19)
    for s in SIDES:
        x=s*15
        drumfield(m,x,13,1)
        rack(m,x,-19,6,4.9,3)
        pump(m,x,-22)
    return {'steam_in':(-5,-30,3.08),'hot_water_out':(5,-30,1.05)}

def filter_hall(m):
    m.group('Filter hall / foundation')
    plinth(m,0,22.1,36.4,14.65)
    for s in SIDES:
        open_wall(m,s,17.84*s,15,29.2,.49,8.42,'brick',
                  [(v,3.1,3.72,3.86,5,5) for v in (17.41,22.1,26.79)])
        m.group('Filter hall / clad service floor')
        m.box(17.84*s,22.1,8.42,.33,14.3,3.23,'zinc')
        for i in range(73):m.box(18.03*s,15+.196*i,8.42,.078,.064,3.23,'galv')
        for y in (15,19.79,24.4,29.2):
            m.box(s*18.02,y,.48,.23,.28,11.24,'frame')
        x=18.26*s
        m.roundpipe([(17.66*s,28.61,11.82),(x,28.61,11.82),(x,28.61,.63),(x+s*.55,28.61,.22)],.116,'steel')
        for h in range(1,12,2):m.box(x,28.61,h,.46,.31,.08,'gun')
    for y in (15,29.2):
        open_wall(m,0,y,-17.84,17.84,.49,8.42,'brick',
                  [(x,3.1,4.57,3.86,6,5) for x in (-14.7,-8.8,8.8,14.7)])
        m.group('Filter hall / headers')
        m.box(0,y,8.42,35.76,.32,3.23,'zinc')
        for i in range(178):m.box(-17.76+.2*i,y+(.19 if y>20 else -.19),8.42,.056,.08,3.23,'silver')
        for i in range(-3,4):m.box(5.89*i,y,.5,.32,.51,11.24,'frame')
        for h in (8.26,11.46):m.box(0,y,h,36.04,.49,.19,'frame')
    m.box(0,22.1,11.65,36.47,14.75,.308,'concrete')
    flat_seams(m,0,22.1,11.96,36.32,14.65)
    for y in (14.82,29.39):m.box(0,y,11.97,36.42,.16,.18,'steel')
    for x in (-18.16,18.16):m.box(x,22.1,11.97,.16,14.71,.18,'steel')
    cage(m,17.77,14.46,.16,12.11)
    for x in (-5.5,5.5):
        m.box(x,22.1,11.98,3.83,3.83,.51,'gun')
        fan(m,x,22.1,13.06)
    for y,h in [(18.87,15),(25.52,25)]:
        for x in (-11.87,0,11.87):
            m.group('Hall flue %g %g'%(x,h))
            m.cyl(x,y,11.96,2.48,.46,'concrete',48)
            m.cyl(x,y,12.42,2.17,1.55,'graphite',48,1.59)
            collar(m,x,y,12.58,2.19,'steel',.17,20)
            for j in range(12):
                a=j*pi/6
                m.rot(x+1.98*cos(a),y+1.98*sin(a),13.05,.49,.116,.81,'steel',(0,0,a))
            z=12+h
            m.cyl(x,y,13.97,1.59,h-2.24,'jacket',48,1.24)
            for j in range(14,z-1,2):
                r=1.59-.35*(j-13.97)/(h-2.24)
                m.cyl(x,y,j,r+.036,.073,'steel',48)
            for j in (0,2):
                a=z-1.74-j*1.61
                m.cyl(x,y,a,1.605-.35*(a-13.97)/(h-2.24),1.52,'railred',48,1.605-.35*(a+1.52-13.97)/(h-2.24))
            m.cyl(x,y,z-.31,1.24,.032,'black',48)
            for j in range(48):
                a=j*tau/48
                m.rot(x+1.227*cos(a),y+1.227*sin(a),z-.16,.104,.164,.32,'gun',(0,0,a))
            m.ring(x,y,z-.06,1.264,.06,'steel','Z',48)
            m.cyl(x,y,z-.13,1.19,.016,'bore',48)
            ring_walk(m,x,y,z-6,1.445,1.04,.22)
            cage(m,x-2.09,y,12.02,z-6)
            for b in range(13,z-6,3):m.box(x-1.79,y,b,.7,.141,.083,'steel')

def treatment(m,standalone=False):
    pad(m)
    if not standalone:station(m)
    control_house(m)
    # Two packed wash towers, rear solvent regenerator and wet gas coolers.
    for x,h in [(-7,27),(7,32)]:
        column(m,x,0,3.72,h,[5,11,17,23],'peacock')
        scrubber(m,x,10.43,3.18,20.8,'enamel')
        m.group('Wash circuit %g'%x)
        m.roundpipe([(x,0,h+2.21),(x,0,h+4.41),(x,10.43,h+4.41),(x,10.43,20.41)],.667,'silver',1.41)
        for v in (3,6,8.6):
            flange(m,x,v,h+4.41,.667,'steel')
        for v in (5.89,):
            for s in SIDES:column_leg(m,x+s*1.08,v,h+3.84,.22)
            m.box(x,v,h+3.51,2.67,.36,.27,'frame')
        for s in SIDES:
            m.roundpipe([(x+s*2.6,0,3.1),(x+s*5.92,0,3.1),(x+s*5.92,10.43,3.1),(x+s*2.4,10.43,3.1)],.33,'blue',.74)
            for v in (2,7,9.72):column_leg(m,x+s*5.92,v,2.8,.17)
        pump(m,x,-8.11)
    m.group('Flue supply')
    if standalone:
        port(m,-17,3.2,.77,'graphite')
        m.roundpipe([(-17,-29.63,3.2),(-17,-8,3.2),(-17,-8,EXIT),(-17,0,EXIT),(-13.48,0,EXIT)],.77,'silver',1.7)
        for v,h in [(-26,3.2),(-19,3.2),(-12,3.2),(-4,EXIT)]:
            column_leg(m,-17,v,h-.77)
            flange(m,-17,v,h,.77,'gun')
    else:
        join(m,-20,0,EXIT,1)
        m.rod((-19.8,0,EXIT),(-13.5,0,EXIT),R,'silver',48)
        support(m,-17.4,EXIT,2.884)
    m.roundpipe([(-13.51,0,EXIT),(-12.33,0,EXIT),(-12.33,0,8),(-10,0,8)],R,'silver',1.2)
    m.rod((-4,0,8),(4,0,8),1.1,'inox',48)
    for x in (-7,7):
        m.rod((x,12.9,9.96),(x,15.34,9.96),.92,'inox',40)
        flange(m,x,14.26,9.96,.92,'gun')
    filter_hall(m)
    drumfield(m,-9.12,-19.17,3)
    rack(m,.21,-21,10,6.11,4)
    silo(m,4,-18.9,2.84,9.37,'ivory','carbon')
    m.group('Product headers')
    for x,z,r,k,v in [(-9,.8,.38,'carbon',-19),(3,1.05,.52,'graphite',-18.8)]:
        port(m,x,z,r,k)
        m.roundpipe([(x,-29.5,z),(x,v,z),(x,v,2.25)],r,'steel')
        for y in (-28,-26.3):m.box(x,y,.11,.29,.32,z-r-.11,'frame')
    ports={'co2_out':(-9,-30,.8),'exhaust_out':(3,-30,1.05)}
    if standalone:ports['exhaust_in']=(-17,-30,3.2)
    return ports

def high_ducts(m):
    z=BRIDGES['Return']
    adapter(m,z)
    for key in ['Return / raised offset','Return / stack saddle']:
        src=m.parts.pop(key)
        m.group('UpperES')
        off=len(m.m.vertices)
        m.m.vertices.extend(src.vertices)
        m.m.faces.extend(tuple(off+i for i in f) for f in src.faces)
        m.m.finishes.extend(src.finishes)
    for bay in ['WS','EN','WN']:
        m.group('Upper'+bay)
        bridge(m,1 if bay[0]=='E' else -1,bay[1]=='N',z)
    return {}

# North bay exhaust now meets a transverse collector just behind the skid.
COLLECTOR_Y=8.64
def diverted_ducts(m):
    for sign,side in [(-1,'WN'),(1,'EN')]:
        x=17.71*sign
        for upper,z in [(False,EXIT),(True,BRIDGES['Return'])]:
            m.group(('High' if upper else 'Low')+side)
            join(m,20*sign,30,z,-sign)
            end=(11.96 if sign>0 else 8.48) if upper else (13.3 if sign>0 else 6.73)
            path=[(19.9*sign,30,z),(x,30,z),(x,COLLECTOR_Y,z),(end,COLLECTOR_Y,z)]
            if upper:path.append((end,COLLECTOR_Y,EXIT))
            m.roundpipe(path,R,'silver',1.86)
            for v in (26,22,18,14,11):m.ring(x,v,z,R+.016,.064,'steel','Y',40)
            # Shared bents hold both ducts when heat recovery occupies this bay.
            supports=[(x,25.5),(x,12.3)]
            if sign<0:
                supports.append((-3,COLLECTOR_Y))
                for u in range(-14,6,3):
                    m.rod((u-.05,COLLECTOR_Y,z),(u+.05,COLLECTOR_Y,z),R+.056,'gun',40)
            for u,v in supports:
                cross=u==-3
                for d in SIDES:
                    a=u if cross else u+1.57*d-(.39 if sign<0 and d>0 else 0)
                    b=v+1.07*d if cross else v
                    base=EXIT-R-.16 if upper else .45
                    if not upper:m.box(a,b,.11,.56,.56,.34,'concrete')
                    m.box(a,b,base,.21,.21,z-R-base-.18,'gun')
                    m.beam((a,b,z-R-1.82),((a+u)/2,(b+v)/2,z-R-.2),.16,.16,'steel')
                m.box(u,v,z-R-.22,.36 if cross else 3.53,3.53 if cross else .36,.24,'steel')
    return {}

def auxiliary_generator(m):
    from power_services import recovery,east_services
    # Replace the entire chimney, including its plinth and all penetrations.
    # Shift the pad east to keep the existing turbine landing accessible.
    m.group('Generator pad')
    m.box(13.25,1.3,.11,12,12,.37,'concrete',.095)
    for s in SIDES:
        m.box(13.25,1.3+s*5.64,.48,11.53,.115,.012,'hazard')
        m.box(13.25+s*5.76,1.3,.48,.115,11.29,.012,'hazard')
    # Keep the alternator's shaft horizontal. The copper returns and
    # terminal conduits drop into the slab while the feet bear on its top.
    generator(m,0)
    for key in ('Block shaft 0','Coupling shields 0'):m.parts.pop(key)
    m.pivots.clear()
    case=m.parts.pop('Brushless generator 0')
    m.parts['Ground alternator']=case
    case.vertices=[(8.03+(y-7.1)*.855,1.3-x*1.28,.48+(z-.49)*(1.35 if z>=.49 else .81)) for x,y,z in case.vertices]
    m.group('Exciter and terminal leads')
    axis=.48+(H-.49)*1.35
    for a,b,r,k in [(7.56,8.2,1.74,'navy'),(7.51,7.73,1.45,'steel'),(7.48,7.54,1.17,'gun')]:
        m.rod((a,1.3,axis),(b,1.3,axis),r,k,48)
    for j in range(3):
        x=13.06+j*.996
        m.roundpipe([(x,-3.22,4.72),(x,-4.01,4.72),(x,-4.01,.4)],.119,'gun',.34)
        m.cyl(x,-4.01,.48,.21,.23,'steel',20)
    for s in SIDES:
        for i in range(6):
            x=9.32+1.43*i
            y=1.3+s*4.04
            m.box(x,y,.48,.47,.67,.21,'steel')
            m.cyl(x,y+s*.16,.69,.113,.15,'gun',6)
            m.beam((x,y,.69),(x,y-s*.45,1.48),.132,.145,'steel')
    # Shorten the two original turbine outlets and collect them on the
    # west edge, then take the exhaust around the back of the machine.
    for x in AXES:transition(m,x,ROWS[1],6.69)
    m.group('Rear collector')
    m.box(6.69,1.3,3.59,1.46,2.83,8.83,'insulation',.124)
    for h in (3.64,6.99,9.21,12.25):m.box(6.69,1.3,h,1.55,2.94,.128,'gun')
    for v in (.36,2.24):
        m.box(6.69,v,.11,.71,.71,.43,'concrete')
        m.box(6.69,v,.53,.27,.27,3.11,'frame')
    y=COLLECTOR_Y
    m.roundpipe([(6.69,1.3,EXIT),(6.69,y,EXIT),(13.4,y,EXIT)],R,'silver',1.94)
    m.box(10.1,y,EXIT-1.47,6.78,3.02,2.94,'insulation',.126)
    for u in (6.89,10.22,13.28):m.box(u,y,EXIT-1.52,.126,3.14,3.04,'steel')
    for u in (6.82,13.22):
        m.box(u,y,.11,.68,.68,.44,'concrete')
        m.box(u,y,.55,.31,.31,9.06,'frame')
        m.beam((u,y,7.88),(u+(1 if u<10 else -1)*1.53,y,9.56),.22,.22,'steel')
    m.roundpipe([(12.11,y,10.3),(12.11,y,5.64),(12.11,9.4,5.64),(15.31,9.4,5.64)],.64,'silver',.82)
    collar(m,12.11,y,8.03,.76,'gun',.22,14)
    m.box(12.11,y-.79,7.74,.56,.88,.59,'blue')
    recovery(m,converted=True)
    east_services(m,converted=True)
    return {}

def export(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    # Fit a 350 mm neck for the game's low blue water main. Keep the
    # approved industrial 650 mm pump and the other four ports unchanged.
    sc=bpy.context.scene
    if sc['model'] in ('exhaust_treatment','exhaust_scrubber'):
        # The backing wall is opaque. Retain only the outward course faces
        # and the continuous mortar bed on game meshes.
        import bmesh
        for ob in sc.objects:
            if not ob.name.startswith('Filter hall /'):continue
            bm=bmesh.new()
            bm.from_mesh(ob.data)
            brick={i for i,m in enumerate(ob.data.materials) if m.name.startswith('brick')}
            hidden=[]
            for f in bm.faces:
                if f.material_index not in brick:continue
                x,y,z=f.calc_center_median()
                axis=Vector((1 if x>0 else -1,0,0)) if abs(x)>17.72 and 15.12<y<29.08 else Vector((0,1 if y>22 else -1,0))
                if f.normal.dot(axis)<.99:hidden.append(f)
            bmesh.ops.delete(bm,geom=hidden,context='FACES')
            bm.to_mesh(ob.data)
            bm.free()
    if sc['model']=='heat_recovery':
        sc.objects['Port_water_in'].location.z=.35
        sc.objects['Port_water_out'].name='Port_hot_water_out'
        for ob in sc.objects:
            if ob.type!='MESH' or not ob.get('assembly'):continue
            for v in ob.data.vertices:
                x,y,z=v.co
                if abs(x+17)<.79 and y<-27.2 and z>0 and ob.name in ('Front couplings','Feed set -14'):
                    t=min(1,(-27.2-y)/1.18)
                    v.co.x=x-(x+17)*.49*t
                    v.co.z=z+( .35+.51*(z-.65)-z)*t
        save(OUT/'heat_recovery_runtime.blend')
    runpy.run_path(str(Path(__file__).with_name('export_core.py')))

if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    for name,fn in [('steam_turbine_block',steam),('exhaust_treatment',treatment),('exhaust_scrubber',lambda m:treatment(m,True)),('upper_ducts',high_ducts),('diverted_ducts',diverted_ducts),('stack_generator',auxiliary_generator)]:
        if len(sys.argv)>sys.argv.index('--')+1 and name not in sys.argv:continue
        PLAN.append(dict(id=name,grades=[[3]],plot=[40,60,40],motion='Drive shafts and cooler fans'))
        m=Studio(name,1)
        ports=fn(m)
        if ports and name!='exhaust_scrubber':ports.update({'service_'+str(i):(-20,(i-2)*1.057,1.52) for i in range(5)})
        tris=m.finish()
        sc=studio(False)
        sc['model']=name
        for key,xyz in ports.items():
            ob=bpy.data.objects.new('Port_'+key,None)
            ob.location=xyz
            sc.collection.objects.link(ob)
        view(sc,'standalone',(0,0,5 if fn==steam else 14),(.68,-1,1.14),85,(1400,1470))
        bpy.context.view_layer.update()
        size=bounds([o for o in sc.objects if o.type=='MESH' and o.name!='Ground'])
        print(name,tris,size,flush=True)
        if ports:assert size[:2]==[[-20.,20.],[-30.,30.]] and size[2][1]<40 and size[2][0]>=0,size
        path=OUT/(name+'.blend')
        save(path)
        if ports:
            sc.cycles.samples=4
            sc.render.filepath=str(OUT/(name+'.png'))
            bpy.ops.render.render(write_still=True)
        export(path)
    if len(sys.argv)==sys.argv.index('--')+1 or 'heat_recovery' in sys.argv:export(HEAT/'heat_recovery.blend')
