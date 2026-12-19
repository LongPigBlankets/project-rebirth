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


def lace_up_boot(e,j):
    prior=set(e.k.col.objects)
    label=6+2*j
    def section(y,w,r,z):
        return [(w*cos(a)*(1-.137*sin(a)),y+r*sin(a),z) for a in [i*tau/48 for i in range(48)]]
    # The sole curves up under the arch. Leave a gap between the heel and the tread.
    def outsole(z):
        return [(x,y,z+.03*math.exp(-((y-.014)/.066)**2))
                for x,y,_ in section(-.114,.145,.315,z)]
    e.loft('outsole',[outsole(.029),outsole(.081)],'sole',label)
    e.pipe('welt',outsole(.083)+[outsole(.083)[0]],.009,'stitch',label)
    e.block('heel',(0,.113,.027),(.221,.124,.051),'sole',label,.012)
    for k in range(6):
        y=-.372+k*.054
        e.block('lug',(0,y,.021),(.28*(1-((y+.105)/.317)**2)**.5,.039,.041),'sole',label,.005)
    profile=[(-.112,.138,.309,.083),(-.113,.141,.308,.117),(-.112,.139,.301,.158),
             (-.096,.136,.283,.185),(-.063,.131,.237,.199),(.025,.126,.158,.247),
             (.049,.116,.136,.317),(.062,.111,.133,.407),(.067,.123,.138,.466),
             (.068,.127,.139,.488),(.068,.111,.119,.495),(.067,.105,.119,.441)]
    e.soft_loft('burnished upper',[section(*row) for row in profile],'oxblood',label)
    e.loft('boot lining',[section(.066,.106,.114,z) for z in (.421,.476)],'lining',label+1)
    e.pipe('top binding',section(.067,.122,.135,.485),.008,'edge',label)
    # A broad reflected streak and a narrow glint across the rounded toe.
    e.oval((.023,-.355,.169),(.092,.03,.017),'edge',label,-.07)
    e.oval((.022,-.357,.181),(.052,.018,.008),'polish',label,-.07)
    e.pipe('quarter seam',[(.118,.124,.134),(.136,.048,.174),
           (.132,-.043,.185),(.105,-.136,.184),(.082,-.205,.211)],.007,'lining',label+1)
    stay=[(.075,-.198,.211),(.073,-.153,.249),(.066,-.123,.291),
          (.06,-.095,.337),(.06,-.084,.384),(.064,-.081,.428)]
    for sign in (-1,1):
        e.pipe('eye stay',[(x*sign,y+.005,z) for x,y,z in stay],.013,'edge',label)
    for x,y,z in stay[1:]:
        for sign in (-1,1):
            e.pin('eyelet',(x*sign,y-.005,z),.014,.013,'stitch',label+1,'Y')
        e.pipe('lace',[(-x,y-.014,z),(-.027,y-.026,z+.01),
                       (.021,y-.029,z+.007),(x,y-.014,z)],.009,'lining',label+1)
    for ob in set(e.k.col.objects)-prior:
        ob.data.transform(Matrix.Scale(.911,4))
    e.layout(prior,(.305+.243*j,-.407-.214*j,.134),-.827)


