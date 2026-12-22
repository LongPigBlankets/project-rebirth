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


def fleet_shell(e,name,levels,paint,tag):
    """Rounded body sections, each with its own width and front/rear limits."""
    def section(z,w,front,rear,r):
        corners=[(w-r,front+r,-pi/2),(w-r,rear-r,0),(-w+r,rear-r,pi/2),(-w+r,front+r,pi)]
        n=2 if e.small else 6
        return [(x+r*cos(a+k*pi/(2*n)),y+r*sin(a+k*pi/(2*n)),z)
                for x,y,a in corners for k in range(n+1)]
    shell=e.loft(name,[section(*level) for level in levels],paint,tag)
    e.hosts.append(shell.name)
    return shell


def build_agricultural_equipment():
    e=MarketGoods('agricultural_equipment',11.5,49)
    for key,tones in {
        'forest':'254326 466637 618842','tyre':'0c1724 152637 23313e',
        'rubber tread':'1b2732 3c4653 636874','rim':'edce9f ffe6b9 ffeece',
        'tractor glass':'1f2d3d 3b4d5e 697784','light':'ffebc3',
        'harvest gold':'ab550e f39b1d ffc54e','dark gold':'643912 a55f14 e99b1d',
    }.items(): supply_paint(e,key,*tones.split())
    n=20 if e.small else 56
    e.block('chassis',(0,-.029,.396),(.608,1.417,.271),'tyre',1,.043)
    # The bonnet tapers into a sloping grille between the headlights.
    fleet_shell(e,'bonnet',[(.399,.212,-.815,-.081,.046),(.642,.274,-.887,-.056,.089),
                (.725,.274,-.833,-.056,.095),(.814,.208,-.421,-.043,.083),
                (.817,.167,-.35,-.075,.046)],'forest',2)
    e.loft('grille',[[(x,y-.303*(z-.451),z) for x,z in
                 [(-.164,.451),(.164,.451),(.244,.658),(-.244,.658)]] for y in (-.853,-.833)],'tyre',3)
    e.block('counterweight',(0,-.831,.339),(.482,.182,.108),'slate',3,.014)
    for s in (-1,1):
        e.loft('lamp',[[(s*x,y-.303*(z-.451),z) for x,z in
               [(.065,.556),(.199,.568),(.232,.646),(.086,.63)]] for y in (-.861,-.849)],'light',3)
        e.pipe('bonnet stripe',[(s*.152,-.873,.667),(s*.144,-.839,.724),
                 (s*.112,-.424,.817),(s*.105,-.157,.819)],.012,'light',2)
    fleet_shell(e,'cab',[(.533,.319,-.15,.575,.049),(.692,.316,-.164,.575,.047),
                (1.177,.276,-.059,.542,.04)],'tractor glass',4)
    fleet_shell(e,'canopy',[(1.162,.337,-.126,.604,.045),(1.217,.341,-.128,.607,.047),
                (1.254,.29,-.093,.551,.043),(1.271,.217,-.002,.448,.029)],'forest',5)
    e.block('sill',(0,.235,.601),(.649,.728,.162),'tyre',4,.019)
    for s in (-1,1):
        for y,top in [(-.146,-.05),(.207,.216),(.552,.521)]:
            e.rod((s*.317,y,.631),(s*.278,top,1.184),.018,'tyre',4)
        e.block('lamp bezel',(.261*s,-.118,1.188),(.119,.07,.069),'tyre',5,.011)
        e.block('lamp lens',(.261*s,-.155,1.188),(.08,.014,.041),'light',5,.006)
        e.rod((s*.274,-.038,1.136),(s*.398,-.058,1.121),.012,'tyre',4)
        e.block('mirror',(s*.398,-.058,1.069),(.053,.049,.123),'tyre',4,.014)
        e.block('handle',(s*.305,.151,.859),(.024,.077,.022),'rim',4)
        for y in (-.215,.055):
            e.rod((s*.361,y,.235),(s*.315,y,.59),.017,'slate',6)
        for z in (.25,.37,.49):
            e.block('step',(s*(.409-z*.159),-.08,z),(.109,.284,.024),'rim',6)
        # Chevron tread blocks sweep from the crown onto the two shoulders.
        for y,r in [(-.586,.283),(.437,.418)]:
            x=s*.404
            e.pin('tractor tyre',(x,y,r),r*.943,r*.715,'tyre',7,'X',n)
            for j in range(12):
                ang=j*tau/12
                for side in (-1,1):
                    lug=e.block('chevron',(0,0,0),(r*.461,r*.137,r*.128),'rubber tread',7)
                    lug.data.transform(Matrix.Translation((x,y,r)) @ Matrix.Rotation(ang,4,'X') @
                          Matrix.Translation((side*r*.176,0,.93*r)) @ Matrix.Rotation(side*.501,4,'Z'))
            for h,rad,t in [(.364,.609,'rim'),(.384,.424,'tyre'),(.407,.371,'rim'),(.425,.185,'forest')]:
                e.pin('hub',(x+s*h*r,y,r),rad*r,.034*r,t,8,'X',n)
            edge=[(y+(r+.035)*cos(a),r+(r+.035)*sin(a)) for a in
                  [.157+2.719*i/20 for i in range(21)]]
            e.loft('wheel arch',[[(s*xx,b,z+dz) for xx,dz in
                   [(.282,0),(.523,0),(.523,.043),(.282,.043)]] for b,z in edge],'forest',9)
            if not e.small:
                e.pipe('wing trim',[(s*.523,b,z+.041) for b,z in edge[:17]],.007,'light',9)
    e.pin('muffler',(-.239,-.328,.896),.047,.407,'tyre',10,n=n)
    e.pipe('stack',[(-.239,-.328,1.055),(-.239,-.328,1.131),(-.239,-.357,1.169),
            (-.239,-.426,1.193)],.024,'slate',10)
    if not e.small:
        # Towed feed hopper and bent discharge chute from the catalogue plate.
        e.ring('steering',(.06,-.178,.971),(0,-.61,.79),.074,.09,.012,'tyre',4)
        e.rod((.06,-.172,.968),(.06,-.146,.736),.012,'tyre',4)
        e.rod((-.186,-.133,.868),(.031,-.075,1.144),.014,'light',4)
        for s in (-1,1):
            e.rod((s*.194,.68,.335),(s*.243,1.189,.357),.042,'forest',11)
            e.rod((s*.194,.69,.296),(s*.243,1.193,.586),.029,'forest',11)
            for y in (1.174,1.663):
                e.block('stand',(s*.272,y,.224),(.061,.064,.302),'dark gold',12)
                e.block('pad',(s*.272,y,.072),(.118,.139,.034),'harvest gold',12)
        e.block('hopper base',(0,1.428,.312),(.561,.588,.197),'harvest gold',12,.018)
        e.block('flange',(0,1.428,.448),(.635,.693,.083),'harvest gold',12,.018)
        e.pin('drum',(0,1.428,.474),.311,.566,'harvest gold',13,'X',64)
        for j in range(3):
            e.block('louvre',(.282,1.429,.278+j*.049),(.012,.321,.015),'tyre',12)
        e.loft('funnel',[[(x*w,y*d+1.244,z) for x,y in
                  [(-1,-1),(1,-1),(1,1),(-1,1)]] for w,d,z in [(.159,.068,.696),(.266,.151,.987)]],
                  'harvest gold',14)
        e.block('rim',(0,1.244,.992),(.54,.302,.012),'light',14)
        e.block('throat',(0,1.244,1.001),(.482,.245,.012),'tyre',14)
        e.pipe('discharge',[(0,1.558,.681),(0,1.618,.887),(0,1.702,.956),
               (0,1.812,.973),(0,1.929,.946)],.067,'harvest gold',15)
        e.pipe('drum highlight',[(.229,1.428-.314*cos(a),.474+.314*sin(a))
                 for a in [j*.081 for j in range(21)]],.012,'light',13)
        for height in (.318,.516):
            e.pin('linkage',(.333,1.121,height),.043,.044,'rim',11,'X',32)
        e.rod((.333,.764,.326),(.333,1.121,.517),.045,'forest',11)
        e.rod((.333,1.121,.517),(.333,1.171,.312),.041,'forest',11)
    info=e.done('Green tractor, flared feed hopper and bent discharge chute',[13])
    info['stipple'].update(dot_radius_fraction=.002,strength=.25)
    return info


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


