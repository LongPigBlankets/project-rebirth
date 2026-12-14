"""Automated high-bay freezer. Metres, +Y north. Run tools/asset-build frozen_storage_g2."""
from math import cos, sin, pi, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from armouries import LAMP
from civic_mesh import export
from frozen_storage import METAL, EDGE, DARK, GOLD, CONCRETE, BLUE, TEAL, FROST

ENAMEL, TRIM, GLASS = 'FFF9EB', 'A8BBC9', '385767'
RUBBER, INK, PV = '343536', '1A3945', '344974'
FANS = (-1.82, .31, 2.96, 5.09)
MACHINES = (-1.42, 1.61, 4.64)


def facade(m,x,y,z,w,d,h,c,cut=0):
    # Small surface details reduce to a single outward-facing quad at distance.
    if m.near:
        m.box(x,y,z,w,d,h,c,cut)
        return
    a,b=x-w/2,x+w/2
    v=y+d/2 if y>0 else y-d/2
    face=[(a,v,z),(b,v,z),(b,v,z+h),(a,v,z+h)]
    m.poly(face[::-1] if y>0 else face,c)


def snowflake(m):
    # Three axes with forked tips. The mark remains distinct on the distant mesh.
    for i in range(6):
        a = i*pi/3 + pi/2
        def pt(r, w):
            return (r*cos(a)-w*sin(a), -3.663, 11.54+r*sin(a)+w*cos(a))
        m.poly([pt(0,-.167),pt(2.09,-.167),pt(2.09,.167),pt(0,.167)], TEAL)
        for s in (-1,1):
            m.poly([pt(1.01,0),pt(1.416,0),pt(1.92,.61*s),pt(1.624,.764*s)][::s], TEAL)


def shell(m):
    # Plan corners retain their bevels at every zoom.
    def ring(z, margin=0):
        a,b,c = 7.16+margin, -3.60-margin, 3.92+margin
        return [(x,y,z) for x,y in [(-a+.63,b),(a-.63,b),(a,b+.63),(a,c-.63),
                                      (a-.63,c),(-a+.63,c),(-a,c-.63),(-a,b+.63)]]
    m.solid([ring(0,.046),ring(.88,.046)],CONCRETE)
    m.solid([ring(.88),ring(14.61)],ENAMEL)
    m.solid([ring(14.61,.03),ring(14.97,.03)],TEAL,EDGE)
    m.solid([ring(14.968,-.135),ring(14.989,-.135)],METAL)
    # Raised parapet, with a continuous clear strip around both PV arrays.
    for side in (-1,1):
        m.box(0,.16+side*3.714,14.962,13.146,.141,.209,TEAL)
        m.box(side*7.109,.16,14.962,.141,6.247,.209,TEAL)
        for end in (-1,1):
            x,y=side*6.552,.16+end*3.153
            outline=[(x,y+end*.487),(x+side*.491,y),(x+side*.627,y),(x,y+end*.631)]
            m.solid([[(a,b,z) for a,b in outline[::side*end]] for z in (14.96,15.173)],TRIM)
    for sx in (-1,1):
        for sy in (-1,1):
            # Metallic corner casings wrap both planes and the diagonal face.
            def corner(z, recess):
                plan=[(6.13,2.93),(7.215-recess,2.93),(7.215-recess,3.144-recess),
                      (6.585-recess,3.774-recess),(6.13,3.774-recess)]
                return [(sx*x,.16+sy*y,z) for x,y in plan[::sx*sy]]
            m.solid([corner(.88,0),corner(14.534,0),corner(14.98,.105)],TRIM)
        if not m.far:
            for z in (4.28,7.82,11.24):
                m.box(0,.16+sx*3.765,z,12.25,.016,.027,'8A8984')
                m.box(sx*7.164,.16,z,.015,5.87,.027,'8A8984')
            for x in (-3.57,-1.203,1.203,3.57):
                m.box(x,.16+sx*3.765,.9 if sx>0 else 8.37,.023,.016,13.71 if sx>0 else 6.24,'AAA398')
            for y in (-1.344,1.665):
                m.box(sx*7.164,y,.88,.016,.022,13.74,'AAA398')
        # Independent solar arrays with a central inspection path.
        x=sx*3.233
        m.box(x,.15,14.992,5.75,6.41,.062,INK)
        m.box(x,.15,15.051,5.68,6.334,.028,PV)
        if not m.far:
            for i in range(1,6):
                m.box(x-2.84+i*5.68/6,.15,15.079,.037,6.335,.014,TRIM)
            for i in range(1,6):
                m.box(x,-3.018+i*6.334/6,15.079,5.68,.033,.013,TRIM)
        if m.near:
            for i in range(6):
                m.box(x-2.84+(i+.5)*5.68/6,.15,15.079,.009,6.33,.005,'7494BD')
            for i in range(1,24):
                if i%4: m.box(x,-3.018+i*6.334/24,15.079,5.68,.01,.005,'7494BD')
            for i in range(8):
                m.box(sx*6.577,-2.669+i*.79,14.99,.719,.756,.026,'CED1C9')
    m.box(-6.41,2.796,15.01,.978,1.263,.125,EDGE,.041)
    m.box(-6.41,2.796,15.135,.879,1.134,.058,ENAMEL)
    snowflake(m)