def build_leather_goods():
    e=MarketGoods('leather_goods',8)
    supply_paint(e,'hide','69250f','a1431b','da7231')
    supply_paint(e,'trim','351615','6a2514','903912')
    supply_paint(e,'oxblood','281219','571b17','8a2c1b')
    supply_paint(e,'cognac','953715','da6b26','ffad53')
    supply_paint(e,'lining','180f16','21161b','412226')
    supply_paint(e,'sole','15151b','332221','563323')
    supply_paint(e,'edge','792721','a64430','d46046')
    supply_paint(e,'stitch','91522a','b57039','edac61')
    supply_paint(e,'polish','ffe1a5')
    # A close-cut shell with a pulled-in waist and a slanted yoke.
    def body(z,w,d):
        return [(w*cos(a),d*sin(a)*(1+.041*cos(5*a+z*4)),z) for a in [tau*k/64 for k in range(64)]]
    shell=e.soft_loft('blouson',[body(*r) for r in [
        (.308,.406,.221),(.347,.407,.23),(.472,.392,.206),(.644,.322,.189),
        (.772,.342,.203),(.985,.422,.227),(1.133,.429,.202),
        (1.218,.292,.173),(1.253,.179,.156)]],'hide',1)
    e.hosts.append(shell.name)
    e.loft('waistband',[body(.287,.405,.226),body(.359,.407,.231)],'hide',1)
    e.pipe('waist seam',body(.359,.409,.232),.007,'trim',1)
    e.ring('raised collar',(0,0,1.276),(0,0,1),.156,.187,.126,'hide',2)
    e.pin('lined opening',(0,0,1.326),.154,.011,'lining',2,n=48)
    clothing_panel(e,'open neck',[(-.156,1.298),(.156,1.298),(0,.976)],-.23,'trim',2)
    e.pipe('inner neck binding',[(-.139,-.244,1.246),(0,-.248,1.256),(.139,-.244,1.246)],.009,'lining',2)
    for s in (-1,1):
        def panel(name,points,y,paint,label):
            clothing_panel(e,name,[(s*x,z) for x,z in points],y,paint,label)
        panel('lapel',[(0,.963),(.126,1.166),(.221,1.042)],-.25,'hide',3)
        panel('collar point',[(0,.964),(.151,1.342),(.306,1.083),(.137,1.135)],-.266,'cognac',4)
        panel('collar facing',[(.129,1.144),(.157,1.299),(.289,1.099)],-.275,'hide',4)
        e.pipe('turned seam',[(0,-.283,.964),(s*.151,-.283,1.336),
                              (s*.301,-.282,1.089)],.006,'cognac',4)
        panel('welt',[(.187,.671),(.22,.673),(.312,.419),(.275,.404)],-.196,'cognac',3)
        e.rod((s*.214,-.214,.653),(s*.295,-.213,.422),.008,'lining',3)
        rings=[]
        for x,z,w,d,dy in [(.345,1.161,.04,.07,.021),(.384,1.125,.086,.151,0),
                (.44,1.006,.102,.154,-.022),(.469,.84,.1,.131,-.043),
                (.483,.768,.11,.143,-.064),(.496,.705,.092,.119,-.059),
                (.499,.656,.112,.146,-.086),(.517,.578,.101,.133,-.098),
                (.528,.438,.091,.12,-.086),(.526,.213,.078,.105,-.066)]:
            rings.append([(s*(x+w*cos(a)),d*sin(a)+dy,z+.023*cos(a))
                          for a in [i*tau/48 for i in range(48)]])
        arm=e.soft_loft('sleeve',rings,'hide',5,1)
        e.hosts.append(arm.name)
        e.loft('turned cuff',[[(s*.526+.081*cos(a),-.067+.104*sin(a),z)
                for a in [i*tau/36 for i in range(36)]] for z in [.193,.273]],'hide',5)
        e.pipe('cuff seam',[(s*.526+.082*cos(a),-.067+.106*sin(a),.271)
                for a in [i*tau/36 for i in range(37)]],.006,'trim',5)
        panel('elbow fold',[(.57,.777),(.48,.693),(.508,.663),(.461,.55),
                            (.546,.671),(.524,.705)],-.226,'trim',5)
        e.pipe('shoulder seam',[(s*.27,-.146,1.197),(s*.374,-.152,1.138),
                    (s*.348,-.185,1.017),(s*.369,-.194,.886)],.006,'trim',5)
    clothing_panel(e,'chest glint',[(-.324,1.052),(-.217,.962),(-.123,.931),
                   (-.211,.714),(-.211,.864)],-.236,'cognac',1)
    clothing_panel(e,'sleeve glint',[(-.404,1.05),(-.424,.914),(-.545,.716),
                   (-.51,.876)],-.201,'cognac',5)
    clothing_panel(e,'forearm glint',[(-.521,.626),(-.489,.57),(-.569,.318),
                   (-.563,.507)],-.229,'cognac',5)
    e.rod((0,-.243,.298),(0,-.243,.967),.016,'trim',3)
    for k in range(25):
        e.rod((-.01,-.258,.31+k*.026),(.01,-.258,.31+k*.026),.004,'stitch',3)
    e.block('brass pull',(0,-.28,.922),(.033,.023,.083),'golden',3,.007)
    e.pin('pull slot',(0,-.297,.903),.008,.008,'lining',3,'Y')
    for j in range(2): lace_up_boot(e,j)
    return finish_outfit(e,'Fitted leather jacket with notched lapels and oxblood work boots',[5])


def finish_outfit(e,description,labels):
    info=e.done(description,labels)
    info['revision']=e.good+'_v3'
    info['stipple'].update(strength=.24,dot_radius_fraction=.0022)
    return info


def clothing_panel(e,name,outline,y,tone,label):
    return e.loft(name,[[(x,d,z) for x,z in outline] for d in (y,y+.012)],tone,label)


def knit_gloves(e):
    # Stagger the palms. Each finger tapers independently into its rounded tip.
    supply_paint(e,'glove','80441a','da8024','ffbb56')
    for j in range(2):
        before=set(e.k.col.objects)
        label=9+j
        e.oval((0,0,.198),(.131,.054,.123),'glove',label)
        e.loft('knit cuff',[[(w*cos(a),.054*sin(a),z) for a in (i*tau/32 for i in range(32))]
                           for w,z in [(.094,.256),(.105,.312),(.1,.351)]],'glove',label)
        for k in range(7):
            x=(k-3)*.026
            e.rod((x,-.055,.27),(x,-.055,.344),.006,'umber',label)
        for k,length in enumerate([.103,.137,.153,.139]):
            a=Vector(((k-1.5)*.055,-.002,.172))
            b=Vector(((k-1.5)*.065,-.028,.175-length))
            e.rod(a,b,.032,'glove',label)
            e.oval(b,(.033,.033,.032),'glove',label)
            if k<3: e.rod(a+Vector((.027,-.023,-.008)),b+Vector((.032,-.024,.008)),.004,'umber',label)
        thumb=Vector((.121 if j==0 else -.119,-.078,.146))
        e.rod((thumb.x*.47,-.042,.234),thumb,.041,'glove',label)
        e.oval(thumb,(.041,.042,.043),'glove',label)
        for ob in set(e.k.col.objects)-before:
            ob.data.transform(Matrix.Scale(.84,4))
        e.layout(before,(-.568+.349*j,-.352-.133*j,.083+.019*j),.59 if j==0 else -.37,'Y')


