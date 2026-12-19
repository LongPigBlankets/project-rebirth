"""Garden beds, irrigation and greenhouse assemblies. Metres, front at Blender -Y."""
from pathlib import Path
from math import tau, sin, cos
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from civic_mesh import export, LAMP
from garden_crops import library
from sanitation import TIMBER

IRON='metal_88968E'
ZINC='metal_D8D8C8'
DARK='metal_465659'


def hoop(m,x,y,z,r,t,c,vertical=False):
    def p(i):
        a=i*tau/16
        return x+r*cos(a),y if vertical else y+r*sin(a),z+r*sin(a) if vertical else z
    for i in range(16): m.rod(p(i),p(i+1),t,c)


def watering_can(m):
    x,y=0,-1.03
    m.post((x,y,0),(x,y,.26),.115,IRON,tip=.106,sides=16)
    m.rod((x,y,.255),(x,y,.263),.089,'2E3936')
    m.post((x,y,.054),(-.19,y-.224,.29),.032,IRON,tip=.013)
    m.post((-.19,y-.224,.29),(-.206,y-.245,.31),.018,ZINC,tip=.043)
    if m.near:
        for z in [.02,.241]: hoop(m,x,y,z,.113,.006,ZINC)
        for i in range(10):
            def p(j): return (.107*cos(j*tau/20),y,.24+.141*sin(j*tau/20))
            m.rod(p(i),p(i+1),.008,IRON)
        for z in [.06,.211]: m.rod((.085,y,z),(.176,y,z),.009,IRON)
        m.rod((.176,y,.06),(.176,y,.211),.01,IRON)


def beds(m):
    for i,x in enumerate(centers):
        # Both types have a 30 cm soil datum and leave the central path clear.
        m.box(x,0,0,1.01,length,.30,'704A30',.018)
        if m.far: continue
        for s in [-1,1]:
            for j in range(2 if m.near and grade<3 else 1):
                z=j*.171
                h=.167 if m.near and grade<3 else .338
                colour=m.rng.choice(TIMBER) if grade<3 else IRON
                m.box(x+s*.523,0,z,.045,length,h,colour,.004)
                m.box(x,s*length*.5,z,1.08,.044,h,colour,.005)
            if m.near and grade<3:
                for j in range(3 if grade==1 else 5):
                    y=(length-.06)*(j/(2 if grade==1 else 4)-.5)
                    m.box(x+s*.551,y,0,.072,.09,m.rng.uniform(.355,.402),TIMBER[j%4],.008)
                    for z in [.09,.245]: m.rod((x+s*.58,y,z),(x+s*.594,y,z),.01,DARK)
        if m.near and grade<3:
            for j in range(int(length*31)):
                q=m.rng.uniform(.012,.037)
                m.box(x+m.rng.uniform(-.47,.47),m.rng.uniform(-length*.48,length*.48),.296,q,q*.83,q*.5,m.rng.choice(['966745','523928','714A30']))
    if grade==1 and not m.far: watering_can(m)


BLUE='metal_396277'
RED='metal_D54B27'


def irrigation(m):
    x0,y,z=inlet
    x=x0+(.22 if grade==2 else .50)
    back=length/2+.29
    # Same 95 mm radius as the pipe kit. The end face is exactly on the port.
    m.rod(inlet,(x,y,z),.095,BLUE)
    m.rod((x0+.025,y,z),(x0+.128,y,z),.14,IRON)
    m.rod((x,y,0),(x,y,1.07),.079,BLUE)
    m.rod((x,y,.75),(x,back,.75),.065,BLUE)
    m.rod((x-.052,back,.75),(centers[-1]+.18,back,.75),.072,BLUE)
    m.rod((x,y,.91),(x,y,.98),.102,IRON)
    if m.near:
        for h in [.03,.30,.76,.84]:
            m.rod((x,y,h),(x,y,h+.047),.112,IRON)
        hoop(m,x,y,1.064,.144,.016,RED)
        for a,b in [(.14,0),(0,.14)]:
            m.rod((x+a,y+b,1.064),(x-a,y-b,1.064),.012,RED)
        m.rod((x,y-.38,.62),(x,y,.62),.057,DARK)
        m.rod((x,y-.38,.14),(x,y-.38,.62),.105,'metal_C69548')
        for h in [.125,.19,.50,.56,.62]:
            m.rod((x,y-.38,h),(x,y-.38,h+.048),.125,DARK)
        for i in range(12):
            a,b=x+.105*cos(i*tau/12),y-.38+.105*sin(i*tau/12)
            m.rod((a,b,.20),(a,b,.53),.006,IRON)
    else:
        m.rod((x,y,.99),(x,y,1.05),.14,RED)
    for i,a in enumerate(centers):
        if i%4==3 or i==0:
            m.rod((a+.14,back,0),(a+.14,back,.75),.045,IRON)
        if m.far: continue
        m.rod((a,back,.75),(a,back,.36),.035,DARK)
        m.rod((a,back,.36),(a,-length/2-.06,.36),.024,DARK)
        m.rod((a-.066,back,.75),(a+.066,back,.75),.09,IRON)
        if m.near:
            m.rod((a,-length/2-.05,.37),(a,-length/2-.05,.21),.029,DARK)
            for h in [.39,.64]:
                m.rod((a,back,h),(a,back,h+.05),.05,ZINC)
            for j in range(int(length/1.4)):
                yy=length/2-j*1.4-.47
                m.box(a,yy,.31,.086,.04,.085,IRON)