def utility_body(e,military):
    # Separate catalogue scene. The playable pickup keeps its own paint and mesh.
    for key,tones in {
        'ink':'0c1724 122031 202936','graphite':'1c2532 394455 697078',
        'bright trim':'b89972 e2c29a fce6c6','beam':'ffeac1',
        'glazing':'152331 263345 3d4a59','reflection':'657285 758295 91a1b1',
        'indicator':'b54817 e78220 fca940','red light':'7f2117 b33121 f76d36',
        'bodywork':'29384b 516074 86929e' if military else '405978 5c7698 98b0ca',
        'belt':'333e4d 62748a 9aaabd' if military else '354e69 637d9d a7bfd4',
    }.items(): supply_paint(e,key,*tones.split())
    if not military:
        alloy_finish(e,'metallic','748ca8 536a85 7e99b6 b0c6d8 7e96b0 48617b'.split())
    top='belt' if military else 'metallic'
    n=20 if e.small else 64
    def front(name,points,y,t,i,rake=0):
        def point(x,z,dy):
            depth=y+dy+(z-.648)*rake
            if name in ('lamp bezel','front lamp','turn signal') and x<0 and not military:
                # The far headlight wraps onto the side of the nose.
                x*=.925
                depth+=.084*max(0,(-x-.315)/.12)
            return x,depth,z
        e.loft(name,[[point(x,z,dy) for x,z in points] for dy in (0,.014)],t,i)
    def side_panel(s,name,points,w,t,i,rake=0):
        e.loft(name,[[(s*(w+dw-(z-.636)*rake),y,z) for y,z in points]
                    for dw in (0,-.011)],t,i)
    e.block('chassis',(0,0,.273),(.813,2.289,.126),'ink',1,.026)
    fleet_shell(e,'body',[(.264,.442,-1.133,1.167,.061),(.349,.481,-1.183,1.186,.064),
                    (.559,.483,-1.183,1.184,.082),(.635,.455,-1.139,1.173,.066)],'bodywork',1)
    fleet_shell(e,'bonnet',[(.608,.459,-1.156,-.448,.081),(.655,.417,-1.11,-.44,.066),
                    (.698,.356,-.759,-.444,.038)],top,2)
    fleet_shell(e,'cab',[(.599,.458,-.605,.47,.051),(.663,.441,-.574,.458,.049),
                    (.904,.398,-.329,.414,.063),(.944,.384,-.274,.381,.067),
                    (.965,.32,-.237,.346,.071)],'bodywork',3)
    fleet_shell(e,'roof',[(.932,.387,-.295,.389,.059),(.96,.363,-.251,.362,.057),
                    (.975,.296,-.221,.335,.042)],top,3)
    # Raked glass and a broad reflection, kept clear of the two pillars.
    front('screen',[(-.404,.672),(.404,.672),(.351,.91),(-.351,.91)],-.607,'ink',4,1.00)
    front('tinted glass',[(-.381,.685),(.381,.685),(.333,.894),(-.333,.894)],-.616,'glazing',4,1.00)
    front('sky',[(-.324,.687),(-.169,.687),(-.058,.895),(-.201,.895)],-.622,'reflection',4,1.0)
    if not e.small:
        front('seat',[(.107,.684),(.264,.684),(.258,.752),(.231,.773),(.127,.773),(.107,.751)],-.627,'ink',4,1)
    # Sides of the bed rise above a recessed, ribbed liner.
    e.block('liner',(0,.802,.636),(.82,.63,.024),'graphite',5)
    for k in range(-4,5):
        e.block('bed rib',(.081*k,.804,.65),(.019,.61,.016),'ink',5)
    e.block('tailgate',(0,1.139,.63),(.909,.081,.163),'bodywork',5,.018)
    e.block('tail trim',(0,1.14,.716),(.886,.076,.019),'belt',5)
    e.block('tail latch',(0,1.182,.606),(.153,.012,.033),'ink',5)
    e.block('rear bumper',(0,1.171,.29),(.97,.103,.077),'graphite',5,.016)
    e.block('back glass',(0,.443,.793),(.658,.034,.191),'glazing',3,.015)
    for s in (-1,1):
        e.block('rail',(s*.437,.808,.626),(.078,.698,.171),'bodywork',5,.021)
        e.block('rail cap',(s*.434,.815,.706),(.083,.695,.027),top,5,.009)
        for h,col in [( .48,'indicator'),(.556,'red light')]:
            e.block('taillight',(s*.452,1.149,h),(.058,.075,.071),col,5,.01)
        for pts in [[(-.533,.666),(.035,.666),(.035,.91),(-.281,.91),(-.325,.886)],
                    [(.073,.666),(.411,.666),(.357,.891),(.313,.91),(.073,.91)]]:
            side_panel(s,'side window',pts,.462,'ink',4,.17)
            side_panel(s,'door glass',[(.9*y+.1*pts[1][0]-.011,.84*z+.127)
                      for y,z in pts],.464,'glazing',4,.17)
        e.block('sill',(s*.469,-.03,.288),(.089,.96,.051),'graphite',1,.015)
        for y in (-.044,.31):
            e.block('handle',(s*.49,y,.593),(.019,.112,.032),'ink',1,.008)
        for y in (-.482,.054,.465):
            e.block('door reveal',(s*.485,y,.458),(.008,.009,.332),'ink',1)
        e.rod((s*.455,-.448,.643),(s*.53,-.419,.732),.019,'ink',3)
        e.block('mirror',(s*.523,-.398,.726),(.124,.108,.084),'graphite',3,.024)
        e.block('mirror glint',(s*.523,-.451,.74),(.103,.009,.02),'belt',3,.004)
        for y in (-.761,.759):
            # Rounded shoulders, a recessed wheel centre and a flared arch.
            e.pin('tyre',(s*.433,y,.236),.236,.193,'ink',6,'X',n)
            e.pin('rim',(s*.533,y,.236),.151,.025,'graphite',7,'X',n)
            e.pin('recess',(s*.549,y,.236),.111,.009,'ink',7,'X',n)
            e.pin('axle',(s*.564,y,.236),.055,.026,'graphite',7,'X',n)
            if not e.small:
                for i in range(6):
                    a=tau*i/6
                    e.rod((s*.556,y+.037*cos(a),.236+.037*sin(a)),
                          (s*.556,y+.128*cos(a),.236+.128*sin(a)),.012,'graphite',7)
                for i in range(22):
                    a=tau*i/22
                    lug=e.block('tread',(0,0,0),(.138,.021,.011),'graphite',6)
                    lug.data.transform(Matrix.Translation((s*.456,y,.236)) @
                          Matrix.Rotation(a,4,'X') @ Matrix.Translation((0,0,.234)))
            path=[i*pi/(12 if e.small else 36) for i in range(13 if e.small else 37)]
            e.loft('wheel arch',[[(s*w,y+r*cos(a),.236+r*sin(a)) for w,r in
                  [(.459,.241),(.531,.241),(.518,.286),(.462,.301)]] for a in path],'graphite',6)
            e.loft('painted arch',[[(s*w,y+r*cos(a),.236+r*sin(a)) for w,r in
                  [(.47,.28),(.518,.28),(.513,.307),(.466,.332)]] for a in path],'bodywork',1)
        front('lamp bezel',[(s*x,z) for x,z in [(.286,.477),(.408,.49),(.471,.603),(.278,.593)]],-1.179,'ink',8)
        front('front lamp',[(s*x,z) for x,z in [(.311,.507),(.396,.516),(.442,.586),(.28,.567)]],-1.188,'beam',8)
        front('turn signal',[(s*x,z) for x,z in [(.404,.518),(.431,.544),(.45,.59),(.435,.584)]],-1.192,'indicator',8)
        e.pipe('bonnet crease',[(s*.307,-1.112,.652),(s*.258,-.771,.702),
                 (s*.265,-.573,.701)],.009,'belt',2)
    e.block('bumper',(0,-1.162,.361),(.981,.139,.143),'graphite',9,.023)
    front('intake',[(-.299,.306),(.299,.306),(.245,.393),(-.245,.393)],-1.234,'ink',9)
    for s in (-1,1):
        e.pin('fog bezel',(s*.39,-1.233,.352),.058,.018,'ink',9,'Y',n)
        e.pin('fog light',(s*.39,-1.244,.352),.032,.012,'beam',9,'Y',n)
    for scale,y,t in [(1,-1.205,'bright trim'),(.877,-1.215,'ink')]:
        front('grille',[(x*scale,.536+z*scale) for x,z in [(-.226,-.099),(.226,-.099),
              (.311,0),(.236,.104),(-.236,.104),(-.311,0)]],y,t,10)
    for z in (.509,.565):
        e.block('chrome slat',(0,-1.218,z),(.474,.014,.018),'bright trim',10)
    e.block('blank badge',(0,-1.236,.54),(.125,.023,.066),'graphite',10,.011)
    e.block('badge face',(0,-1.249,.54),(.093,.009,.038),'bright trim',10,.004)