def work_gloves(e):
    # Place the wrists together and fan the fingers outward. Only the front
    # glove turns its black gripper palm toward the camera.
    supply_paint(e,'glove','a63417','e75b20','ff8a33')
    supply_paint(e,'grip','18202e','303944','485460')
    for j in (0,1):
        prev=set(e.k.col.objects)
        label=9+j
        hand=1 if j==0 else -1
        palm=e.soft_loft('work glove',[[(w*cos(a),d*sin(a),z)
                    for a in [i*tau/32 for i in range(32)]] for z,w,d in [
                    (.143,.146,.042),(.179,.153,.064),(.255,.133,.072),
                    (.31,.105,.062),(.369,.116,.056),(.386,.113,.053)]],'glove',label)
        e.hosts.append(palm.name)
        for k,length in enumerate([.117,.161,.181,.158]):
            x=(k-1.5)*hand
            a=Vector((x*.066,-.011,.196))
            mid=Vector((x*.079,-.035,.196-.68*length))
            b=Vector((x*.086,-.051,.196-length))
            stick(e,'finger',[a,a.lerp(mid,.46),mid],[.037,.039,.036],'glove',label)
            e.rod(mid,b,.036,'grip',label)
            e.oval(b,(.036,.036,.037),'grip',label)
            if k<3:
                e.rod((a.x+hand*.033,-.063,.18),(mid.x+hand*.039,-.061,mid.z),.005,'grip',label)
        if j:
            e.oval((0,-.051,.213),(.135,.035,.062),'grip',label,-.109)
        tip=Vector((hand*.156,-.091,.121))
        stick(e,'thumb',[(hand*.038,-.041,.257),(hand*.105,-.077,.215),tip],
              [.056,.051,.039],'grip' if j else 'glove',label)
        e.oval(tip,(.041,.04,.04),'grip',label)
        for h in (.308,.369):
            e.pipe('gauntlet seam',[(.105*cos(a),.063*sin(a),h) for a in
                    [pi+i*pi/20 for i in range(21)]],.006,'umber',label)
        e.layout(prev,(-.647+.341*j,-.341-.203*j,.056-.012*j),.482 if not j else -.558,'Y')


def high_visibility_piece(e,name,profile,label):
    # The reflective material belongs to the jacket surface. Each band follows
    # the taper and tilt of the cloth all the way around the arm or body.
    rings=[]
    for z,x,w,d,slope,tone in profile:
        rings.append([(x+w*cos(a),d*sin(a)*(1+.038*cos(5*a+z*3)),z+slope*cos(a))
                      for a in (i*tau/48 for i in range(48))])
    ob=e.loft(name,rings,profile[0][-1],label)
    for tone in ('hi vis','silver tape','indigo'): ob.data.materials.append(e.mat(tone))
    e.hosts.append(ob.name)
    supply_paint(e,'tape glint','b7c5d4','d2d9df','f0f3ff')
    ob.data.materials.append(e.mat('tape glint'))
    for f in ob.data.polygons[2:]:
        row,k=divmod(f.index-2,48)
        f.material_index=1+('hi vis','silver tape','indigo').index(profile[row][-1])
        if f.material_index==2 and k in (30,31,36,37,43,44):
            f.material_index=4
        f.use_smooth=True


