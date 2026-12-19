"""Bales, technical textiles, and garments."""
from math import pi, sin, cos, tau


def build_fibre_crops():
    e=MarketGoods('fibre_crops',12)
    if e.small: return bale(e,'paper')
    supply_paint(e,'cotton','968477','efdcc2','fff8e8')
    supply_paint(e,'hull','471d19','88422a','b76832')
    stick(e,'stem',[(.224,.014,.006),(.059,.027,.149),(-.012,.013,.319),(.003,.032,.555)],
          [.046,.052,.057,.09],'hull',1)
    # One open boll. Each lock has a fluted surface, wisps and a tapered dried bract.
    for j,(x,y,z,r) in enumerate([(.004,.014,1.099,.351),(-.315,.002,.839,.342),
                                   (.331,.042,.845,.341),(.035,-.305,.755,.368)]):
        rings=[]
        for i in range(33):
            a=(i/32-.5)*3.113
            row=[]
            for k in range(64):
                b=tau*k/64
                w=r*(1+.045*sin(6*b+3*a+j)+.037*sin(9*a+sin(b*5+j))+.016*cos(17*b-a*4))
                row.append((x+w*cos(a)*cos(b),y+w*cos(a)*sin(b),z+w*sin(a)*1.049))
            rings.append(row)
        ob=e.loft('cotton lock',rings,'cotton',2+j)
        for f in ob.data.polygons: f.use_smooth=True
        for k in range(7):
            a=j*1.71+k*.91
            b=a+.028*k
            stick(e,'filament',[(x+(r+.028*sin(pi*t))*cos(a+.31*t),y-.012-.048*t,
                                z+(r+.03*sin(pi*t))*sin(b+.31*t)) for t in [i/9 for i in range(10)]],
                  [.009-.008*i/9 for i in range(10)],'paper',2+j,sides=6)
    for j,(x,y,z,w) in enumerate([(-.77,-.119,.754,.139),(.747,-.081,.737,.163),
                                  (-.309,-.505,.798,.098),(.362,-.482,.712,.11),(.097,-.549,.584,.094)]):
        base=Vector((0,-.106,.279))
        d=Vector((x,y,z))-base
        u=Vector((-d.z,0,d.x)).normalized()
        def sep(t,v):
            return base+t*d+u*((.013+sin(pi*t)**.94)*w*v+(.115 if x<0 else -.115)*sin(pi*t))+Vector((0,-.125*sin(pi*t)+.048*abs(v),0))
        e.loft('dry bract',[[sep(k/24,v)+Vector((0,h,0)) for v,h in [(-1,0),(0,0),(1,0),(1,.03),(0,.03),(-1,.03)]] for k in range(25)],'hull',7+j)
        e.pipe('rib',[sep(k/24,0) for k in range(22)],.013,'husk',7+j)
    return e.done('One open cotton boll with four locks and split dried hull',[2,3,4,5])


def build_silk():
    supply={'velvet':('431352','8238a5','bc76df'),'selvedge':('84229d','c883ea','f5cff9'),'plum':('260d43','50116b','6c2589')}
    if globals().get('RB_CARGO'): return textile_bolt('silk',*supply,paints=supply)
    e=MarketGoods('silk',22,38)
    for key,values in supply.items(): supply_paint(e,key,*values)
    e.pin('roll',(0,0,.34),.326,.832,'velvet',1,'X',64)
    line=[]
    for j in range(132):
        a=tau*j/52
        r=.037+.00218*j
        line.append((.418,r*cos(a),.34+r*sin(a)))
    e.pipe('coil',line,.024,'plum',2)
    e.soft_loft('drape',[[(-.416,-t,z),(.416,-t,z),(.416,-t,z+.039),(-.416,-t,z+.039)] for t,z in [(0,.012),(.36,.065),(.58,.085),(.784,.064),(.94,0)]],'velvet',3)
    for a,w in [(1.96,.104),(2.12,.029),(2.31,.011)]:
        e.loft('warp sheen', [[(x,(.328+d)*cos(t),.34+(.328+d)*sin(t)) for d,t in
            [(0,phi),(.003,phi),(.003,phi+width),(0,phi+width)]]
            for j in range(33) for x in [(j-16)*.024] for phi in [a+.079*cos(x*6)]
            for width in [w*(1-.77*abs(x/.385)**2)]], 'selvedge',1)
    e.pipe('coil edge',[(x+.009,y+.012*cos(k*tau/52),z+.012*sin(k*tau/52)) for k,(x,y,z) in enumerate(line)],.009,'selvedge',2)
    return e.done('Purple silk, unfurling from a wound bolt')