EAVE=3.06
RIDGE=4.12
PANE='glass_CCE0E4'


def panes(m):
    for sign in [-1,1]:
        y=sign*edge
        # The sliding doors are glazed down to the threshold.
        m.poly([(-edge,y,.2),(edge,y,.2),(edge,y,EAVE),(-edge,y,EAVE)],PANE)
        m.poly([(y,-edge,.2),(y,edge,.2),(y,edge,EAVE),(y,-edge,EAVE)],PANE)
    for peak in peaks:
        for sign in [-1,1]:
            y=sign*edge
            m.poly([(peak-pitch,y,EAVE),(peak+pitch,y,EAVE),(peak,y,RIDGE)],PANE)
            # Actual opening under each raised roof vent.
            def pane(start,end,a,b,open_lid=False):
                def p(t,y): return (peak+sign*t*pitch,y,RIDGE-t*(RIDGE-EAVE) if not open_lid else RIDGE+.08*t)
                m.poly([p(start,a),p(end,a),p(end,b),p(start,b)],m.rng.choice([PANE,'glass_E0E8E4','glass_B3D6E4']))
            if m.far or sign==1:
                pane(0,1,-edge,edge)
            else:
                pane(0,1,-edge,0)
                pane(0,1,step,edge)
                pane(.46,1,0,step)
                pane(0,.46,0,step,True)


def facade(m):
    m.box(0,0,0,edge*2,edge*2,.05,'9C9481')
    for side in [-1,1]:
        m.box(side*edge,0,0,.18,edge*2,.215,'B6AF98')
        m.box(side*(edge+1)*.5,-edge,0,edge-1,.18,.215,'B6AF98')
        for x in [-edge,edge]:
            m.box(x,side*edge,.19,.102,.102,EAVE-.14,IRON)
        for z in [.2,1.53,EAVE-.05]:
            if m.far and z<EAVE-.1: continue
            m.box(side*edge,0,z,.069,edge*2,.072,ZINC)
            if side==-1 and z<2.4:
                for sign in [-1,1]:
                    m.box(sign*(edge+1)*.5,-edge,z,edge-1,.069,.072,ZINC)
            else:
                m.box(0,side*edge,z,edge*2,.069,.072,ZINC)
    m.box(0,edge,0,edge*2,.18,.215,'B6AF98')
    # Double sliding leaves with a head track, kick plates and pull bars.
    for x in [-1,0,1]:
        m.box(x,-edge-.055,0,.086,.087,2.43,IRON)
        if m.near and x==0:
            for a in [-.12,.12]:
                m.box(a,-edge-.129,.89,.034,.04,.48,DARK)
                for z in [.91,1.32]: m.box(a,-edge-.09,z,.032,.09,.032,DARK)
    for z in [.03,2.39]:
        m.box(0,-edge-.065,z,2.1,.113,.113,ZINC)
    for j in range(1,n,2 if m.far else 1):
        a=-edge+step*j
        for s in [-1,1]:
            m.box(s*edge,a,.2,.057,.062,EAVE-.14,IRON)
            h=RIDGE if j%4==2 else EAVE if j%4==0 else (EAVE+RIDGE)/2
            bottom=2.46 if s==-1 and abs(a)<1 else .2
            m.box(a,s*edge,bottom,.065,.055,h-bottom,IRON)
    if not m.far:
        for s in [-1,1]:
            for x in [p-pitch for p in peaks]+[edge]:
                m.rod((x,s*(edge+.087),.09),(x,s*(edge+.087),EAVE),.048,DARK)
                if m.near:
                    for h in [.29,1.55,2.9]:
                        m.rod((x,s*(edge+.087),h),(x,s*(edge+.087),h+.059),.059,ZINC)