def build_industrial_protective_equipment():
    e=MarketGoods('industrial_protective_equipment',6)
    supply_paint(e,'hi vis','69750c','b9c918','edf134')
    supply_paint(e,'silver tape','727d91','b6c1cf','e0e6f3')
    supply_paint(e,'indigo','0e192e','1b2e4c','2c476a')
    supply_paint(e,'visor','4a7696','8bb7d7','c4e5fa')
    supply_paint(e,'hi vis shadow','899719')
    supply_paint(e,'lemon','fdff75')
    high_visibility_piece(e,'two-tone shell',[(z,0,w,d,0,t) for z,w,d,t in [
        (.42,.37,.186,'indigo'),(.456,.374,.2,'indigo'),(.73,.334,.195,'silver tape'),
        (.819,.334,.196,'hi vis'),(.91,.343,.207,'silver tape'),(1,.351,.212,'hi vis'),
        (1.209,.386,.2,'hi vis'),(1.307,.341,.169,'hi vis'),(1.395,.155,.13,'hi vis')]],1)
    for s in (-1,1):
        high_visibility_piece(e,'sleeve',[(z,s*x,w,d,s*m,t) for z,x,w,d,m,t in [
            (.476,.551,.086,.115,.017,'indigo'),(.549,.548,.094,.128,.026,'hi vis'),
            (.575,.557,.108,.139,.029,'hi vis'),(.609,.552,.111,.134,.028,'hi vis'),
            (.64,.544,.111,.132,.027,'silver tape'),(.729,.527,.115,.131,.025,'hi vis'),
            (.774,.513,.119,.145,.033,'hi vis'),(.787,.49,.104,.127,.043,'hi vis'),
            (.829,.504,.126,.141,.032,'hi vis'),(.861,.488,.114,.132,.034,'silver tape'),
            (.947,.465,.111,.132,.034,'hi vis'),(1.105,.434,.118,.141,.033,'hi vis'),(1.191,.404,.105,.134,.01,'hi vis'),
            (1.295,.35,.074,.118,-.039,'hi vis'),(1.327,.28,.048,.076,-.021,'hi vis')]],2)
        clothing_panel(e,'elbow fold',[(s*.397,.873),(s*.488,.824),(s*.571,.808),
                (s*.462,.819),(s*.406,.768)],-.146,'hi vis shadow',2)
        clothing_panel(e,'cuff gather',[(s*.446,.652),(s*.517,.598),(s*.615,.577),
                (s*.572,.601)],-.14,'hi vis shadow',2)
        clothing_panel(e,'armhole',[(s*.381,1.244),(s*.317,1.018),(s*.269,1.066),
                (s*.312,.983),(s*.351,1.0)],-.156,'hi vis shadow',1)
        clothing_panel(e,'shoulder light',[(s*.312,1.287),(s*.119,1.147),
                (s*.218,1.171),(s*.193,1.121),(s*.36,1.261)],-.174,'lemon',1)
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
    work_gloves(e)
    prior=set(e.k.col.objects)
    # A continuous shield curves past the temples, with a cutout for the nose.
    def visor(t,v,d=0):
        return (.284*t+.347,-.452+.102*t*t+d,.029+.022*t*t+.184*v+(.084*math.exp(-41*(t+.14)**2)+.033*abs(t)**8)*(1-v))
    e.loft('wraparound lens',[[visor(i/32,v,d) for v,d in [(0,0),(1,0),(1,.02),(0,.02)]] for i in range(-32,33)],'visor',12)
    for v,r in [(0,.007),(1,.024)]: e.pipe('visor edge',[visor(i/32,v) for i in range(-32,33)],r,'char',13)
    for s in (-1,1):
        x,y,z=visor(s,1)
        e.pipe('temple',[(x,y,z),(x+s*.024,-.215,.298),(x+s*.021,-.066,.321),
                          (x-s*.051,.028,.309),(x-s*.082,.034,.217)],.019,'char',13)
    for start,width in [(-.93,.158),(-.689,.063),(.54,.115)]:
        e.loft('glass reflection',[[visor(start+.251*v+dx,v,depth) for dx,depth in
                [(0,-.004),(width,-.004),(width,.004),(0,.004)]] for v in [.081,.93]],'ice',12)
    for ob in set(e.k.col.objects)-prior:
        ob.data.transform(Matrix.Translation((.484,0,.114)) @ Matrix.Rotation(.043,4,'Y') @
                          Matrix.Rotation(-.56,4,'Z') @ Matrix.Rotation(.159,4,'X') @
                          Matrix.Translation((-.347,.22,-.154)))
    return finish_outfit(e,'High-visibility jacket with fitted reflective tape, gripper gloves and a wraparound visor',[])


def parka_hood(e):
    # Work from the crown over the fleece roll and back into the shadow of the hood.
    # The low point opens into the throat instead of closing in a circular ring.
    def hood_ring(w,h,y,fringe):
        ring=[]
        for j in range(80):
            a=tau*j/80
            notch=max(0,-sin(a))**3
            r=1+fringe*(sin(13*a)+.55*sin(21*a))
            x=w*r*cos(a)*(1-.33*notch)
            z=1.355+h*r*sin(a)+.36*x-.085*notch
            ring.append((x,y+.045*cos(a)-.044*notch,z))
        return ring
    rings=[(.095,.077,.205,0),(.27,.197,.13,0),(.329,.236,-.034,0),
           (.314,.212,-.203,0),(.285,.186,-.275,0),(.254,.161,-.305,.027),
           (.209,.127,-.288,.066),(.186,.111,-.234,.017),(.154,.096,-.149,0)]
    ob=e.loft('lined hood',[hood_ring(*r) for r in rings],'parka',6)
    for t in ('lining','fleece','hood shadow','nap'): ob.data.materials.append(e.mat(t))
    ob.data.polygons[1].material_index=3
    for f in ob.data.polygons[2:]:
        row,j=divmod(f.index-2,80)
        f.material_index=(0,0,0,0,1,2 if j%7 in (0,1) else 1,4,3)[row]
        f.use_smooth=True
    e.hosts.append(ob.name)
    clothing_panel(e,'throat',[(-.143,1.266),(-.012,.979),(.178,1.309)],-.321,'hood shadow',6)
    for s in (-1,1):
        z=1.234+.07*s
        clothing_panel(e,'standing storm collar',[(s*.028,1.024),(s*.096,1.211),
            (s*.282,z+.062),(s*.285,z-.044),(s*.143,z-.069)],-.328,'parka',6)
        e.pin('collar snap',(s*.222,-.346,z-.011),.017,.018,'golden',6,'Y')
        stick(e,'turned fleece',[(s*.013,-.353,1.016),(s*.041,-.355,1.116),
              (s*.071,-.355,1.182+s*.041),(s*.117,-.35,1.222+s*.051),
              (s*.184,-.327,z+.041),(s*.239,-.28,z+.086),(s*.251,-.257,z+.128)],
              [.024,.031,.034,.029,.026,.024,.008],'lining',7)