def build_aramid():
    if globals().get('RB_CARGO'): return textile_bolt('aramid','enamel_gold','canvas_gold','residue_brown')
    e=MarketGoods('aramid',59,16)
    supply_paint(e,'warp','8d4712','f1a314','ffd851')
    supply_paint(e,'weft','5e270c','bc6511','eda123')
    # Four tapes in each direction. Their crests alternate at every crossing.
    pitch=.27
    samples=[k/24-.5 for k in range(4*24+1)]
    for axis in (0,1):
        for i in range(4):
            label=1+axis*4+i
            def point(t,v,d=0):
                a=(i-1.5)*pitch+.129*v
                b=(t-1.5)*pitch
                x,y=(a,b) if axis else (b,a)
                wave=.071*cos(pi*(i+t+axis))
                z=.124+wave+.424*x*x+.184*y+.039*sin(y*5+x)+.023*(1-v*v)
                return (x,y,z+d)
            rows=[[point(t,k/6,d) for d,steps in [(0,range(-6,7)),(-.037,range(6,-7,-1))] for k in steps]
                  for t in samples]
            ob=e.loft('warp' if axis else 'weft',rows,'warp' if axis else 'weft',label)
            ob.data.materials.append(e.mat('husk'))
            ob.data.materials.append(e.mat('golden'))
            for face in ob.data.polygons:
                if face.index<2: continue
                face.use_smooth=True
                row=(face.index-2)//26
                depth=cos(pi*(i+(row+.5)/24-.5+axis))
                if depth<-.21: face.material_index=1
                elif depth<.53: face.material_index=2
            for v in (-.76,-.55,.67):
                e.pipe('silk filament',[point(t,v,.003) for t in samples],.004,'vein',label)
    return e.done('Aramid swatch with four warp and four weft tapes',[1,3,5,7])


def work_boot(e,x,y,t,i):
    prior=set(e.k.col.objects)
    e.block('sole',(0,0,.047),(.237,.498,.085),'char',i,.042)
    e.oval((0,-.046,.121),(.118,.223,.094),t,i)
    e.pin('shaft',(0,.115,.259),.108,.331,t,i,n=32)
    e.ring('cuff',(0,.115,.423),(0,0,1),.092,.119,.039,'slate',i+1)
    e.pin('lining',(0,.115,.427),.09,.007,'char',i+1)
    for j in range(4): e.rod((-.06,.003,.183+.047*j),(.06,.003,.183+.047*j),.01,'husk',i)
    e.layout(prior,(x,y,0),-.78)


