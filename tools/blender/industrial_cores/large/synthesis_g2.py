"""TL6 Synthesis & Finishing. South forecourt, east service rack, dimensions in metres."""
from steam_g2 import *
from oil_synthesis import products, TANKS, window
from oil_surface import grain_finish
from oil_purification import saddle
from works import stairs
from polymer_finish import wheel

VESSELS=(-11.8,-3.7)
COLUMNS=(6.86,15.33)
FILTERS=(4.08,7.33,10.58,13.83,17.08)

def finishes():
    finish_panels()
    grain_finish({'synRed':(7,.25,.352,(2.,2.,.45),.15),'synGreen':(7,.28,.32,(2.,2.,.33),.14),
                  'synRoof':(5,.57,.42,(2.,.34,1.),.17),'blueDrive':(7,.23,.33,(1.,2.,2.),.16),
                  'bright316':(6,.73,.249,(1.,1.,5.),.11),'brushed':(6,.68,.29,(1.,1.,4.),.14)})
    for n in material('clear').node_tree.nodes:
        if n.type=='MIX_SHADER':n.inputs[0].default_value=.03
        if n.type=='BSDF_TRANSPARENT':n.inputs[0].default_value=(.975,.99,1,1)

def hall(m):
    m.window_bays=[]
    # Glazing terminates at the metal service bands. Neither riser goes through glass.
    levels=(.11,5.49,10.55,15.61,20.67)
    for i,z in enumerate(levels):
        m.group('Hall rails')
        h=.86 if i==0 else 1.42
        base=z if not i else z-h/2
        for x,y,w,d in [(-6.95,4,18.3,.27),(2.2,15, .27,22)]:
            m.box(x,y,base,w,d,h,'concrete' if not i else 'steel')
            m.box(x,y,base+h-.18,w+.136,d+.136,.19,'synRed')
        if i<4:
            window(m,4,0,-16.1,2.2,base+h,levels[i+1]-.71,12,2)
            window(m,2.2,1,4,26,base+h,levels[i+1]-.71,12,2)
    m.group('Enamelled steel portal frames')
    for x in (-18.65,-16.1,-6.95,2.2):
        m.box(x,3.84,.11,.28,.34,21.14,'synRed')
        m.box(x,3.65,.11,.31,.078,21.14,'synRed')
    for i in range(5):
        for x in (-18.65,2.2):
            m.box(x,4+i*5.5,.11,.35,.35,21.14,'synRed')
            m.box(x,4+i*5.5,.11,.58,.58,.62,'concrete')
        m.box(-8.225,4+i*5.5,20.72,20.85,.3,.44,'gun')
    m.group('Insulated ribbed walls')
    for x,y,w,d,z in [(-18.65,15,.23,22,.11),(-8.225,26,20.85,.23,.11),(-17.375,4,2.55,.23,3.3)]:
        m.box(x,y,z,w,d,21.25-z,'ivory')
        for j in range(round(max(w,d)/.216)):
            if d>w:m.box(x-.145,y-d/2+.1+j*.216,z,.084,.076,21.25-z,'synRoof')
            else:m.box(x-w/2+.1+j*.216,y+(.145 if y==26 else -.145),z,.076,.084,21.25-z,'synRoof')
    for h in (8.4,14.2):
        m.box(-17.375,3.78,h,2.18,.16,.92,'graphite')
        for j in range(7):m.rot(-17.375,3.676,h+.09+.124*j,2.13,.136,.044,'steel',(.43,0,0))
    for w,y,z,h,k in [(2.55,4,.11,3.19,'concrete'),(1.73,3.84,.11,2.9,'graphite'),(1.53,3.73,.11,2.8,'synGreen'),(2.,3.48,3.07,.119,'galv')]:
        m.box(-17.375,y,z,w,.95 if y==3.48 else .23,h,k)
    m.box(-16.91,3.58,1.24,.26,.122,.06,'brass')
    union(m,(2.38,17.33,10.55),(1,0,0),.26,12)
    for x in VESSELS:
        for z in (5.49,10.55):
            union(m,(x,3.63,z),(0,1,0),.56 if x==-3.7 and z==10.55 else .29,12)