def parka_scarf(e):
    # Draped ribbon with a central trough and two curled edges. The same
    # cross-section turns over the shoulder and hangs behind the right sleeve.
    path=[(.241,-.271,.992,.027,.068),(.246,-.293,1.088,.03,.094),
          (.346,-.225,1.202,.035,.105),(.438,-.127,1.246,.047,.097),
          (.53,.008,1.238,.092,.084),(.578,.103,1.143,.111,.062),
          (.59,.128,.973,.124,.029),(.611,.14,.791,.143,.006),
          (.651,.156,.584,.151,-.022),(.672,.173,.435,.142,-.038),
          (.673,.173,.413,.144,-.038)]
    rings=[]
    for j,(x,y,z,w,h) in enumerate(path):
        def point(t,back):
            r=.017*cos(5*t+j*.23)+.006*sin(7*t)
            return (x+w*t,y+back+r,z+h*t)
        rings.append([point(i/10,b) for b,d in [(0,1),(.061,-1)] for i in range(-10*d,11*d,d)])
    scarf=e.soft_loft('scarf drape',rings,'wool scarf',10)
    e.hosts.append(scarf.name)
    for t in (-.61,.38):
        points=[(x+w*t,y-.014,z+h*t) for x,y,z,w,h in path]
        stick(e,'wool valley',points,[.006,.013,.017,.019,.018,.012,.012,.014,.009,.004],'wool shadow',10)
    for i in range(8):
        t=(i-3.5)/3.5
        x=.671+t*.124
        z=.463-.038*t
        e.rod((x,.192,z),(x+.01,.158,z-.124+.01*cos(4*i)),.014,'wool scarf',10,10)
    # Fold the short end back across the chest at the throat.
    stick(e,'scarf roll',[(.233,-.256,1.026),(.268,-.279,1.139),(.385,-.217,1.24),
          (.505,-.134,1.28),(.602,-.01,1.208),(.66,.076,1.07),(.68,.14,.957)],
          [.018,.076,.09,.093,.079,.058,.016],'wool scarf',10)
    stick(e,'turnback',[(.246,-.334,1.082),(.324,-.35,1.17),(.414,-.304,1.227),
          (.515,-.234,1.27),(.609,-.104,1.195),(.668,.051,1.066)],
          [.005,.013,.018,.017,.013,.004],'wool shadow',10)


def build_cold_weather_clothing():
    e=MarketGoods('cold_weather_clothing',7,26)
    supply_paint(e,'parka','202f28','485734','84884c')
    supply_paint(e,'pocket','2d392a','606c38','99994f')
    supply_paint(e,'lining','af8751','e5c48e','fff0c3')
    supply_paint(e,'fleece','c08c54','f7d59f','fff1c6')
    supply_paint(e,'nap','815b32','b48952','d8b178')
    supply_paint(e,'hood shadow','291e18','4d3523','634737')
    supply_paint(e,'wool scarf','661c13','b93d24','f07543')
    supply_paint(e,'wool shadow','481716','71251b','992e17')
    supply_paint(e,'crease','15272a','22302a','36432b')
    def section(x,y,z,w,d,tilt=0):
        return [(x+w*cos(a),y+d*sin(a)*(1+.076*cos(6*a+3*z)),z+tilt*cos(a))
                for a in [i*tau/48 for i in range(48)]]
    coat=e.soft_loft('winter coat',[section(0,0,*r) for r in [
        (.054,.47,.278),(.084,.48,.28),(.26,.433,.25),(.49,.362,.222),
        (.593,.373,.226),(.671,.336,.209),(.723,.379,.214),
        (1.043,.402,.228),(1.172,.377,.212),(1.259,.19,.143)]],'parka',1)
    e.hosts.append(coat.name)
    e.pipe('bottom seam',[(.468*cos(a),.287*sin(a),.094) for a in
                          [pi+i*pi/36 for i in range(37)]],.009,'crease',1)
    for s in (-1,1):
        # The forearm angles forward, with ridges of bunched fabric at the elbow.
        profile=[(.449,-.312,.561,.078,.095,-.029),(.459,-.311,.606,.104,.126,-.037),
                 (.473,-.28,.68,.121,.132,-.033),(.475,-.265,.708,.092,.107,.005),
                 (.49,-.203,.764,.128,.161,.044),(.477,-.166,.822,.14,.158,.046),
                 (.458,-.153,.846,.098,.116,.04),(.477,-.11,.891,.153,.162,.014),
                 (.459,-.058,.995,.13,.151,-.065),(.409,-.02,1.153,.128,.166,-.054),
                 (.296,.006,1.206,.074,.108,-.016)]
        arm=e.soft_loft('bent sleeve',[section(s*x,y,z,w,d,s*t) for x,y,z,w,d,t in profile],'parka',2,1)
        e.hosts.append(arm.name)
        e.loft('ribbed cuff',[section(s*.454,-.309,z,.098,.112,-s*.035) for z in [.543,.595]],'pocket',3)
        e.oval((s*.451,-.337,.544),(.085,.114,.041),'crease',3,.34*s)
        for z,y in [(.628,-.418),(.766,-.364),(.912,-.276)]:
            stick(e,'inside fold',[(s*.369,y+.021,z-.021),(s*.447,y,z+.022),
                 (s*.524,y+.014,z+.041),(s*.587,y+.087,z+.018)],
                 [.002,.016,.012,.002],'crease',2)
        x=.224*s
        e.soft_loft('cargo pocket',[section(x,-.18,z,w,d) for z,w,d in
                    [(.422,.122,.043),(.466,.132,.07),(.687,.116,.074),(.726,.107,.044)]],'pocket',4)
        clothing_panel(e,'storm flap',[(x-.121,.74),(x+.121,.74),(x+.118,.647),
                       (x,.62),(x-.119,.646)],-.261,'pocket',5)
        e.pin('brass snap',(x,-.275,.656),.016,.013,'golden',5,'Y',24)
        clothing_panel(e,'pocket gusset',[(x-.085,.463),(x+.059,.589),(x+.019,.476)],-.255,'parka',4)
        clothing_panel(e,'chest fold',[(s*.102,.788),(s*.246,1.133),(s*.195,.879)],-.235,'crease',1)
        clothing_panel(e,'skirt pleat',[(s*.111,.373),(s*.19,.238),(s*.392,.129),
                       (s*.221,.158)],-.228,'crease',1)
        e.pipe('placket seam',[(s*.101,-.293,.075),(s*.078,-.264,.603),
                              (s*.093,-.259,1.042)],.008,'crease',1)
    stick(e,'fleece facing',[(0,-.302,.078),(-.009,-.28,.219),(.004,-.261,.388),
          (-.006,-.268,.625),(.011,-.251,.777),(0,-.317,.935),(0,-.353,1.075)],
          [.047,.035,.041,.029,.036,.025,.042],'lining',7)
    # Broader shadows and edge lights under the near pocket and shoulder.
    clothing_panel(e,'hem fold',[(.119,.359),(.251,.217),(.441,.117),
                    (.302,.131),(.224,.169)],-.172,'crease',1)
    clothing_panel(e,'pocket tuck',[(.119,.414),(.151,.381),(.312,.324)],-.221,'pocket',1)
    clothing_panel(e,'chest light',[(.109,.826),(.144,1.065),(.205,1.144)],-.252,'pocket',1)
    parka_hood(e)
    parka_scarf(e)
    prior=set(e.k.col.objects)
    knit_gloves(e)
    e.layout(prior,(.023,-.036,.008),0)
    return finish_outfit(e,'Three-quarter olive parka with recessed fleece hood, wrapped scarf and gloves',[1,2,4])


