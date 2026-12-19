"""Catalogue vehicles are separate world units, never miniatures in another truck bed."""
from math import pi, sin, cos, tau


def fleet_cab(e,x,y,z,w,d,h,paint):
    before=set(e.k.col.objects)
    e.block('cab',(x,y,z+h*.5),(w,d,h),paint,1,.063)
    glass='slate'
    if not e.small and e.good in ('truck','pickup_truck','military_vehicles','agricultural_equipment','construction_equipment','locomotive'):
        supply_paint(e,'windscreen','10212d','223745','446070')
        glass='windscreen'
    e.block('windows',(x,y,z+.564*h),(w+.013,d+.016,.643*h),glass,2,.046)
    if glass=='windscreen':
        for side in [-1,1]:
            e.block('window trim',(x+side*(w*.5+.011),y,z+h*.281),(.019,d*.897,.025),'char',1,.004)
            e.block('corner post',(x+side*(w*.5+.012),y+d*.426,z+h*.556),(.026,.043,h*.706),paint,1,.006)
            e.rod((x+.515*side*w,y-.36*d,z+h*.343),(x+.515*side*w,y-.237*d,z+h*.694),.008,'rolled',2)
        e.block('windscreen trim',(x,y-d*.5-.012,z+h*.281),(w*.94,.019,.031),'char',1,.006)
        if e.good in ['truck','locomotive']:
            e.block('divider',(x,y-.5*d-.012,z+h*.553),(.021,.033,h*.701),paint,1,.006)
    e.block('roof',(x,y,z+h),(w+.037,d+.04,.071),paint,1,.029)
    for hand in (-1,1):
        e.block('pillar',(x+hand*w*.495,y+.03,z+h*.537),(.036,.042,h*.811),paint,1,.007)
        e.block('post',(x+hand*w*.457,y-d*.483,z+h*.537),(.05,.038,h*.811),paint,1,.009)
    e.rod((x-w*.326,y-d*.518,z+h*.361),(x-w*.157,y-d*.518,z+h*.778),.009,'ice',2)

    if not e.small:
        for hand in (-1,1):
            e.rod((x+hand*.391*w,y-.519*d,z+h*.29),(x+hand*.082*w,y-.519*d,z+h*.413),.013,'char',2)
            e.block('door handle',(x+hand*.51*w,y+.226*d,z+h*.194),(.023,.16*d,.023),'char',1,.006)
    slope=.173 if e.good in ['pickup_truck','military_vehicles','car'] else .068
    for ob in set(e.k.col.objects)-before:
        for v in ob.data.vertices:
            t=max(0,min(1,(v.co.z-z-h*.214)/(.682*h)))
            v.co.y+=t*(slope if v.co.y<y else -.035)
            v.co.x=x+(v.co.x-x)*(1-.082*t)
    if e.good in ['truck','pickup_truck','car','military_vehicles']:
        for side in [-1,1]:
            e.block('wing mirror',(x+side*w*.578,y-d*.363,z+.45*h),(.103,.054,.069),paint,1,.018)
            e.rod((x+w*.421*side,y-d*.314,z+.288*h),(x+side*w*.568,y-d*.364,z+.444*h),.012,'char',1)


def build_agricultural_equipment():
    e=MarketGoods('agricultural_equipment',16,49)
    e.block('tractor',(0,-.024,.427),(.638,1.351,.298),'leaf',3,.094)
    fleet_cab(e,0,.254,.453,.621,.599,.62,'leaf')
    e.block('bonnet',(0,-.409,.601),(.581,.731,.267),'leaf',4,.091)
    e.block('grill',(0,-.766,.542),(.413,.051,.21),'char',5,.024)
    e.pin('exhaust',(.219,-.281,.901),.032,.544,'slate',6)
    for s in [-1,1]:
        e.pin('lamp',(.215*s,-.769,.653),.052,.067,'paper',6,'Y')
        for y,r in [(-.523,.255),(.42,.381)]:
            road_wheel(e,s*.405,y,r,7,'paper',True)
    if not e.small:
        e.block('hopper',(0,1.184,.484),(.553,.671,.486),'golden',9,.092)
        e.rod((0,1.179,.621),(0,1.512,.989),.067,'husk',10)
        for s in (-1,1): road_wheel(e,.296*s,1.223,.175,11)
    return e.done('Green tractor with treaded wheels and yellow attachment')