def roof(m):
    m.group('Standing seam roof and drains')
    m.box(-8.22,15,21.15,21.7,22.91,.24,'synRoof')
    for j in range(82):m.box(-18.94+j*.264,15,21.39,.054,22.9,.064,'galv')
    for d in SIDES:
        x=-8.22+10.82*d
        m.box(x,15,21.21,.17,23.05,.33,'steel')
        v=15+d*11.58
        m.box(-8.22,v,21.09,21.79,.32,.069,'gun')
        for e in SIDES:
            m.box(-8.22,v+.15*e,21.14,21.8,.057,.204,'galv')
            u=-8.22+10.45*e
            run(m,[(u,v,21.11),(u,v,.52),(u,v+.44*d,.52),(u,v+.44*d,.12)],.099,'steel')
            for h in (1,6,11,16,20):m.box(u,v-d*.28,h,.23,.78,.088,'gun')
    for x in (-16.77,.43):
        for v in (6.07,22.99):
            casing(m,x,v,21.407,1.64,1.64,.89,.12,'brushed')
            for j in range(5):m.box(x,v-.83,21.55+j*.12,1.36,.13,.059,'gun')
            casing(m,x,v,22.29,1.87,1.87,.143,.14,'bright316')
    for x in (-14.11,-10.25,-6.39,-2.53):
        for v in (10.72,14.58,18.44):m.box(x,v,21.26,.21,.23,1.38,'graphite')
        m.box(x,14.58,22.57,.27,8.1,.19,'steel')
    for v in (10.72,14.58,18.44):m.box(-8.32,v,22.72,11.88,.27,.21,'gun')
    for x in (-12.18,-8.32,-4.46):
        for v in (12.65,16.51):fan(m,x,v,23.49)
    m.group('Cooling deck access')
    deck(m,-14.39,-.92,9.32,10.72,22.94,'flr')
    deck(m,-2.5,-.92,10.72,27.41,22.94,'lr')
    for v in (9.57,15,20,25):
        for x in (-2.33,-1.15):m.box(x,v,21.33,.14,.14,1.5,'steel')
    cage(m,-1.72,27.58,.11,22.94,1)
    for z in (1,6,11,16,20):
        for x in (-2.06,-1.38):m.box(x,26.82,z,.11,1.65,.13,'steel')

def reactors(m):
    for i,x in enumerate(VESSELS):
        m.group('Reactor '+str(i))
        y=10.15
        skirt(m,x,y,2.72,2.42)
        jacket(m,x,y,2.72,2.42,17.71,'bright316',[],'gun')
        crown(m,x,y,2.72,17.71,1.14)
        for z in (3.21,16.87):
            collar(m,x,y,z,2.96,'steel',.31,36)
        for z in (6.98,12.14):
            cover(m,x,y-2.7,z,.49)
            for d in SIDES:
                u=x+d*1.53
                m.rod((u,7.99,z),(u,6.91,z),.134,'steel')
                dial(m,u,6.88,z,.212)
        run(m,[(x,y,19.39),(x,y,20.2),(x,17.33,20.2),(x,17.33,3.39),(x,12.66,3.39)],.271,'brushed')
        drum(m,x,21.2,5.14,1.62,5.6,'brushed')
        run(m,[(x,17.33,4.19),(x,21.2,4.19)],.21)
        run(m,[(x,21.2,6.59),(x,21.2,23.17),(-12.18 if i==0 else -4.46,19.7,23.17),
               (-12.18 if i==0 else -4.46,18.14,23.17)],.175)
        collar(m,x,21.2,21.36,.361,'gun',.26,8)
        for d in SIDES:
            u=x+d*3.01
            run(m,[(x+d*2.58,y,4.14),(u,y,4.14),(u,y,18.14),(x+d*2.18,y,18.14)],.17,'brushed')
            for h in (6.51,11.57,16.63):collar(m,u,y,h,.264,'gun',.13,10)
        for z in (4.77,9.71,15.61,20.2):
            m.box(x,5.54,z+.38,2.2,.34,.094,'steel')
            m.box(x,5.54,z+.315,2.02,.25,.067,'lamp')
            m.lamp(x,5.61,z-.2,1320)
    m.group('Catalyst service galleries')
    prev=.11
    for z in (2.69,7.75,12.81,17.87):
        deck(m,-15.39,.87,5.38,7.17,z,'fr')
        deck(m,-17.63,-15.39,5.38,6.69,z,'f')
        cage(m,-16.55,6.74,prev,z,1)
        for x in (-15.26,-7.,.73):
            for y in (5.48,7.02):m.box(x,y,prev,.157,.165,z-prev-.12,'steel')
        prev=z
        for x in VESSELS:
            for u in (x-1.42,x+1.42):
                m.box(u,6.95,z,.66,.38,1.23,'synGreen',.053)
                dial(m,u,6.73,z+.94,.136)