def build_luxury_clothing():
    e=MarketGoods('luxury_clothing',12)
    supply_paint(e,'satin','02231e','063e31','116044')
    supply_paint(e,'gather','001515','03271e','043828')
    supply_paint(e,'sheen','13593e','237850','3e9666')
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
            scale=1+ripple*(.39*cos(6*a)+.19*sin(4*a-.72))
            hem=max(0,1-z/.23)*(.037*cos(8*a+.21)+.014*cos(3*a))
            points.append((w*cos(a-phase)*scale,d*sin(a-phase)*(1+ripple*cos(6*a)),z+hem))
        return points
    profile=[(.048,.62,.317,.139,.51),(.057,.612,.315,.136,.498),
             (.184,.434,.241,.121,.43),(.428,.247,.179,.088,.27),
             (.654,.161,.133,.071,.078),(.802,.182,.151,.048,-.19),
             (.945,.207,.164,.034,-.485),(1.048,.165,.132,.02,-.77),
             (1.101,.116,.093,.006,-.916),(1.113,.115,.091,0,-.96)]
    skirt_mesh=e.loft('bias-cut skirt',[skirt(*row) for row in profile],'satin',1)
    skirt_mesh.data.materials.append(e.mat('gather'))
    skirt_mesh.data.materials.append(e.mat('sheen'))
    for f in skirt_mesh.data.polygons[2:]:
        k=(f.index-2)%96
        if k in (70,71,72,73,83,84,85,86): f.material_index=1
        if k in (58,59,60,74,75,76): f.material_index=2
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
    e.loft('waist seam',[neck(1.094,.127,.104,.003),neck(1.104,.122,.097,.003)],'lining',1)

    clothing_panel(e,'satin catchlight',[(-.171,1.44),(-.042,1.421),(-.116,1.348),
        (-.074,1.193),(-.149,1.34)],-.168,'sheen',1)
    clothing_panel(e,'dart',[(.209,1.417),(.073,1.27),(.026,1.191),
        (.087,1.23),(.051,1.104),(.161,1.292)],-.153,'gather',1)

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
    loop=[(.576+.111*cos(a),.022+.039*sin(a),1.245+.063*sin(a)) for a in [i*tau/48 for i in range(49)]]
    e.pipe('neck band',loop,.022,'wine silk',4)
    e.pipe('turned edge',[(x,y-.019,z+.007) for x,y,z in loop[:25]],.006,'knot',4)
    e.soft_loft('tie knot',[blade(*row) for row in [(1.103,.042,-.048,0),(1.13,.054,-.057,0),
                 (1.203,.094,-.056,0),(1.225,.079,-.036,0)]],'knot',5)
    for ob in e.k.col.objects:
        if ob.get('part_label') in (3,4,5):
            ob.data.transform(Matrix.Translation((.804,0,.0)) @ Matrix.Rotation(-.091,4,'Y') @ Matrix.Translation((-.576,0,0)))
        else:
            ob.data.transform(Matrix.Rotation(.079,4,'Y'))
    return finish_outfit(e,'Bias-cut emerald satin gown with a scalloped train and knotted burgundy silk tie',[])


