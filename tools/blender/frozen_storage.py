"""TL4 cold store. Build via ./tools/asset-build frozen_storage_g1. Metres, south is -Y."""
from pathlib import Path
import sys
from math import cos, sin, pi, tau

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from armouries import LAMP
from civic_mesh import export

PANEL, IVORY, TEAL = 'B6C9D2','FFF0D6','164A61'
METAL, EDGE, DARK = 'BCC6CB','697B84','263138'
GOLD, CONCRETE, DOOR = 'FDC437','BAAC97','E3DED2'
FROST, BLUE = 'EDF9FA','316185'


def emblem(m):
    # Relief on the front upper band. Keep the stroke weight legible at map zoom.
    def line(a,b,r):
        x,z=a
        u,v=b
        length=((u-x)**2+(v-z)**2)**.5
        dx,dz=(v-z)*r/length,(x-u)*r/length
        m.poly([(i,-3.756,6.56+j) for i,j in
                [(x+dx,z+dz),(u+dx,v+dz),(u-dx,v-dz),(x-dx,z-dz)]],TEAL)
    for i in range(6):
        ang=pi/2+i*pi/3
        def pt(r,s=0): return (r*cos(ang)-s*sin(ang),r*sin(ang)+s*cos(ang))
        line(pt(0),pt(.706),.066)
        for s in [-1,1]: line(pt(.32),pt(.538,s*.209),.048)


def roof(m):
    def height(x,y): return 8.20-.535*((y+.60)/3.8)**2
    n=16 if m.near else 8 if not m.far else 4
    for i in range(n):
        a=-3.85+6.48*i/n
        b=a+6.48/n
        m.slab(-5.32,5.32,a,b,height,.19,('BEC8CD','C6CED1')[i%2])
        # Fill the end gables without projecting through the roof.
        m.slab(-5.2,5.2,max(a,-3.7),min(b,2.5),lambda x,y:height(x,y)-.12,.62,IVORY)
        if m.near:
            for j in range(18):
                x=-5.27+.618*j
                m.slab(x,x+.029,a,b,lambda x,y:height(x,y)+.028,.042,'DEE2E0')
    for y in [-3.82,2.596]:
        m.box(0,y,height(0,y)-.23,10.65,.153,.156,EDGE)
    if m.far: return
    for x in [-5.06,5.06]:
        for y in [-3.84,2.624]:
            m.rod((x,y,.13),(x,y,height(x,y)-.146),.068,METAL)
            m.rod((x,y,.17),(x,y+(.158 if y>0 else -.158),.095),.073,EDGE)
            if m.near:
                for z in [.35,1.5,4.1,7.09]:
                    m.rod((x,y,z),(x,y,z+.071),.089,EDGE)


def hatch(m,s):
    # Edge-centred pallet conveyor, 0.8 m to the crowns of the rollers.
    m.box(s*5.245,0,.72,.131,1.58,1.62,EDGE)
    m.box(s*5.321,0,.792,.05,1.363,1.44,DARK)
    m.box(s*5.363,0,1.012,.075,1.276,1.19,DOOR)
    for y in [-.633,.633]:
        m.box(s*5.60,y,.60,.795,.071,.194,EDGE)
        if not m.far: m.box(s*5.806,y,0,.072,.064,.66,EDGE)
    if m.far:
        m.box(s*5.61,0,.674,.75,1.21,.126,METAL)
    else:
        for j in range(5):
            x=s*(5.371+j*.139)
            m.rod((x,-.615,.737),(x,.615,.737),.063,METAL if j<4 else TEAL)