def columns(m):
    y=18.
    for i,x in enumerate(COLUMNS):
        m.group('Column '+str(i))
        r=2.58
        top=30.1+6.17*i
        levels=[5.6,12.28,18.96,25.64,32.32][:4+i]
        skirt(m,x,y,r,3.03)
        jacket(m,x,y,r,3.03,top,'bright316',[z-1.23 for z in levels]+[top-.69],'synGreen')
        crown(m,x,y,r,top,1.23)
        for z in levels:
            walk(m,x,y,r,z,ladder=True,bridge_side=(1-2*i) if z==25.64 else 0)
            cover(m,x+1.13,y-2.27,z+1.59,.424)
        cage(m,x,y-3.89,.11,levels[-1])
        # Overheads drop to the receiver on the far side of the tower.
        drum(m,x,25.4,4.14,1.62,5.78,'brushed')
        run(m,[(x,y,top+1.79),(x,y,top+2.93),(x,23.11,top+2.93),
               (x,23.11,7.93),(x,25.4,7.93),(x,25.4,5.61)],.298,'bright316')
        run(m,[(x-1.78,25.4,5.56),(x-1.78,25.4,8.57),(x-1.78,19.71,8.57)],.204)
        for z in levels:
            m.box(x,21.83,z-.324,.215,2.8,.17,'gun')
            m.beam((x,20.49,z-1.63),(x,23.,z-.32),.12,.12,'steel')
    m.group('Column bridge')
    deck(m,10.49,11.7,17.4,18.6,25.64,'fb')
    for x,d in ((10.49,1),(11.7,-1)):
        for v in (17.5,18.5):m.beam((x,v,24.82),(x+.6*d,v,25.52),.127,.15,'gun')
    m.group('Interstage')
    run(m,[(9.32,y,9.33),(12.9,y,9.33)],.3,'bright316')

def storage(m):
    products(m)
    m.group('Secondary containment')
    for d in SIDES:
        m.box(-8.6,-21.6+d*6.39,.11,21.14,.27,1.19,'concrete',.042)
        m.box(-8.6+d*10.44,-21.6,.11,.27,12.65,1.19,'concrete',.042)
        m.box(-8.6,-21.6+d*6.39,1.29,21.18,.32,.079,'galv')
        for j in range(6):
            m.box(-8.6,-27.99-d*(.26*j+.27),.11,1.24,.267,.204*(6-j),'steel')
        for u in (-9.18,-8.02):
            rail(m,(u,-27.99,1.36),(u,-27.99+1.68*d,.26))
    m.box(-8.6,-27.99,1.31,1.24,.34,.09,'steel')
    for x in TANKS:
        for d in SIDES:
            u=x+d*2.07
            m.cyl(u,-21.6,8.64,.136,.98,'brushed')
            m.cyl(u,-21.6,9.52,.262,.162,'steel',32,.186)
        m.cyl(x,-25.56,.89,.067,7.27,'bright316',16)
        m.box(x,-25.65,1.61,.22,.124,5.99,'ivory')
        for i in range(24):m.box(x,-25.73,1.65+i*.25,.2 if i%4==0 else .106,.05,.062,'gun')
    for i,(x,u) in enumerate(zip(TANKS,(-9.4,-2.6))):
        m.group('Fill '+str(i))
        v=-12.85-i*.82
        run(m,[(u,-7.,8.84),(u,-7.,11.57),(u,v,11.57),(x,v,11.57),
               (x,-21.6,11.57),(x,-21.6,9.61)],.225,'bright316')
        for a in (u,x):saddle(m,a,v,11.35)
        union(m,(x,-21.6,10.04),(0,0,1),.23,12)

