"""Gas Treatment & Purification. Layout B, +X faces the host."""
from oil_services import *
from oil_distillation import jacket, skirt, crown, walk, switchback, manifold, pump_set, RACK
from oil_finishing import cover
from equipment import cooling
from refinery_storage import gas_holder

BEDS=(-15.2,-11,-6.8,-2.6)
ROWS=(-13.75,-4.85)

def saddle(m,x,y,top):
    m.box(x,y,.11,.53,.51,.38,'concrete')
    m.box(x,y,.49,.18,.18,top-.63,'graphite')
    m.box(x,y,top-.14,.25,.79,.14,'gun')

def platform(m,a,b,y,h):
    deck(m,a,b,y-1.55,y,h,'flr')
    n=ceil((b-a)/4)
    for i in range(n+1):
        x=a+.18+(b-a-.36)*i/n
        for v in (y-.12,y-1.43):
            m.box(x,v,.11,.39,.39,.3,'concrete')
            m.box(x,v,.41,.14,.14,h-.55,'graphite')
            m.beam((x,v,h-1.04),(x+(.7 if i<n else -.7),v,h-.17),.09,.09,'steel')
    cage(m,a+.66,y-1.61,.11,h)

def scrubbers(m):
    for x,y,r,h,n in [(-14,17,2.78,29.65,5),(-1,16.8,2.55,12.55,2)]:
        m.group('Absorber' if n==5 else 'Regenerator')
        skirt(m,x,y,r,3.67)
        landings=[.11+(j+1)*5.58 for j in range(n)]
        if n==5:
            # Leave one off-white band midway between each of the upper four walks.
            stripes=[(a+b)/2 for a,b in zip(landings[-4:],landings[-3:])]
            jacket(m,x,y,r,3.67,h,'enamel',stripes,'jacket')
        else:
            jacket(m,x,y,r,3.67,h,'jacket',[],'enamel')
        for z in landings:
            if n==2:m.cyl(x,y,z-1.7,r+.04,3.,'enamel',96)
            walk(m,x,y,r,z,n==5,n==2)
            cover(m,x,y-r,z+.81,.43)
        crown(m,x,y,r,h,1.45)
        if n==5:switchback(m,(x,y),r,n,'Absorber stairs')
        else:cage(m,x,y-r-1.2,.11,11.27)
    m.group('Solvent circulation')
    run(m,[(-14,17,31.57),(-14,17,33),(-18.52,17,33),(-18.52,17,4.6),
           (-18.52,10.1,4.6),(-1,10.1,4.6),(-1,14.4,4.6)],.31)
    run(m,[(-1,16.8,14.48),(-1,16.8,17.65),(-1,21.85,17.65),(-14,21.85,17.65),
           (-14,21.85,12.32),(-14,19.6,12.32)],.29)
    for x in (-11,-5):
        saddle(m,x,10.1,4.29)
        saddle(m,x,21.85,17.36)
    cooling(m,6.55,26,1,6,7.2)
    for n,x in enumerate((0,4.9,9.8,14.7)):
        pump_set(m,x,20.87,'azure',n)
        m.group('Coolant circulation %d'%n)
        run(m,[(x-.96,20.87,1.69),(x-.96,20.87,4.98),(x-.96,24.45,4.98),
               (x-.96,24.45,6.5)],.148)

def adsorbers(m):
    for j,y in enumerate(ROWS):
        m.group('Swing beds %d'%j)
        platform(m,-17.1,-.7,y-1.98,3.62)
        # The top nozzle of every bed has its own isolation valve.
        for x in BEDS:
            skirt(m,x,y,1.71,2.15)
            jacket(m,x,y,1.71,2.15,8.36,'jacket',[],'enamel')
            m.cyl(x,y,2.15,1.76,3.1,'enamel',80)
            crown(m,x,y,1.71,8.36,.94)
            cover(m,x,y-1.74,4.42,.39)
            run(m,[(x,y,9.82),(x,y,10.85),(x,y+2.38,10.85)],.167)
            run(m,[(x,y-1.61,2.75),(x,y-3.81,2.75),(x,y-3.81,1.56)],.184)
            for u in (x-.74,x+.74):
                m.rod((u,y-1.41,4.21),(u,y-2.1,4.21),.098,'steel')
                tee(m,u,y-2.09,4.21,.15)
        for v,z,r in [(y+2.38,10.85,.254),(y-3.81,1.56,.224)]:
            run(m,[(BEDS[0]-.32,v,z),(BEDS[-1]+.32,v,z)],r)
            for x in (BEDS[0]-.32,BEDS[-1]+.32):
                m.ring(x,v,z,r,.074,'gun','X',20)
            for x in (-13.1,-4.7):saddle(m,x,v,z-r)
    m.group('Bed equalisation')
    for v in ROWS:
        run(m,[(-9,v-3.81,1.56),(-9,v-3.81,.14)],.16,'steel')

