"""Project Rebirth bridge kits, Blender Z up. The central span fits the river.
The graded spans start halfway along the dry approaches. Z=2 is the dry bank datum.
"""
from pathlib import Path
import json
import sys
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from armouries import LAMP
from civic_mesh import export
from sanitation import TIMBER

ROAD = 2.27
OAK, END, BOLT = "wood_A59483","wood_E9DDCD","524B41"
STEEL, ALLOY, CONCRETE = "65717A","ABB5BD","C0BAAB"
ASPHALT, WHITE, DARK, GOLD = "52545A","F0EBDB","353D45","EDAA34"


def timber(m,left,right,side):
    w = right-left
    cx = (right+left)*.5
    n = round(w/.25) if m.near else round(w/.5) if not m.far else 1
    for j in range(n):
        x=left+(j+.5)*w/n
        m.box(x,0,ROAD-.135,w/n-.006,3.96,.135,m.rng.choice(TIMBER))
        if m.near:
            for y in (-1.44,1.44):
                m.box(x,y,ROAD,.036,.036,.006,BOLT)
    for y in (-1.62,-.56,.56,1.62):
        m.box(cx,y,ROAD-.434,w,.244,.30,OAK)
    if side:
        for i in range(3):
            m.box(cx-side*.2,0,1.086+i*.25,.54,3.93,.245,TIMBER[i])
        m.box(cx+side*.18,0,1.63,.63,3.92,.205,OAK)
    for sign in (-1,1):
        y=sign*1.815
        for h in (.43,.94):
            m.box(cx,y,ROAD+h,w,.121,.122,TIMBER[1])
        for x in ([cx+side*.36,cx-side*.36] if side else [0]):
            m.box(x,y,ROAD-.39,.221,.224,1.535,OAK,.015)
            m.box(x,y,ROAD+1.145,.22,.22,.022,END)
            if m.far: continue
            for h in (-.148,.438,.94):
                m.box(x,y,ROAD+h,.238,.244,.122,BOLT,.015)
                if m.near:
                    for dx in (-.061,.061):
                        m.box(x+dx,y+sign*.122,ROAD+h+.04,.031,.024,.031,"B29E7D")