def roof(m):
    for peak in peaks:
        m.box(peak,0,RIDGE-.03,.106,2*edge,.085,ZINC)
        m.box(peak-pitch,0,EAVE-.042,.17,2*edge,.101,IRON)
        for s in [-1,1]:
            def height(x,_y=None): return RIDGE-(x-peak)*s*(RIDGE-EAVE)/pitch+.03
            a,b=sorted([peak,peak+s*pitch])
            for j in range(0,n+1,4 if m.far else 2 if not m.near and grade==4 else 1):
                y=-edge+j*step
                w=.046 if j%4 else .084
                m.slab(a,b,y-w*.5,y+w*.5,height,w,ZINC)
            if not m.far:
                x=peak+s*pitch*.46
                m.box(x,0,height(x)-.04,.041,2*edge,.051,IRON)
                if s==-1:
                    m.box(x,step/2,RIDGE+.01,.064,step,.078,ZINC)
                    for y in [0,step]:
                        m.slab(x,peak,y-.034,y+.034,lambda v,_y:RIDGE+.04+.08*(peak-v)/pitch,.062,ZINC)
                        m.rod((x,y,height(x)),(x,y,RIDGE+.04),.023,DARK)
        if m.near:
            for j in range(1,n//4):
                y=-edge+4*step*j
                m.box(peak,y,EAVE-.105,2*pitch,.064,.1,IRON)
                for s in [-1,1]:
                    m.rod((peak,y,EAVE),(peak+s*pitch/2,y,(EAVE+RIDGE)/2),.026,ZINC)
    m.box(edge,0,EAVE-.042,.17,2*edge,.101,IRON)


def luminaires(m,lit=False):
    segments=1 if m.far else n//4
    spacing=2*edge/segments
    for peak in peaks:
        for s in [-1,1]:
            x=peak+s*pitch*.5
            for j in range(segments):
                y=-edge+spacing*(j+.5)
                m.box(x,y,2.74 if lit else 2.80,.19 if lit else .094,spacing-.85,.062 if lit else .082,LAMP if lit else DARK)
                if not lit and m.near:
                    for t in [-1,1]:
                        a=y+t*step
                        m.rod((x,a,2.88),(x,a,(EAVE+RIDGE)*.5),.014,IRON)


RAIL=14.51
YELLOW='metal_FFAD18'
OCHRE='metal_D9780D'


def services(m):
    for s in [-1,1]:
        x=s*RAIL
        m.box(x,0,1.81,.18,2*edge,.14,DARK)
        m.box(x,0,1.95,.12,2*edge,.055,ZINC)
        for i in range(-4,5):
            m.box(x+s*.15,i*step*2,1.72,.44,.084,.13,IRON)
        for t in [-1,1]:
            m.box(x,t*14.67,1.99,.24,.20,.28,YELLOW)
    # Twin door control pedestal inside front glazing, below the machine envelope.
    x,y=-edge+1,-edge+.29
    m.box(x,y,0,1.24,.53,.17,DARK)
    m.box(x,y,.17,1.21,.49,1.43,IRON,.035)
    for s in [-1,1]:
        m.box(x+s*.286,y-.25,.23,.55,.031,1.30,ZINC)
        m.box(x+s*.073,y-.291,.65,.037,.05,.23,DARK)
    m.box(x-.27,y-.28,1.1,.35,.034,.27,DARK)
    m.box(x-.27,y-.30,1.15,.28,.021,.181,'51B6AC')
    for i,c in enumerate(['84D042',RED,YELLOW]):
        m.rod((x+.15+i*.13,y-.31,1.21),(x+.15+i*.13,y-.26,1.21),.043,c)
    # Branches distribute water from the west riser into five irrigation zones.
    a=-half+.50
    m.rod((a,0,.75),(a,-3.35,.75),.069,BLUE)
    for j in range(5):
        b=-.85-.58*j
        m.rod((a,b,.12),(a,b,.88),.053,BLUE)
        m.rod((a,b,.81),(a,b,.86),.084,RED)
        m.rod((a,b,.12),(peaks[j],b,.12),.042,BLUE)
        if m.near:
            hoop(m,a,b,.884,.106,.016,RED)
            m.rod((a,b-.11,.884),(a,b+.11,.884),.014,RED)


def gantry(m):
    # Travels along Y, from -14 to +14. Keep the swept volume between orchard and lamps.
    for side in [-1,1]:
        x=side*RAIL
        m.box(x,0,2.11,.51,1.11,.31,OCHRE,.04)
        m.box(x,0,2.42,.43,.74,.23,YELLOW,.025)
        m.box(x+side*.20,0,2.17,.145,.52,.36,DARK,.01)
        for t in [-1,1]:
            y=t*.40
            m.rod((x-.19,y,2.14),(x+.19,y,2.14),.136,DARK)
            m.rod((x-.201,y,2.14),(x+.201,y,2.14),.065,ZINC)
            m.box(x,t*.55,2.28,.35,.034,.084,YELLOW)
        for h in [2.12,2.53]:
            m.box(0,side*.208,h,RAIL*2,.115,.104,YELLOW)
        if not m.far:
            for j in range(36):
                x0=RAIL*(j/18-1)
                z=2.17 if j%2==0 else 2.58
                m.rod((x0,side*.208,z),(x0+RAIL/18,side*.208,4.75-z),.043,OCHRE)
    m.box(0,0,2.18,2*RAIL,.12,.17,DARK)
    for x in peaks:
        m.box(x,0,2.08,1.15,.56,.2,DARK,.02)
        m.box(x,0,2.25,.87,.62,.24,YELLOW,.024)
        for s in [-1,1]:
            a=x+s*.39
            m.rod((a,0,1.80),(a,0,2.09),.042,ZINC)
            m.box(a,0,1.73,.205,.24,.16,DARK,.014)
            m.box(a,0,1.83,.214,.255,.046,YELLOW)
            if m.near:
                m.rod((a,0,1.89),(a+s*.15,0,2.14),.028,DARK)
                m.box(x+s*.50,0,2.53,.091,.50,.108,OCHRE)


if __name__=='__main__':
    project=Path(sys.argv[sys.argv.index('--project')+1])
    out=Path(sys.argv[sys.argv.index('--output')+1])
    kind=sys.argv[sys.argv.index('--kind')+1]
    grade=int(kind[-1])
    spec=next(b for b in json.loads((project/'data/catalog/buildings.json').read_text()) if b['id']==kind)
    half=1.5 if grade==1 else spec['footprint'][0]
    length=2*half-(.44 if grade==1 else 1.14 if grade==2 else 2.3)
    rows=[2,4,8,20][grade-1]
    centers=[(i-(rows-1)*.5)*(1.53 if grade==1 else 1.34 if grade==2 else 1.42) for i in range(rows)]
    markers=[('Bed%02d'%i,(x,0,.30)) for i,x in enumerate(centers)]
    markers.append(('BedEnd',(centers[0],length/2,.30)))
    parts=[]
    if grade==1: library(project,out)
    if grade>=2:
        port=spec['ports'][0]
        assert port['direction']=='west' and port['offset'][0]==0
        inlet=(-half,half-(port['offset'][1]*2+1),port['height'])
        markers.append(('Port_'+port['id'],inlet))
        parts.append(('Water',(0,0,0),irrigation))
    if grade>=3:
        edge=half-.16
        bays=2 if grade==3 else 5
        pitch=edge/bays
        peaks=[-edge+(2*i+1)*pitch for i in range(bays)]
        n=bays*4
        step=2*edge/n
        for label,build in [('Glass',panes),('Frame',facade),('Roof',roof),('Fixtures',luminaires),
                            ('Lights',lambda m:luminaires(m,True))]:
            parts.append((label,(0,0,0),build))
    if grade==4:
        parts.extend([('Rails',(0,0,0),services),('Gantry',(0,0,0),gantry)])
    export(project,out,kind,'Garden','Beds',beds,(half,half,spec['hit_height']),
           wood=grade<3,lamps=grade>=3,metal=True,glass=grade>=3,parts=parts,markers=markers)