def build_military_vehicles():
    e=MarketGoods('military_vehicles',6,42)
    supply_paint(e,'olive','302f1c','727043','a59b53')
    supply_paint(e,'canvas','53442e','a4864d','d9bd7d')
    utility_body(e,True)
    e.block('canvas load',(0,.81,.848),(.772,.614,.407),'canvas',11,.115)
    for s in (-1,1):
        for y in (.532,.834,1.135):
            e.block('stake',(s*.454,y,.809),(.04,.046,.442),'ink',11,.006)
        for z in (.773,.944):
            e.block('bed rail',(s*.45,.837,z),(.044,.741,.039),'ink',11,.007)
        e.block('side board',(s*.487,.83,.63),(.031,.682,.104),'canvas',11,.008)
        e.pipe('cargo strap',[(s*.192,y,z) for y,z in [(.49,.729),(.507,.966),
              (.589,1.054),(1.045,1.054),(1.124,.967),(1.139,.739)]],.023,'olive',11)
    e.pin('roof pivot',(0,.084,1.018),.19,.103,'ink',12,n=24)
    e.loft('roof shield',[[(x,y,z) for y,z in [(-.108,1.049),(-.012,1.184),(.181,1.184),
                 (.277,1.101),(.246,1.049)]] for x in (-.148,.148)],'graphite',12)
    e.rod((0,-.322,1.105),(0,.063,1.105),.029,'ink',12)
    if not e.small:
        # The second vehicle is a background silhouette on the inventory plate.
        prior=set(e.k.col.objects)
        for s in (-1,1):
            outline=[(-1.039,.258),(-.831,.019),(.866,.019),(1.006,.26),(.946,.394),(-1,.394)]
            e.loft('track',[[(s*w,y,z) for y,z in outline] for w in (.299,.554)],'ink',13)
            for j in range(7):
                e.pin('roadwheel',(.558*s,-.753+.249*j,.183),.105,.021,'graphite',13,'X',32)
            for i in range(4):
                e.block('tread',(s*.42,-1.017+.049*i,.248-.053*i),(.222,.034,.033),'graphite',13)
            for i in range(5):
                e.block('skirt',(s*.566,-.743+.356*i,.363),(.044,.343,.173),'olive',14)
        fleet_shell(e,'hull',[(.218,.552,-1.066,.945,.03),(.337,.571,-1.039,.979,.031),
                     (.507,.521,-.766,.98,.05)],'olive',14)
        for s in (-1,1):
            e.block('front skirt',(s*.419,-.971,.341),(.303,.208,.152),'olive',14,.028)
            e.block('headlamp recess',(s*.419,-1.081,.371),(.191,.023,.067),'ink',14)
            e.block('headlamp',(s*.419,-1.096,.371),(.142,.012,.03),'beam',14)
            e.rod((s*.241,-1.048,.344),(s*.241,-.775,.511),.012,'beam',14)
        e.pin('turret ring',(0,.015,.559),.42,.109,'ink',15,n=48)
        fleet_shell(e,'turret',[(.575,.411,-.567,.599,.08),(.638,.414,-.571,.602,.067),
                     (.886,.329,-.376,.559,.086)],'olive',15)
        e.pin('cupola',(.119,.027,.916),.151,.088,'olive',15,n=36)
        e.pin('aerial',(.287,.451,.993),.021,.326,'graphite',15,n=16)
        e.pin('barrel',(0,-1.015,.724),.071,1.373,'olive',15,'Y',36)
        e.pin('muzzle',(0,-1.709,.724),.044,.019,'ink',15,'Y',36)
        e.rod((.031,-1.681,.784),(.031,-.56,.784),.009,'beam',15)
        e.block('sight',(-.137,.302,.92),(.226,.172,.081),'graphite',15,.019)
        e.rod((.318,-.314,.891),(.42,-.492,.647),.021,'beam',15)
        e.layout(prior,(-1.649,-.327,.414),-.211)
    return e.done('Slate utility truck with canvas stowage and an olive tracked vehicle behind',[])