def exchanger(m):
    m.group('Stacked exchangers')
    for x in (-9.51,-2.41):
        for y in (-8.79,-5.21):
            m.box(x,y,.11,.71,.68,.53,'concrete')
            m.box(x,y,.64,.32,.32,6.89,'graphite')
        for h in (1.47,5.37):
            m.box(x,-7,h-.18,.63,4.38,.21,'steel')
            m.box(x,-7,h,.54,2.42,.64,'gun')
    for h in (3.17,7.31):
        m.rod((-11.47,-7,h),(-.45,-7,h),1.57,'bright316',80)
        for d in SIDES:
            x=-5.96+5.49*d
            m.rod((x,-7,h),(x+.21*d,-7,h),1.45,'brushed',64,1.26)
            for j in range(3):
                u=x-d*(.24+j*.29)
                m.rod((u,-7,h),(u+d*.126,-7,h),1.664,'steel',64)
                for i in range(26):
                    a=i*tau/26
                    v,z=-7+1.61*cos(a),h+1.61*sin(a)
                    m.rod((u-.117,v,z),(u+.117,v,z),.068,'gun',6)
        for u in (-9.51,-2.41,-6.14):m.ring(u,-7,h,1.58,.075,'steel','X',56)
        cover(m,-6.1,-8.55,h,.39)
    run(m,[(-.29,-7,7.31),(1.42,-7,7.31),(1.42,-7,3.17),(-.29,-7,3.17)],.36,'brushed')
    deck(m,-11.87,-.05,-10.34,-8.81,5.38,'fr')
    cage(m,-11.92,-9.59,.11,5.38)
    for x in (-11.45,-6.,-.51):
        for y in (-10.23,-8.94):m.box(x,y,.11,.18,.18,5.18,'gun')
    m.group('Recycle arch')
    run(m,[(-11.56,-7,3.17),(-13.68,-7,3.17),(-13.68,-7,12.81),
           (-3.7,-7,12.81),(-3.7,-3.84,12.81),(-3.7,-3.84,10.55),(-3.7,7.56,10.55)],.555,'bright316')
    for x in (-11.43,-5.98):union(m,(x,-7,12.81),(1,0,0),.551,16)
    for x in (-10.,-5.18):
        for y in (-8.78,-5.22):m.box(x,y,5.22,.179,.179,7.01,'steel')
        m.box(x,-7,12.,.235,3.79,.25,'gun')
    union(m,(-13.68,-7,8.51),(0,0,1),.551,16)
    m.group('Reactor link')
    run(m,[(-11.58,-7,7.31),(-11.8,-7,7.31),(-11.8,-3.52,7.31),(-11.8,-3.52,5.49),
           (-11.8,7.56,5.49)],.266,'brushed')

def drive_set(m,x,y,z,i):
    # The larger recycle machine and all five product pumps run on horizontal shafts.
    recycle=i is None
    n='Recycle' if recycle else 'Pump '+str(i)
    r=1.04 if recycle else .414
    m.group(n)
    if recycle:
        casing(m,x+1.9*r,y,z+r*.79,1.5,1.62,.71,.111,'synRoof')
        for j in range(6):
            m.box(x+1.47+j*.197,y-.836,z+1.03,.087,.084,.417,'graphite')
    for j in range(6):
        u=x+r*(j*.35-2.64)
        m.rod((u,y,z),(u+r*.36,y,z),r*(1-.04*j),'brushed',40)
        m.rod((u,y,z),(u+r*.11,y,z),r*(1.07-.04*j),'steel',40)
    m.box(x-1.54*r,y,z-r*1.38,r*2.06,r*1.55,.85*r,'graphite')
    m.group(n+' motor')
    drive(m,x+1.99*r,y,z,'synRoof' if recycle else 'blueDrive',2.83*r,r)
    m.box(x+1.99*r,y,z-r*1.38,r*2.64,r*1.6,.7*r,'steel')
    m.group(n+' guard')
    # Openwork guard stays on the base while the contrasting shaft keys turn inside.
    for d in SIDES:
        u=x+d*r*.445
        m.ring(u,y,z,.706*r,.064*r,'yellow','X',24)
        for side in SIDES:
            m.box(u,y+side*r*.698,z-r*1.38,.117*r,.109*r,1.41*r,'yellow')
    for j in range(16):
        t=j*tau/16
        m.rot(x,y+.711*r*cos(t),z+.711*r*sin(t),.9*r,.056*r,.063*r,'yellow',(t,0,0))
    m.group('Compressor coupling' if recycle else 'Pump coupling '+str(i),(x,y,z))
    m.rod((x-.71*r,y,z),(x+.73*r,y,z),.245*r,'inox',24)
    for i in range(6):
        t=tau*i/6
        v,h=y+.322*r*cos(t),z+.322*r*sin(t)
        m.rod((x-.33*r,v,h),(x+.33*r,v,h),.122*r,'synRed' if i==0 else 'gun' if i%2 else 'bright316',10)