def build_rubber():
    e=MarketGoods('rubber',16,26)
    if e.small:
        for i in range(3):
            e.block('sheet',(0,0,.072+.139*i),(.797,.534,.139),'char',1+i,.063)
        for x in [-.245,.245]: e.block('band',(x,0,.224),(.037,.546,.408),'khaki',5,.012)
        return e.done('Bound sheets of rubber')
    supply_paint(e,'rubber sheet','0b1019','1c2433','313d50')
    supply_paint(e,'rubber edge','19232e','3b485b','566477')
    supply_paint(e,'inside fold','040711','0a101b','101923')
    supply_paint(e,'rubber shine','465468','74869b','acb9c8')
    supply_paint(e,'gum','68240c','af470b','ef8b23')

    # Round returns with unequal radii, a low middle and a curled free corner.
    # Sweep one continuous cross-section from the bottom to the exposed flap.
    knots=[(.578,.052),(.13,.048),(-.484,.048),(-.673,.075),(-.739,.166),(-.69,.262),
           (-.531,.314),(-.221,.291),(.239,.226),(.439,.252),(.516,.343),(.484,.449),
           (.39,.494),(.169,.493),(-.177,.464),(-.346,.501),(-.398,.612),(-.347,.711),
           (-.222,.771),(-.032,.773),(.213,.687),(.451,.589),(.659,.514)]
    def curve(t):
        i=min(int(t),len(knots)-2)
        u=t-i
        a,b,c,d=[Vector(knots[max(0,min(k,len(knots)-1))]) for k in range(i-1,i+3)]
        return .5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)

    def surface(t,v,h):
        x,z=curve(t)
        dx,dz=(curve(t+.001)-curve(t-.001)).normalized()
        lift=max(0,(t-16)/6)
        return (x-dz*h+.019*v*v, .485*v, z+dx*h+.013*sin(4*v+t*.49)+lift*(.087*v*v+.052*v+.029*sin(5*x+v)))
    rows=[]
    for j in range(177):
        rows.append([surface(j/8,v,h) for v,h in
                    [(-1,-.031),(-.99,-.041),(-.97,-.045)]
                    +[(k/20,-.045) for k in range(-19,20)]
                    +[(.97,-.045),(.99,-.041),(1,-.031),(1,.031),(.99,.041),(.97,.045)]
                    +[(k/20,.045) for k in range(19,-20,-1)]
                    +[(-.97,.045),(-.99,.041),(-1,.031)]])
    sheet=e.loft('S fold',rows,'rubber sheet',1)
    sheet.data.materials.append(e.mat('rubber edge'))
    sheet.data.materials.append(e.mat('inside fold'))
    for face in sheet.data.polygons:
        if face.index<2: continue
        face.use_smooth=True
        step,edge=divmod(face.index-2,len(rows[0]))
        if edge in (44,89): face.material_index=1
        elif (edge<44 and (step<61 or step>107)) or (edge>44 and 61<=step<=107):
            face.material_index=2
    # Specular streaks follow the outside of each curved fold.
    for k,t in enumerate([5.58,11.57,18.23]):
        for offset,width,length,tone in [(0,.265,1.15,'rubber shine'),(.34,.102,.834,'paper')]:
            line=[]
            for j in range(29):
                u=j/28
                v=-.944+length*u
                centre=t+offset+.297*u+.096*sin(pi*u)
                spread=.006+width*sin(pi*u)**.79
                h=.054 if k!=1 else -.054
                line.append([surface(centre+s*spread,v,h+q) for s,q in [(-1,0),(1,0),(1,.004),(-1,.004)]])
            e.loft('reflected streak',line,tone,1)

    # Moulded Wellington boots. A hollow shaft narrows at the ankle and flows into
    # the instep. The sole follows the same rounded toe as the upper.
    supply_paint(e,'boot black','080d15','131b29','263141')
    supply_paint(e,'boot lining','060a0e','090e16','0c131a')
    supply_paint(e,'boot trim','987a52','dac29e','ffebc8')
    for i in range(2):
        prior=set(e.k.col.objects)
        label=3+i*2
        def section(y,w,r,z):
            return [(w*cos(a),y+r*sin(a),z) for a in [j*tau/48 for j in range(48)]]
        sole=[(-.151,.165,.356,.018),(-.151,.171,.366,.033),(-.151,.171,.366,.1),
              (-.151,.166,.355,.122)]
        e.loft('outsole',[section(*ring) for ring in sole],'boot black',label)
        e.pipe('sole welt',section(-.151,.172,.367,.114),.009,'rubber edge',label)
        for j in range(7):
            y=-.449+j*.098
            width=.325*(1-((y+.151)/.355)**2)**.5
            e.block('lug',(0,y,.019),(width,.073,.048),'boot black',label,.012)
        profile=[(-.151,.161,.351,.098),(-.152,.164,.351,.137),(-.151,.163,.352,.206),
                 (-.142,.162,.349,.259),(-.131,.161,.309,.295),(-.077,.148,.245,.312),(-.01,.137,.176,.352),
                 (.021,.118,.142,.431),(.035,.13,.15,.565),(.048,.168,.174,.79),
                 (.055,.186,.182,.992),(.055,.188,.184,1.013),(.055,.151,.151,1.013),
                 (.047,.143,.143,.905),(.045,.136,.14,.793)]
        e.soft_loft('moulded boot',[section(*ring) for ring in profile],'boot black',label,2)
        e.ring('rolled collar',(0,.055,.997),(0,0,1),.146,.194,.048,'rubber edge',label+1)
        e.pin('dark inner shaft',(0,.055,1.009),.151,.008,'boot lining',label+1,n=48)
        e.ring('pale lining',(0,.055,1.021),(0,0,1),.149,.175,.008,'boot trim',label+1)
        # One tapered reflection on the shin and a shorter one over the toe.
        e.loft('shin reflection',[[(-.068+d,y+q,z) for d,q in [(-w,0),(w,0),(w,.006),(-w,.006)]]
                                  for z,y,w in [(.49,-.106,.003),(.617,-.113,.014),(.902,-.122,.029),(.932,-.121,.02)]],
               'rubber shine',label)
        e.pipe('toe reflection',[(.048,-.481,.249),(.068,-.414,.291),(.076,-.323,.304)],.009,'rubber shine',label)
        e.loft('shin highlight', [[(x,y+q,z) for x,q in [(a,0),(b,0),(b,.005),(a,.005)]]
               for a,b,y,z in [(.031,.037,-.106,.559),(.023,.064,-.121,.766),(.011,.084,-.127,.938)]],
               'rubber shine',label)
        for ob in set(e.k.col.objects)-prior:
            ob.data.transform(Matrix.Diagonal((1.23,.978,.839,1)))
        e.layout(prior,(-1.071+.314*i,.327+.136*i,.253),-.543)
    e.block('raw gum',(.334,.706,.426),(.481,.405,.819),'gum',9,.075)
    for j in range(6):
        e.pipe('pressed ridges',[(.152+.045*k,.573+.048*j+.016*sin(k+j),.822+.012*sin(1.535*k+j)) for k in range(9)],.014,'amber',9)
    # Keep the boots above the fold and tuck the bale into the back of the stack.
    for ob in e.k.col.objects:
        for v in ob.data.vertices:
            v.co.x*=.89
            if ob.get('part_label')==9:
                v.co.z+=.156
                v.co.x-=.067
            elif ob.get('part_label')==1:
                v.co.z*=1.127
    return e.done('Folded black rubber with hollow returns, work boots and a raw gum bale',[1,9])