def build_pickup_truck():
    e=MarketGoods('pickup_truck',8,43)
    utility_body(e,False)
    # The muted blue-grey paint catches a lighter band across the doors.
    for y0,y1 in [(-.444,.04),(.072,.442),(.518,1.115)]:
        e.rod((.483,y0,.535),(.483,y1,.535),.005,'metallic',1)
    return e.done('Metallic blue double cab pickup with a raked screen, open bed and ribbed liner',[])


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
    e=MarketGoods('flying_vehicles',10,59)
    supply_paint(e,'ivory','aca090','e6d6b6','ffebc7')
    supply_paint(e,'ruby','702923','a93428','cc503b')
    supply_paint(e,'glass','112234','23374a','344d61')
    supply_paint(e,'rubber','101925','1d2e41','354458')
    # Tapered monocoque, a wrap-around cowling and the rising tail boom.
    def shell(name,stations,tone,tag):
        ob=e.loft(name,[[(w*cos(a*tau/32),y,z+h*sin(a*tau/32)) for a in range(32)]
                    for y,w,z,h in stations],tone,tag)
        for f in ob.data.polygons[2:]: f.use_smooth=True
        e.hosts.append(ob.name)
    shell('airframe',[(-.83,.164,.473,.147),(-.54,.192,.463,.178),(-.26,.193,.463,.189),
          (.055,.173,.469,.161),(.42,.119,.498,.116),(.943,.056,.556,.061),(1.156,.019,.572,.031)],'ivory',1)
    shell('engine cowl',[(-1.011,.077,.471,.082),(-.994,.12,.471,.122),(-.946,.15,.471,.143),
          (-.81,.169,.473,.151),(-.765,.178,.473,.16)],'ruby',2)
    # Glazing includes a slanted screen, quarter lights and cream door pillars.
    e.loft('cab glazing',[[(-w,f,z),(w,f,z),(w,b,z),(-w,b,z)] for z,w,f,b in
           [(.506,.174,-.664,.088),(.57,.186,-.643,.061),(.745,.145,-.481,-.095)]],'glass',3)
    e.rod((0,-.659,.56),(0,-.486,.739),.01,'ivory',3)
    for s in (-1,1):
        for front,top,r in [(-.648,-.491,.017),(-.375,-.369,.012),(-.128,-.154,.009),(.068,-.087,.021)]:
            e.rod((s*.183,front,.552),(s*.144,top,.737),r,'ivory',3)
        e.rod((s*.183,-.636,.554),(s*.182,.08,.554),.016,'ivory',3)
        for a,b in zip([(-.774,.179),(-.48,.194),(-.23,.194),(.061,.175),(.43,.122)],
                       [(-.48,.194),(-.23,.194),(.061,.175),(.43,.122),(.97,.054)]):
            stripe=[(s*x,y,.477+(y+.77)*.054+u*(.019-.006*(y+.77))) for (y,x),u in [(a,-1),(b,-1),(b,1),(a,1)]]
            fleet_panel(e,'paint stripe',stripe,(-s*.019,0,0),'ruby',1)
        e.rod((s*.104,-.406,.352),(s*.95,-.39,.749),.019,'ivory',5)
        e.rod((s*.097,-.128,.395),(s*.335,-.354,.097),.025,'ivory',5)
        e.pin('tyre',(s*.336,-.354,.09),.09,.064,'rubber',6,'X',32)
        e.pin('wheel rim',(s*.336,-.354,.09),.047,.069,'ivory',6,'X',24)
        e.pin('axle',(s*.336,-.354,.09),.014,.077,'slate',6,'X')
        e.rod((s*.04,-.994,.445),(s*.105,-.974,.443),.018,'rubber',2)
    e.rod((0,.957,.52),(0,1.09,.396),.013,'slate',5)
    e.pin('tailwheel',(0,1.093,.392),.041,.023,'rubber',6,'X')
    for main,span,cy,cz,chord in [(True,1.46,-.31,.751,.438),(False,.465,.966,.599,.261)]:
        # Cambered airfoil, washout and round tips.
        profile=[(-.5,0),(-.47,.046),(-.33,.081),(-.12,.087),(.2,.06),(.5,.006),
                 (.5,-.014),(-.37,-.042),(-.481,-.029)]
        wing=e.loft('aerofoil',[[(x*span,cy+chord*(v*m+.08*abs(x)),cz+chord*(h*m+.06*abs(x)))
               for v,h in profile] for x,m in [(-1,.19),(-.989,.61),(-.956,.82),(-.63,1),(0,1),(.63,1),(.956,.82),(.989,.61),(1,.19)]],'ivory',7 if main else 8)
        e.hosts.append(wing.name)
        for s in (-1,1):
            e.rod((s*.46*span,cy+.32*chord,cz+.071*chord),(s*.952*span,cy+.3*chord,cz+.096*chord),.003,'slate',7,8)
    fin=[(.736,.56),(.856,.686),(.997,.902),(1.039,.928),(1.118,.932),(1.157,.903),(1.16,.569)]
    e.loft('rudder',[[(x,y,z) for y,z in fin] for x in (-.018,.018)],'ivory',8)
    for s in (-1,1):
        fleet_panel(e,'rudder paint',[(.02*s,y,z) for y,z in [(1.07,.606),(1.133,.916),(1.158,.895),(1.16,.605)]],(-s*.01,0,0),'glass',8)
        blade=[(.014,.028),(.04,.11),(.077,.369),(.066,.412),(.048,.381),(-.008,.084)]
        e.loft('propeller blade',[[(-s*x,y,.47+s*z) for x,z in blade] for y in (-1.046,-1.025)],'rubber',9)
    shell('spinner',[(-1.15,.005,.47,.005),(-1.086,.052,.47,.052),(-1.032,.061,.47,.061),(-1.004,.055,.47,.055)],'ivory',10)
    if e.small:
        # On the apron the airframe sits nose-up on all three tyres.
        angle=-.239
        axle=Vector((0,-.354,.09))
        stance=Matrix.Translation(axle) @ Matrix.Rotation(angle,4,'X') @ Matrix.Translation(-axle)
        for ob in e.k.col.objects:
            ob.data.transform(stance)
    return e.done('Ivory high-wing taildragger with a red cowl, cabin glazing and wing struts',[1,2,7])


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
    e=MarketGoods('ship',6,90)
    supply_paint(e,'marine','101f30','1e384e','274960')
    supply_paint(e,'oxide','802f26','ac4434','c9513e')
    supply_paint(e,'oat','b09272','e7cba4','ffedc7')
    supply_paint(e,'ochre','c06b24','ed992b','ffbc41')
    supply_paint(e,'freight blue','213950','315879','4678a0')
    supply_paint(e,'rust red','933b2b','b94c32','d9613b')
    supply_paint(e,'plating','7b6c5d','b39e80','cbb79a')
    # Matching waterlines, narrow stem and rounded transom.
    def outline(z,w,bow,stern):
        half=[(.01,bow),(.25,bow+.054),(.56,bow+.178),(.82,bow+.335),
              (.96,bow+.492),(1,-.91),(1,.916),(.99,stern-.213),
              (.93,stern-.094),(.81,stern-.03),(.62,stern)]
        return [(s*x*w,y,z) for s in (1,-1) for x,y in (half if s==1 else reversed(half))]
    wl=(.118,.342,-1.594,1.423)
    sheer=(.387,.375,-1.761,1.606)
    for name,tone,levels,tag in [
        ('underbody','oxide',[(0,.247,-1.586,1.253),(.027,.286,-1.65,1.336),(.062,.319,-1.651,1.385),wl],1),
        ('hull','marine',[wl,(.21,.365,-1.643,1.525),sheer],2),
        ('bulwark','ochre',[sheer,(.41,.377,-1.766,1.609)],2),
        ('deck','plating',[(.41,.368,-1.744,1.594),(.415,.368,-1.744,1.594)],2)]:
        ob=e.loft(name,[outline(*level) for level in levels],tone,tag)
        e.hosts.append(ob.name)
    # Three distinct bays on hatch covers with two tiers of containers.
    colors=['ochre','rust red','freight blue']
    for bay in range(3):
        mid=-.867+.709*bay
        e.block('hatch cover',(0,mid,.426),(.614,.668,.03),'marine',3,.005)
        for col in range(3):
            x=(col-1)*.194
            for row in range(2):
                y=mid+(row-.5)*.322
                for tier in range(2):
                    z=.519+tier*.158
                    tone=colors[(bay+row+col-tier+2)%3]
                    e.block('freight box',(x,y,z),(.19,.317,.155),tone,4+bay*2+tier,.006)
                    if col!=1:
                        for rib in range(9 if e.small else 5):
                            offset=(rib/(8 if e.small else 4)-.5)*.29
                            e.block('side rib',((col-1)*.29,y+offset,z),(.007,.009,.142),tone,4+bay*2+tier)
                    if tier==1 and e.small:
                        for rib in range(4):
                            e.block('roof rib',(x,y-.108+rib*.072,z+.078),(.169,.01,.005),tone,5+bay*2)
    e.block('deckhouse',(0,1.199,.628),(.591,.477,.442),'oat',10,.017)
    e.block('wheelhouse base',(0,1.122,.811),(.729,.461,.079),'oat',10,.014)
    e.block('bridge glazing',(0,1.111,.871),(.747,.467,.066),'marine',11,.009)
    e.block('visor',(0,1.107,.924),(.77,.489,.05),'oat',10,.009)
    e.block('radar deck',(0,1.079,.964),(.456,.276,.05),'oat',10,.004)
    for s in (-1,1):
        for j in range(6):
            e.block('bridge post',(.37*s,.89+j*.088,.872),(.017,.011,.068),'oat',11)
        for j in range(4):
            e.block('bridge post',(s*(.06+j*.096),.88,.87),(.013,.018,.067),'oat',11)
        for k in range(2):
            for j in range(4):
                e.block('portlight',(s*.296,1.049+.095*j,.58+k*.114),(.012,.054,.038),'marine',10,.003)
            e.block('walkway',(s*.303,1.202,.519+k*.115),(.054,.49,.013),'oat',10)
        # Anchor, shank and flukes following the flare of the bow.
        e.pin('hawse',(.266*s,-1.383,.313),.047,.091,'char',2,'X')
        e.rod((s*.316,-1.383,.319),(s*.316,-1.383,.214),.013,'plating',2)
        e.pipe('anchor arms',[(s*.316,y,z) for y,z in [(-1.451,.258),(-1.424,.227),(-1.383,.214),(-1.335,.231),(-1.321,.258)]],.012,'plating',2)
        for y in (-1.199,1.48):
            e.pin('bollard',(s*.245,y,.443),.021,.063,'marine',2)
            e.pin('cap',(s*.245,y,.476),.027,.01,'marine',2)
    e.block('funnel casing',(0,1.437,.596),(.28,.215,.374),'oat',10,.01)
    for z,w,tone,h in [(.824,.134,'marine',.258),(.973,.113,'ochre',.055),(1.022,.104,'marine',.06)]:
        e.block('funnel',(0,1.43,z),(2*w,1.49*w,h),tone,12,.011)
    for y,bottom,top in [(-1.411,.411,.754),(1.047,.97,1.164)]:
        e.pin('signal mast',(0,y,(bottom+top)/2),.014,top-bottom,'oat',13)
        e.rod((0,y-.063,top-.056),(0,y+.063,top-.056),.012,'oat',13)
        e.rod((-.106,y,top-.06),(.106,y,top-.06),.009,'oat',13)
        e.pin('beacon',(0,y,top),.019,.032,'ochre',13)
    return e.done('Broadside cargo ship with a flared bow, three container bays and aft bridge',[1,2,10])