def dock(m):
    m.box(-.755,-4.295,0,9.268,1.129,1.2,CONCRETE,.036)
    m.box(-.755,-4.798,1.197,9.27,.124,.009,GOLD)
    for x in [-4.387,-2.06,-.434,1.897]:
        m.box(x,-4.917,.773,.531,.137,.304,DARK,.026)
        if m.near:
            for dx in [-.183,.183]: m.box(x+dx,-4.988,.89,.042,.014,.044,METAL)
    m.box(.732,-4.421,1.201,1.69,1.047,.032,EDGE)
    if m.near:
        for i in range(19): m.box(.732,-4.906+i*.053,1.233,1.65,.012,.004,METAL)
    for x in [-4.814,2.259]:
        m.box(x,-4.53,1.2,.273,.275,.065,EDGE)
        if m.far: m.box(x,-4.53,1.25,.16,.16,.898,GOLD)
        else: m.rod((x,-4.53,1.25),(x,-4.53,2.146),.098,GOLD)
    # The southeast stair is recessed into the shell. Keep the threshold flush.
    for i in range(7):
        m.box(4.431,-4.854+.265*i,0,1.058,.264,1.2*(i+1)/7,CONCRETE)
    if not m.far:
        for y,z in [(-4.85,.17),(-4.055,.69),(-3.265,1.2)]:
            m.rod((4.949,y,z),(4.949,y,z+.99),.035,GOLD)
        m.rod((4.949,-4.85,1.16),(4.949,-3.265,2.19),.042,GOLD)
    m.box(4.411,-3.01,1.2,1.087,.14,2.23,EDGE)
    m.box(4.411,-3.106,1.231,.957,.085,2.113,DOOR)
    m.box(4.411,-3.18,3.576,.596,.26,.11,LAMP)
    m.box(4.048,-3.2,2.189,.068,.109,.273,GOLD)
    if not m.far:
        m.rod((4.411,-3.155,2.769),(4.411,-3.195,2.769),.202,EDGE)
        m.rod((4.411,-3.185,2.769),(4.411,-3.208,2.769),.162,DARK)
    m.box(3.289,-3.866,2.104,.623,.226,.919,METAL)
    m.box(3.289,-3.985,2.595,.451,.044,.249,DARK)
    m.box(3.289,-4.013,2.691,.207,.02,.049,'95EFC4')
    if m.near:
        for i in range(5): m.box(3.29,-3.988,2.18+i*.063,.423,.027,.024,EDGE)
    for x in [-3.207,.731]:
        m.box(x,-3.735,1.204,2.64,.136,2.832,EDGE)
        m.box(x,-3.826,1.216,2.419,.073,2.67,DARK)
        m.box(x,-3.915,4.092,3.424,.17,.123,METAL)
        if m.near:
            for j in range(4):
                m.box(x-1.535+j*1.019,-3.898,4.034,.102,.282,.258,EDGE)
        m.box(x,-3.982,1.207,2.415,.231,.015,FROST)
    # One bay reveals a shrouded pallet behind the overlapping PVC strips.
    m.box(1.048,-3.886,1.256,1.073,.061,.123,'9C8059')
    for i in range(3):
        for x in [.776,1.315]:
            m.box(x,-3.885,1.39+.285*i,.527,.065,.275,'CEB498')
    if not m.far:
        for j in range(10):
            x=.1+j*.184
            m.box(x,-3.93,1.244,.024,.028,2.61,'AFC7D4')
            m.box(x+.067,-3.916,2.273,.102,.024,1.592,('7E919F','667887')[j%2])
    for x,w in [(-3.207,2.485),(-.622,2.427)]:
        m.box(x,-4.028,1.223,w,.143,2.71,DOOR,.043)
        m.box(x+w*.5-.072,-4.112,1.238,.068,.042,2.647,EDGE)
        if not m.far:
            for dx in (-w*.34,w*.34): m.box(x+dx,-4.022,3.812,.135,.112,.397,EDGE)
            m.box(x+w*.5-.223,-4.165,2.215,.069,.11,.452,METAL)
            m.box(x+w*.5-.32,-4.184,2.461,.275,.076,.063,GOLD)