def jacket(good,t):
    e=MarketGoods(good,10)
    winter=good=='cold_weather_clothing'
    high=good=='industrial_protective_equipment'
    hem='navy' if high else t
    e.soft_loft('body',[[(w*cos(i*tau/56),d*sin(i*tau/56)*(1+.047*sin(i*tau/7+z*5)),z) for i in range(56)]
        for z,w,d in [(.16,.417,.242),(.44,.39,.216),(.792,.42,.222),(1.052,.378,.2),(1.171,.193,.157)]],t,1)
    if high:
        for z,h,tone in [(.326,.309,'navy'),(.592,.072,'ice'),(.719,.074,'ice')]:
            e.block('panel',(0,-.144,z),(.712,.18,h),tone,2,.033)
    for s in (-1,1):
        a=Vector((s*.321,0,.977))
        b=Vector((s*.562,-.087,.247))
        stick(e,'sleeve',[a.lerp(b,k/24)+Vector((s*.033*sin(k*pi/24),-.013*sin(k*pi/24),0)) for k in range(25)],
              [.139-.026*k/24+.014*sin(k*1.55)*sin(pi*k/24) for k in range(25)],t,3,sides=36)
        e.pipe('seam',[(s*.267,-.167,.206),(s*.193,-.201,.512),(s*.261,-.19,.908)],.009,'umber' if not high else 'khaki',1)
        if not high:
            e.block('breast pocket',(.211*s,-.19,.716),(.203,.044,.153),t,7,.019)
            e.block('pocket flap',(.211*s,-.208,.779),(.218,.041,.059),'husk' if not winter else 'khaki',8,.011)
            e.pin('snap',(.211*s,-.232,.771),.017,.013,'pearl',8,'Y')
        if winter:
            for k in range(4):
                z=.251+.11*k
                e.pipe('quilt',[(s*.035,-.229,z),(s*.19,-.207,z-.026),(s*.368,-.101,z-.051)],.013,'khaki',1)
        e.oval(a,(.13,)*3,t,3)
        for f in ([.48,.67,1] if high else [1]):
            e.rod(a.lerp(b,f-.083),a.lerp(b,f),.134,hem if f==1 else 'ice',4)
        e.pipe('pocket',[(s*.307,-.194,.259),(s*.241,-.217,.472)],.018,'char',1)
        e.loft('lapel',[[(s*.186,y,1.202),(s*.31,y,.997),(s*.184,y,1.023),(0,y,.876)] for y in (-.217,-.196)],'paper' if winter else t,5)
    e.rod((0,-.245,.169),(0,-.245,1.013),.016,'paper' if winter else 'char',6)
    for k in range(12):
        e.rod((-.023,-.259,.218+k*.054),(.023,-.259,.218+k*.054),.006,'rolled',6)
    e.block('pull',(.027,-.259,.787),(.046,.024,.122),'slate',6,.009)
    if winter:
        for i in range(16):
            a=pi*i/15
            e.oval((.271*cos(a),-.183,1.154+.183*sin(a)),(.058,.047,.061),'paper',8)
        e.oval((0,.027,1.176),(.321,.215,.241),'khaki',7)
        e.oval((0,-.16,1.173),(.255,.121,.177),'paper',8)
        e.oval((0,-.196,1.16),(.19,.113,.138),'umber',9)
        e.pipe('scarf',[(.172,-.19,1.204),(.437,-.179,1.144),(.56,-.13,.877),(.684,-.067,.537)],.073,'scarlet',10)
    if high or winter:
        for j in range(2):
            x=-.475+.21*j
            e.oval((x,-.386,.133),(.117,.14,.103),'amber' if high else 'husk',11+j)
            for i in range(4):
                e.rod((x+(i-1.5)*.05,-.417,.133),(x+(i-1.5)*.055,-.626,.048),.026,'amber' if high else 'husk',11+j)
        if high:
            for side in (-1,1):
                e.oval((.303+.124*side,-.427,.089),(.132,.079,.087),'rolled',13,-side*.17)
                e.pipe('temple',[(.303+.237*side,-.432,.158),(.303+.277*side,-.301,.149),(.303+.261*side,-.125,.077)],.018,'char',14)
            e.pipe('rim',[(.303+k*.027,-.469+.001*k*k,.16-.014*cos(k*.34)) for k in range(-10,11)],.018,'char',14)
    else:
        for j in range(2): work_boot(e,.241+j*.302,-.462,'umber',8+j*2)
    return e.done('Utility jacket with cuffs, lapels, zip and matching accessories',[1,3])