def fleet_panel(e,name,points,depth,tone,label):
    """Give a shaped inset its own backing so it survives the world mesh export."""
    return e.loft(name,[points,[Vector(p)+Vector(depth) for p in points]],tone,label)


def cargo_car():
    e=MarketGoods('car',6.2,47)
    supply_paint(e,'lacquer','73302b','a4433d','c05547')
    if e.small:
        # Sunlit bodywork in the world receives a second highlight from the sky.
        supply_paint(e,'lacquer','993d35')
    supply_paint(e,'sill','642b29','933a36','ae4638')
    supply_paint(e,'screen','293847','4e606d','657a88')
    supply_paint(e,'shine','99abad','c6c4b6','e8decd')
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
    # The windscreens roll around to meet the rails at the sides.
    def glass(x,z,back=False):
        y=.745-1.19*(z-.50) if back else -.493+1.19*(z-.50)
        return (x,y,z)
    canopy=[]
    for z,narrow,inset in [(.47,0,0),(.538,0,0),(.628,0,0),(.697,.002,0),
                            (.73,.006,0),(.762,.014,.009),(.783,.026,.036),
                            (.8,.046,.079),(.81,.076,.14),(.815,.136,.21)]:
        w=.403-.227*(z-.5)-narrow
        f=glass(0,z)[1]+inset
        r=glass(0,z,True)[1]-inset
        radius=min(.068,(r-f)*.36)
        ring=[]
        for side,end,angle in [(1,f,-pi/2),(1,r,0),(-1,r,pi/2),(-1,f,pi)]:
            for j in range(6):
                a=angle+j*pi/10
                ring.append((side*(w-radius)+radius*cos(a),end+radius*((1 if end==f else -1)+sin(a)),z))
        canopy.append(ring)
    roof=e.loft('arched roof',canopy,'lacquer',1)
    e.hosts.extend([shell.name,roof.name])
    for face in roof.data.polygons: face.use_smooth=True
    for back in (False,True):
        sign=1 if back else -1
        for h,H,w,W,offset,tone in [(.526,.756,.34,.269,.006,'char'),(.541,.74,.326,.257,.012,'screen')]:
            fleet_panel(e,'windscreen',[glass(x,z,back) for x,z in [(-w,h),(w,h),(W,H),(-W,H)]],(0,sign*offset,0),tone,2)
        for a,b in [(-.233,-.102),]:
            fleet_panel(e,'sky in glass',[glass(x,z,back) for x,z in [(a,.548),(b,.548),(b+.144,.737),(a+.144,.737)]],
                        (0,sign*.017,0),'shine',2)
    for s in (-1,1):
        def pane(outline,depth,tone):
            fleet_panel(e,'side glass',[(s*(.403-.25*(z-.5)),y,z) for y,z in outline],(s*depth,0,0),tone,2)
        pane([(-.389,.528),(-.188,.699),(-.116,.741),(-.045,.758),(.245,.758),
              (.302,.749),(.368,.72),(.647,.533)],.014,'char')
        pane([(-.336,.547),(-.169,.693),(-.104,.726),(-.052,.739),(.082,.739),(.101,.547)],.019,'screen')
        pane([(.137,.547),(.118,.739),(.244,.739),(.319,.721),(.435,.547)],.019,'screen')
        pane([(.457,.547),(.351,.704),(.596,.547)],.019,'screen')
        for y in (-.244,.185):
            pane([(y,.549),(y+.071,.549),(y+.196,.719),(y+.138,.728)],.024,'shine')
        e.rod((s*.399,-.277,.559),(s*.432,-.254,.58),.016,'char',2)
        e.oval((s*.436,-.252,.586),(.081,.055,.048),'lacquer',3,name='wing mirror')
        e.oval((s*.436,-.216,.586),(.05,.022,.028),'screen',2)
        e.block('rocker',(s*.425,0,.157),(.038,.875,.045),'sill',1,.012)
        fleet_panel(e,'sill glint',[(s*.442,y,z) for y,z in [(-.407,.216),(-.168,.254),(.402,.287),(.049,.249)]],(s*.003,0,0),'polish',1)
        for y in (-.35,.103,.557):
            end=min(.394,y)
            e.pipe('door shut',[(s*.429,y,.5),(s*.442,y,.447),(s*.442,end,.235),(s*.44,end,.181)],.0045,'sill',1)
        for y in (.023,.446):
            e.block('handle recess',(s*.44,y,.461),(.017,.109,.035),'char',1,.007)
            e.block('chrome handle',(s*.449,y,.466),(.016,.091,.022),'polish',1,.005)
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
        lamp=[(.184,-1.063,.31),(.342,-1.061,.317),(.38,-1.031,.36),
              (.409,-.952,.416),(.346,-1.034,.41),(.258,-1.065,.394)]
        fleet_panel(e,'swept headlight',[(s*x,y,z) for x,y,z in lamp],(0,.039,0),'polish',4)
        fleet_panel(e,'headlight facet',[(s*x,-1.068,z) for x,z in [(.246,.318),(.291,.321),(.344,.395),(.307,.395)]],(0,.023,0),'shine',4)
        e.pipe('wing reflection',[(s*.412,-.949,.416),(s*.427,-.87,.436),(s*.429,-.73,.459),
                                   (s*.43,-.612,.455),(s*.44,-.52,.437)],.008,'pearl',1)
        e.block('fog light',(s*.311,-1.033,.238),(.11,.048,.052),'char',5,.013)
        e.block('lamp surround',(s*.286,1.018,.388),(.19,.043,.089),'char',4,.017)
        e.block('tail lamp',(s*.295,1.023,.388),(.161,.046,.07),'scarlet',4,.018)
        e.block('reverse lamp',(s*.263,1.048,.391),(.068,.008,.018),'paper',4)
        e.loft('bonnet reflection',[[(s*x,y,z),(s*(x+w),y,z),(s*(x+w),y,z-.01),(s*x,y,z-.01)]
                for x,y,z,w in [(.162,-1.015,.411,.004),(.169,-.954,.443,.054),(.175,-.892,.465,.082),
                                (.207,-.759,.487,.076),(.239,-.64,.5,.049),(.268,-.485,.516,.003)]],'polish',1)
        e.pipe('eyebrow',[(s*.439,-.65+.216*cos(a),.19+.243*sin(a)) for a in
                [pi*(.19+j*.031) for j in range(21)]],.007,'polish',1)

    e.block('lower bumper',(0,-.969,.23),(.798,.149,.182),'lacquer',1,.053)
    e.pipe('front lip',[(-.375,-1.018,.157),(-.312,-1.047,.149),(0,-1.051,.146),(.312,-1.047,.149),(.375,-1.018,.157)],.01,'sill',1)
    e.loft('roof glint',[[(x,y,z),(x,y+w,z+h),(x,y+w,z+h-.014),(x,y,z-.014)]
             for x,y,z,w,h in [(-.28,-.148,.768,.004,.002),(-.21,-.141,.779,.073,.023),(.13,-.136,.781,.059,.021),(.265,-.11,.786,.003,.001)]],'polish',1)
    for z,h,w,W in [(.309,.086,.193,.264),(.177,.084,.259,.193)]:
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
    # Keep the parked vehicle at road scale and strengthen the icon silhouette.
    if not e.small:
        for ob in e.k.col.objects:
            ob.data.transform(Matrix.Diagonal((1,.94,1.065,1)))
    info=e.done('Red saloon with swept headlamps, five spoke wheels and arched glass',[1])
    info['revision']='car_v4'
    info['stipple']['strength']=.055
    return info