def build_construction_equipment():
    e=MarketGoods('construction_equipment',19,52)
    e.block('engine',(0,0,.426),(.661,1.109,.337),'golden',3,.049)
    fleet_cab(e,0,.164,.532,.639,.578,.522,'golden')
    for s in [-1,1]:
        e.block('track',(.39*s,0,.189),(.261,1.268,.346),'char',4,.127)
        for j in range(5): e.pin('idler',(.523*s,(j-2)*.219,.18),.106,.026,'slate',5,'X')
        e.rod((.396*s,-.316,.289),(.396*s,-.86,.346),.046,'amber',6)
    e.block('blade',(0,-.895,.236),(1.249,.124,.434),'husk',7,.026)
    e.block('edge',(0,-.973,.047),(1.251,.132,.083),'slate',8,.008)
    if not e.small:
        for y in [.946,1.073]: e.rod((0,y,0),(0,y,2.009),.028,'husk',9)
        for j in range(11):
            e.rod((0,.946,j*.172),(0,1.073,(j+1)*.172),.011,'amber',9)
        for z in [1.781,1.914]:
            e.rod((0,-.283,z),(0,1.873,z),.026,'golden',10)
        for j in range(12): e.rod((0,-.283+.176*j,1.781),(0,-.107+.176*j,1.914),.017,'husk',10)
        e.block('weight',(0,1.722,1.769),(.263,.288,.251),'slate',11,.028)
        e.rod((0,-.129,1.774),(0,-.129,1.367),.008,'char',12)
        e.ring('hook',(0,-.129,1.316),(1,0,0),.042,.067,.032,'amber',12)
    return e.done('Crawler dozer and lattice tower crane')