def build_thermoplastic():
    e=MarketGoods('thermoplastic',10)
    supply_paint(e,'resin','587691','8ba7bb','c0cdd4')
    supply_paint(e,'gloss','fff5e0')
    supply_paint(e,'closure','36516b','67849a','bacdda')
    supply_paint(e,'inside','516d83','819cb0','c6d4df')
    supply_paint(e,'blue resin','064273','1476ac','51afe2')
    # Recessed mould lines between broad ribs on a blow-moulded bottle.
    x,y=-.506,.134
    profile=[(0,.034),(.211,.034),(.269,.048),(.289,.089)]
    for z in (.32,.515,.71,.905):
        profile.extend([(.296,z-.045),(.286,z-.022),(.269,z-.011),
                        (.269,z+.009),(.29,z+.018),(.296,z+.039)])
        e.ring('rib edge',(x,y,z+.017),(0,0,1),.265,.291,.019,'gloss',1)
    profile.extend([(.289,.975),(.269,1.013),(.16,1.153),(.13,1.198),(.13,1.236),(0,1.236)])
    bottle=e.spin((x,y),profile,'resin',1)
    e.hosts.append(bottle.name)
    for a in (-2.39,-1.96):
        for z,h in [(.112,.178),(.351,.134),(.548,.132),(.739,.131)]:
            e.rod((x+.294*cos(a),y+.294*sin(a),z),(x+.294*cos(a),y+.294*sin(a),z+h),
                  .011 if a<-2 else .023,'gloss',1)
    e.pipe('shoulder reflection',[(x-.48*r,y-.887*r,z) for r,z in profile[-7:-1]],.022,'gloss',1)
    e.pin('closure',(x,y,1.285),.162,.147,'closure',2,n=56)
    e.ring('tamper band',(x,y,1.204),(0,0,1),.122,.167,.033,'closure',2)
    e.pin('cap top',(x,y,1.355),.151,.013,'gloss',2,n=48)
    for i in range(16):
        a=i*tau/16
        e.pin('cap rib',(x+.161*cos(a),y+.161*sin(a),1.291),.008,.109,'gloss',2,n=10)
    # Hollow pipe. The far inner wall is visible through the cut end.
    axis=Vector((.812,-.574,-.079)).normalized()
    end=Vector((.681,-.25,.32))
    length=.951
    tube=e.ring('pipe',end-axis*length/2,axis,.228,.278,length,'resin',3)
    e.hosts.append(tube.name)
    tube.data.materials.append(e.mat('inside'))
    for face in tube.data.polygons:
        if (face.center-end).dot(face.normal)<-.12 and abs(face.normal.dot(axis))<.1:
            face.material_index=1
    e.ring('cut rim',end,axis,.222,.281,.021,'gloss',3)
    e.ring('inner bevel',end-axis*.008,axis,.211,.228,.023,'char',3)
    side=axis.cross(Vector((0,0,1))).normalized()
    up=side.cross(axis).normalized()
    for a,r in [(.78,.026),(.05,.011)]:
        start=end+.276*(side*cos(a)+up*sin(a))
        e.rod(start-axis*.067,start-axis*.93,r,'gloss',3)
    # Tipped pellets behind two rows of loose granules.
    for j,(xx,zz,tilt) in enumerate([
            (-.108,.347,-.24),(.094,.348,.31),(-.252,.281,-.44),(.228,.296,-.15),
            (-.047,.242,.39),(.107,.242,-.39),(-.357,.149,.17),(-.212,.174,-.15),
            (.002,.166,.04),(.154,.138,.33),(.297,.17,-.24),(.463,.141,-.04),
            (-.464,.081,.02),(-.299,.027,0),(-.123,.073,-.23),(.076,.033,.08),(.274,.067,0)]):
        prior=set(e.k.col.objects)
        tag=4+j%5
        e.spin((0,0),[(0,-.051),(.074,-.051),(.092,-.045),(.092,.037),(.081,.049),(0,.049)],'blue resin',tag)
        e.pin('flat cut',(0,0,.049),.079,.009,'blue resin',tag,n=32)
        e.rod((-.041,-.082,-.036),(-.041,-.082,.035),.009,'ice',tag)
        e.layout(prior,(0,0,0),.18+.095*cos(j*1.7),'X')
        e.layout(prior,(xx*.955,-.554-.061*j,zz*.739+.044),tilt,'Y')
    return e.done('Ribbed bottle, hollow pale pipe and loose blue thermoplastic pellets',[])