def receivers(m):
    m.group('Condensate knockouts')
    for y in (8.8,16.45):
        drum(m,11.6,y,4.,2.,10.5,'brushed')
        platform(m,6.28,16.95,y-2.23,3.08)
        for x in (8.7,11.6,14.5):
            cover(m,x,y-2.,4.,.365)
            m.cyl(x,y,5.91,.22,.69,'steel')
            collar(m,x,y,6.47,.33,'gun',.115,10)
        run(m,[(11.6,y,2.1),(11.6,y,.15)],.19,'steel')
    run(m,[(8.7,8.8,6.5),(8.7,8.8,7.5),(8.7,16.45,7.5),(8.7,16.45,6.5)],.244)
    run(m,[(14.5,16.45,6.5),(14.5,16.45,8.3),(14.5,25,8.3),(14.5,25,6.59)],.231)
    run(m,[(17.92,8.8,4),(18.53,8.8,4),(18.53,16.45,4),(17.92,16.45,4)],.27)

def crossover(m):
    manifold(m)
    m.group('Five separate transfer lines')
    # Inside turns follow the outside turn, with constant centre spacing.
    for i in range(5):
        x=RACK[1+i]
        y=(2-i)*1.057
        v=3.1+i*.64
        u=(-15.2,-11,-6.8,-2.6,-.95)[i]
        h=12.16
        route=[(x,y,5.46),(x,y,h),(x,v,h),(u,v,h)]
        if i<2:route.extend([(u,ROWS[i]+2.38,h),(u,ROWS[i]+2.38,10.85)])
        if i==2:route.extend([(u,v,7.7),(-14,v,7.7),(-14,14.36,7.7)])
        if i==3:route.extend([(u,v,8.37),(11.6,v,8.37),(11.6,8.8,8.37),(11.6,8.8,6.48)])
        if i==4:route.extend([(u,v,8.96),(3.34,v,8.96),(3.34,16.45,8.96),(3.34,16.45,4),(5.31,16.45,4)])
        run(m,route,.167,'inox')
    for x in (-12.67,-8.92,-4.75,.48):
        for y in (2.63,6.11):
            m.box(x,y,.11,.46,.46,.42,'concrete')
            m.box(x,y,.53,.22,.22,11.32,'graphite')
            m.beam((x,y,10.6),(x,4,11.81),.13,.13,'steel')
        m.box(x,4.37,11.79,.21,3.94,.2,'gun')
    for y in (-8.83,-1.):trestle(m,-15.2,y,11.993,2.18)


def compressor_train(m):
    y,z=-23.93,2.42
    m.group('Two stage compressor skid')
    plinth(m,-1.5,y,27.8,4.2)
    platform(m,-15.5,12.,y-2.05,1.31)
    m.rod((-11,y,z),(8,y,z),.365,'steel',36)
    for s in SIDES:
        x=-1.5+s*10.56
        m.group('Recycle drive %d'%s)
        drive(m,x,y,z,'azure',4.,1.33)
        m.box(x,y,.49,3.94,2.18,.81,'steel')
        for j in range(2):
            u=-1.5+s*(2.+3.47*j)
            m.rod((u-1.65,y,z),(u+1.65,y,z),1.17,'brushed',64)
            for d in (-1.45,-1.24,1.24,1.45):
                m.ring(u+d,y,z,1.19,.111,'gun','X',44)
                m.box(u+d,y,.49,.19,2.35,1.37,'graphite')
            cover(m,u,y-1.17,z,.31)
            run(m,[(u,y,3.49),(u,y,4.63),(u,y+3.15,4.63),(u,y+3.15,2.13)],.184)
        q=-1.5+s*7.82
        for u in (q-.55,q+.55):
            m.ring(u,y,z,.83,.075,'yellow','X',32)
            for d in SIDES:m.box(u,y+d*.82,.5,.11,.13,1.97,'ochre')
        for j in range(23):
            a=j*pi/22
            m.rod((q-.57,y+.83*cos(a),z+.83*sin(a)),(q+.57,y+.83*cos(a),z+.83*sin(a)),.044,'yellow')
        m.group('Compressor coupling' if s==-1 else 'Pump coupling 9',(q,y,z))
        for j in range(8):
            a=j*tau/8
            m.rod((q-.54,y+.47*cos(a),z+.47*sin(a)),(q+.54,y+.47*cos(a),z+.47*sin(a)),.104,'brass')
    m.group('Compressor suction and delivery')
    for j,u in enumerate((-6.97,-3.5,.5,3.97)):
        v=y+3.15
        target=ROWS[j%2]-3.81
        if j==1:run(m,[(u,v,2.13),(u,v,.73),(-5.03,v,.73),(-5.03,target,.73),(-5.03,target,1.56)],.184)
        elif j==0:run(m,[(u,v,2.13),(u,v,1.56),(u,target,1.56)],.184)
        else:run(m,[(u,v,2.13),(u,v,1.56),(u,target,1.56),(-2.6,target,1.56)],.184)
    drum(m,13.88,y,2.76,1.21,4.7,axis='Y')
    run(m,[(3.97,y+1.2,4.63),(3.97,y+1.2,5.7),(13.88,y+1.2,5.7),(13.88,y+1.2,3.93)],.208)
    run(m,[(13.88,y-.65,3.91),(13.88,y-.65,4.95),(16,y-.65,4.95),
           (16,-5,4.95),(16,-5,.14)],.21)
    for v in (-21,-15,-9):trestle(m,16,v,4.74)
    saddle(m,8.16,y+1.2,5.492)

def gas_treatment(m):
    scrubbers(m)
    adsorbers(m)
    receivers(m)
    crossover(m)
    compressor_train(m)
    gas_holder(m,9.,-11.4,r=5.,header=(16.,4.95))