def road_body(e,paint,truck=False,car=False):
    for s in [-1,1]:
        for y in ([-.665,.468,.915] if truck else [-.635,.638]):
            road_wheel(e,s*.399,y,.223,4,'slate')
    e.block('chassis',(0,0,.291),(.779,2.027,.157),'char',3,.053)
    if truck:
        e.block('tractor',(0,-.519,.571),(.882,.974,.524),paint,6,.062)
        fleet_cab(e,0,-.51,.657,.874,.951,.622,paint)
        e.pin('coupling',(0,.624,.437),.242,.078,'slate',7)
        for s in [-1,1]:
            e.block('tank',(s*.365,.17,.341),(.221,.392,.243),'slate',7,.058)
            e.block('mirror',(s*.504,-.882,.893),(.106,.083,.244),'char',8,.028)
    else:
        e.block('paint',(0,0,.459),(.868,1.995,.314),paint,6,.075)
        fleet_cab(e,0,-.126,.542,.775,.902 if not car else 1.236,.35,paint)
        if not car:
            e.block('bed',(0,.668,.606),(.769,.593,.044),'char',7,.021)
            for s in [-1,1]:
                e.block('side',(s*.394,.663,.653),(.078,.678,.151),paint,7,.018)
                e.block('handle',(s*.438,-.175,.563),(.021,.106,.028),'char',7,.007)
            e.block('tailgate',(0,.967,.634),(.825,.071,.193),paint,7,.016)
    for s in (-1,1):
        for pos in ([-.665,.468,.915] if truck else [-.635,.638]):
            e.pipe('wheel well',[(s*.446,pos+.25*cos(j*pi/18),.223+.25*sin(j*pi/18)) for j in range(19)],.028,'char',3)
            for j in range(6):
                e.pin('lug',(s*.49,pos+.109*cos(j*tau/6),.223+.109*sin(j*tau/6)),.012,.017,'ice',4,'X',8)
        e.block('tail lamp',(s*.354,1.01,.505 if not truck else .311),(.122,.026,.083),'scarlet',7,.008)
        if not truck:
            e.block('step',(s*.459,0,.247),(.117,.724,.049),'slate',7,.017)
            for y in [-.506,-.088,.322]:
                e.rod((s*.438,y,.323),(s*.438,y,.576),.007,'char',7)
            e.rod((s*.442,-.82,.605),(s*.442,.933,.605),.011,'husk',7)
        else:
            e.block('lamp',(s*.287,-.933,1.227),(.14,.043,.066),'paper',8,.013)
            e.block('step',(s*.449,-.318,.266),(.124,.284,.044),'slate',7,.008)
    if not e.small and not car:
        for side in [-1,1]:
            for y in ([-.665,.468,.915] if truck else [-.635,.638]):
                e.ring('wheel lip',(.489*side,y,.223),(1,0,0),.126,.147,.018,'rolled',5)
                e.pin('centre cap',(.505*side,y,.223),.048,.024,'slate',5,'X',8)
            e.pin('fog lamp',(.344*side,-1.053,.313),.036,.022,'ice',8,'Y')
            if truck:
                for n in range(4):
                    e.block('cooling vents',(side*.45,-.289,.637+.038*n),(.014,.278,.021),'char',6,.005)
                for y in [-.879,-.129]:
                    e.rod((.447*side,y,.44),(.447*side,y,.829),.009,'char',6)
                e.block('marker lamp',(side*.394,-1.013,.444),(.067,.033,.042),'amber',10,.008)
                if side==1: e.block('visor',(0,-.962,1.267),(.931,.172,.048),paint,6,.02)
            else:
                e.rod((side*.302,-.933,.617),(side*.332,-.504,.617),.01,'pearl' if paint=='golden' else 'rolled',6)
                e.block('side vent',(side*.44,-.474,.522),(.018,.092,.044),'char',6,.009)
                e.block('tail cap',(side*.393,.671,.729),(.093,.669,.024),'slate',7,.012)
                for y in [-.161,.235]:
                    e.block('outside handle',(side*.442,y,.563),(.022,.105,.026),'char',6,.007)
        e.block('plate',(0,-1.052,.319),(.207,.017,.057),'paper',8,.004)
        e.block('surround',(0,-1.023,.528),(.514,.041,.341 if truck else .177),'rolled',9,.022)
    e.block('bumper',(0,-1.005,.31),(.912,.088,.117),'slate',8,.022)
    e.block('grill',(0,-1.013,.528),(.486,.06,.314 if truck else .143),'char',9,.018)
    for j in range(5 if truck else 2): e.block('slat',(0,-1.047,.478+.043*j),(.452,.014,.014),'slate',9)
    for s in [-1,1]:
        e.block('light',(s*.333,-1.009,.512),(.133,.036,.077),'paper',10,.013)


def build_military_vehicles():
    e=MarketGoods('military_vehicles',17,51)
    road_body(e,'slate')
    e.block('rack',(0,.657,.762),(.687,.519,.31),'khaki',11,.051)
    e.rod((0,.094,.982),(0,-.782,1.067),.041,'char',12)
    if not e.small:
        e.block('hull',(-.971,.231,.413),(.857,1.801,.393),'khaki',13,.102)
        e.block('turret',(-.971,.256,.802),(.617,.952,.456),'khaki',14,.147)
        e.rod((-.971,-.009,.865),(-.971,-1.345,.922),.056,'slate',15)
        for s in (-1,1): e.block('track',(-.971+s*.373,.231,.222),(.192,1.826,.389),'char',13,.079)
    return e.done('Armoured utility truck with tracked vehicle behind')


def build_pickup_truck():
    e=MarketGoods('pickup_truck',19,52)
    road_body(e,'golden')
    return e.done('Ochre double cab pickup with open bed',[1,6])


def build_truck():
    e=MarketGoods('truck',21,38)
    road_body(e,'enamel_teal',truck=True)
    return e.done('Teal three axle tractor with exposed fifth wheel',[1,6])


