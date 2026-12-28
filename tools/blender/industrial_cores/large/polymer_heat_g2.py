"""B3, Polymer Works heat recovery. The service face is +X. Blender Z is up."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from oil_bays import *
from oil_services import run
from oil_distillation import crown, jacket, skirt
from polymer_recovery import rotor, window
from works import stairs, deck, rail
from extrusion_line import pillar, trunk, union
from extrusion_g2 import finishes
from build_polymer_recovery import verify, instance
from verify import check_windows

KEY='polymer_heat_recovery'
DEST=ROOT/'art_source/industrial_cores/large/polymer/heat-recovery-g2'
MODEL=DEST/(KEY+'_g2.blend')
ARGS=sys.argv[sys.argv.index('--')+1:]
ROWS=(-9.,-2.6,3.8)
PUMPS=(-25.5,-21.5,-17.5)
RED,BLUE='resin','motorblue'
palette.update(deepTeal='164952',motorblue='155396',resin='B13727',stainless='C7CDCF',
               jacket='D7D5CE',peacock='28676C',duck='368188',mill='264A50',
               navy='254B65',incandescent='FFF2BC',lip='CA561D')
metals.update(['deepTeal','navy','jacket'])

def collar_x(m,x,y,z,r,k='gun'):
    m.rod((x-.14,y,z),(x+.14,y,z),r,k,48)
    for j in range(16):
        a=tau*j/16
        u,v=y+.88*r*cos(a),z+.88*r*sin(a)
        m.rod((x+.13,u,v),(x+.21,u,v),.055,'galv',6)

# Insulated removable panels use the existing refinery material families.
# The coarse folds and seams are geometry so they survive the GLB bake.
palette.update(heatPearl='E2E8E5',heatAlloy='B9C9CF',heatNickel='8DA4B1',
               heatSeal='253742',heatJade='147A79',heatSpine='194655')
metals.update(('heatPearl','heatAlloy','heatNickel','heatSeal','heatJade','heatSpine'))

def battery_finishes():
    from oil_surface import grain_finish
    spec={
        'heatPearl': (5,.21,.342,(1.42,1.42,.41),.128),
        'heatAlloy': (6,.74,.259,(.84,.84,6.1),.151),
        'heatNickel': (6,.69,.315,(5.6,5.6,.55),.166),
        'heatSeal': (7,.16,.54,(1.,1.,.8),.094),
        'heatJade': (7,.34,.286,(1.8,1.8,.4),.155),
        'heatSpine': (7,.45,.32,(2.,2.,.419),.124)}
    grain_finish({k:spec[k.split(':')[0]] for k in matcache if k.split(':')[0] in spec})

def panel_wall(m,axis,sign):
    # u runs left to right looking at each elevation. d is depth outside the jacket.
    def point(u,h,d):
        if axis==0:return (-9+sign*(10+d),-2+sign*u,h)
        return (-9-sign*u,-2+sign*(10+d),h)
    def strip(u,h,d,width,height,depth,k):
        m.box(*point(u,h,d),*((depth,width) if axis==0 else (width,depth)),height,k)
    def stud(u,h,d):
        m.rod(point(u,h,d),point(u,h,d+.046),.085,'heatSeal',12)
        m.rod(point(u,h,d+.04),point(u,h,d+.092),.057,'heatAlloy',6)
    m.group('Battery / ceramic cassettes')
    for i in range(6):
        u=-8+3.2*i
        for row in range(10):
            z=2.29+2*row
            # Drawn metal returns around a ceramic-coated, shallow crowned face.
            def edge(w,h,cut,d):
                return [point(u+a,z+b,d) for a,b in (
                    (-w+cut,-h),(w-cut,-h),(w,-h+cut),(w,h-cut),
                    (w-cut,h),(-w+cut,h),(-w,h-cut),(-w,-h+cut))]
            skin='heatNickel' if row in (0,9) else 'heatPearl'
            tone=skin+':'+str(m.rand.choice((.94,.98,1.,1.04)))
            m.m.solid([edge(1.576,.979,.097,-.046),edge(1.576,.979,.097,.029),
                       edge(1.505,.913,.14,.075),edge(1.433,.853,.148,.075),
                       edge(1.37,.79,.162,.107)],'heatAlloy',tone)
            # A pressed bead and a pair of locks across the bottom fold.
            for dz in (-.61,-.49):
                strip(u,z+dz,.113,2.39,.038,.025,'heatAlloy')
            for s in SIDES:
                strip(u+1.22*s,z+.692,.113,.182,.063,.025,'heatNickel')
        # Deep reveals divide the long sides into three pairs of removable panels.
        if i%2==1 and i!=5:
            strip(u+1.6,1.3,.057,.245,20.,.15,'heatSpine')
            strip(u+1.6,1.3,.136,.114,20.,.037,'heatAlloy')
    # Expansion bands with stainless slip joints and a protected instrument raceway.
    m.group('Battery / tension bands')
    for h in (1.29,5.29,9.29,13.29,19.29,21.26):
        accent=h in (13.29,19.29)
        width=.499 if accent else .21
        strip(0,h-width/2,.093,19.5,width,.129,'heatJade' if accent else 'heatNickel')
        for s in SIDES:
            strip(0,h+s*width*.48-.022,.165,19.51,.048,.046,'heatAlloy')
        for u in (-6.4,-3.2,0,3.2,6.4):
            strip(u,h-width/2-.04,.165,.489,width+.08,.064,'heatSpine')
            for s in SIDES:stud(u+s*.136,h,.195)
    for s in SIDES:
        u=s*9.16
        strip(u,.91,.086,.67,20.65,.196,'heatSpine')
        strip(u,1.28,.196,.33,20.04,.046,'heatJade')
        for v in (u-.262,u+.262):strip(v,1.31,.198,.072,20.,.05,'heatAlloy')
        for h in (1.29,5.29,9.29,13.29,19.29,21.26):
            strip(u,h-.272,.236,.733,.544,.1,'heatNickel')
            for v in (u-.218,u+.218):stud(v,h,.28)
    # Strap-on temperature transmitters on the service side, linked by conduit.
    if axis==0 and sign==1:
        m.group('Battery / temperature monitor rail')
        for z in (12.61,12.743):
            m.rod(point(-8.96,z,.179),point(8.96,z,.179),.046,'heatAlloy',10)
        for u in (-6.4,-3.2,0,3.2,6.4):
            strip(u,12.24,.195,.947,.85,.24,'heatSpine')
            strip(u,12.31,.335,.82,.706,.071,'heatNickel')
            strip(u,12.57,.381,.613,.268,.037,'heatSeal')
            strip(u,12.652,.406,.451,.089,.019,'heatJade')
            for v in (-.22,0,.22):
                m.rod(point(u+v,12.434,.37),point(u+v,12.434,.423),.039,'brass',8)

def covers(m):
    from distillation_g2 import casing
    m.group('Battery / roof deck')
    # Perimeter service path and drainage channels, clear of the stair landing.
    m.box(-9,-2,21.91,20.,20.,.055,'heatNickel',.12)
    for s in SIDES:
        for j in range(32):
            m.box(-18.6875+j*.625,-2+s*9.12,21.963,.6,1.556,.024,'heatAlloy')
            m.box(-9+s*9.12,-10.06+j*.52,21.963,1.556,.494,.024,'heatAlloy')
        for j in range(4):
            d=s*(8.1+.057*j)
            m.box(-9,-2+d,21.965,16.61,.032,.048,'heatSeal')
            m.box(-9+d,-2,21.965,.032,16.22,.048,'heatSeal')
    for x in (-11.76,-6.24):
        m.box(x,-2,21.96,.595,16.29,.086,'heatSeal')
        for j in range(97):m.box(x,-10+j/6,22.041,.574,.077,.057,'heatNickel')
    # Six sealed lift-out lids. A bolted curb and captive latches keep the
    # raised covers independent of the surrounding inspection path.
    m.group('Battery / removable insulated covers')
    for x in (-14.52,-9,-3.48):
        for y in (-6.12,2.12):
            casing(m,x,y,21.951,4.94,7.84,.18,.394,'heatSpine')
            casing(m,x,y,22.116,4.75,7.634,.148,.38,'heatJade')
            casing(m,x,y,22.25,4.65,7.53,.117,.373,'heatSeal')
            casing(m,x,y,22.35,4.62,7.52,.362,.416,'heatAlloy',.15)
            casing(m,x,y,22.691,3.971,6.89,.073,.317,'heatPearl')
            for j in range(-3,4):
                casing(m,x+j*.521,y,22.758,.191,5.64,.091,.082,'heatAlloy',.031)
            for s in SIDES:
                for t in SIDES:
                    u,v=x+s*1.495,y+t*3.114
                    m.box(u,v,22.758,.54,.351,.061,'heatSpine',.063)
                    m.ring(u,v,22.851,.131,.045,'heatNickel','Y',16)
                for j in range(-2,3):
                    u,v=x+s*2.348,y+j*1.411
                    m.box(u,v,22.085,.253,.412,.415,'heatNickel',.044)
                    m.box(u-.085*s,v,22.495,.396,.23,.196,'heatAlloy',.033)
                    m.cyl(u,v,22.659,.083,.099,'heatSpine',6)

def battery(m):
    m.group('Battery / base and corner iron')
    m.box(-9,-2,.11,20.69,20.69,.58,'concrete',.17)
    m.box(-9,-2,.69,19.94,19.94,20.96,'heatSeal',.19)
    for s in SIDES:
        for t in SIDES:
            x,y=-9+s*9.84,-2+t*9.84
            m.box(x,y,.68,.76,.76,21.67,'deepTeal',.09)
            for z in (.69,5.49,10.59,15.27,20.93):
                m.box(x,y,z,.97,.97,.4,'graphite',.06)
                for d in SIDES:
                    m.rod((x+s*.47,y+d*.23,z+.2),(x+s*.54,y+d*.23,z+.2),.073,'galv',6)
    for z in (.7,21.32):
        m.box(-9,-2,z,20.49,20.49,.59,'deepTeal',.14)
        m.box(-9,-2,z+.51,20.6,20.6,.09,'brushed',.12)
    for axis in (0,1):
        for sign in SIDES:panel_wall(m,axis,sign)
    covers(m)
    m.group('Battery / roof deck')
    for s in SIDES:
        rail(m,(-18.89,-2+s*9.91,21.97),(.89,-2+s*9.91,21.97))
        rail(m,(-9+s*9.89,-11.91 if s<0 else -7.01,21.97),(-9+s*9.89,7.91,21.97))
    rail(m,(.89,-11.91,21.97),(.89,-8.12,21.97))
    m.group('Battery / access')
    # The same right-hand landing serves the inspection gallery and roof.
    y=stairs(m,2.3,-10.01,21.97,n=8,through=True)
    ledge=.11+(21.97-.11)*6/8
    for i in range(2,9,2):
        z=.11+(21.97-.11)*i/8
        if i==6:
            deck(m,1.19,3.38,y+.5,7.41,z,'rb')
            for u in (-6,-2,2,6.82):
                m.beam((1.,u,z-1.68),(3.23,u,z-.16),.18,.147,'graphite')
                m.box(2.16,u,z-.31,2.38,.2,.17,'steel')
        else:rail(m,(1.22,y+.5,z),(3.38,y+.5,z))
        if i<8:rail(m,(1.22,y-.5,z),(1.22,y+.5,z))
        else:deck(m,.86,1.22,y-.5,y+.5,z,'fb')
    # Thick refractory cheeks surround the luminous recess. Shutters clear the landing.
    for j in range(4):
        v=-4.84+j*3.61
        z=ledge+1.37
        m.group('Sight ports / jambs and shutters')
        for s in SIDES:
            m.box(1.41,v+s*.754,z-.9,.58,.296,1.8,'graphite',.044)
            m.box(1.41,v,z+s*.754-.148,.58,1.23,.296,'graphite',.032)
            m.box(1.417,v-.775,z+s*.894-.052,.15,3.5,.094,'brushed')
            m.box(1.49,v+s*.559,z-.61,.418,.103,1.22,'lip')
            m.box(1.49,v,z+s*.559-.051,.418,1.05,.102,'lip')
            for p in (-.726,0,.726):
                m.rod((1.68,v+.735*s,z+p),(1.76,v+.735*s,z+p),.059,'stainless',6)
        m.box(1.5,v-1.663,z-.782,.113,1.342,1.564,'steel',.05)
        for i in range(8):m.box(1.57,v-1.663,z-.69+i*.174,.029,1.24,.116,'brushed')
        m.roundpipe([(1.54,v-2.18,z-.29),(1.77,v-2.18,z-.29),(1.77,v-2.18,z+.29),(1.54,v-2.18,z+.29)],.037,'gun')
        m.group('Thermal reveal')
        m.box(1.263,v,z-.61,.062,1.22,1.22,'hearth')
        m.group('Thermal core')
        m.box(1.309,v,z-.463,.04,.926,.926,'incandescent')

def salt(m):
    x=-10.9
    for i,(v,col) in enumerate(((13.94,RED),(24.42,BLUE))):
        m.group('Salt buffer '+str(i))
        r=4.42
        skirt(m,x,v,r,1.17)
        jacket(m,x,v,r,1.17,11.87,'jacket',[9.63],col)
        crown(m,x,v,r,11.87,1.69)
        for j in range(32):
            a=tau*j/32
            m.tube([(x+r*cos(a)*cos(t*.103),v+r*sin(a)*cos(t*.103),11.87+1.69*sin(t*.103)) for t in range(15)],.025,'steel',6)
        for s in SIDES:
            a=s*.75
            u,w=cos(a),sin(a)
            m.rod((x+4.23*u,v+4.23*w,5.51),(x+4.81*u,v+4.81*w,5.51),.466,'steel',48)
            union(m,(x+4.8*u,v+4.8*w,5.51),(u,w,0),.34,12)
        for a in (1.58,3.48):
            def p(d,h):return (x+(r+d)*cos(a),v+(r+d)*sin(a),h)
            run(m,[p(-.14,1.8),p(.38,1.8),p(.38,8.8),p(-.14,8.8)],.082,'brushed')
            for h in (2.31,8.21):collar(m,*p(.38,h),.128,'steel')
        collar_x(m,x+r+.08,v,3.55,.87)
    m.group('Salt buffer / isolated level instruments')
    for v in (13.94,24.42):
        run(m,[(x-4.32,v,2.3),(-16.26,v,2.3),(-16.26,v,10.61),(x-4.32,v,10.61)],.144,'stainless')
        for z in (3.05,9.93):collar(m,-16.26,v,z,.191,'gun')


def motor(m,x,y,z,r,idx):
    """Suction at -X, electric drive on +X. One rigid rotating shaft with end fan."""
    label=('Compressor' if idx>2 else 'Pump')
    def shaft(a,b,d,k,n=48):
        m.rod((x+a*r,y,z),(x+b*r,y,z),d*r,k,n)
    m.group('Drive skid '+str(idx))
    m.box(x+1.33*r,y,.11,4.95*r,2.85*r,.37,'concrete',.088)
    for s in SIDES:
        m.box(x+1.32*r,y+s*.79*r,.48,4.72*r,.28,.168,'gun')
        for u in (0,2.1,3.12):
            m.box(x+u*r,y+s*.61*r,.648,.57*r,.62*r,z-.65,'deepTeal',.07)
    shaft(-.73,.56,1.24,'deepTeal')
    shaft(-.54,.41,1.336,'enamel')
    shaft(.51,.746,.62,'steel')
    for a in (-.61,.48):
        m.ring(x+a*r,y,z,1.175*r,.09*r,'brushed','X',48)
    shaft(-.99,-.53,.7,'steel')
    collar_x(m,x-.933*r,y,z,.749*r)
    shaft(1.38,3.62,1.,BLUE,64)
    for j in range(42):
        a=tau*j/42
        m.rot(x+2.55*r,y+r*cos(a),z+r*sin(a),1.72*r,.169*r,.069*r,BLUE,(a,0,0))
    shaft(1.32,1.59,1.09,BLUE)
    shaft(3.49,3.72,1.051,BLUE)
    shaft(3.7,3.77,.92,'graphite')
    for j in range(1,10):m.ring(x+4.04*r,y,z,.093*r*j,.015*r,'steel','X',32)
    for j in range(8):
        a=tau*j/8
        m.rod((x+4.04*r,y,z),(x+4.04*r,y+.958*r*cos(a),z+.958*r*sin(a)),.021,'iron',6)
    for j in range(20):
        a=tau*j/20
        u,v=y+.94*r*cos(a),z+.94*r*sin(a)
        m.rod((x+3.69*r,u,v),(x+4.04*r,u,v),.043*r,BLUE,8)
    m.ring(x+4.04*r,y,z,.942*r,.06*r,BLUE,'X',48)
    m.box(x+2.36*r,y,z+.93*r,.96*r,.844*r,.33*r,BLUE,.085)
    m.roundpipe([(x+2.36*r,y-.39*r,z+1.061*r),(x+2.36*r,y-1.19*r,z+1.061*r),
                 (x+2.36*r,y-1.19*r,.51)],.044,'iron')
    m.group(label+' coupling X '+str(idx),(x+r,y,z))
    shaft(.711,1.365,.325,'graphite')
    shaft(.83,1.24,.49,'steel')
    for i in range(8):
        a=i*tau/8
        u,v=y+.473*r*cos(a),z+.473*r*sin(a)
        m.rod((x+.79*r,u,v),(x+1.28*r,u,v),.073*r,'brass' if i%3 else 'yellow',8)
        a=tau*i/8
        m.rot(x+3.894*r,y+.49*r*cos(a),z+.49*r*sin(a),.055*r,.793*r,.211*r,
              'galv' if i%2 else 'brushed',(a-.21,.32,0))
    shaft(3.75,3.983,.193,'steel')

def hall(m):
    from works import cage
    m.group('Hall / insulated roof and drains')
    m.box(-3.5,-21.5,.11,15.95,15.05,.73,'concrete',.09)
    m.box(-3.5,-21.5,.84,15.48,14.67,.21,'deepTeal')
    m.box(-3.5,-21.5,7.18,15.58,14.61,.45,'deepTeal',.08)
    for j in range(22):
        m.box(-3.5,-28.325+.65*j,7.63,15.45,.639,.071,'brushed')
    for y in (-28.74,-14.26):
        m.box(-3.5,y,7.5,15.8,.255,.24,'gun')
        for x in (-11.23,4.23):
            m.box(x,y,.81,.29,.3,6.71,'deepTeal')
            m.cyl(x,y+(.22 if y>-21 else -.22),.19,.094,7.37,'brushed')
    # Two solid end bays for risers. The glazed sides have recessed reveals.
    for x,side in ((-11.,-1),(4.,1)):
        window(m,x,side,-28.56,-14.44,1.05,7.18,7,1)
    for v,side in ((-28.61,0),(-14.39,2)):
        window(m,v,side,-8.09,3.94,1.05,7.18,6,1)
        m.group('Hall / insulated spandrels')
        for j in range(10):
            m.box(-10.86+.292*j,v,1.04,.281,.21,6.14,'deepTeal')
    m.group('Hall / switchgear')
    for i in range(5):
        y=-27.4+1.41*i
        m.box(-9.14,y,.84,1.26,1.34,3.03,'jacket',.07)
        m.box(-8.47,y,2.62,.116,.946,.61,'graphite')
        for j in range(5):m.box(-8.46,y,1.21+j*.088,.08,.94,.046,'steel')
        for j in range(4):m.rod((-8.47,y-.34+.22*j,2.946),(-8.38,y-.34+.22*j,2.946),.046,'oxide' if j==0 else 'brass')
    # A lit work bay with a sliding service door in the side glazing.
    m.group('Hall / sliding service door')
    v=-28.76
    for u in (-6.08,-4.08):
        m.box(u,v,1.05,.081,.1,2.89,'deepTeal')
    m.box(-5.08,v,3.9,2.12,.16,.112,'deepTeal')
    m.box(-5.08,v,1.03,2.12,.14,.19,'steel')
    m.rod((-4.38,v-.08,1.57),(-4.38,v-.08,2.32),.049,'steel')
    for i in range(4):
        m.box(-5.08,-28.79-i*.29,.11,2.38,.29,.933-.22*i,'concrete')
    for i,v in enumerate((-24.54,-18.46)):
        light=bpy.data.lights.new('Hall worklights '+str(i),'AREA')
        light.energy=640.
        light.shape='RECTANGLE'
        light.size=5.25
        light.size_y=1.2
        fixture=bpy.data.objects.new(light.name,light)
        bpy.context.collection.objects.link(fixture)
        fixture.location=(.8,v,6.93)
        m.group('Hall / luminaires')
        m.box(.8,v,7.01,5.36,1.25,.17,'jacket')
        motor(m,-2.35,v,2.96,1.21,3+i)
        m.group('Compressor discharge '+str(i))
        run(m,[(-2.35,v,4.1),(-2.35,v,5.97),(-6.23,v,5.97),(-6.23,v,8.61)],.497,'stainless')
        for z in (4.78,7.75):collar(m,-2.35 if z<5 else -6.23,v,z,.656,'steel',.158)
        m.group('Compressor feed '+str(i))
        trunk(m,[(-3.36,v,2.96),(-6.23,v,2.96),(-6.23,v,1.41),(-6.23,-15.64,1.41)] if i else
              [(-3.36,v,2.96),(-6.23,v,2.96),(-6.23,v,1.41),(-6.23,-27.56,1.41)],.41)
        run(m,[(-6.23,-15.64 if i else -27.56,1.41),
               (-6.23,-15.64 if i else -27.56,8.59),(-6.23,-17.37 if i else -25.78,8.59)],.407,'stainless')
    m.group('Roof / service access')
    rail(m,(-11.16,-28.62,7.71),(4.14,-28.62,7.71))
    for x in (-11.16,4.14):rail(m,(x,-28.62,7.71),(x,-14.38,7.71))
    rail(m,(-11.16,-14.38,7.71),(2.43,-14.38,7.71))
    rail(m,(3.59,-14.38,7.71),(4.14,-14.38,7.71))
    cage(m,3.01,-14.04,.11,7.71,side=1)
    for v in (-24.74,-18.26):
        m.group('Roof / V coil '+str(v))
        m.box(-3.5,v,8.25,12.61,2.79,.58,'deepTeal',.06)
        for x in (-9.43,-6.23,-3.52,2.44):
            for s in SIDES:
                m.box(x,v+s*1.2,7.69,.245,.234,.91,'graphite')
                m.beam((x,v+s*1.27,8.39),(x,v+s*2.79,12.12),.206,.18,'graphite')
        for s in SIDES:
            m.rod((-9.68,v+s*1.2,8.61),(2.69,v+s*1.2,8.61),.221,'brushed')
            for k in range(100):
                x=-9.529+k*.122
                m.beam((x,v+s*1.2,8.56),(x,v+s*2.76,12.13),.102,.21,'brushed' if k%3 else 'steel')
            m.rod((-9.67,v+s*2.76,12.07),(2.67,v+s*2.76,12.07),.16,'steel')
        m.box(-3.5,v,12.08,12.59,5.68,.32,'deepTeal',.07)
        m.box(-3.5,v,12.4,12.52,5.62,.085,'jacket',.06)
        for s in SIDES:
            rail(m,(-9.63,v+s*2.767,12.49),(2.63,v+s*2.767,12.49))
            for u in (-9.74,2.74):
                m.beam((u,v,8.62),(u,v+s*2.73,12.11),.189,.189,'steel')
                m.beam((u,v+s*1.28,8.62),(u,v+s*2.73,12.11),.21,.19,'deepTeal')
            rail(m,(-9.7,v,12.49),(-9.7,v+s*2.75,12.49))
            rail(m,(2.72,v+s*.51,12.49),(2.72,v+s*2.75,12.49))
        # Vertical rung ladder between the fan deck and hall roof.
        for s in SIDES:
            m.cyl(2.89,v+s*.434,7.7,.043,5.73,'yellow')
            for h in (8.,12.29):m.rod((2.89,v+s*.434,h),(2.58,v+s*.434,h),.042,'graphite')
        for j in range(15):m.rod((2.89,v-.434,8.+j*.305),(2.89,v+.434,8.+j*.305),.032,'steel')
        for x in (-6.59,-.41):rotor(m,x,v,12.48)
    for i,(x,z) in enumerate(((-9.38,6.4),(-10.33,5.42))):
        m.group('Hall exchange '+str(i))
        v=(-17.24,-19.23)[i]
        u=(-7.49,-8.66)[i]
        run(m,[(x,-11.81,z),(x,v,z),(x,v,8.57),(u,v,8.57),(u,v-6.77,8.57)],.241,'stainless')

def plates(m):
    for j,y in enumerate(ROWS):
        m.group('Plate pack '+str(j))
        for x in (6.91,11.65):
            m.box(x,y,.51,.39,5.18,7.86,'deepTeal',.16)
            for s in SIDES:
                v=y+s*2.065
                m.box(x,v,.11,1.2,1.12,.42,'concrete',.055)
                m.box(x,v,.53,.88,.95,.16,'steel')
                m.ring(x,v,8.37,.23,.084,'deepTeal','X',24)
        # Thin, separate stamped sheets between two heavy compression plates.
        for i in range(52):
            x=7.112+(i+.5)*4.336/52
            m.box(x,y,.99,.074,4.324,7.06,m.vary('brushed'),.03)
            m.box(x,y,7.94,.055,4.09,.137,'stainless')
        for s in SIDES:
            for i in range(7):
                h=1.09+i*1.141
                v=y+s*2.348
                m.rod((6.32,v,h),(12.262,v,h),.099,'steel',16)
                for x in (6.59,11.96):
                    m.rod((x-.125,v,h),(x+.125,v,h),.164,'brushed',6)
                    m.rod((x-.051,v,h),(x+.051,v,h),.196,'galv',24)
        for x,v,hh in [(11.89,y+1.19,(1.93,7.01)),(6.68,y-1.17,(2.5,6.54))]:
            for z in hh:collar_x(m,x,v,z,.692)
        for i,(h,z,k) in enumerate(((7.01,9.31,RED),(1.93,1.38,BLUE))):
            m.group('Salt branch %d %d'%(j,i))
            v=y+1.19
            # Bottom flange uses a swept offset to meet the low return.
            m.roundpipe([(11.76,v,h),(13.31,v,h),(13.31,v,z)],.403,k,.82)
            if i==0:union(m,(13.31,v,8.47),(0,0,1),.34,12)
        for i,z in enumerate((6.54,2.5)):
            m.group('Battery branch %d %d'%(j,i))
            m.rod((5.27,y-1.17,z),(6.85,y-1.17,z),.4,'stainless',32)
            union(m,(6.19,y-1.17,z),(1,0,0),.34,12)
    # Independent circuits. The high and low headers face the salt tanks.
    for i,(y,h,k) in enumerate(((13.94,9.31,RED),(24.42,1.38,BLUE))):
        m.group('Salt line '+str(i))
        path=[(-6.66,y,3.55),(-1.55,y,3.55),(-1.55,y,h),(13.31,y,h),(13.31,ROWS[0]+1.19,h)]
        run(m,path,.43,k)
        for x in (-4.28,2.59,7.64,11.7):
            pillar(m,x,y,(3.55 if x<0 else h)-.405,.19)
        if not i:
            for v in (-5.76,.6,7.42,12.11):
                pillar(m,12.43,v,8.94,.229)
                m.box(13.06,v,8.7,1.46,.233,.207,'steel')
                m.beam((12.43,v,7.75),(13.47,v,8.71),.178,.125,'graphite')
        else:
            for v in (-4.86,-.45,6.49,11.08,17.43,22.31):
                pillar(m,13.31,v,.98,.18)
    for i,(y,z) in enumerate(((-3.19,6.54),(2.37,2.5))):
        m.group('Battery line '+str(i))
        m.roundpipe([(.82,y,z),(5.27,y,z)],.658,'stainless')
        collar_x(m,1.34,y,z,1.05)
        union(m,(2.34,y,z),(1,0,0),.562,14)
        run(m,[(5.27,ROWS[0]-1.17,z),(5.27,ROWS[-1]-1.17,z)],.47,'stainless')
    m.group('Battery rack')
    for v in (-8.24,-2.18,1.71):
        for x in (4.54,6.02):pillar(m,x,v,6.14,.142)
        for z in (1.87,5.92):m.box(5.28,v,z,1.85,.17,.161,'graphite')

def circulation(m):
    for j,v in enumerate(PUMPS):
        motor(m,10.22,v,1.806,.852,j)
        m.group('Suction '+str(j))
        run(m,[(7.24,v,1.806),(9.64,v,1.806)],.327,'steel')
        m.group('Discharge '+str(j))
        run(m,[(10.22,v,2.54),(10.22,v,4.19),(8.94,v,4.19)],.315,'stainless')
        collar(m,10.22,v,3.11,.436,'steel',.192)
    m.group('Pump feed')
    run(m,[(7.24,-25.5,1.806),(7.24,-14.83,1.806),(7.24,-14.83,1.38),
           (7.24,-12.78,1.38),(13.31,-12.78,1.38),(13.31,-7.81,1.38)],.364,'steel')
    m.group('Pump return')
    run(m,[(8.94,-25.5,4.19),(8.94,-14.7,4.19),(8.94,-14.7,9.31),
           (8.94,-12.78,9.31),(13.31,-12.78,9.31),(13.31,-7.81,9.31)],.364,'stainless')
    m.group('Pump supports')
    for v in (-24.12,-19.61,-15.94):
        pillar(m,7.24,v,1.49,.2)
        pillar(m,8.94,v,3.84,.2)
    pillar(m,9.57,-14.17,9.,.204)
    for h in (5.53,8.8):m.beam((9.57,-14.17,h),(8.94,-14.7,h),.135,.18,'steel')
    # The outer service branches turn first. Different levels leave a through aisle.
    station(m,False,exposed=True)
    legs=[
        [(15.53,-2.114,3.55),(15.53,-16.77,3.55),(15.53,-16.77,5.2),(8.94,-16.77,5.2),(8.94,-16.77,4.19)],
        [(14.66,-1.057,3.55),(14.66,-11.9,3.55),(14.66,-11.9,1.38),(13.31,-11.9,1.38)],
        [(14.62,0,3.55),(14.62,0,9.31),(13.31,0,9.31)],
        [(14.52,1.057,3.55),(14.52,1.057,1.38),(13.31,1.057,1.38)],
        [(15.52,2.114,3.55),(15.52,10.36,3.55),(15.52,10.36,9.31),(13.31,10.36,9.31)]]
    for i,leg in enumerate(legs):
        m.group('Service line '+str(i))
        run(m,[(16.25,(i-2)*1.057,3.55)]+leg,.167,('stainless',BLUE,RED,BLUE,'brushed')[i])
        union(m,(16.254,(i-2)*1.057,3.55),(1,0,0),.167,8)
    m.group('Access lane')
    for v in (-15.,-10.,-5.5,5.,9.44):
        pillar(m,15.14,v,3.39,.165)
        m.box(15.12,v,3.224,1.43,.2,.156,'steel')
    for v in (-28.67,28.67):m.box(0,v,.111,36.,.087,.015,'ochre')
    for v in (-16.,16.):m.box(17.04,v,.111,.083,25.36,.015,'ochre')
    for v in (-23.64,24.62):
        m.box(16.,v,.11,1.11,1.82,.28,'concrete')
        for t in SIDES:m.box(16.,v+t*.47,.39,.12,.139,.92,'steel')
        m.box(16.,v,1.11,.68,1.56,1.26,'jacket',.065)
        m.box(16.37,v,1.76,.11,.91,.373,'gun')
        for j in range(4):
            m.rod((16.32,v-.42+j*.27,1.534),(16.46,v-.42+j*.27,1.534),.056,'brass' if j else 'resin',12)


VIEWS=[('Overview',(0,0,9.55),(1,-.095,.444),68.8,(1950,1320)),
       ('Plan',(0,0,9),(0.001,0,1),65,(1620,1170)),
       ('Battery',(-8.96,-2,12.58),(1,.432,.61),40,(1840,1570)),
       ('Inspection',(1.1,-.21,17.8),(1,.22,.19),21,(1540,880)),
       ('Machines',(7.12,-17.5,5.),(1,.566,.46),34,(1510,1170)),
       ('Exchange',(7.67,-.27,4.81),(1,.658,.81),36,(1540,1200))]
MOUNTED=[('Plant',(-17,-4,13),(.635,-1,1.4),156,(1900,1770)),
         ('Courtyard',(-28,-26,12),(.51,-1,1.35),106,(1960,1480)),
         ('Overlook',(-31,-28,10),(1,-.55,1.52),87,(1890,1470)),
         ('Joint',(-20,-30,1.52),(0,-.001,1),11,(1340,930))]

def renders(sc,views):
    for name,*args in views:
        camera(sc,name,*args)
        if name=='Joint':sc.objects[name].data.clip_start=239.1
    sc.camera=sc.objects[views[0][0]]
    sc.render.resolution_x,sc.render.resolution_y=sc.camera['size']
    sc.cycles.samples=8
    save(MODEL if views==VIEWS else DEST/'Attached-G2.blend')
    for name,*_ in views:
        if 'review' not in ARGS and name not in ARGS:continue
        sc.camera=sc.objects[name]
        sc.render.resolution_x,sc.render.resolution_y=sc.camera['size']
        sc.render.resolution_percentage=48 if 'draft' in ARGS else 100
        sc.cycles.samples=3 if 'draft' in ARGS else 8
        sc.render.filepath=str(DEST/(name+'.png'))
        bpy.ops.render.render(write_still=True)

def check_routes(sc):
    """Use actual meshes, including bends, for connection and isolation checks."""
    from mathutils.bvhtree import BVHTree
    from functools import lru_cache
    from itertools import combinations
    @lru_cache(None)
    def mesh(name):
        ob=sc.objects[name]
        return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
                                    [p.vertices[:] for p in ob.data.polygons],epsilon=.00002)
    pairs=[]
    def join(a,b):pairs.append((a,b))
    networks=[]
    for i in range(2):
        for service in ('Salt','Battery'):
            line=service+' line '+str(i)
            net=[line]
            for j in range(3):
                tap=service+' branch %d %d'%(j,i)
                join(tap,'Plate pack '+str(j))
                join(tap,line)
                net.append(tap)
            join(line,'Salt buffer '+str(i) if service=='Salt' else 'Battery / ceramic cassettes')
            networks.append(net)
        join('Hall exchange '+str(i),'Battery / ceramic cassettes')
        for j in range(2):join('Hall exchange '+str(i),'Roof / V coil '+str((-24.74,-18.26)[j]))
        for name in ('Compressor feed ','Compressor discharge '):
            join(name+str(i),'Drive skid '+str(i+3))
            join(name+str(i),'Roof / V coil '+str((-24.74,-18.26)[i]))
    for i in range(3):
        for a,b in [('Suction ','Pump feed'),('Discharge ','Pump return')]:
            join(a+str(i),'Drive skid '+str(i))
            join(a+str(i),b)
    join('Pump feed','Salt line 1')
    join('Pump return','Salt line 0')
    services=[]
    for i,k in enumerate(['Pump return','Pump feed','Salt line 0','Salt line 1','Salt line 0']):
        name='Service line '+str(i)
        services.append(name)
        join(name,'Service flange '+str(i))
        join(name,k)
    separate=list(combinations(services,2))
    for a,b in combinations(networks,2):
        separate.extend((l,r) for l in a for r in b)
    lines=[s for net in networks for s in net if 'line' in s]+['Pump feed','Pump return']
    separate.extend((a,b) for a in services for b in lines if (a,b) not in pairs)
    for l in services+lines:
        for r in ['Battery / access','Window glass','Plate pack 0','Plate pack 1','Plate pack 2']:
            separate.append((l,r))
    separate.extend([('Pump feed','Pump return'),('Hall exchange 0','Hall exchange 1')])
    join('Battery / removable insulated covers','Battery / roof deck')
    for part in ('Thermal core','Thermal reveal','Battery / access'):
        separate.append(('Battery / removable insulated covers',part))
    for part in ('Battery / tension bands','Battery / temperature monitor rail'):
        for other in ('Thermal core','Thermal reveal','Battery line 0','Battery line 1'):
            separate.append((part,other))
    errors=[('gap',a,b) for a,b in pairs if not mesh(a).overlap(mesh(b))]
    errors.extend(('clash',a,b) for a,b in separate if mesh(a).overlap(mesh(b)))
    print('Contacts',len(pairs),'clearances',len(separate),errors,flush=True)
    assert not errors,errors
    sc['checks']=json.dumps(dict(contacts=pairs,clearance=separate))

def build():
    DEST.mkdir(exist_ok=True,parents=True)
    PLAN.append(dict(id=KEY,grades=[[4],[6]],plot=[40,60,40],motion='Closed-loop recovery'))
    m=Studio(KEY,2)
    m.window_bays=[]
    floor(m,False)
    battery(m)
    hall(m)
    plates(m)
    circulation(m)
    salt(m)
    tris=m.finish()
    steel()
    finish()
    coatings()
    finish_materials()
    finishes()
    battery_finishes()
    for k,power,c in [('incandescent',7.,(1.,.79,.45,1.)),('hearth',3.7,(1.,.24,.014,1.))]:
        bs=matcache[k].node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value=c
        bs.inputs['Emission Strength'].default_value=power
    sc=stage(m)
    sc['model']=KEY+'_g2'
    sc['tech_level']=6
    sc['grade']=2
    sc['footprint_m']=[40,60]
    sc['ports']=json.dumps(ports(KEY))
    sc['window_bays']=json.dumps(m.window_bays)
    sc['triangles']=tris
    for name,p in ports(KEY).items():
        marker=bpy.data.objects.new('Port_'+name,None)
        sc.collection.objects.link(marker)
        marker.location=p
        marker.empty_display_size=.16
    bpy.context.view_layer.update()
    pts=[o.matrix_world@Vector(v) for o in sc.objects if o.get('assembly') for v in o.bound_box]
    bounds=[(round(min(v[i] for v in pts),4),round(max(v[i] for v in pts),4)) for i in range(3)]
    print('Bounds',bounds,'triangles',tris,flush=True)
    assert bounds[:2]==[(-20.,20.),(-30.,30.)] and 0<=bounds[2][0] and bounds[2][1]<=40,bounds
    sc['bounds']=json.dumps(bounds)
    oil_distillation.working_preview(sc,burners=False)
    check_windows(sc,2)
    check_routes(sc)
    renders(sc,VIEWS)

def mounted():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    sc=stage(None)
    core=instance(sc,DEST.parents[1]/'polymer_g2/polymer_g2.blend','Polymer Works',(0,0,0))
    bay=instance(sc,MODEL,'Heat recovery',(-40,-30,0))
    report={'flange_errors_mm':verify(bay,core)}
    for prefix,n in [('Air cooler rotor',4),('Compressor coupling',2),('Pump coupling',3)]:
        nodes=[ob for ob in bay if ob.name.startswith(prefix)]
        assert len(nodes)==n and all(ob.animation_data for ob in nodes)
        report[prefix]=len(nodes)
    print('G2 sockets',report,flush=True)
    (DEST/'Attached-G2.json').write_text(json.dumps(report,indent=2)+'\n')
    renders(sc,MOUNTED)
    assert all(lib.filepath.startswith('//') and not lib.is_missing for lib in bpy.data.libraries)

if __name__=='__main__':
    if 'build' in ARGS:build()
    if 'attached' in ARGS:mounted()
