"""Catalogue vehicles are separate world units, never miniatures in another truck bed."""
from math import pi, sin, cos, tau


def fleet_cab(e,x,y,z,w,d,h,paint):
    before=set(e.k.col.objects)
    e.block('cab',(x,y,z+h*.5),(w,d,h),paint,1,.063)
    glass='slate'
    if not e.small and e.good in ('truck','pickup_truck','military_vehicles','agricultural_equipment','locomotive'):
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
    if globals().get('RB_CARGO'):
        e=MarketGoods('truck',21,38)
        road_body(e,'enamel_teal',truck=True)
        return e.done('Teal three axle tractor with exposed fifth wheel',[1,6])

    # High-roof cab-over. The small icon needs a continuous curved roof and a
    # large dark windscreen, with the pale trim tracing the actual panel edges.
    e=MarketGoods('truck',12.25,29)
    for key,tones in {
        'sea green':'335856 507777 719b91', 'roof teal':'233e44 527574 83a399',
        'truck ink':'0b141f 0e1925 162230', 'windscreen':'10202d 263844 445861',
        'steel grey':'28313e 484e59 686b71', 'chrome trim':'937e60 d9bf9a ffe8be',
        'sunlit':'ffecca', 'tyre':'09121c 101b25 182532',
    }.items(): supply_paint(e,key,*tones.split())

    supply_paint(e,'wheel cream','d5b88c','ead3ac','ffedcd')
    supply_paint(e,'door teal','345556','527875','73978e')
    # Cross sections include the radiused front corners, raked glass and roof brow.
    def shell(name,profile,colour,label):
        rows=[]
        for z,w,front,rear,r in profile:
            corners=[(w-r,front+r,-pi/2),(w-r,rear-r,0),(-w+r,rear-r,pi/2),(-w+r,front+r,pi)]
            rows.append([(x+r*cos(phi+k*pi/12),y+r*sin(phi+k*pi/12),z) for x,y,phi in corners for k in range(7)])
        ob=e.loft(name,rows,colour,label)
        for face in ob.data.polygons: face.use_smooth=face.index>1
    def panel(name,pts,y,colour,label,slope=0):
        return e.loft(name,[[(x,y+dy+slope*(z-.876),z) for x,z in pts] for dy in [0,.014]],colour,label)

    supply_paint(e,'wheel steel','2f3a47','485262','676e77')
    e.block('frame',(0,.071,.342),(.796,2.15,.163),'truck ink',1,.046)
    e.block('deck',(0,.592,.487),(.719,1.093,.076),'steel grey',1,.02)
    e.pin('fifth wheel',(0,.749,.594),.246,.119,'truck ink',1,n=48)
    e.pin('coupling plate',(0,.749,.658),.222,.023,'wheel steel',1,n=48)
    e.pin('kingpin recess',(0,.751,.675),.059,.019,'truck ink',1,n=24)
    for side in (-1,1):
        e.pin('plate bolt',(.133*side,.785,.676),.019,.014,'truck ink',1,n=16)
        for y in (-.635,.48,1.046):
            e.pin('tyre',(.442*side,y,.273),.273,.203,'tyre',2,'X',56)
            e.pin('rim',(.546*side,y,.273),.196,.029,'wheel steel',3,'X',48)
            e.pin('hub',(.563*side,y,.273),.131,.02,'truck ink',3,'X',48)
            e.pin('centre',(.578*side,y,.273),.091,.02,'wheel cream',3,'X',40)
            e.ring('bright rim',(.576*side,y,.273),(1,0,0),.114,.127,.01,'sunlit',3)
            arc=[(y+.308*cos(a),.265+.308*sin(a)) for a in [j*pi/32 for j in range(33)]]
            e.loft('mudguard',[[(x*side,b,z+h) for x,h in [(.338,-.027),(.57,-.027),(.57,.027),(.338,.027)]] for b,z in arc],
                   'steel grey',4)
            e.pipe('mudguard trim',[(.558*side,b,z+.027) for b,z in arc],.014,'sunlit',4)
        e.block('tank',(.423*side,-.025,.381),(.219,.342,.328),'chrome trim',5,.043)
        e.block('tank strap',(.423*side,-.02,.381),(.234,.031,.338),'truck ink',5,.009)
        e.block('step',(.402*side,-.256,.356),(.261,.139,.329),'steel grey',5,.021)

    shell('sleeper',[(.44,.484,-1.067,-.148,.062),(.492,.51,-1.092,-.116,.087),
        (.842,.512,-1.092,-.116,.088),(.912,.515,-1.053,-.116,.076),
        (1.364,.519,-.994,-.116,.072),(1.411,.506,-.965,-.122,.076)],'sea green',6)
    for side in (-1,1):
        e.block('door skin',(.51*side,-.573,.951),(.017,.803,.769),'door teal',6,.008)
    shell('raised roof',[(1.353,.505,-1.006,-.122,.061),(1.435,.502,-.974,-.125,.063),
        (1.543,.487,-.884,-.134,.082),(1.602,.468,-.778,-.151,.092),
        (1.628,.431,-.721,-.185,.103),(1.635,.402,-.705,-.211,.111)],'roof teal',7)
    e.block('bumper',(0,-1.017,.307),(1.059,.214,.371),'steel grey',8,.061)
    panel('lower intake',[(-.213,.211),(.213,.211),(.244,.332),(-.244,.332)],-1.135,'truck ink',8)
    panel('grille',[(-.196,.438),(.196,.438),(.319,.763),(-.319,.763)],-1.113,'truck ink',9)
    for j,z in enumerate([.511,.643]):
        w=.201+.047*j
        panel('chrome slat',[(-w,z),(w,z),(w+.013,z+.036),(-w-.013,z+.036)],-1.123,'sunlit',9)

    panel('screen surround',[(-.412,.866),(.412,.866),(.454,.925),(.446,1.351),(-.446,1.351),(-.454,.925)],-1.09,'truck ink',10,.147)
    panel('screen',[(-.381,.897),(.381,.897),(.419,.94),(.412,1.323),(-.412,1.323),(-.419,.94)],-1.097,'windscreen',10,.147)
    panel('reflection',[(-.413,.943),(-.261,.943),(-.039,1.322),(-.193,1.322)],-1.106,'sunlit',10,.147)
    e.pipe('steering wheel',[(.246+.137*cos(a),-1.11+.147*(z-.876),z) for a in [j*pi/20 for j in range(21)]
                             for z in [.919+.145*sin(a)]],.016,'steel grey',10)
    for side in (-1,1):
        x=.37*side
        e.block('headlamp bezel',(x,-1.126,.394),(.248,.033,.132),'truck ink',8,.02)
        e.block('lamp',(x,-1.149,.394),(.199,.026,.091),'sunlit',8,.014)
        e.block('fog light',(x,-1.129,.244),(.124,.017,.052),'chrome trim',8,.009)
        e.block('lamp recess',(x,-.967,1.448),(.184,.106,.103),'truck ink',7,.019)
        e.block('roof lamp',(x,-.996,1.45),(.15,.061,.075),'sunlit',7,.013)
        e.block('side window',(side*.517,-.704,1.129),(.024,.473,.392),'truck ink',10,.011)
        e.block('side glass',(side*.531,-.694,1.144),(.007,.392,.321),'windscreen',10)
        e.block('door catch',(side*.521,-.445,.72),(.026,.127,.058),'truck ink',6,.009)
        e.block('handle',(side*.537,-.445,.72),(.01,.085,.018),'steel grey',6,.004)
        e.pipe('door seam',[(side*.518,-.43,.574),(side*.518,-.43,1.33)],.006,'truck ink',6)
        e.pipe('mirror arm',[(side*.471,-.916,.86),(side*.596,-.946,.888),(side*.596,-.946,1.284),(side*.482,-.92,1.306)],.022,'truck ink',11)
        for z,h in [(.983,.132),(1.158,.178)]:
            e.block('mirror shell',(.595*side,-.979,z),(.138,.093,h),'truck ink',11,.029)
            e.block('mirror back',(.595*side,-1.035,z),(.099,.035,h-.04),'wheel steel',11,.014)
            e.rod((side*.551,-1.057,z-h*.32),(side*.551,-1.057,z+h*.32),.009,'sunlit',11)
        e.pipe('wiper trim',[(side*.216+u,-1.14,z) for u,z in [(-.165,.952),(.096,.952),(.151,.896)]],.006,'sunlit',10)
        e.pipe('wiper',[(side*.216+u,-1.122,z) for u,z in [(-.167,.939),(.097,.939),(.149,.886)]],.014,'truck ink',10)
        e.pipe('body trim',[(side*.45,-1.093,.531),(side*.45,-1.093,.792),
                           (side*.418,-1.089,.831),(0,-1.089,.831)],.011,'sunlit',6)
    for side in (-1,1):
        e.pipe('roof piping',[(0,-.967,1.499),(.392*side,-.967,1.499),(.446*side,-.898,1.537),
                               (.448*side,-.772,1.594),(.441*side,-.258,1.601),(.379*side,-.189,1.616),(0,-.189,1.646)],.014,'sunlit',7)
        e.pipe('mirror bracket',[(.508*side,-.933,1.308),(.596*side,-.978,1.295),(.594*side,-.954,1.239)],.012,'sunlit',11)
        e.rod((.544*side,-.485,.723),(.544*side,-.407,.723),.01,'wheel steel',6)
    for y in [-.353,-.577]:
        e.block('roof crease',(0,y,1.634),(.539,.035,.014),'truck ink',7,.006)
    e.rod((.111,-.79,1.6),(.142,-.622,1.865),.018,'truck ink',7)
    return e.done('Three-axle teal cab-over tractor with raked screen, high roof and exposed fifth wheel',[6])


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
    e=MarketGoods('locomotive',7,90)
    supply_paint(e,'rail','24424b','41666b','698787')
    supply_paint(e,'housing','1d353f','33565d','52747a')
    supply_paint(e,'diesel','1a2330','303c4c','51606b')
    supply_paint(e,'safety','d58c22','ffbb32','ffdc63')
    supply_paint(e,'ivory','c5b59a','f4dfb8','fff2d4')
    supply_paint(e,'cabglass','847f76','cebfa4','ecdbb9')
    e.block('walkway',(0,0,.363),(.694,2.96,.098),'diesel',1,.014,True)
    e.block('long hood',(0,.45,.713),(.492,1.952,.623),'rail',2,.054)
    e.block('equipment skirt',(0,.45,.469),(.512,1.93,.124),'housing',2,.016)
    e.block('fuel tank',(0,0,.21),(.589,.837,.256),'diesel',1,.046)
    e.block('short hood',(0,-1.095,.605),(.525,.501,.396),'rail',2,.063)
    # Cab with canted front panes and a rolled crown.
    def cab_face(y,w,bottom,top):
        return [(-w,y,bottom),(w,y,bottom),(w,y,top-.073),(w-.084,y,top),
                (-w+.084,y,top),(-w,y,top-.073)]
    e.loft('driving cab',[cab_face(-.97,.308,.41,1.13),cab_face(-.482,.308,.41,1.13)],'rail',3)
    e.loft('raked cab front', [[(x,y,z) for x,y in [(-.308,f),(.308,f),(.308,-.94),(-.308,-.94)]]
                              for z,f in [(.764,-1.019),(1.049,-.978)]],'rail',3)
    e.loft('cream roof',[cab_face(-1.018,.33,1.06,1.157),cab_face(-.453,.33,1.06,1.157)],'ivory',3)
    e.loft('visor',[cab_face(-1.03,.328,1.033,1.122),cab_face(-1.013,.328,1.033,1.122)],'housing',3)
    e.block('headlight cluster',(0,-1.032,1.084),(.19,.061,.087),'char',4,.032)
    for s in (-1,1):
        # The front windows are raked back toward the sun visor.
        def windshield(x,z):
            return (s*x,-1.017+.145*(z-.78),z)
        for x,w,h,H,depth,tone in [(.01,.294,.775,1.037,.009,'char'),(.023,.273,.805,1.019,.014,'cabglass')]:
            fleet_panel(e,'windscreen',[windshield(i,z) for i,z in ((x,h),(w,h),(w,H),(x,H))],(0,-depth,0),tone,4)
        fleet_panel(e,'reflection',[windshield(x,z) for x,z in ((.049,.812),(.118,.812),(.236,1.013),(.166,1.013))],
                    (0,-.019,0),'ivory',4)
        e.rod((s*.114,-1.061,.795),(s*.23,-1.03,.929),.007,'char',4,8)
        e.pin('lamp',(s*.045,-1.067,1.085),.034,.021,'ivory',4,'Y')
        e.block('door',(s*.311,-.601,.744),(.015,.218,.614),'housing',3,.006)
        for y in (-.84,-.599):
            for x,w,h,tone in [(.319,.158,.22,'char'),(.326,.13,.192,'ivory'),(.333,.099,.16,'slate')]:
                e.block('side window',(s*x,y,.911),(.011,w,h),tone,4,.004)
        e.block('latch',(s*.331,-.635,.732),(.021,.089,.026),'ivory',3,.006)
        e.block('cab stripe',(s*.311,-.84,.661),(.012,.252,.031),'safety',3)
        e.block('nose stripe',(s*.263,-1.123,.661),(.011,.351,.031),'safety',2)
        e.pipe('nose chevron',[(0,-1.349,.588),(s*.21,-1.349,.645),(s*.255,-1.331,.655),
                              (s*.265,-1.295,.661)],.016,'safety',2)
        e.block('cantrail',(s*.245,.444,.981),(.012,1.86,.028),'ivory',2)
        e.block('waist stripe',(s*.248,.444,.647),(.012,1.864,.034),'safety',2)
        for j in range(3):
            y=-.338+.192*j
            e.block('access cover',(s*.247,y,.816),(.009,.182,.254),'housing',2,.004)
            e.block('panel',(s*.252,y,.816),(.008,.167,.239),'rail',2)
            e.block('catch',(s*.261,y+.056,.744),(.014,.025,.047),'diesel',2)
        for y in (.425,.998):
            e.block('radiator recess',(s*.252,y,.817),(.024,.518,.248),'char',5,.01)
            for j in range(7):
                e.block('horizontal louvre',(s*.268,y,.72+.032*j),(.015,.485,.012),'rail',5)
        e.pipe('handrail',[(s*.34,-.452,.401),(s*.34,-.452,.61),(s*.34,-.417,.614),
                           (s*.34,1.349,.614),(s*.34,1.447,.584),(s*.34,1.447,.371)],.019,'safety',6)
        for y in (-.016,.445,.894,1.313):
            e.rod((s*.34,y,.406),(s*.34,y,.615),.015,'safety',6,8)
        for y in (-.266,.266):
            e.block('tank strap',(s*.295,y,.212),(.015,.031,.212),'char',1)
        # Twin three-axle trucks with flanged tyres, bearings and a cast equaliser.
        for centre in (-.887,.887):
            e.block('truck frame',(s*.236,centre,.281),(.149,.838,.096),'char',1,.02)
            for y in (centre-.309,centre,centre+.309):
                e.pin('flange',(s*.196,y,.145),.145,.027,'slate',7,'X',24)
                e.pin('wheel',(s*.25,y,.145),.142,.085,'char',7,'X',24)
                e.ring('tyre',(s*.295,y,.145),(1,0,0),.086,.122,.012,'ivory',7)
                e.pin('wheel web',(s*.298,y,.145),.083,.021,'diesel',7,'X')
                e.pin('axlebox',(s*.333,y,.166),.061,.058,'diesel',1,'X')
                e.pin('bearing',(s*.369,y,.166),.033,.021,'slate',1,'X')
            fleet_panel(e,'equaliser',[(s*.301,centre+y,z) for y,z in
                [(-.434,.127),(-.434,.176),(-.31,.262),(.31,.262),(.405,.195),(.402,.137),(.303,.16),(-.319,.16)]],
                (s*.049,0,0),'diesel',1)
            e.block('beam edge',(s*.352,centre,.255),(.009,.623,.012),'slate',1)
        for end in (-1,1):
            e.pipe('step rail',[(s*.338,end*1.311,.337),(s*.338,end*1.311,.556),
                     (s*.338,end*1.336,.589),(s*.338,end*1.448,.589),(s*.338,end*1.486,.553),
                     (s*.338,end*1.486,.128)],.019,'safety',6)
            for z in (.145,.216,.287):
                e.block('step',(s*.296,end*1.411,z),(.098,.146,.019),'safety',6)
            e.pipe('end grab',[(s*.111,end*1.462,.39),(s*.111,end*1.462,.501),
                     (s*.239,end*1.462,.501),(s*.239,end*1.462,.39)],.018,'safety',6)
            e.block('marker socket',(s*.212,end*1.486,.339),(.129,.037,.105),'char',1,.016)
            e.block('marker lamp',(s*.212,end*1.509,.339),(.092,.019,.063),'ivory' if end<0 else 'scarlet',8,.009)
    for end in (-1,1):
        e.block('pilot',(0,end*1.434,.228),(.605,.112,.268),'diesel',1,.018)
        e.block('buffer',(0,end*1.501,.211),(.187,.073,.143),'char',1,.021)
        e.block('knuckle',(0,end*1.562,.216),(.136,.104,.101),'slate',1,.012)
        for x in (-.219,-.152,.152,.219):
            e.block('plough slot',(x,end*1.491,.168),(.043,.013,.089),'char',1)
    for y in (.448,1.023):
        e.pin('fan housing',(0,y,1.025),.196,.022,'housing',2,n=32)
        e.pin('fan screen',(0,y,1.039),.173,.012,'char',2,n=32)
        for j in range(-3,4):
            e.block('fan guard',(j*.044,y,1.049),(.012,2*math.sqrt(.17**2-(j*.044)**2),.01),'rail',2)
    e.pin('exhaust',(0,-.063,1.067),.069,.126,'diesel',1)
    e.ring('exhaust collar',(0,-.063,1.13),(0,0,1),.059,.091,.035,'slate',1)
    e.pin('soot',(0,-.063,1.132),.057,.007,'char',1)
    info=e.done('Diesel locomotive with twin radiator banks, safety rails and six exposed axles',[2])
    info['revision']='locomotive_v4_side'
    info['stipple']['strength']=.19
    return info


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