def conveyor(m, s):
    # One 0.8 m pallet transfer on each side, clear of the personnel approach.
    m.box(s*7.225,0,.591,.107,1.736,1.827,EDGE)
    m.box(s*7.297,0,.76,.057,1.568,1.509,INK)
    m.box(s*7.338,0,1.08,.059,1.48,1.127,METAL)
    for y in (-.704,.704):
        m.box(s*7.615,y,.615,.757,.071,.181,EDGE)
        if not m.far: m.box(s*7.823,y,0,.088,.081,.631,EDGE)
    if m.far:
        m.box(s*7.613,0,.71,.757,1.391,.09,METAL)
        return
    for i in range(5):
        x=s*(7.383+i*.136)
        m.rod((x,-.67,.738),(x,.67,.738),.062,METAL if i<4 else TEAL)
    if m.near:
        for i in range(8):
            m.box(s*7.369,0,1.103+i*.13,.02,1.43,.021,EDGE)


def gallery(m):
    # The visor projects past the top of the sloped glazing.
    m.box(0,-4.727,5.134,13.98,2.61,3.147,ENAMEL)
    m.box(0,-5.051,5.06,14.137,3.267,.256,TEAL)
    m.box(0,-5.125,5.316,14.09,3.136,.092,METAL)
    m.box(0,-5.00,7.714,14.083,3.055,.194,ENAMEL)
    m.box(0,-4.831,8.234,14.054,2.927,.185,TEAL)
    m.box(0,-4.8,8.413,13.795,2.612,.031,METAL)
    def pt(x,z,offset=0):
        return (x,-6.069-(z-5.408)*.146-offset,z)
    def pane(a,b,z,h,c,off=0):
        m.poly([pt(a,z,off),pt(b,z,off),pt(b,z+h,off),pt(a,z+h,off)],c)
    pane(-6.835,6.835,5.40,2.326,GLASS)
    pane(-6.835,6.835,5.405,.536,INK,.011)
    for x in (-6.916,6.916):
        m.solid([[(a,b,z) for a,b in [(x-.096,pt(x,z)[1]),(x+.096,pt(x,z)[1]),
                                       (x+.096,-5.971),(x-.096,-5.971)]] for z in (5.4,7.718)],ENAMEL)
    for i in range(11):
        x=-6.81+1.362*i
        pane(x-.04,x+.04,5.41,2.31,DARK,.074)
        if m.near:
            pane(x-.04,x-.021,5.41,2.31,EDGE,.077)
            if i<10:
                # Slanted reflections and recessed monitor silhouettes behind the glass.
                m.poly([pt(x+.07,5.53,.012),pt(x+.41,5.53,.012),
                        pt(x+1.184,7.62,.012),pt(x+.808,7.62,.012)],'446572')
                if i in (1,2,4,7,8):
                    pane(x+.095,x+1.275,5.865,.072,'788986',.018)
                    pane(x+.65,x+.726,5.929,.14,INK,.024)
                    pane(x+.288,x+1.086,6.044,.461,INK,.031)
                    pane(x+.337,x+1.034,6.092,.364,'477DA0',.042)
                    pane(x+.356,x+.577,6.116,.292,'6394B7',.05)
                    for j in range(3): pane(x+.654,x+.929,6.134+j*.109,.02,'A0C6CC',.05)
                    pane(x+.233,x+1.133,7.438,.037,LAMP,.05)


