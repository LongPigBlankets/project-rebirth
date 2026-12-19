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


def finish_outfit(e,description,labels,width):
    # Keep the accessories and outerwear legible together in a square inventory tile.
    for ob in e.k.col.objects:
        ob.data.transform(Matrix.Diagonal((width,1,1,1)))
    info=e.done(description,labels)
    info['stipple'].update(strength=.24,dot_radius_fraction=.0022)
    return info


def clothing_panel(e,name,outline,y,tone,label):
    return e.loft(name,[[(x,d,z) for x,z in outline] for d in (y,y+.012)],tone,label)


def glove_pair(e,work):
    # Stagger the palms. Each finger tapers independently into its rounded tip.
    leather=('992e12','e2541c','ff9032') if work else ('80441a','da8024','ffbb56')
    supply_paint(e,'glove',*leather)
    for j in range(2):
        before=set(e.k.col.objects)
        label=9+j
        e.oval((0,0,.198),(.131,.054,.123),'glove',label)
        e.loft('knit cuff',[[(w*cos(a),.054*sin(a),z) for a in (i*tau/32 for i in range(32))]
                           for w,z in [(.094,.256),(.105,.312),(.1,.351)]],'glove',label)
        if work:
            e.oval((0,-.051,.21),(.113,.023,.061),'char',label,-.14)
        else:
            for k in range(7):
                x=(k-3)*.026
                e.rod((x,-.055,.27),(x,-.055,.344),.006,'umber',label)
        for k,length in enumerate([.103,.137,.153,.139]):
            a=Vector(((k-1.5)*.055,-.002,.172))
            b=Vector(((k-1.5)*.065,-.028,.175-length))
            e.rod(a,b,.032,'glove',label)
            if work: e.rod(a.lerp(b,.62),b,.033,'char',label)
            e.oval(b,(.033,.033,.032),'char' if work else 'glove',label)
            if k<3: e.rod(a+Vector((.027,-.023,-.008)),b+Vector((.032,-.024,.008)),.004,'char' if work else 'umber',label)
        thumb=Vector((.121 if j==0 else -.119,-.078,.146))
        e.rod((thumb.x*.47,-.042,.234),thumb,.041,'glove',label)
        e.oval(thumb,(.041,.042,.043),'char' if work else 'glove',label)
        if not work:
            for ob in set(e.k.col.objects)-before: ob.data.transform(Matrix.Scale(.84,4))
        e.layout(before,(-.568+.314*j,-.352-.133*j,.083+.019*j),.35 if j==0 else -.543,'Y')