def plant(m):
    # Independent steelwork occupies the north strip, 0.1 m clear of the slab.
    for x in [-.696,3.399]:
        for y in [2.99,4.608]:
            m.box(x,y,0,.368,.36,.232,CONCRETE)
            m.box(x,y,.232,.152,.161,4.689,EDGE)
            if m.near:
                m.rod((x,y,1.62),(x+(.62 if x<0 else -.62),y,2.29),.055,EDGE)
    for z in [2.259,4.816]:
        m.box(1.36,3.8,z,4.4,2,.141,EDGE)
        m.box(1.36,3.8,z+.134,4.412,2.007,.044,METAL)
    # Air-cooled condenser housing and louvres above the two compressor sets.
    m.box(1.352,3.669,4.994,2.714,1.491,1.592,IVORY,.06)
    m.box(1.352,4.427,5.152,2.557,.043,1.249,DARK)
    m.box(1.352,4.498,5.14,.079,.064,1.324,METAL)
    if not m.far:
        for i in range(12):
            m.box(1.352,4.472,5.13+i*.106,2.56,.072,.042,METAL)
        for x in [-.514,3.286]:
            for y in [2.961,4.668]:
                m.box(x,y,4.991,.045,.045,1.014,GOLD)
            m.box(x,3.81,5.975,.054,1.733,.061,GOLD)
        for x in [.53,1.61,2.51]:
            m.box(x,4.67,4.99,.041,.043,1.014,GOLD)
        for h in (5.473,5.975): m.box(1.39,4.67,h,3.849,.054,.056,GOLD)
    for x in FAN_X:
        m.post((x,3.669,6.574),(x,3.669,6.758),.563,EDGE,end=DARK,sides=20 if m.near else 9)
        if m.near:
            for j in range(9):
                y=(j-4)*.119
                half=(.555**2-y*y)**.5
                m.box(x,3.669+y,6.885,2*half,.013,.015,METAL)
    for x in [.906,2.278]:
        m.box(x,3.728,2.432,1.066,1.271,.13,EDGE)
        m.box(x,3.712,2.553,.884,1.083,.669,BLUE,.087)
        if not m.far:
            m.rod((x,3.978,2.941),(x,4.335,2.941),.322,DARK)
            for dx in (-.241,.241):
                m.box(x+dx,3.731,3.19,.317,.631,.211,BLUE,.029)
            m.rod((x,3.628,3.33),(x,3.628,3.926),.094,METAL)
            m.rod((x,3.628,3.926),(x,2.506,3.926),.094,METAL)
            m.box(x,2.535,3.749,.369,.111,.381,EDGE)
        if m.near:
            for i in range(7):
                m.box(x-.3+i*.1,4.408,2.614,.016,.023,.65,GOLD)
            for z in [2.602,3.251]: m.box(x,4.412,z,.661,.029,.038,GOLD)
    m.box(-.313,3.812,2.433,.494,1.071,.2,EDGE)
    m.rod((-.313,3.188,2.977),(-.313,4.393,2.977),.346,'B7B4A9')
    if not m.far:
        for x in [-2.36,-1.99]:
            m.rod((x,2.556,4.092),(x,3.956,4.092),.118,METAL)
            m.rod((x,3.956,4.092),(.188,3.956,4.092),.12,METAL)
            m.box(x,2.553,3.894,.353,.103,.391,EDGE)
            m.rod((x,3.916,4.092),(x,4.002,4.092),.133,EDGE)
        m.rod((.177,3.956,4.092),(.177,3.956,5.01),.118,METAL)
        m.rod((-.273,3.949,3.278),(-.273,3.949,4.11),.086,EDGE)
        for x in [3.72,4.41]: m.box(x,3.995,0,.046,.05,5.976,GOLD)
        for j in range(16): m.box(4.065,3.995,.284+j*.306,.718,.056,.046,GOLD)
        if m.near:
            for z in [2.27,3.31,4.36,5.6]:
                last=None
                for j in range(9):
                    a=j*pi/8
                    pt=(4.065+.376*cos(a),4+.503*sin(a),z)
                    if last: m.rod(last,pt,.019,GOLD)
                    last=pt
            m.box(4.065,4.498,2.26,.032,.036,3.36,GOLD)
        m.box(3.79,3.862,4.836,.672,.609,.142,EDGE)
    # Signal mast and hooded work light.
    m.box(4.61,3.159,0,.476,.45,.325,CONCRETE)
    m.box(4.61,3.159,.325,.144,.144,10.977,EDGE)
    for i,c in enumerate([DARK,'44EF84','E7AB2E','B94334',DARK]):
        m.box(4.61,3.159,11.292+i*.164,.231,.231,.162,c,.053)
    m.box(4.402,3.148,9.753,.508,.14,.104,EDGE)
    m.box(4.087,3.165,9.664,.521,.349,.283,DARK)
    m.box(4.087,3.347,9.709,.443,.032,.188,LAMP)