def dock(m,x,opened):
    facade(m,x,-6.026,1.2,3.52,.304,3.704,RUBBER,.061)
    facade(m,x,-6.205,1.203,2.998,.088,3.078,INK)
    m.box(x,-6.309,4.249,3.572,.678,.611,DARK,.089)
    for s in [-1,1]:
        m.box(x+s*1.607,-6.309,1.203,.318,.527,3.227,RUBBER,.021)
        facade(m,x+s*1.58,-6.597,1.204,.177,.091,.784,GOLD)
        m.box(x+s*1.232,-6.848,.676,.353,.154,.638,DARK,.023)
    m.box(x,-6.448,1.203,2.832,.592,.048,EDGE)
    if not opened:
        facade(m,x,-6.28,1.249,2.921,.081,3.027,METAL)
        if not m.far:
            for i in range(15):
                facade(m,x,-6.329,1.285+i*.193,2.894,.023,.025,EDGE)
    else:
        facade(m,x,-6.271,1.26,2.874,.083,3.035,'426D93')
        facade(m,x,-6.461,1.258,1.295,.397,.144,'AB8355')
        for i in range(3):
            facade(m,x,-6.46,1.424+.422*i,1.238,.369,.413,'C5B5A5')
        if not m.far:
            for i in range(12):
                a=x-1.343+i*.242
                facade(m,a,-6.33,1.315,.033,.022,2.931,'8DAFCB')
                if abs(a-x)<.613: facade(m,a,-6.656,1.433,.022,.02,1.22,'EFF5FB')
            m.box(x,-6.693,1.252,2.77,.066,.016,FROST)
    if not m.far:
        facade(m,x-1.964,-6.063,2.764,.173,.149,.569,INK)
        for i,c in enumerate(['51F29A' if opened else '34564B','895532' if opened else 'FFB535']):
            facade(m,x-1.965,-6.154,2.862+i*.224,.119,.052,.129,c,.03)


def wing(m):
    m.box(-.475,-5.068,0,13.088,3.406,1.2,CONCRETE)
    m.box(-.475,-4.703,1.2,13.006,2.542,3.939,ENAMEL)
    m.box(6.522,-4.117,0,1.044,1.409,5.141,ENAMEL)
    m.box(6.529,-4.861,1.198,.968,.14,2.296,EDGE)
    facade(m,6.529,-4.941,1.21,.849,.066,2.195,METAL)
    facade(m,6.529,-4.989,2.489,.401,.045,.469,GLASS)
    m.box(6.529,-5.021,3.753,.511,.199,.098,LAMP)
    m.box(6.889,-5.343,4.528,.268,1.164,.558,ENAMEL)
    if not m.far: m.box(6.251,-5.041,2.144,.073,.127,.259,METAL)
    if m.far:
        m.slab(6.073,7.141,-6.951,-4.973,lambda x,y:.076+(y+6.951)*.567,.075,CONCRETE)
    for j in range(0 if m.far else 7):
        m.box(6.608,-6.814+j*.283,0,1.081,.284,(j+1)*1.2/7,CONCRETE)
    for x in (6.092,7.12):
        if not m.far:
            for j in (0,3,6): m.box(x,-6.815+j*.283,(j+1)*1.2/7,.052,.051,.956,GOLD)
            m.rod((x,-6.815,1.123),(x,-5.117,2.155),.032,GOLD)
    for x in (-5,-1,3): dock(m,x,x==-1)
    gallery(m)
    if not m.far:
        for y in (-5.729,-4.417):
            for x in (-7.019,7.022): m.box(x,y,5.328,.016,.023,2.77,EDGE)
        m.box(-1,-6.456,4.977,11.779,.94,.095,METAL)
        for x in [-6.51,-3,1,4.51]:
            m.rod((x,-6.585,4.898),(x,-6.18,5.042),.047,EDGE)