def compressor(m):
    m.group('Skid')
    frame(m,3.1,11.29,-12.72,-8.1,[1.6],ends=(),back=False)
    deck(m,2.89,11.52,-12.87,-7.88,1.61,'br')
    rail(m,(4.77,-12.87,1.61),(11.52,-12.87,1.61))
    flight(m,(3.91,-15.08,.26),(3.91,-12.87,1.61),1.38)
    drive_set(m,7.,-10.,3.04,None)
    m.group('Return')
    run(m,[(5.25,-10,3.93),(5.25,-10,5.49),(5.25,-3.01,5.49),(-3.7,-3.01,5.49),(-3.7,7.61,5.49)],.31,'bright316')
    m.group('Column feed')
    run(m,[(-3.7,17.33,10.55),(4.56,17.33,10.55)],.21,'brushed')

def polish(m):
    m.group('Polishing pad')
    m.box(10.54,-22.47,.11,16.83,11.55,.21,'concrete',.071)
    for x in FILTERS:
        casing(m,x+.08,-26.08,.315,2.99,1.47,.083,.117,'gun',.018)
        for d in SIDES:
            for e in SIDES:m.cyl(x+.08+d*1.29,-26.08+e*.58,.39,.063,.065,'steel',6)
    for i,x in enumerate(FILTERS):
        m.group('Filter '+str(i))
        y=-20.
        jacket(m,x,y,.859,.82,5.66,'bright316',[1.13],'gun')
        m.cyl(x,y,.32,.941,.53,'steel',40)
        m.oval(x,y,5.66,.856,.856,.419,'brushed',36)
        collar(m,x,y,5.66,.957,'steel',.196,20)
        cover(m,x,y-.832,3.37,.27)
        dial(m,x,y-.892,2.29,.163)
        run(m,[(x,y,5.94),(x,y,6.94),(x,-17.62,6.94)],.158)
        drive_set(m,x,-26.08,.9,i)
        m.group('Draw '+str(i))
        run(m,[(x,-20.72,1.72),(x,-23.14,1.72),(x-.67,-23.14,1.72),
               (x-.67,-26.08,1.72),(x-.67,-26.08,1.23)],.137)
        wheel(m,x,-22.33,1.72,.18)
        run(m,[(x-1.01,-26.08,.9),(x-1.33,-26.08,.9),(x-1.33,-24.33,.9)],.129)
    m.group('Product header')
    run(m,[(2.61,-24.33,.9),(18.47,-24.33,.9)],.196,'steel')
    m.group('Filter supply')
    run(m,[(4.,-17.62,6.94),(17.27,-17.62,6.94)],.224,'brushed')
    for x in (5.41,11.87,16.18):
        saddle(m,x,-17.62,6.71)
        saddle(m,x,-24.33,.706)
    run(m,[(16.52,-17.62,6.94),(16.52,6.86,6.94),(15.33,6.86,6.94),(15.33,15.61,6.94)],.217,'bright316')
    for y in (-12.33,-6.,4.91):saddle(m,16.52,y,6.72)