def fleet_panel(e,name,points,depth,tone,label):
    """Give a shaped inset its own backing so it survives the world mesh export."""
    return e.loft(name,[points,[Vector(p)+Vector(depth) for p in points]],tone,label)


def build_car():
    e=MarketGoods('car',8,47)
    supply_paint(e,'lacquer','873833','b84e42','db7160')
    if e.small:
        # Sunlit bodywork in the world receives a second highlight from the sky.
        supply_paint(e,'lacquer','993d35')
    supply_paint(e,'sill','642b29','933a36','ae4638')
    supply_paint(e,'screen','344457','516779','738794')
    supply_paint(e,'shine','93abba','adbfc5','dae3e1')
    supply_paint(e,'polish','f5ddbb')
    # Stations along the pressed shell. The lower edge follows the two tyre openings.
    stations=[(-1.04,.324,.378),(-1.02,.37,.405),(-.957,.41,.441),
              (-.89,.432,.464),(-.65,.44,.495),(-.39,.44,.519),
              (.42,.44,.533),(.65,.44,.53),(.89,.427,.505),(.99,.396,.483),(1.03,.349,.448)]
    ys={v[0] for v in stations}
    for axle in (-.65,.65):
        ys.update(axle+.214*cos(pi*j/20) for j in range(21) if j!=10)
    loops=[]
    for y in sorted(ys):
        a,b=next((a,b) for a,b in zip(stations,stations[1:]) if a[0]<=y<=b[0])
        t=(y-a[0])/(b[0]-a[0])
        w,z=[a[k]+t*(b[k]-a[k]) for k in (1,2)]
        d=abs(abs(y)-.65)
        base=.19+math.sqrt(max(0,.214**2-d*d)) if d<=.215 else .14
        half=[(.96*w,base),(w,base+.019),(w,z-.062),(.97*w,z-.039),(.87*w,z-.016),(.71*w,z)]
        loops.append([(s*x,y,h) for s in (1,-1) for x,h in (half if s==1 else reversed(half))])
    shell=e.loft('pressed wings and bonnet',loops,'lacquer',1)
    for f in shell.data.polygons: f.use_smooth=True
    e.block('floor',(0,0,.201),(.698,1.845,.135),'char',5,.029)
    # Matching rakes on the glass and the roof pillars.
    def glass(x,z,back=False):
        return (x, (.731-1.31*(z-.50)) if back else (-.465+1.26*(z-.50)),z)
    canopy=[]
    for z in (.47,.534,.697,.731,.75,.768,.78):
        w=.403-.25*(z-.5)-max(0,z-.73)*1.68
        f=glass(0,z)[1]+max(0,z-.735)*2.5
        r=glass(0,z,True)[1]-max(0,z-.735)*2.5
        canopy.append([(x,y,z) for x,y in [(-w+.057,f),(w-.057,f),(w,f+.06),(w,r-.07),
                                            (w-.057,r),(-w+.057,r),(-w,r-.07),(-w,f+.06)]])
    roof=e.loft('arched roof',canopy,'lacquer',1)
    for face in roof.data.polygons: face.use_smooth=True
    for back in (False,True):
        sign=1 if back else -1
        for h,H,w,W,offset,tone in [(.532,.735,.342,.29,.006,'char'),(.546,.721,.328,.279,.012,'screen')]:
            fleet_panel(e,'windscreen',[glass(x,z,back) for x,z in [(-w,h),(w,h),(W,H),(-W,H)]],(0,sign*offset,0),tone,2)
        for a,b in [(-.232,-.147),(-.134,-.115)]:
            fleet_panel(e,'sky in glass',[glass(x,z,back) for x,z in [(a,.548),(b,.548),(b+.114,.718),(a+.114,.718)]],
                        (0,sign*.017,0),'shine',2)
    for s in (-1,1):
        def pane(outline,depth,tone):
            fleet_panel(e,'side glass',[(s*(.403-.25*(z-.5)),y,z) for y,z in outline],(s*depth,0,0),tone,2)
        pane([(-.345,.534),(-.078,.731),(.337,.731),(.608,.535)],.009,'char')
        pane([(-.303,.551),(-.064,.718),(.107,.718),(.094,.551)],.014,'screen')
        pane([(.142,.551),(.155,.718),(.33,.718),(.551,.551)],.014,'screen')
        for y in (-.16,.144):
            pane([(y,.554),(y+.052,.554),(y+.176,.713),(y+.126,.713)],.019,'shine')
        e.rod((s*.399,-.277,.559),(s*.463,-.309,.568),.016,'char',2)
        e.oval((s*.475,-.313,.58),(.061,.049,.034),'lacquer',3,name='wing mirror')
        e.oval((s*.475,-.281,.58),(.05,.022,.028),'screen',2)
        e.block('rocker',(s*.425,0,.157),(.038,.875,.045),'sill',1,.012)
        e.rod((s*.441,-.43,.214),(s*.441,.434,.244),.006,'pearl',1,8)
        for y in (-.35,.103,.557):
            end=min(.394,y)
            e.pipe('door shut',[(s*.429,y,.5),(s*.442,y,.447),(s*.442,end,.235),(s*.44,end,.181)],.0045,'sill',1)
        for y in (.023,.446):
            e.block('handle recess',(s*.44,y,.461),(.015,.102,.025),'char',1,.007)
            e.block('chrome handle',(s*.449,y,.466),(.012,.085,.014),'polish',1,.005)
        for axle in (-.65,.65):
            e.pipe('wheel arch',[(s*.434,axle+.217*cos(pi*j/22),.19+.217*sin(pi*j/22)) for j in range(23)],.01,'sill',1)
            e.pin('tyre',(s*.388,axle,.19),.19,.112,'char',5,'X',36)
            e.ring('rim',(s*.448,axle,.19),(1,0,0),.101,.124,.014,'ice',5)
            for j in range(5):
                t=tau*j/5
                fleet_panel(e,'spoke',[(s*.445,axle+r*cos(t+a),.19+r*sin(t+a)) for a,r in
                             [(-.56,.033),(-.139,.111),(.139,.111),(.56,.033)]],(s*.012,0,0),'ice',5)
            e.pin('hub',(s*.451,axle,.19),.044,.024,'slate',5,'X')
            e.pin('hub cap',(s*.467,axle,.19),.026,.011,'ice',5,'X')
        lamp=[(.187,-1.063,.307),(.342,-1.061,.317),(.402,-1.007,.361),
              (.411,-.951,.418),(.346,-1.034,.405),(.258,-1.065,.394)]
        fleet_panel(e,'swept headlight',[(s*x,y,z) for x,y,z in lamp],(0,.039,0),'polish',4)
        e.rod((s*.315,-1.065,.32),(s*.362,-1.037,.4),.006,'pearl',4)
        e.pipe('wing reflection',[(s*.412,-.949,.416),(s*.427,-.87,.436),(s*.429,-.73,.459),
                                   (s*.43,-.612,.455),(s*.44,-.52,.437)],.008,'pearl',1)
        e.block('fog light',(s*.311,-1.033,.238),(.103,.026,.043),'char',5,.013)
        e.block('lamp surround',(s*.286,1.018,.388),(.19,.043,.089),'char',4,.017)
        e.block('tail lamp',(s*.295,1.023,.388),(.161,.046,.07),'scarlet',4,.018)
        e.block('reverse lamp',(s*.263,1.048,.391),(.068,.008,.018),'paper',4)
        e.pipe('bonnet crease',[(s*.182,-1.017,.41),(s*.209,-.895,.469),(s*.245,-.655,.501),(s*.273,-.422,.523)],.006,'pearl',1)
    for z,h,w,W in [(.309,.086,.193,.264),(.178,.074,.256,.208)]:
        fleet_panel(e,'air intake',[(x,-1.051,v) for x,v in [(-w,z),(w,z),(W,z+h),(-W,z+h)]],(0,.036,0),'char',5)
    for z,w in [(.318,.398),(.359,.464),(.39,.519),(.206,.425)]:
        e.block('grille blade',(0,-1.054,z),(w,.009,.011),'ice' if z>.3 else 'slate',5)
    e.block('boot trim',(0,1.032,.387),(.426,.017,.015),'ice',1,.006)
    e.block('bumper',(0,1.006,.208),(.751,.093,.102),'sill',1,.036)
    e.block('valance',(0,1.019,.163),(.621,.062,.048),'char',5,.021)
    e.pin('exhaust',(-.222,1.042,.145),.024,.045,'slate',5,'Y')
    e.pin('exhaust bore',(-.222,1.066,.145),.017,.005,'char',5,'Y')
    e.block('rear inset',(0,1.033,.312),(.237,.018,.069),'char',5,.009)
    e.block('plate',(0,1.045,.312),(.162,.011,.052),'paper',5)
    info=e.done('Red saloon with swept headlamps, five spoke wheels and arched glass',[1])
    info['revision']='car_v3'
    info['stipple']['strength']=.16
    return info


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
def build_motorised_cart():
    e=MarketGoods('motorised_cart',35,33)
    supply_paint(e,'oxide','582d1c','97442a','c36539')
    supply_paint(e,'patina','324947','58827a','93b3a2')
    supply_paint(e,'wheel steel','402d22','6d4733','8f6049')
    # The salvaged G1 chassis has no body over the engine or seat.
    for s in (-1,1):
        e.block('frame rail',(s*.388,0,.298),(.082,2.33,.118),'oxide',1,.014)
        for y in (-.903,.83):
            road_wheel(e,.592*s,y,.251,5,'wheel steel')
            e.pin('axle',(s*.31,y,.25),.061,.62,'slate',1,'X')
        e.pipe('mudguard',[(s*.582,-.902+.324*sin(k*.12),.251+.312*cos(k*.12))
                           for k in range(-10,10)],.036,'oxide',1)
        e.rod((s*.429,-.849,.349),(s*.467,-.935,.612),.022,'oxide',1)
        e.pin('lamp shell',(s*.467,-.94,.62),.094,.102,'wheel steel',4,'Y')
        e.pin('headlight',(s*.467,-.996,.62),.073,.016,'paper',4,'Y')
    e.block('bumper',(0,-1.171,.261),(.995,.101,.107),'oxide',1,.016)
    e.block('footwell',(0,-.22,.33),(.845,.634,.064),'slate',1,.011)
    e.block('engine',(0,-.846,.521),(.551,.532,.412),'slate',2,.042)
    e.block('radiator',(0,-1.105,.535),(.521,.072,.376),'char',2,.02)
    for k in range(8):
        e.block('grille',((k-3.5)*.056,-1.146,.544),(.022,.018,.289),'rolled',2,.004)
    e.pin('air intake',(0,-.86,.788),.161,.125,'rolled',3,n=36)
    e.pin('air filter',(0,-.86,.855),.179,.025,'char',3,n=36)
    for s in (-1,1):
        e.pipe('exhaust manifold',[(s*.248,-.97,.694),(s*.32,-.968,.614),
                (s*.32,-.801,.517),(s*.28,-.637,.452)],.033,'wheel steel',2)
    e.block('seat',(0,-.151,.52),(.524,.44,.122),'wheel steel',6,.053)
    e.block('seat back',(0,.049,.737),(.501,.113,.507),'wheel steel',6,.054)
    e.rod((0,-.589,.429),(0,-.454,.805),.027,'slate',7)
    e.ring('steering wheel',(0,-.454,.803),(0,.47,.871),.183,.203,.039,'char',7)
    for j in range(3):
        a=tau*j/3
        e.rod((0,-.454,.803),(.195*cos(a),-.454+.169*sin(a),.803-.092*sin(a)),.015,'slate',7)
    e.block('bed',(0,.654,.597),(1.21,1.08,.096),'oxide',8,.011)
    for s in (-1,1):
        e.block('side',(s*.591,.654,.86),(.046,1.064,.457),'patina',8,.01)
        for j in range(4):
            e.block('pine plank',(0,.654+s*.503,.699+.108*j),(1.144,.055,.102),'husk',9,.006)
        for y in (.163,.653,1.142):
            e.block('strapping',(s*.618,y,.859),(.019,.055,.467),'oxide',8,.005)
            for z in (.704,1.014):
                e.pin('bolt',(s*.631,y,z),.015,.016,'pearl',8,'X')
        e.rod((s*.61,.134,1.088),(s*.61,1.177,1.088),.018,'wheel steel',8)
    return e.done('Salvaged motorised cart with open motor, four road wheels and timber-lined cargo box',[1,8])