def build_flying_vehicles():
    e=MarketGoods('flying_vehicles',16,58)
    e.loft('fuselage',[[(w*cos(j*tau/28),y,.466+h*sin(j*tau/28)) for j in range(28)]
                       for y,w,h in [(-1.043,.102,.121),(-.853,.168,.162),(-.273,.187,.202),(.049,.161,.181),(1.168,.034,.058)]],'paper',1)
    for s in [-1,1]:
        e.rod((s*.151,-.768,.464),(s*.046,1.154,.468),.027,'scarlet',2)
        e.rod((s*.123,-.322,.405),(s*.277,-.41,.071),.014,'slate',3)
        e.pin('tyre',(.277*s,-.414,.069),.071,.039,'char',4,'X')
        e.rod((.131*s,-.137,.433),(.914*s,-.329,.767),.017,'slate',3)
    e.block('windscreen',(0,-.292,.65),(.32,.533,.205),'navy',5,.062)
    e.block('wing',(0,-.309,.769),(2.636,.437,.064),'paper',6,.03)
    e.block('tailplane',(0,1.049,.511),(.921,.239,.038),'paper',7,.017)
    e.loft('rudder',[[(x,.829,.489),(x,1.096,.816),(x,1.202,.802),(x,1.124,.481)] for x in [-.017,.017]],'paper',7)
    e.rod((0,-1.089,.466),(0,-.907,.466),.128,'scarlet',8)
    e.rod((.131,-1.107,.09),(-.131,-1.107,.841),.019,'char',9)
    e.oval((0,-1.124,.466),(.061,.079,.061),'amber',10)
    return e.done('High-wing single prop aircraft with red cowling')


def build_locomotive():
    e=MarketGoods('locomotive',16,61)
    e.block('frame',(0,0,.233),(.687,2.601,.193),'slate',1,.029)
    e.block('hood',(0,.329,.601),(.47,1.836,.618),'enamel_teal',2,.046)
    e.block('nose',(0,-1.021,.466),(.61,.538,.356),'enamel_teal',3,.056)
    fleet_cab(e,0,-.657,.487,.632,.542,.542,'enamel_teal')
    for s in [-1,1]:
        e.block('sill',(.318*s,0,.334),(.045,2.601,.051),'golden',4,.008)
        for j in range(10): e.block('louvre',(.237*s,.368+.067*j,.654),(.019,.036,.345),'slate',2,.006)
        e.rod((.316*s,-1.264,.636),(.316*s,1.199,.636),.015,'golden',4)
        for j in range(7): e.rod((.316*s,-1.264+.413*j,.329),(.316*s,-1.264+.413*j,.636),.013,'golden',4)
        for y in [-1.052,-.754,-.462,.487,.776,1.05]:
            e.pin('wheel',(.263*s,y,.127),.128,.129,'char',5,'X')
            e.pin('rim',(.329*s,y,.127),.087,.016,'slate',5,'X')
        e.pin('lamp',(.209*s,-1.292,.561),.049,.039,'paper',6,'Y')
    if not e.small:
        for y in [.361,.986]:
            e.pin('roof fan',(0,y,.92),.174,.031,'char',5)
            for j in range(4):
                e.block('grille',(0,y-.091+j*.062,.944),(.288,.021,.019),'rolled',2,.004)
        for side in [-1,1]:
            e.block('bogie',(side*.336,side*.744,.131),(.042,.788,.07),'slate',5,.02)
            for y in [-1.052,-.754,-.462,.487,.776,1.05]:
                e.pin('wheel bearing',(side*.363,y,.134),.043,.047,'rolled',5,'X')
            e.rod((.309*side,-1.268,.666),(.309*side,-.921,.666),.017,'golden',4)
    e.pin('stack',(0,.051,.937),.06,.152,'char',7)
    return e.done('Diesel locomotive with yellow rails, vents and twin bogies')