def cooling(m):
    # Three enclosed units under the independent rear service walkway.
    m.box(1.35,5.376,2.973,10.412,2.492,.215,EDGE)
    m.box(1.35,5.376,3.174,10.417,2.494,.063,METAL)
    for x in (-3.664,-.058,3.177,6.362):
        for y in (4.326,6.482):
            if not m.far: m.box(x,y,0,.343,.348,.323,CONCRETE)
            m.box(x,y,0,.147,.151,3.028,EDGE)
            if m.near:
                d=1 if x<1 else -1
                m.rod((x,y,2.314),(x+d*.622,y,2.997),.047,EDGE)
    for i,x in enumerate(MACHINES):
        m.box(x,5.351,0,2.615,1.993,.294,CONCRETE)
        m.box(x,5.287,.289,2.386,1.764,1.907,BLUE,.112)
        facade(m,x,6.183,.553,1.964,.057,1.469,'416988')
        facade(m,x,6.223,.667,1.53,.054,.731,INK)
        if m.near:
            for j in range(7): m.box(x,6.261,.72+j*.096,1.494,.028,.025,EDGE)
            m.box(x+.676,6.226,1.795,.33,.081,.116,DARK)
            m.box(x+.676,6.278,1.823,.209,.039,.044,'EFAC36' if i==2 else '5DE49A')
            m.rod((x,5.428,2.189),(x,5.428,2.706),.122,METAL)
    # Condenser plenum, inlet louvres, recessed fan guards.
    for x in (-.755,4.025):
        m.box(x,5.087,3.237,4.457,1.824,2.045,METAL,.067)
        facade(m,x,6.009,3.462,4.236,.045,1.614,DARK)
        if not m.far:
            m.box(x,6.052,3.446,.097,.089,1.666,METAL)
            for j in range(10):
                facade(m,x,6.041,3.51+j*.164,4.176,.081,.058,'B1BDC6')
    for x in FANS:
        m.post((x,5.087,5.276),(x,5.087,5.429),.732,EDGE,end=DARK,sides=20 if m.near else 9)
        if m.near:
            for i in range(-6,7):
                y=i*.106
                w=2*(.698**2-y*y)**.5
                m.box(x,5.087+y,5.557,w,.019,.018,EDGE)
                m.box(x+y,5.087,5.575,.019,w,.016,EDGE)
    # Stairs run east along the remaining 3.9 metres of the north strip.
    if m.far:
        m.slab(-7.777,-3.859,5.347,6.484,lambda x,y:3.237*(x+7.777)/3.918+.084,.083,EDGE)
    else:
        for i in range(17):
            m.box(-7.662+i*.23,5.907,(i+1)*3.237/17-.071,.236,1.142,.071,METAL)
        for y in (5.367,6.448):
            m.rod((-7.772,y,.056),(-3.814,y,3.183),.07,EDGE)
            m.rod((-7.772,y,1.112),(-3.814,y,4.212),.037,GOLD)
            for i in (0,5,10,16): m.box(-7.662+i*.23,y,(i+1)*3.237/17-.061,.041,.045,1.097,GOLD)
        for z in (3.768,4.204): m.box(1.345,6.527,z,10.385,.06,.047,GOLD)
        for j in range(9): m.box(-3.82+j*1.289,6.527,3.228,.053,.05,1.019,GOLD)
        m.box(6.456,5.397,4.199,.056,2.281,.051,GOLD)
        m.box(6.456,4.279,3.238,.047,.047,1.006,GOLD)
        # Continuous pipework from the distribution header to both condensers.
        m.box(6.772,3.974,2.182,.673,.419,2.455,EDGE)
        for i in range(2):
            x=6.616+i*.292
            z=3.754+i*.463
            m.rod((x,3.94,z),(x,5.168,z),.111,METAL)
            m.rod((x,5.168,z),(6.123,5.168,z),.111,METAL)
            m.rod((x,4.666,z),(x,4.792,z),.135,EDGE)
        m.rod((-1.42,5.428,2.661),(5.921,5.428,2.661),.11,METAL)
        for x in (-1.42,4.64): m.rod((x,5.428,2.651),(x,5.428,3.295),.112,METAL)
    # High alarm repeater on the roof and a local indicator on the stair landing.
    for x,y,z,h in [(6.484,2.55,14.982,1.284),(-3.581,4.699,3.237,1.772)]:
        if m.far and z<10: continue
        m.box(x,y,z,.251,.251,.121,EDGE)
        m.box(x,y,z+.101,.098,.098,h,DARK)
        for i,c in enumerate((DARK,'B84234','8B6435','46FA99',DARK)):
            m.box(x,y,z+h+i*.133,.203,.203,.131,c,.036)


def fan(x):
    def build(m):
        for i in range(6):
            a=i*tau/6
            m.poly([(x+r*cos(a+t),5.087+r*sin(a+t),5.483+h) for r,t,h in
                    [(.072,0,0),(.666,.172,0),(.642,.612,.023),(.101,.766,.036)]],METAL)
        if not m.far: m.rod((x,5.087,5.418),(x,5.087,5.55),.119,EDGE)
    return build


def highbay(m):
    shell(m)
    wing(m)
    cooling(m)
    for s in (-1,1): conveyor(m,s)


if __name__=='__main__':
    project=Path(sys.argv[sys.argv.index('--project')+1])
    output=Path(sys.argv[sys.argv.index('--output')+1])
    export(project,output,'frozen_storage_g2','HighbayFreezer','HighbayFreezer',highbay,(8,7,17),
           modern=True,finish_uv_metres=(.24,.31),
           parts=[(f'Fan{i}',(x,5.087,5.483),fan(x)) for i,x in enumerate(FANS)],
           markers=[('Port_goods_in',(-8,0,.8)),('Port_goods_out',(8,0,.8))])