def build_wagon():
    e=MarketGoods('wagon',7,90)
    supply_paint(e,'oxide','a63624','c04629','e96939')
    supply_paint(e,'rib','bc4327','dd5e32','f99358')
    supply_paint(e,'sill','552523','943421','cd5732')
    supply_paint(e,'tank','0b192d','1c3044','33475d')
    supply_paint(e,'frame','142338','2c4055','57728a')
    supply_paint(e,'sun','ffdf9e')
    supply_paint(e,'brasswheel','bd5716','f59b0f','ffe36d')
    # Open gondola with a heavy centre sill, separate steel floor and dark lining.
    e.block('centre sill',(0,0,.277),(.214,2.79,.119),'frame',1,.009,True)
    e.block('sole plate',(0,0,.334),(.778,2.782,.061),'sill',2,.007)
    e.block('interior',(0,0,.372),(.737,2.718,.025),'tank',3)
    for j in range(-4,5):
        e.block('floor seam',(0,.29*j,.386),(.689,.01,.008),'frame',3)
    for s in (-1,1):
        x=s*.364
        e.block('side sheet',(x,0,.699),(.034,2.739,.674),'oxide',2)
        e.block('liner',(s*.343,0,.696),(.012,2.708,.653),'tank',3)
        e.block('rolled top chord',(x,0,1.038),(.096,2.813,.052),'rib',4,.011)
        e.block('lip',(s*.359,0,1.065),(.034,2.794,.005),'sun',4)
        e.block('side beam',(s*.368,0,.309),(.064,2.791,.112),'frame',1,.006)
        e.block('bottom chord',(s*.388,0,.372),(.041,2.81,.056),'rib',2,.004)
        for j in range(9):
            y=(j-4)*.342
            if j<8:
                fleet_panel(e,'recess',[(s*.383,y+u,z) for u,z in
                    ((.027,.407),(.068,.494),(.068,.948),(.311,1.006),(.027,1.006))],
                    (-s*.006,0,0),'sill',2)
            e.block('post',(s*.392,y,.698),(.051,.054,.647),'rib',5,.004)
            e.block('flange',(s*.418,y-.021,.698),(.006,.014,.628),'sun',5)
            e.block('gusset',(s*.406,y,.316),(.024,.091,.073),'sill',2)
            for k in range(7):
                if e.small and k%2: continue
                z=.317+.106*k
                e.pin('rivet',(s*.422,y,z),.009,.011,'frame',5,'X',8)
        y=1.364*s
        e.block('end sheet',(0,y,.692),(.736,.038,.667),'oxide',2)
        e.block('end liner',(0,1.34*s,.693),(.691,.013,.641),'tank',3)
        e.block('end cap',(0,1.373*s,1.037),(.811,.081,.054),'rib',4,.011)
        e.block('rim glint',(0,1.375*s,1.065),(.775,.021,.005),'sun',4)
        e.block('end stiffener',(0,1.394*s,.654),(.735,.039,.044),'rib',2,.004)
        e.block('end beam',(0,1.383*s,.298),(.788,.075,.103),'frame',1,.009)
        for k in (-.35,-.142,.142,.35):
            e.block('end post',(k,1.395*s,.691),(.052,.041,.662),'rib',5,.005)
            if abs(k)>.3:
                e.block('corner plate',(k,1.423*s,.299),(.083,.017,.086),'oxide',2)
                for j in range(8):
                    e.pin('end rivet',(k,1.43*s if j==0 else 1.418*s,.304+.095*j),.009,.017,'tank',5,'Y',8)
        e.block('draft gear',(0,1.424*s,.255),(.171,.112,.096),'tank',1,.011)
        e.block('drawbar',(0,1.497*s,.257),(.077,.128,.069),'rolled',1,.008)
        e.block('knuckle',(s*.021,1.566*s,.258),(.103,.069,.092),'frame',1,.014)
        e.block('jaw',(-s*.031,1.593*s,.256),(.058,.061,.074),'tank',1,.009)
    # Two independently supported wheelsets per bogie, with exposed coil springs.
    for centre in (-.908,.908):
        e.block('bolster',(0,centre,.223),(.658,.121,.091),'frame',1,.013)
        for y in (centre-.254,centre+.254):
            e.pin('axle',(0,y,.124),.031,.724,'frame',1,'X')
        for s in (-1,1):
            for y in (centre-.254,centre+.254):
                e.pin('wheel flange',(s*.208,y,.124),.124,.023,'frame',6,'X',32)
                e.pin('tyre',(s*.239,y,.124),.117,.049,'tank',6,'X',32)
                e.ring('tread',(s*.266,y,.124),(1,0,0),.088,.115,.013,'paper',6)
                e.pin('wheel web',(s*.276,y,.124),.081,.027,'frame',6,'X',24)
                e.pin('axle box',(s*.326,y,.126),.059,.102,'frame',1,'X')
                e.pin('bearing cap',(s*.382,y,.126),.032,.021,'rolled',1,'X')
            fleet_panel(e,'cast side frame',[(s*.304,centre+y,z) for y,z in
                [(-.313,.123),(-.309,.176),(-.237,.228),(.237,.228),(.309,.176),
                 (.313,.123),(.235,.131),(.167,.09),(-.167,.09),(-.235,.131)]],(s*.046,0,0),'frame',1)
            e.block('bottom bar',(s*.346,centre,.094),(.068,.283,.03),'rolled',1,.008)
            e.block('upper bar',(s*.348,centre,.222),(.069,.439,.025),'rolled',1,.007)
            for offset in (-.071,0,.071):
                e.pin('spring seat',(s*.367,centre+offset,.159),.026,.117,'tank',1)
                for n in range(4):
                    e.pin('spring coil',(s*.367,centre+offset,.121+.024*n),.033,.011,'rolled',1,n=10)
    # Mount the hand brake at the side of the first bay so it reads in profile.
    brake=set(e.k.col.objects)
    e.block('brake bracket',(0,-1.419,.662),(.136,.067,.119),'sill',2,.009)
    e.pin('gearbox',(0,-1.444,.662),.066,.064,'frame',7,'Y')
    e.ring('handwheel',(0,-1.485,.662),(0,1,0),.094,.117,.023,'brasswheel',7)
    for j in range(6):
        a=tau*j/6
        e.rod((0,-1.485,.662),(.103*cos(a),-1.485,.662+.103*sin(a)),.009,'brasswheel',7,10)
    e.pin('hub',(0,-1.491,.662),.028,.032,'brasswheel',7,'Y')
    e.pin('nut',(0,-1.512,.662),.013,.011,'frame',7,'Y',6)
    e.pin('brake spindle',(0,-1.435,.474),.013,.279,'brasswheel',7)
    for z in (.401,.495):
        e.block('guide',(0,-1.424,z),(.063,.068,.027),'frame',7,.004)
    e.layout(brake,(-1.002,-1.197,0),pi/2,'Z')
    info=goods_finish(e,'Side view of an oxide-red open freight carriage with two bogies',[3])
    info['stipple']['strength']=.12
    return info