def build_leather_goods():
    e=MarketGoods('leather_goods',8)
    supply_paint(e,'hide','622314','a2441c','dc7738')
    supply_paint(e,'trim','321216','6e2511','9d4621')
    supply_paint(e,'oxblood','28121a','5a1c18','933a21')
    supply_paint(e,'cognac','9b4221','d57833','ffb364')
    # Tapered body with a raised collar, a zipped front and slanted welt pockets.
    e.soft_loft('blouson',[[(w*cos(a),d*sin(a),z) for a in [i*tau/64 for i in range(64)]]
        for z,w,d in [(.243,.444,.236),(.321,.446,.229),(.5,.393,.214),(.85,.46,.234),
                      (1.093,.488,.205),(1.17,.332,.19),(1.218,.221,.161)]],'hide',1)
    e.block('waistband',(0,-.007,.284),(.868,.44,.093),'trim',1,.041)
    e.pipe('hem',[(-.406,-.214,.326),(0,-.239,.326),(.406,-.214,.326)],.008,'cognac',1)
    e.oval((0,0,1.24),(.182,.143,.092),'trim',2)
    e.ring('standing collar',(0,0,1.276),(0,0,1),.171,.208,.114,'hide',2)
    e.pin('lined opening',(0,0,1.316),.176,.011,'char',2,n=56)
    e.loft('open neck',[[(x,y,z) for x,z in [(-.16,1.301),(.16,1.301),(0,.959)]] for y in [-.232,-.222]],'trim',2)
    for s in (-1,1):
        def panel(name,points,y,paint):
            e.loft(name,[[(s*x,d,z) for x,z in points] for d in (y,y+.013)],paint,3)
        panel('lapel',[(0,.96),(.189,1.286),(.315,1.075),(.212,1.094)],-.251,'cognac')
        panel('collar point',[(0,.96),(.154,1.337),(.286,1.128),(.17,1.166)],-.266,'hide')
        e.pipe('piping',[(0,-.273,.96),(s*.158,-.273,1.33),(s*.285,-.273,1.127)],.009,'cognac',3)
        panel('welt',[(.285,.641),(.331,.645),(.387,.408),(.343,.395)],-.222,'cognac')
        e.rod((s*.309,-.236,.629),(s*.367,-.236,.403),.014,'char',1)
        rings=[]
        for x,z,w,d in [(.386,1.132,.06,.093),(.425,1.086,.109,.16),(.473,.946,.119,.169),
                         (.505,.726,.102,.13),(.514,.658,.119,.143),(.547,.602,.094,.128),
                         (.529,.551,.11,.139),(.55,.407,.091,.125),(.547,.208,.079,.11)]:
            rings.append([(s*(x+w*cos(a)),d*sin(a)-.042,z+.021*cos(a)) for a in [i*tau/48 for i in range(48)]])
        e.soft_loft('sleeve',rings,'hide',4)
        e.rod((s*.547,-.042,.201),(s*.55,-.042,.277),.094,'trim',4)
        e.pipe('elbow crease',[(s*.594,-.139,.704),(s*.48,-.174,.598),(s*.562,-.177,.514)],.012,'trim',4)
        e.pipe('shoulder seam',[(s*.373,-.163,1.112),(s*.415,-.218,.957),(s*.423,-.168,.811)],.008,'trim',1)
    e.rod((0,-.241,.25),(0,-.241,.963),.014,'trim',5)
    for k in range(25):
        e.rod((-.01,-.256,.271+k*.027),(.01,-.256,.271+k*.027),.004,'husk',5)
    e.ring('pull',(0,-.271,.937),(0,1,0),.012,.024,.017,'golden',5)
    for j in range(2):
        prior=set(e.k.col.objects)
        label=6+j*2
        def section(y,w,r,z):
            return [(w*cos(a),y+r*sin(a),z) for a in [i*tau/48 for i in range(48)]]
        e.loft('sole',[section(-.107,.144,.304,z) for z in (.018,.078)],'char',label)
        e.pipe('welt',section(-.107,.143,.303,.084),.009,'husk',label)
        for k in range(7):
            y=-.355+k*.081
            e.block('tread',(0,y,.018),(.263*(1-((y+.107)/.304)**2)**.5,.058,.035),'char',label,.008)
        profile=[(-.106,.136,.298,.073),(-.107,.138,.297,.149),(-.105,.135,.28,.195),
                 (-.032,.13,.201,.214),(.029,.113,.144,.295),(.057,.119,.139,.409),(.058,.121,.135,.474)]
        e.soft_loft('leather upper',[section(*row) for row in profile],'oxblood',label)
        e.ring('padded cuff',(0,.054,.458),(0,0,1),.095,.13,.045,'oxblood',label+1)
        e.pin('lining',(0,.054,.466),.094,.011,'char',label+1,n=36)
        e.pipe('toe cap',[(.128*cos(a),-.24-.042*sin(a),.124+.067*sin(a)) for a in [i*pi/24 for i in range(25)]],.006,'trim',label)
        for k,y in enumerate([-.18,-.132,-.111,-.096,-.085]):
            z=.223+.043*k
            for sign in (-1,1):
                e.pin('eyelet',(.054*sign,y,z),.013,.012,'husk',label+1,'Y')
                e.rod((.054*sign,y-.009,z),(-.054*sign,y+.007,z+.028),.009,'char',label+1)
        e.layout(prior,(.14+.235*j,-.426-.141*j,0),-.879)
    return e.done('Leather jacket with standing collar, welt pockets and two oxblood lace-up boots',[1,4,6,8])