def build_ship():
    e=MarketGoods('ship',24,64)
    for k,(z,h,t) in enumerate([(0,.096,'scarlet'),(.096,.286,'slate')]):
        e.loft('hull',[[(w*x,y,a) for x,y in [(-1,1.589),(-1,-.994),(-.84,-1.304),(-.42,-1.582),(0,-1.699),(.42,-1.582),(.84,-1.304),(1,-.994),(1,1.589)]] for w,a in [(.346+.097*k,z),(.443+.097*k,z+h)]],t,k+1)
    for j in range(5):
        for i in range(3):
            for layer in range(1 if j==0 or (i==1 and j==3) else 2):
                t=['amber','golden','navy','scarlet','husk'][(j*3+i*2+layer)%5]
                e.block('container',((i-1)*.306,-.952+.429*j,.477+.183*layer),(.304,.421,.179),t,3+j,.011)
    e.block('bridge',(0,1.234,.621),(.761,.448,.488),'paper',9,.028)
    e.block('windows',(0,1.207,.855),(.889,.391,.135),'navy',10,.028)
    e.block('roof',(0,1.207,.939),(.93,.426,.052),'paper',9,.013)
    e.pin('funnel',(0,1.307,1.016),.093,.163,'char',11)
    if not e.small:
        for side in [-1,1]:
            for k in range(13):
                e.pin('porthole',(side*.532,-.858+.169*k,.297),.023,.036,'paper',2,'X',12)
            for k in range(5):
                for l in range(3):
                    e.block('corrugation',(side*.461,-1.06+.429*k+.113*l,.468 if k==0 else .561),(.013,.017,.13 if k==0 else .322),'husk',3+k,.004)
            for k in range(4):
                e.block('bridge window post',(side*(.068+.106*k),1.003,.85),(.023,.014,.131),'paper',9,.005)
        e.pin('radar mast',(0,1.114,1.108),.022,.353,'slate',12)
        e.block('aerial',(0,1.114,1.272),(.344,.036,.032),'paper',12,.005)
    e.pin('mast',(0,-1.448,.579),.019,.43,'paper',12)
    return e.done('Red waterline cargo vessel and multicolour container stacks')


def build_car():
    e=MarketGoods('car',21,52)
    road_body(e,'scarlet',car=True)
    for ob in e.k.col.objects:
        for v in ob.data.vertices:
            x,y,z=v.co
            if z>.604:
                v.co.y-=.184*max(0,(z-.623)/.31) if y>.34 else 0
                v.co.x*=1-.12*(z-.61)
            if z>.409: v.co.z=.409+.724*(z-.409)-.083*max(0,abs(y)-.649)
        ob.data.update()
    return e.done('Red four door saloon',[1,6])


def hand_cart(good):
    e=MarketGoods(good,26,48)
    powered=good=='motorised_cart'
    h=.649 if powered else .582
    e.block('floor',(0,0,h),(.736,.934,.067),'husk',1,.012)
    for s in [-1,1]:
        e.block('side',(.356*s,0,h+.148),(.053,.948,.282),'husk',2,.008)
        e.block('end',(0,s*.445,h+.148),(.706,.052,.281),'pearl',3,.009)
        for y in [-.38,.38]:
            e.block('band',(.391*s,y,h+.148),(.019,.056,.293),'char',4,.006)
        if powered:
            for y in [-.377,.377]: road_wheel(e,.409*s,y,.238,5)
            e.rod((.301*s,.41,.538),(.301*s,.819,.917),.029,'slate',7)
        else:
            e.rod((s*.36,-.491,.259),(s*.36,.911,.863),.038,'umber',8)
            e.rod((s*.36,.249,.034),(s*.36,.249,.594),.029,'slate',9)
    if powered:
        e.block('motor',(0,0,.391),(.709,.899,.412),'slate',10,.086)
        e.block('fuel tank',(0,.524,.54),(.371,.197,.253),'amber',11,.047)
        e.rod((-.386,.819,.917),(.386,.819,.917),.041,'char',8)
    else:
        e.pin('tyre',(0,-.49,.26),.26,.12,'char',5,'X',32)
        e.pin('wheel',(0,-.49,.26),.225,.131,'husk',6,'X',32)
        e.pin('axle',(0,-.49,.26),.054,.764,'slate',7,'X')
    if not e.small:
        for s in (-1,1):
            for z in (h+.083,h+.199):
                e.block('joint',(.385*s,0,z),(.007,.916,.012),'umber',2)
                e.block('joint',(0,.474*s,z),(.69,.009,.014),'husk',3)
    return e.done('Motorised utility cart' if powered else 'Timber barrow with a single iron rimmed wheel')


def build_wheelbarrow(): return hand_cart('wheelbarrow')
def build_motorised_cart(): return hand_cart('motorised_cart')