def services(m):
    station(m,False,exposed=True)
    routes=[
        [(15.38,-2.114,3.55),(15.38,-15.67,3.55),(18.43,-15.67,3.55),
         (18.43,-24.33,3.55),(18.43,-24.33,.9)],
        [(14.54,-1.057,3.55),(14.54,-5.32,3.55),(3.13,-5.32,3.55),
         (3.13,-10.,3.55),(3.13,-10.,3.04),(4.43,-10.,3.04)],
        [(13.58,0,3.55),(13.58,0,9.09),(-6.85,0,9.09),(-6.85,-5.62,9.09),(-6.85,-5.62,7.31)],
        [(12.56,1.057,3.55),(12.56,1.057,13.45),(-11.8,1.057,13.45),(-11.8,1.057,10.55),(-11.8,7.56,10.55)],
        [(14.29,2.114,3.55),(14.29,6.36,3.55),(14.29,6.36,9.46),(14.29,15.78,9.46)]]
    for i,route in enumerate(routes):
        y=(i-2)*1.057
        m.group('Service line '+str(i))
        run(m,[(16.34,y,3.55)]+route,.218,'bright316')
        union(m,(15.96,y,3.55),(1,0,0),.205,8)
    m.group('Service rack')
    supports=(-9.7,-5.35,.8,6.25,11.58)
    for x in supports:
        for v in (-.49,1.54):
            m.box(x,v,.11,.45,.445,.41,'concrete')
            m.box(x,v,.52,.176,.187,12.71,'graphite')
        m.box(x,.51,13.045,.178,2.21,.19,'steel')
        if x>-9:m.box(x,.51,8.69,.18,2.21,.18,'steel')
        for v in (-.49,1.54):
            m.beam((x,v,11.56),(x,.51,13.07),.138,.138,'steel')
            m.box(x,v,.38,.306,.295,.16,'steel')
    for x,end in zip(supports,supports[1:]):
        for h in (12.11,13.11):
            m.box((x+end)/2,1.54,h,end-x,.137,.118,'steel')
        for j in range(4):
            a=x+(end-x)*j/4
            m.beam((a,1.54,12.16+j%2),(a+(end-x)/4,1.54,13.16-j%2),.085,.085,'gun')
    for x,v,z in [(15.38,-6,3.33),(15.38,-12.5,3.33),(18.43,-20.,3.33),
                  (14.29,11.2,9.25),(10.83,-5.32,3.33),(5.92,-5.32,3.33)]:
        saddle(m,x,v,z)
    for x,y in [(-12,28.85),(12,28.85),(-12,-29.16),(12,-29.16)]:
        m.box(x,y,.11,7.13,.47,.037,'gun')
        for j in range(47):m.box(x-3.45+j*.15,y,.14,.053,.45,.036,'galv')

def build_equipment(m):
    palette.update(synRed='963E30',synGreen='235138',synRoof='B8BEBD',bright316='CFD8DC',
                   blueDrive='20599B',brushed='ABBAC1')
    metals.update(('bright316','blueDrive'))
    hall(m)
    roof(m)
    reactors(m)
    columns(m)
    storage(m)
    exchanger(m)
    compressor(m)
    polish(m)
    services(m)

def connections():
    for i,end in enumerate(('Product header','Recycle','Stacked exchangers','Reactor 0','Column 1')):
        yield 'Service flange '+str(i),'Service line '+str(i)
        yield 'Service line '+str(i),end
    for i in range(2):
        yield 'Liquid finishing / product tank yard','Fill '+str(i)
        yield 'Fill '+str(i),'Stacked exchangers'
        yield 'Reactor '+str(i),'Fan deck • shrouds and guards'
    for chain in [('Reactor 0','Reactor link','Stacked exchangers','Recycle arch','Reactor 1','Column feed',
                   'Column 0','Interstage','Column 1','Filter supply'),
                  ('Recycle motor','Compressor coupling','Recycle','Return','Reactor 1')]:
        yield from zip(chain,chain[1:])
    for i in range(5):
        n=str(i)
        for chain in [('Filter supply','Filter '+n,'Draw '+n,'Product header'),
                      ('Draw '+n,'Pump '+n,'Pump coupling '+n,'Pump '+n+' motor')]:
            yield from zip(chain,chain[1:])