def build_cold_weather_clothing(): return jacket('cold_weather_clothing','khaki')
def build_industrial_protective_equipment(): return jacket('industrial_protective_equipment','limegreen')


def build_luxury_clothing():
    e=MarketGoods('luxury_clothing',11)
    supply_paint(e,'jade','092721','085438','168258')
    e.soft_loft('gown',[[(w*cos(i*tau/64)*(1+f*sin(i*tau/8)),w*.58*sin(i*tau/64)*(1+f*sin(i*tau/8)),z)
                    for i in range(64)] for z,w,f in [(0,.446,.099),(.294,.301,.073),(.589,.204,.044),(.878,.18,.025),
                    (.984,.134,.016),(1.092,.098,0),(1.32,.205,.016),(1.402,.212,.02)]],'jade',1)
    e.oval((0,0,1.397),(.177,.101,.018),'char',2)
    e.loft('tie',[[ (.556+w,y,z),(.556-w,y,z),(.556-w,y+.041,z),(.556+w,y+.041,z)]
                  for z,w,y in [(.264,.006,-.057),(.371,.113,-.049),(1.006,.051,-.021),(1.076,.081,-.022),(1.14,.083,-.018)]],'scarlet',3)
    for j in range(6):
        e.rod((.506,-.066,.449+.087*j),(.608,-.066,.492+.087*j),.009,'umber',3)
    e.pipe('sash',[(-.108,-.053,1.112),(-.078,-.097,.933),(.091,-.086,.823),(.162,-.033,.68)],.022,'jade',1)
    e.ring('loop',(.556,0,1.186),(0,1,0),.075,.103,.047,'scarlet',4)
    return e.done('Pleated emerald dress and red necktie')