def roadway(m,left,right,side,lanes):
    x,w,y=(left+right)*.5,right-left,2*lanes
    m.box(x,0,ROAD-.28,w,2*y,.21,CONCRETE if lanes==2 else DARK)
    m.box(x,0,ROAD-.07,w,2*y-.45,.07,ASPHALT)
    if lanes==6:
        m.box(x,0,ROAD,w,.36,.55,CONCRETE)
        m.box(x,0,ROAD+.55,w,.27,.054,ALLOY)
    elif lanes==2:
        if not side:
            m.box(x,0,ROAD,w*.51,.156,.014,WHITE)
    for sign in (-1,1):
        m.box(x,sign*(y-.66),ROAD,w,.12,.014,WHITE)
        if lanes>2:
            m.box(x,sign*(.31 if lanes==6 else .134),ROAD,w,.119,.015,GOLD)
            if not side:
                count=max(1, round(w/6))
                for j in range(count):
                    for line in range(1,lanes//2):
                        m.box(left+w*(j+.5)/count,sign*line*3.85,ROAD,w*.48/count,.142,.014,WHITE)
        edge=sign*(y-.218)
        m.box(x,edge,ROAD,w,.43,.247,CONCRETE)
        for h in ([.88] if m.far else [.53,.91]):
            m.box(x,edge,ROAD+h,w,.166,.139,ALLOY if lanes!=4 else STEEL)
        count=max(1,round(w/(9 if m.far and lanes==6 else 4 if m.far else 2.4)))
        for j in range(count):
            px=left+w*(j+.5)/count
            m.box(px,edge,ROAD+.24,.114,.129,.69,STEEL)
            if side or m.near:
                m.box(px,edge,ROAD+1.048,.138,.16,.066,GOLD if lanes==2 else LAMP)


def bridgehead(m, side):
    """Level approach slab, bank retaining wall, wing returns and end blocks."""
    bank = side*half
    x = bank + side*landing_m/2
    end = bank + side*landing_m
    edge = width-.24
    finish = "E5E0D1" if grade == 4 else CONCRETE
    accent = [None,None,GOLD,"DF7628","298E92"][grade]
    # Ground-level reinforced seat and a movement joint at the foot of the ramp.
    m.box(x,0,1.56,landing_m,2*width,.41,finish)
    m.box(bank+side*.39,0,.36,.78,2*width-.04,1.2,finish,.06)
    m.box(bank+side*.41,0,.22,.82,2*width,.18,STEEL)
    m.box(bank+side*.113,0,1.97,.21,2*width-.95,.042,DARK)
    for dx in (.04,.178):
        m.box(bank+side*dx,0,2.012,.027,2*width-.97,.013,ALLOY)
    # Paved approaches carry the lane markings across the full dry landing.
    length=landing_m-.23
    centre=x+side*.115
    n=max(1,round(length/5))
    for j in range(lanes):
        cy=-width+2+4*j
        m.box(centre,cy,1.97,length,3.983,.03,"B2AD9E" if grade==2 else "66686A")
        if m.near:
            for i in range(10):
                m.box(bank+side*.11,cy-1.7+i*.37,2.012,.094,.053,.014,STEEL)
    if lanes==6:
        m.box(x,0,2,landing_m-.01,.39,.55,finish,.115)
        m.box(x,0,2.55,landing_m-.05,.28,.059,ALLOY)
    for sign in (-1,1):
        y=sign*edge
        m.box(x,y,.65,landing_m-.01,.47,.94,finish)
        m.box(x,y,1.97,landing_m,.48,.39,finish)
        if lanes>2:
            m.box(centre,sign*(width-.66),2,length,.12,.014,WHITE)
            m.box(centre,sign*(.31 if lanes==6 else .134),2,length,.119,.015,GOLD)
            for j in range(n):
                for line in range(1,lanes//2):
                    m.box(bank+side*(.23+length*(j+.5)/n),sign*line*3.85,2,length*.48/n,.142,.014,WHITE)
        # Solid return at the entrance, with regularly spaced reflectors.
        a,b=sorted([bank,end])
        m.slab(a+.02,b-.02,y-.215,y+.215,lambda px,py:2.69+.45*min(1,abs(end-px)/landing_m),.55,finish)
        m.box(bank+side*.29,y,2.19,.56,.474,1.03,finish,.045)
        m.box(bank+side*.29,y,3.22,.545,.473,.068,STEEL)
        m.box(bank+side*.29,y,3.29,.424,.4,.077,GOLD if grade==2 else LAMP)
        m.box(end-side*.24,y,2.24,.465,.47,.546,STEEL,.04)
        for z in (2.33,2.61):
            m.box(end-side*.238,y,z,.475,.48,.104,accent)
        for j in range(2,int(landing_m),2):
            m.box(bank+side*j,y,2.49,.065,.49,.18,accent)
        if m.near:
            for j in range(5):
                m.box(bank+side*(.48+.17*j),y-sign*.37,2.01,.098,.182,.012,DARK)
        if lanes == 4:
            # The towers bear on the abutments, outside the four lanes.
            px=bank+side*.68
            py=sign*7.62
            m.box(px,py,2,1.35,.75,.78,finish,.065)
            m.box(px,py,2.78,1.19,.73,.22,ALLOY,.04)
            m.box(px,py,3,.83,.697,9.64,DARK,.08)
            for z in (3.54,11.37,11.72):
                m.box(px,py,z,.88,.728,.172,accent)
            m.box(px,py,12.64,1.03,.73,.13,ALLOY)
            m.box(px,py,12.77,.22,.23,.093,LAMP)
            m.rod((px,py,12.23),(bank,py,11.55),.103,ALLOY)
            m.rod((px,py,10.47),(px,sign*5.85,12.18),.167,DARK)
    if lanes == 4:
        m.box(bank+side*.68,0,11.95,.859,15.35,.694,DARK,.04)
        m.box(bank+side*.68,0,12.644,.9,15.31,.054,STEEL)


def frame(m, left, right):
    """Build the road, rails and load-bearing members together before grading."""
    x, w = (left+right)/2, right-left
    if grade == 2:
        for y in (-3.45,-1.2,1.2,3.45):
            m.box(x,y,1.25,w,.173,.668,"546775")
            for z in (1.19,1.905): m.box(x,y,z,w,.45,.084,STEEL)
            if not m.far:
                count=max(1,round(w/2))
                for j in range(count):
                    px=left+(j+.5)*w/count
                    m.box(px,y,1.26,.094,.42,.65,"77909A")
                    if m.near:
                        for z in (1.34,1.74): m.box(px,y,z,.145,.444,.09,"916947")
    for sign in (-1,1):
        if grade == 3:
            y=sign*7.62
            m.box(x,y,1.42,w,.634,.59,"3B4349")
            m.box(x,y,1.37,w,.708,.105,ALLOY)
            count=max(1,round(w/4))
            for j in range(count): m.box(left+(j+.5)*w/count,y,1.34,.32,.739,.68,"DF7628")
        if grade == 4:
            m.box(x,sign*11.67,1.12,w,.62,.88,"E5E0D1")
            m.box(x,sign*11.72,1.35,w,.56,.194,"298E92")
            m.box(x,sign*11.68,1.01,w,.59,.12,DARK)
            if m.near:
                for i in range(round(w/4)):
                    m.box(left+1+i*4,sign*11.99,1.401,1.615,.02,.054,LAMP)
    if not m.far:
        count=max(1,round(w/3))
        for j in range(count):
            m.box(left+(j+.5)*w/count,0,1.34,.25,2*width-1,.61,STEEL)


def suspension(m, left, right):
    n = max(2,round((right-left)/(3 if m.far else 1.5)))
    for sign in (-1,1):
        y=sign*7.62
        def cable(i):
            px=left+(right-left)*i/n
            return (px,y,6.65+4.9*(px/half)**2)
        for j in range(n):
            a,b=cable(j),cable(j+1)
            m.rod(a,b,.103,ALLOY)
            if a[0] <= -half: continue
            x,_,z=a
            base=1.595+lift(x)
            m.box(x,y,base,.067,.068,z-base,STEEL)
            if m.near: m.box(x,y,z-.1,.19,.205,.214,DARK,.02)


def stay(m, sign, x, z):
    # Cable fan pivots at the ramp crest. The outer pylon and abutments
    # never stretch when the level middle is fitted to a different river.
    y=sign*11.78
    top=lift(x)+3.12
    m.rod((-crest,sign*.87,z),(x,y,top),.095,STEEL)
    if not m.far:
        m.box(x,y,top-.86,.67,.43,.86,"E5E0D1",.06)
        m.box(x,y,top,.57,.42,.09,"298E92")


def mast(m):
    ivory="E5E0D1"
    # Keep the pylon foot on the bank and the crown at the new crest.
    def station(u):
        return -crest+(u-20)*1.7
    def ring(cx,cy,z,a,b):
        return [(cx+a*s,cy+b*t,z) for s,t in [(-.7,-1),(.7,-1),(1,-.7),(1,.7),(.7,1),(-.7,1),(-1,.7),(-1,-.7)]]
    for sign in (-1,1):
        m.box(station(1.7),sign*11.43,.44,3.28,1.11,4.02,ivory,.16)
        m.solid([ring(station(px),py*sign,z,a,b) for px,py,z,a,b in [
            (1.7,11.45,4.4,1.46,.55),(5.4,11.34,10.0,1.33,.56),
            (8.7,10.03,14.3,1.21,.66),(12.1,6.99,18.56,1.07,.79),
            (18.25,1.0,25.13,.96,1.0),(20,.55,27.22,.97,.55)]],ivory)
        for j in range(6): stay(m,sign,-half+3.7+5.9*j,26.8-.25*j)
    m.solid([ring(station(10.84),0,17.16,1.06,8.34),ring(station(12.17),0,18.79,1.07,7.12)],ivory)
    m.solid([ring(station(18.24),0,25.04,1.02,1.64),ring(-crest,0,27.25,1.09,1.25)],ivory)
    for z,h,c in ((27.25,.44,"298E92"),(27.69,.125,LAMP),(27.815,.2,ivory)):
        m.solid([ring(-crest,0,z,1.11,1.25),ring(-crest,0,z+h,1.11,1.25)],c)


def lift(x):
    return rise*min(1,max(0,(half-abs(x))/run))


def segment(m,left,right,side):
    start=len(m.vertices)
    roadway(m,left,right,0,lanes)
    frame(m,left,right)
    # These parts end exactly at the changes of grade. Vertical posts remain
    # plumb, and longitudinal beams, paint, barriers and curbs follow the road.
    for i in range(start,len(m.vertices)):
        x,y,z=m.vertices[i]
        m.vertices[i]=(x,y,z-ROAD+2+lift(x))
    if grade==3:
        suspension(m,left,right)
    if grade==4 and side<0:
        mast(m)
    if grade==4 and not side:
        n=4 if m.far else 7
        for sign in (-1,1):
            for i in range(n):
                stay(m,sign,left+(right-left)*(i+.8)/n,25.36+1.78*i/(n-1))
    if side:
        # Bridge seat, elastomer bearings and tapered concrete wing walls.
        for sign in (-1,1):
            y=sign*(width-.5)
            m.box(side*(half-.46),y,.45,.92,.92,.45,CONCRETE,.04)
            m.box(side*(half-.46),y,.9,.73,.77,.23,DARK)
            if grade==4:
                m.slab(side*(half-7) if side>0 else -half,
                       half if side>0 else -half+7,y-.44,y+.44,
                       lambda px,py:.71+lift(px),.63,CONCRETE)
        m.box(side*(crest+.05),0,2+rise,.1,width*2-.95,.012,DARK)


if __name__ == "__main__":
    project = Path(sys.argv[sys.argv.index("--project")+1])
    output = Path(sys.argv[sys.argv.index("--output")+1])
    kind = sys.argv[sys.argv.index("--kind")+1]
    grade = int(kind[-1])
    catalogue=json.loads((project/'data/catalog/buildings.json').read_text())
    plan=next(row for row in catalogue if row['id']==('bridge' if grade==1 else kind))
    lanes=plan['lanes']
    reach=plan['bank_reach_m']
    landing_m=reach if grade==1 else reach/2
    half=plan['reference_span_m']/2 + reach-landing_m
    width=lanes*2
    run,rise=plan.get('ramp_run_m',0),plan.get('ramp_rise_m',0)
    crest=half-run
    def landing(m,side):
        if grade==1:
            timber(m,-half-landing_m,-half,-1) if side<0 else timber(m,half,half+landing_m,1)
        else:
            bridgehead(m,side)
    banks=[("LandingA",(-half,0,0),lambda m: landing(m,-1)),
           ("LandingB",(half,0,0),lambda m: landing(m,1))]
    if grade>1:
        banks.extend([("RampA",(-half,0,0),lambda m: segment(m,-half,-crest,-1)),
                      ("RampB",(half,0,0),lambda m: segment(m,crest,half,1))])
    middle = (lambda m: timber(m,-half,half,0)) if grade==1 else (lambda m: segment(m,-crest,crest,0))
    export(project,output,kind,"Bridge","Span",middle,
           (half+landing_m+.01,width+.01,[4,5,16,32][grade-1]),wood=grade==1,lamps=grade>=3,
           modern=grade>=3,parts=banks)