def high_visibility_piece(e,name,profile,label):
    # The reflective material belongs to the jacket surface. Each band follows
    # the taper and tilt of the cloth all the way around the arm or body.
    rings=[]
    for z,x,w,d,slope,tone in profile:
        rings.append([(x+w*cos(a),d*sin(a)*(1+.038*cos(5*a+z*3)),z+slope*cos(a))
                      for a in (i*tau/48 for i in range(48))])
    ob=e.loft(name,rings,profile[0][-1],label)
    for tone in ('hi vis','silver tape','indigo'): ob.data.materials.append(e.mat(tone))
    for f in ob.data.polygons[2:]:
        f.material_index=1+('hi vis','silver tape','indigo').index(profile[(f.index-2)//48][-1])
        f.use_smooth=True


def build_industrial_protective_equipment():
    e=MarketGoods('industrial_protective_equipment',7)
    supply_paint(e,'hi vis','72810c','b5c812','e5ef36')
    supply_paint(e,'silver tape','727d91','b6c1cf','e0e6f3')
    supply_paint(e,'indigo','0e192e','1b2e4c','2c476a')
    supply_paint(e,'visor','4a7696','8bb7d7','c4e5fa')
    high_visibility_piece(e,'two-tone shell',[(z,0,w,d,0,t) for z,w,d,t in [
        (.42,.37,.186,'indigo'),(.456,.374,.2,'indigo'),(.73,.334,.195,'silver tape'),
        (.819,.334,.196,'hi vis'),(.91,.343,.207,'silver tape'),(1,.351,.212,'hi vis'),
        (1.209,.386,.2,'hi vis'),(1.307,.341,.169,'hi vis'),(1.395,.155,.13,'hi vis')]],1)
    for s in (-1,1):
        high_visibility_piece(e,'sleeve',[(z,s*x,w,d,s*m,t) for z,x,w,d,m,t in [
            (.463,.567,.092,.115,.017,'indigo'),(.536,.556,.102,.128,.026,'hi vis'),
            (.64,.544,.111,.132,.027,'silver tape'),(.729,.527,.115,.131,.025,'hi vis'),
            (.783,.508,.12,.134,.033,'hi vis'),(.861,.488,.106,.128,.034,'silver tape'),
            (.947,.465,.111,.132,.034,'hi vis'),(1.162,.405,.109,.131,.038,'hi vis'),
            (1.295,.35,.074,.118,-.039,'hi vis'),(1.327,.28,.048,.076,-.021,'hi vis')]],2)
        e.pipe('armhole',[(s*.343,-.164,.962),(s*.351,-.142,1.143),(s*.387,-.108,1.267)],.009,'khaki',1)
        e.rod((s*.28,-.157,.495),(s*.231,-.161,.685),.024,'char',1)
        e.rod((s*.278,-.179,.502),(s*.23,-.183,.681),.012,'navy',1)
    e.pipe('hem seam',[(.366*cos(a),.204*sin(a),.467) for a in (pi+i*pi/36 for i in range(37))],.009,'char',1)
    e.oval((0,.004,1.402),(.192,.143,.141),'hi vis',3)
    clothing_panel(e,'lining',[(-.142,1.503),(.142,1.503),(.101,1.416),(0,1.304),(-.108,1.417)],-.18,'indigo',3)
    for s in [-1,1]:
        clothing_panel(e,'turned collar',[(s*.147,1.508),(s*.224,1.322),(s*.134,1.355),(0,1.301)],-.2,'hi vis',4)
    e.rod((0,-.223,.432),(0,-.223,1.312),.014,'char',5)
    e.rod((0,-.237,.441),(0,-.237,1.29),.005,'rolled',5)
    e.block('zip pull',(0,-.25,1.24),(.039,.022,.081),'rolled',5,.008)
    e.pin('zip hole',(0,-.264,1.226),.01,.009,'char',5,'Y')
    glove_pair(e,True)
    prior=set(e.k.col.objects)
    # A continuous shield curves past the temples, with a cutout for the nose.
    def visor(t,v,d=0):
        return (.322*t+.347,-.452+.102*t*t+d,.053+.022*t*t+.196*v+(.094*math.exp(-41*(t+.14)**2)+.033*abs(t)**8)*(1-v))
    e.loft('wraparound lens',[[visor(i/32,v,d) for v,d in [(0,0),(1,0),(1,.02),(0,.02)]] for i in range(-32,33)],'visor',12)
    for v,r in [(0,.007),(1,.024)]: e.pipe('visor edge',[visor(i/32,v) for i in range(-32,33)],r,'char',13)
    for s in (-1,1):
        x,y,z=visor(s,1)
        e.pipe('temple',[(x,y,z),(x+s*.041,-.249,.291),(x+s*.068,-.021,.276),
                          (x+s*.055,.024,.215)],.019,'char',13)
    for start,width in [(-.93,.158),(-.689,.063),(.54,.115)]:
        e.loft('glass reflection',[[visor(start+.251*v+dx,v,depth) for dx,depth in
                [(0,-.004),(width,-.004),(width,.004),(0,.004)]] for v in [.081,.93]],'ice',12)
    for ob in set(e.k.col.objects)-prior:
        ob.data.transform(Matrix.Translation((.363,0,.16)) @ Matrix.Rotation(.093,4,'Y') @
                          Matrix.Rotation(.31,4,'Z') @ Matrix.Rotation(.22,4,'X') @
                          Matrix.Translation((-.347,.22,-.154)))
    return finish_outfit(e,'High-visibility jacket with fitted reflective tape, gripper gloves and a wraparound visor',[1,2,9,10],1.084)


def build_cold_weather_clothing():
    e=MarketGoods('cold_weather_clothing',9,13)
    supply_paint(e,'parka','1c2921','495532','848544')
    supply_paint(e,'pocket','273328','5c6435','979448')
    supply_paint(e,'lining','8c6230','e9c68c','ffedbd')
    supply_paint(e,'wool scarf','621c13','a6361c','e76332')
    supply_paint(e,'wool shadow','441316','7b251b','ba4127')
    # Long insulated shell with a gathered waist and a flared storm skirt.
    def section(x,y,z,w,d,tilt=0):
        return [(x+w*cos(a),y+d*sin(a)*(1+.047*cos(6*a+4*z)),z+tilt*cos(a))
                for a in [i*tau/48 for i in range(48)]]
    e.soft_loft('winter coat',[section(0,0,*r) for r in [
        (.061,.43,.246),(.087,.433,.25),(.268,.399,.226),(.539,.353,.222),
        (.595,.384,.224),(.663,.335,.215),(.718,.376,.213),
        (1.043,.401,.219),(1.172,.372,.208),(1.259,.19,.143)]],'parka',1)
    e.pipe('bottom seam',[(.42*cos(a),.249*sin(a),.095) for a in
                          [pi+i*pi/36 for i in range(37)]],.009,'char',1)
    for s in [-1,1]:
        # Sleeve folds follow the bent elbow, with cuffs angled forward.
        profile=[(.511,-.254,.469,.095,.11,-.034),(.506,-.249,.514,.11,.123,-.035),
                 (.526,-.193,.624,.125,.137,-.02),(.503,-.154,.68,.098,.112,.017),
                 (.504,-.118,.755,.14,.156,.043),(.466,-.066,.818,.104,.12,.046),
                 (.472,-.039,.855,.138,.135,.04),(.447,-.034,.97,.116,.136,-.024),
                 (.397,-.021,1.15,.13,.173,-.047),(.307,.008,1.203,.059,.112,-.016)]
        e.soft_loft('bent sleeve',[section(s*x,y,z,w,d,s*t) for x,y,z,w,d,t in profile],'parka',2)
        e.loft('ribbed cuff',[section(s*.511,-.253,z,.103,.109,-s*.035) for z in [.439,.509]],'pocket',3)
        e.oval((s*.51,-.287,.448),(.085,.109,.044),'char',3,.34*s)
        for k in range(2):
            z=.548+k*.146
            y=-.372+k*.098
            clothing_panel(e,'elbow fold',[(s*.406,z+.078),(s*.489,z+.048),(s*.575,z-.018),
                          (s*.503,z+.017)],y,'parka',2)
        x=.219*s
        e.soft_loft('cargo pocket',[section(x,-.18,z,w,d) for z,w,d in
                    [(.364,.122,.043),(.416,.127,.071),(.618,.119,.071),(.651,.106,.041)]],'pocket',4)
        clothing_panel(e,'storm flap',[(x-.124,.657),(x+.124,.657),(x+.122,.567),
                       (x,.537),(x-.122,.567)],-.259,'pocket',5)
        e.pin('snap',(x,-.274,.582),.016,.014,'golden',5,'Y',24)
        e.pipe('chest dart',[(s*.337,-.152,.667),(s*.271,-.183,.819),(s*.324,-.132,1.04)],.009,'char',1)
        clothing_panel(e,'skirt pleat',[(s*.132,.357),(s*.185,.26),(s*.376,.141),
                           (s*.255,.169)],-.216,'char',1)
        clothing_panel(e,'pocket fold',[(s*.106,.412),(s*.139,.424),(s*.253,.524)],-.255,'parka',4)
        clothing_panel(e,'chest fold',[(s*.225,.897),(s*.342,.719),(s*.307,.704)],-.186,'parka',1)
    # Padded hood with a deep lining and a continuous fleece edge down to the hem.
    e.oval((0,.022,1.329),(.344,.25,.313),'parka',6)
    e.oval((0,-.121,1.312),(.318,.152,.28),'lining',7)
    e.oval((0,-.218,1.319),(.245,.079,.2),'umber',8)
    supply_paint(e,'hood shadow','271b19','412920','60472d')
    e.oval((0,-.247,1.305),(.213,.07,.168),'hood shadow',8)
    # Roll the fleece over the upper edge of the recessed lining.
    clothing_panel(e,'fleece lip',[(-.245,1.32),(-.21,1.409),(-.066,1.49),
                   (.152,1.521),(.086,1.467),(.132,1.469),(-.097,1.401),
                   (-.064,1.425),(-.17,1.374)],-.317,'lining',7)
    for s in [-1,1]:
        clothing_panel(e,'storm collar',[(0,1.021),(s*.091,1.251),(s*.279,1.363),
                       (s*.32,1.226),(s*.19,1.19)],-.321,'parka',6)
        e.pin('collar snap',(s*.258,-.339,1.255),.013,.012,'golden',6,'Y')
    trim=[(-.022,-.282,.086),(-.022,-.276,.549),(-.024,-.308,1.047),(-.094,-.347,1.224)]
    trim+=[(.263*cos(a),-.329,.064*cos(a)+1.344+.183*sin(a))
           for a in [pi-i*pi/24 for i in range(25)]]
    trim+=[(.125,-.35,1.254),(.028,-.336,1.077),(.023,-.271,.587),(.023,-.282,.089)]
    stick(e,'shearling',trim,[.021+.012*sin(i*4)**2 if 3<i<len(trim)-4 else .026
                            for i in range(len(trim))],'lining',7)
    clothing_panel(e,'inner collar',[(-.143,1.242),(0,1.05),(.142,1.244)],-.323,'hood shadow',8)
    e.pipe('zip',[(0,-.313,.071),(0,-.31,.591),(0,-.348,1.071)],.007,'umber',7)
    # A folded scarf sweeps across the shoulder, with a fringed tail behind the arm.
    tail=[(.674,.074,.333,.114,.046),(.672,.074,.427,.125,.049),(.611,.083,.861,.101,.057),
          (.569,.031,1.161,.122,.081),(.406,-.028,1.261,.116,.093),(.28,-.049,1.263,.067,.066)]
    e.soft_loft('scarf tail',[section(*row) for row in tail],'wool scarf',10)
    clothing_panel(e,'long wool fold',[(.644,1.003),(.683,.771),(.778,.394),(.721,.361)],.025,'wool shadow',10)
    for i in range(10):
        x=.574+.022*i
        e.rod((x,.048,.361),(x-.013,.037,.242+.014*cos(i*4)),.009,'wool scarf',10)
    for k,t in enumerate(['wool shadow','wool scarf','wool shadow','wool scarf']):
        path=[(.213,-.252,1.019),(.257,-.257,1.109),(.349,-.246,1.167),
              (.462,-.171,1.222),(.576,-.043,1.19),(.644,.069,1.027)]
        stick(e,'scarf fold',[(x,y-.013*k,z+.028*k) for x,y,z in path],[.021,.043,.045,.046,.039,.018],t,10)
    glove_pair(e,False)
    return finish_outfit(e,'Olive shearling-lined parka with a fringed red scarf, snap pockets and knitted gloves',[1,2,4],1.095)


def build_luxury_clothing():
    e=MarketGoods('luxury_clothing',12)
    supply_paint(e,'satin','02231e','063e31','116044')
    supply_paint(e,'gather','001515','03271e','043828')
    supply_paint(e,'sheen','03412e','0b5b42','298160')
    supply_paint(e,'selvedge','04322a','197755','60b485')
    supply_paint(e,'lining','001611','052d25','0c4435')
    supply_paint(e,'wine silk','2c0818','551122','771029')
    supply_paint(e,'knot','481022','851b34','b3394b')
    # Vary the angular phase as the skirt falls. The long bias folds sweep
    # from the right hip across the front and open into a scalloped train.
    def skirt(z,w,d,ripple,phase):
        points=[]
        for i in range(96):
            a=tau*i/96
            fold=a
            scale=1+ripple*(.58*cos(6*fold)+.34*sin(4*fold-.72))
            hem=max(0,1-z/.28)*(.023*cos(6*fold)+.014*cos(3*a))
            points.append((w*cos(a-phase)*scale,d*sin(a-phase)*(1+2.1*ripple*cos(6*a)),z+hem))
        return points
    profile=[(.034,.495,.31,.104,.49),(.049,.486,.305,.104,.48),
             (.18,.374,.24,.118,.42),(.412,.242,.175,.102,.31),
             (.62,.165,.139,.067,.14),(.817,.187,.151,.061,-.09),
             (.947,.206,.165,.048,-.25),(1.046,.179,.137,.025,-.49),
             (1.104,.124,.095,.006,-.59),(1.113,.119,.09,0,-.61)]
    skirt_mesh=e.loft('bias-cut skirt',[skirt(*row) for row in profile],'satin',1)
    skirt_mesh.data.materials.append(e.mat('gather'))
    skirt_mesh.data.materials.append(e.mat('sheen'))
    for f in skirt_mesh.data.polygons[2:]:
        k=(f.index-2)%96
        if k in (63,64,73,74,75,76): f.material_index=1
        if k in (65,66,72): f.material_index=2
    sub=skirt_mesh.modifiers.new('Bias folds','SUBSURF')
    sub.levels=2
    bpy.context.view_layer.objects.active=skirt_mesh
    bpy.ops.object.modifier_apply(modifier=sub.name)
    for f in skirt_mesh.data.polygons: f.use_smooth=True
    def neck(z,w,d,dip):
        return [(w*cos(a),d*sin(a),z-dip*sin(a)**2) for a in (tau*i/64 for i in range(64))]
    e.soft_loft('fitted bodice',[neck(*row) for row in [
        (1.084,.127,.095,0),(1.154,.104,.088,0),(1.25,.153,.118,.024),
        (1.388,.224,.165,.046),(1.464,.236,.148,.044),(1.474,.229,.146,.044),
        (1.467,.21,.131,.047),(1.403,.181,.119,.048)]],'satin',1)
    e.loft('neckline',[neck(1.466,.229,.146,.044),neck(1.47,.219,.138,.044),
                       neck(1.45,.208,.132,.044)],'selvedge',1)
    e.loft('inner facing',[neck(1.418,.186,.114,.042),neck(1.47,.212,.135,.034)],'lining',1)
    e.loft('waist seam',[neck(1.086,.139,.108,.003),neck(1.103,.131,.099,.003)],'lining',1)

    # Double layer of burgundy silk. The crease narrows into a separate knot.
    def blade(z,w,depth,bow):
        return [(.576+w*x,depth+y,z+bow*x) for x,y in
                [(-1,0),(-.82,-.014),(-.36,-.026),(.61,-.014),(1,0),(.93,.021),(0,.031),(-.92,.02)]]
    ob=e.loft('silk blade',[blade(*row) for row in [
        (.238,.002,-.039,0),(.377,.128,-.036,0),(.851,.081,-.019,.003),
        (1.104,.051,-.015,0),(1.146,.036,-.032,0)]],'wine silk',3)
    ob.data.materials.append(e.mat('knot'))
    for face in ob.data.polygons[2:]:
        if (face.index-2)%8==1: face.material_index=1
    loop=[(.576+.111*cos(a),.024+.022*sin(a),1.24+.086*sin(a)) for a in [i*tau/48 for i in range(49)]]
    e.pipe('neck band',loop,.022,'wine silk',4)
    e.pipe('turned edge',[(x,y-.019,z+.007) for x,y,z in loop[:25]],.006,'knot',4)
    e.soft_loft('tie knot',[blade(*row) for row in [(1.103,.042,-.048,0),(1.13,.054,-.057,0),
                 (1.203,.094,-.056,0),(1.225,.079,-.036,0)]],'knot',5)
    for ob in e.k.col.objects:
        if ob.get('part_label') in (3,4,5):
            ob.data.transform(Matrix.Translation((.117,0,0)))
    return finish_outfit(e,'Bias-cut emerald satin gown with a scalloped train and knotted burgundy silk tie',[1,3],1.116)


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