def build_thermoplastic():
    e=MarketGoods('thermoplastic',14)
    e.spin((-.399,.17),[(0,0),(.282,0),(.296,.049),(.295,.84),(.153,1.028),(.149,1.118),(0,1.118)],'ice',1)
    for j in range(4): e.ring('rib',(-.399,.17,.156+.186*j),(0,0,1),.287,.314,.037,'milkwhite',1)
    e.pin('cap',(-.399,.17,1.148),.183,.129,'slate',2,n=40)
    for i in range(14):
        a=tau*i/14
        e.pin('knurl',(-.399+.181*sin(a),.17+.181*cos(a),1.148),.009,.121,'milkwhite',2)
    e.rod((-.014,.216,.632),(.798,-.121,.336),.237,'ice',3,48)
    e.ring('pipe edge',(.807,-.127,.331),(.812,-.337,-.296),.191,.242,.024,'milkwhite',3)
    e.rod((.793,-.119,.338),(.81,-.127,.329),.203,'slate',4,48)
    for j in range(23):
        r=.094*j**.5
        e.pin('pellet',(.082+r*sin(j*2.4),-.388+.502*r*cos(j*2.4),.211-.339*r),.073,.087,'navy',5+j%3,n=24)
    return e.done('Blown bottle, pipe and blue polymer pellets',[1,3])


def build_thermoset_plastic():
    e=MarketGoods('thermoset_plastic',23)
    e.oval((-.39,.212,.518),(.496,.43,.476),'golden',1)
    e.oval((-.42,.126,.521),(.556,.579,.066),'golden',2)
    e.oval((-.39,.212,.532),(.088,.447,.51),'golden',2)
    e.block('bakelite',(.292,0,.206),(.792,.561,.38),'umber',3,.089)
    e.pipe('receiver',[(.292+.451*sin(a),0,.482+.332*cos(a)) for a in [(j-10)*.149 for j in range(21)]],.084,'char',4)
    for s in (-1,1): e.pin('cup',(.292+s*.423,0,.513),.13,.127,'umber',5)
    for j in range(6):
        a=tau*j/6
        ob=e.block('web',(0,0,0),(.131,.024,.087),'slate',8,.007)
        ob.data.transform(Matrix.Translation((-.169+.156*cos(a),-.508+.156*sin(a),.133)) @ Matrix.Rotation(a,4,'Z'))
    e.pin('wheel',(.292,-.333,.345),.075,.009,'umber',6,'Y',32)
    e.block('foot',(.292,0,.049),(.858,.598,.091),'char',3,.037)
    e.pin('dial surround',(.292,-.279,.348),.229,.043,'char',6,'Y',48)
    e.pin('dial',(.292,-.298,.345),.197,.035,'paper',6,'Y',48)
    for j in range(10):
        a=tau*j/10
        e.pin('hole',(.292+.139*cos(a),-.319,.345+.139*sin(a)),.028,.011,'char',6,'Y')
    e.ring('flange',(-.169,-.508,.053),(0,0,1),.079,.238,.083,'slate',7)
    e.ring('neck',(-.169,-.508,.158),(0,0,1),.079,.111,.235,'char',8)
    if not e.small:
        for j in range(18):
            e.ring('curled cord',(.746,-.08,.442-j*.021),(0,0,1),.041,.059,.013,'char',4)
        e.rod((-.796,-.264,.54),(-.052,-.264,.54),.021,'amber',2)
        for j in [-1,1]:
            e.pipe('raised rib',[(-.39+j*.23,.21+.456*sin(k*.11),.516+.432*cos(k*.11)) for k in range(-13,14)],.024,'golden',1)
    return e.done('Hard hat, rotary telephone and moulded flange')