def build_thermoset_plastic():
    e=MarketGoods('thermoset_plastic',17)
    supply_paint(e,'bakelite','22171a','42241f','63341e')
    supply_paint(e,'glaze','ecb482','ffd4aa','fff1db')
    supply_paint(e,'moulding','152532','32404b','53616b')
    supply_paint(e,'edge','9f8e7b','c9bba2','eee4ce')
    supply_paint(e,'hat','d48803','fba900','ffcb00')
    # Ribbed helmet with a projecting peak. Keep the underside flat.
    prev=set(e.k.col.objects)
    e.spin((0,0),[(0,.004),(.44,.004),(.51,.033),(.518,.081),(.496,.235),
        (.46,.339),(.401,.433),(.321,.506),(.212,.569),(.13,.586),(0,.597)],'hat',1)
    e.loft('peak',[[(w*cos(a),w*sin(a)*(1+.44*max(0,-sin(a))**2),z)
            for a in [tau*j/80 for j in range(80)]] for w,z in
            [(.54,.011),(.569,.024),(.569,.045),(.53,.069)]],'hat',1)
    for x in (-.143,.143):
        e.pipe('moulded rib',[(x,.495*sin(a),.073+.506*cos(a)) for a in
                   [k*.049 for k in range(-32,33)]],.024,'amber',1)
    e.pipe('crown glint',[(-.299,.417*sin(a),.096+.387*cos(a)) for a in
                   [k*.048 for k in range(-27,-6)]],.029,'glaze',1)
    for ob in set(e.k.col.objects)-prev:
        ob.data.transform(Matrix.Translation((-.246,1.067,.482)) @
                          Matrix.Rotation(-.748,4,'Z') @ Matrix.Rotation(.163,4,'X'))
    # Deep tapered case with a sloping front panel and recessed rotary dial.
    prev=set(e.k.col.objects)
    def case(z,w,d,y):
        return [(w*x,y+d*v,z) for x,v in [(-.88,-1),(.88,-1),(1,-.826),(1,.8),
                (.88,1),(-.88,1),(-1,.8),(-1,-.826)]]
    e.loft('plinth',[case(*r) for r in [(.018,.485,.39,0),(.049,.516,.412,0),
        (.082,.51,.411,0),(.239,.47,.374,.016),(.256,.46,.36,.02)]],'bakelite',3)
    e.loft('dial case',[case(*r) for r in [(.24,.465,.373,.019),(.28,.391,.318,.043),
        (.53,.217,.175,.104),(.605,.208,.119,.119)]],'bakelite',3)
    e.rod((-.438,-.359,.244),(.408,-.359,.244),.009,'glaze',3)
    for s in (-1,1):
        e.block('cradle',(s*.184,.114,.622),(.092,.204,.191),'bakelite',3,.026)
        e.block('foot',(s*.414,-.297,.021),(.103,.105,.054),'char',3,.011)
        e.pipe('edge highlight',[(s*.418,-.335,.248),(s*.302,-.237,.339),
                (s*.208,-.075,.516)],.007,'glaze',3)
    receiver=[(.413*sin(a),.128,.584+.181*cos(a)) for a in [(j-15)*.104 for j in range(31)]]
    stick(e,'handset',receiver,[.067+.043*(abs(j-15)/15)**4 for j in range(31)],'bakelite',4,sides=36)
    e.pipe('handle glint',[(x,y-.045,z+.048) for x,y,z in receiver[4:16]],.011,'glaze',4)
    for s in (-1,1):
        start=set(e.k.col.objects)
        e.spin((0,0),[(0,-.087),(.13,-.087),(.156,-.062),(.156,.039),(.114,.112),(0,.15)],'bakelite',4)
        e.ring('receiver seam',(0,0,.012),(0,0,1),.149,.159,.009,'pearl',4)
        for ob in set(e.k.col.objects)-start:
            ob.data.transform(Matrix.Translation((s*.421,.13,.546)) @ Matrix.Rotation(-s*.309,4,'Y'))
    start=set(e.k.col.objects)
    e.pin('bezel',(0,0,0),.225,.081,'char',5,n=64)
    e.pin('dial',(0,0,.042),.206,.023,'paper',5,n=64)
    e.pin('hub',(0,0,.059),.093,.027,'bakelite',5,n=48)
    e.pin('inset',(0,0,.076),.078,.012,'paper',5,n=48)
    for j in range(10):
        a=.207+.551*j
        e.pin('finger hole',(.154*cos(a),.154*sin(a),.054),.033,.012,'bakelite',5,n=24)
    for ob in set(e.k.col.objects)-start:
        ob.data.transform(Matrix.Translation((0,-.209,.407)) @ Matrix.Rotation(.733,4,'X'))
    e.pipe('cord',[(-.52,.031,.561),(-.569,-.176,.553),(-.629,-.276,.482),
            (-.602,-.231,.41),(-.521,-.163,.353),(-.416,-.1,.311),(-.359,-.079,.266)],.021,'bakelite',4)
    e.rod((.116,-.372,.387),(.179,-.361,.311),.013,'char',5)
    e.layout(prev,(.246,-.123,.134),.11)
    # The terminal housing fills the space below the helmet brim.
    prev=set(e.k.col.objects)
    e.block('housing',(0,0,.208),(.579,.28,.388),'moulding',6,.046)
    e.block('recess',(0,-.149,.21),(.503,.021,.316),'char',6,.024)
    for s in (-1,1):
        e.ring('lug',(s*.321,-.049,.197),(0,1,0),.038,.084,.076,'moulding',6)
        e.rod((s*.088,-.174,.062),(s*.088,-.174,.349),.009,'edge',6)
        e.rod((s*.246,-.158,.069),(s*.246,-.158,.344),.008,'edge',6)
    for x in (-.16,0,.16):
        e.block('contact',(x,-.189,.221),(.018,.083,.074),'edge',6,.004)
    e.block('bridge',(0,-.184,.174),(.491,.061,.031),'slate',6,.005)
    for ob in set(e.k.col.objects)-prev:
        ob.data.transform(Matrix.Translation((-.456,-.629,-.115)) @ Matrix.Rotation(.512,4,'Z') @ Matrix.Scale(1.205,4))
    return e.done('Peaked hard hat, Bakelite rotary phone and terminal housing',[3,4])