def store(m):
    # Recess the southeast entrance from the 1.2 m dock to fit the access stairs.
    for a,b,y0 in [(-5.38,3.866,-3.73),(3.866,5.38,-2.97)]:
        m.box((a+b)/2,(y0+2.694)/2,0,b-a,2.694-y0,1.2,CONCRETE)
    m.box(-.672,-.60,1.2,9.056,6.2,4.57,PANEL)
    m.box(4.528,-.23,1.2,1.344,5.46,4.57,PANEL)
    m.box(5.078,-3.33,1.2,.244,.74,3.026,PANEL)
    m.box(4.528,-3.33,4.226,1.344,.74,1.544,PANEL)
    m.box(0,-.60,5.77,10.4,6.2,1.733,IVORY)
    m.box(0,-.60,5.707,10.438,6.238,.109,TEAL)
    if not m.far:
        for x in [-5.162,5.162]:
            for y in [-3.669,2.469]: m.box(x,y,1.2,.11,.111,6.26,EDGE)
        if m.near:
            for i in range(31):
                x=(i-15)*.333
                for y in [-3.704,2.504]:
                    bottom=4.225 if y<0 and 3.856<x<4.956 else 1.202
                    m.box(x,y,bottom,.012,.014,7.423-bottom,'87969C')
            for i in range(18):
                for x in [-5.204,5.204]:
                    m.box(x,-3.44+i*.333,1.201,.014,.012,6.245,'87969C')
    roof(m)
    emblem(m)
    dock(m)
    for s in [-1,1]: hatch(m,s)
    plant(m)


FAN_X=(.704,2.002)


def rotor(x,z,vertical):
    def build(m):
        # Geometry is in world space. The exporter localises it around the pivot.
        def pt(a,r,h):
            u,v=r*cos(a),r*sin(a)
            return (x+u,3.669+v,z+h) if vertical else (x+u,4.355+h,z+v)
        r=.529 if vertical else .278
        for i in range(5):
            a=tau*i/5
            blade=[pt(a+da,r*rr,h) for da,rr,h in [(0,.113,0),(.076,1,0),(.522,.972,.014),(.633,.18,.024)]]
            m.poly(blade if vertical else blade[::-1],METAL)
        if not m.far: m.rod(pt(0,0,-.036),pt(0,0,.051),r*.203,EDGE)
    return build


if __name__=='__main__':
    project=Path(sys.argv[sys.argv.index('--project')+1])
    output=Path(sys.argv[sys.argv.index('--output')+1])
    parts=[(f'Fan{i}',(x,3.669,6.808),rotor(x,6.808,True)) for i,x in enumerate(FAN_X)]
    parts += [(f'Compressor{i}',(x,4.355,2.941),rotor(x,2.941,False))
              for i,x in enumerate((.906,2.278))]
    export(project,output,'frozen_storage_g1','ColdStore','ColdStore',store,(6,5,12.2),
           modern=True,parts=parts,markers=[('Port_goods_in',(-6,0,.8)),('Port_goods_out',(6,0,.8))])