def build_wheelbarrow():
    e=MarketGoods('wheelbarrow',20,37)
    supply_paint(e,'zinc','536781','a4a8ae','ead5b5')
    supply_paint(e,'lip','55667a','b6b8b9','ffebc9')
    supply_paint(e,'enamel','7c1b17','d32c1b','ff5930')
    supply_paint(e,'tyre','0d1524','1c2535','373744')
    supply_paint(e,'tread','101d2f','343a47','625d5c')
    # Continuous pressed shell. The inside floor is the 620 mm freight datum.
    def outline(z,w,front,back,r):
        ring=[]
        n=4 if e.small else 9
        for sign,y,a in ((1,front,-pi/2),(1,back,0),(-1,back,pi/2),(-1,front,pi)):
            for i in range(n+1):
                t=a+i*pi/(2*n)
                ring.append((sign*(w-r)+r*cos(t),y+r*((1 if y==front else -1)+sin(t)),z))
        return ring
    tray=e.loft('galvanised basin',[outline(*row) for row in [
        (.595,.305,-.408,.367,.056),(.607,.339,-.43,.386,.066),
        (.632,.35,-.448,.401,.073),(.891,.423,-.636,.492,.119),
        (.9,.418,-.634,.489,.116),(.891,.408,-.62,.478,.109),
        (.648,.335,-.43,.383,.062),(.626,.322,-.408,.368,.051),
        (.62,.303,-.392,.355,.042)]],'zinc',1)
    e.hosts.append(tray.name)
    rim=outline(.897,.421,-.634,.49,.118)
    e.pipe('rolled lip',rim+[rim[0]],.017,'lip',1)
    handle_parts=[]
    for s in (-1,1):
        e.pipe('pressed rib',[(s*x,y,h) for x,y,h in [
            (.388,-.344,.749),(.395,-.322,.762),(.395,.287,.762),(.388,.309,.749)]],.019,'lip',1)
        handle_parts.append(e.pipe('chassis',[(s*x,y,z) for x,y,z in [
            (.115,-.51,.26),(.158,-.395,.443),(.191,-.32,.538),(.215,-.262,.57),
            (.281,.295,.57),(.29,.378,.58),(.312,.476,.611),(.36,.716,.816),(.36,.875,.85)]],.032,'enamel',2))
        e.pipe('fork brace',[(s*.114,-.51,.26),(s*.192,-.195,.392),(s*.278,.25,.568)],.025,'enamel',2)
        e.pin('axle nut',(s*.152,-.51,.26),.028,.019,'lip',2,'X',6)
        grips=set(e.k.col.objects)
        e.rod((s*.36,.68,.801),(s*.36,.90,.856),.042,'tyre',3)
        for i in range(9):
            y=.69+i*.025
            e.rod((s*.36,y,.801+.248*(y-.68)),(s*.36,y+.008,.803+.248*(y-.68)),.045,'tread',3,16)
        handle_parts.extend(set(e.k.col.objects)-grips)
        e.pin('hinge bolt',(s*.315,.254,.568),.022,.025,'lip',2,'X',6)
    e.rod((-.192,-.33,.527),(.192,-.33,.527),.03,'enamel',2)
    e.rod((-.296,.266,.568),(.296,.266,.568),.029,'enamel',2)
    e.pin('axle',(0,-.51,.26),.033,.292,'enamel',2,'X')
    e.group(e.k.col.objects,'Frame')
    # The legs pivot separately as the handles are raised.
    for s in (-1,1):
        before=set(e.k.col.objects)
        e.pipe('bent support',[(s*x,y,z) for x,y,z in [
            (.278,.239,.57),(.277,.165,.43),(.286,.132,.114),(.286,.157,.085),(.29,.182,.043),(.29,.21,.031),
            (.29,.365,.031),(.29,.408,.046),(.29,.427,.084),(.284,.262,.57)]],.031,'enamel',4)
        e.group(set(e.k.col.objects)-before,'LegL' if s<0 else 'LegR')
    before=set(e.k.col.objects)
    # Rounded tyre profile with staggered shoulder and centre tread blocks.
    tyre=e.loft('pneumatic tyre',[[(x,-.51+r*cos(tau*i/48),.26+r*sin(tau*i/48)) for i in range(48)]
             for x,r in [(-.074,.16),(-.073,.194),(-.059,.226),(-.04,.247),(.04,.247),(.059,.226),(.073,.194),(.074,.16)]],'tyre',5)
    e.hosts.append(tyre.name)
    for i in range(24):
        for s in (-1,1):
            t=(i+.28*s)*tau/24
            e.loft('chevron',[[(s*x,-.51+(r+dr)*cos(t+u),.26+(r+dr)*sin(t+u)) for x,r,u in
                    [(.002,.246,-.088),(.002,.246,.083),(.051,.24,.125),(.068,.214,.125),
                     (.068,.214,-.058),(.051,.24,-.058)]] for dr in (-.01,.014)],'tread',5)
    for s in (-1,1):
        e.pin('rim',(s*.074,-.51,.26),.158,.014,'enamel',6,'X',40)
        e.ring('rim flange',(s*.079,-.51,.26),(1,0,0),.128,.153,.018,'enamel',6)
        e.pin('bearing',(s*.091,-.51,.26),.069,.043,'enamel',6,'X',24)
        e.pin('hub',(s*.114,-.51,.26),.042,.045,'tyre',6,'X',24)
    wheel=set(e.k.col.objects)-before
    e.group(wheel,'Wheel')
    if not e.small:
        # Raise the grips above the rim in the inventory pose.
        for ob in e.k.col.objects:
            for v in ob.data.vertices:
                x,y,z=v.co
                if ob in wheel:
                    v.co.y+=.085*(y+.51)
                    v.co.z+=.085*(z-.26)
                if ob in handle_parts and y>.476:
                    v.co.z+=.425*(y-.476)
                v.co.z*=1.08
                v.co.y*=1.025
    info=e.done('Galvanised industrial wheelbarrow with red tubular frame and treaded tyre',[1])
    info['stipple']['strength']=.22
    return info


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
