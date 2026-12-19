"""Civil and field equipment silhouettes and distinct cases for oversized kit."""
from math import cos, sin, tau, pi


def build_melee_weapons():
    e=MarketGoods('melee_weapons',11)
    v=Vector((.095,0,.111))
    p=Vector((-.596,.096,.054))
    e.rod(p,p+10*v,.065,'umber',1)
    for i in range(7): e.rod(p+1.42*i*v,p+(1.42*i+.176)*v,.067,'paper',1)
    e.oval(p+10*v,(.222,.204,.221),'slate',2)
    for j in range(9):
        e.oval(p+10*v+Vector((.186*sin(j*2.4),-.176*cos(3.13*j),.127*cos(j*2.4))),(.074,)*3,'slate',2)
    e.pipe('bar',[(-.746,-.094,1.015),(-.636,-.094,1.228),(-.54,-.094,1.255),
                  (-.452,-.094,1.2),(.462,-.094,.119),(.557,-.094,.054),(.662,-.094,.11),(.728,-.094,.292)],.054,'slate',3)
    if e.small: e.layout(set(),(0,0,0),-pi/2,'X')
    return e.done('Crossed hooked bar and stone club')


def build_broken_ranged_weapons():
    e=MarketGoods('broken_ranged_weapons',18)
    for x,z,length,w in [(-.461,.263,.722,.223),(.328,.776,.539,.133)]:
        prior=set(e.k.col.objects)
        e.block('stock',(0,0,0),(length,.145,w),'umber',1,.046)
        e.block('trim',(-.47*length,0,0),(.048,.154,w+.032),'slate',2,.012)
        e.rod((-.041,-.07,.033),(.226,-.07,.026),.017,'husk',1)
        if not e.small:
            for j in range(3):
                e.pin('fastener',(-.41*length+j*.038,-.075,.007),.012,.016,'pearl',1,'Y',12)
            if x<0:
                e.loft('flared butt', [[(u,-.069,-v),(u,.069,-v),(u,.069,.089),(u,-.069,.089)]
                    for u,v in [(-.342,.218),(-.267,.203),(-.085,.123),(.061,.061)]],'umber',1)
                e.rod((-.341,0,-.217),(-.341,0,.093),.043,'slate',2)
                for j in range(4):
                    e.rod((.28,-.01,-.073+j*.048),(.471-.039*(j%3),-.01,-.088+j*.054),.019,'pearl',1,6)
                e.pipe('worn grain',[(-.298,-.076,-.123),(-.182,-.076,-.086),(.093,-.076,-.03)],.008,'husk',1)
            else:
                e.rod((-.262,0,.098),(.473,0,.098),.052,'slate',2)
                e.rod((.393,0,.098),(.454,0,.098),.064,'char',2)
                for u in [.074,.166]:
                    e.block('strap',(u,0,.036),(.032,.161,.222),'char',2,.008)
        e.layout(prior,(x,0,z),-.55,'Y')
    e.pipe('broken_limb',[(-.698,.1,.987),(-.401,.1,1.114),(-.227,.1,1.134),(.054,.1,1.123)],.046,'husk',3)
    e.pipe('string',[(-.699,.1,.986),(-.31,.1,.877),(-.113,.1,.543),(.328,.1,.352),(.207,.1,.214),(.059,.1,.214)],.012,'char',4)
    e.pipe('tip',[(.227,.102,1.113),(.511,.101,1.048),(.661,.101,.902)],.05,'umber',3)
    if not e.small:
        for s in [-1,1]:
            e.rod((.117+s*.055,.101,1.136),(.117+s*.016,.101,1.11),.023,'pearl',3,7)
            for j in range(5):
                x=.138+s*(.154+.021*j)
                e.rod((x,.101,1.067-.26*(abs(x-.138)-.146)),(x,.101,1.169-.26*(abs(x-.138)-.146)),.009,'umber',3)
        e.pipe('dangling string',[(.659,.101,.907),(.716,.101,.836),(.703,.101,.742),(.619,.101,.674)],.01,'char',4)
    e.pipe('trigger',[(-.201,0,.441),(-.093,0,.364),(.017,0,.38),(.059,0,.549)],.025,'char',5)
    if e.small: e.layout(set(),(0,0,0),-pi/2,'X')
    return e.done('Split wooden stock and snapped bow with dangling string')


def build_munitions():
    e=MarketGoods('munitions',14,20)
    supply_paint(e,'olive paint','273122','525537','767947')
    supply_paint(e,'lip','303527','707344','aea366')
    supply_paint(e,'stencil','efa826')
    supply_paint(e,'light','ffdc94')
    supply_paint(e,'brass','7f491b','d19836','fed67b')
    supply_paint(e,'copper','341e1c','683727','995033')
    e.block('olive tin',(0,0,.461),(1.182,.576,.711),'olive paint',1,.069,True)
    e.block('rolled seam',(0,0,.813),(1.243,.634,.071),'lip',2,.028)
    e.block('lid',(0,0,.894),(1.215,.625,.132),'olive paint',3,.049,True)
    e.rod((-.542,-.305,.932),(.536,-.305,.932),.007,'light',3)
    e.loft('corner flash',[[(-.54,y,.754),(-.325,y,.754),(-.54,y,.485)]
              for y in (-.291,-.287)],'light',1)
    # Solid two-round stencil printed on the front of the case.
    for s in (-1,1):
        x=.105*s
        e.block('stripe',(x,-.29,.289),(.156,.005,.032),'stencil',1,.002)
        e.block('print',(x,-.29,.43),(.136,.005,.228),'stencil',1,.002)
        outline=[(x+.066*cos(a),.56+.159*sin(a)) for a in (i*tau/40 for i in range(21))]
        e.loft('print tip',[[(u,y,z) for u,z in outline] for y in (-.293,-.287)],'stencil',1)
        e.block('foot',(s*.291,0,.978),(.163,.163,.067),'lip',4,.012)
    pts=[(-.295,1.00),(-.294,1.11),(-.286,1.15),(-.26,1.179),(-.218,1.19),
                      (.218,1.19),(.26,1.179),(.286,1.15),(.294,1.11),(.295,1.00)]
    e.pipe('folding handle',[(x,0,z) for x,z in pts],.052,'olive paint',4)
    e.pipe('handle glint',[(x,-.037,z+.034) for x,z in pts[2:-2]],.009,'light',4)
    for i,(x,y,angle) in enumerate([(-.459,-.393,-.374),(-.538,-.685,-.153),(.301,-.858,-2.27)]):
        prior=set(e.k.col.objects)
        tag=5+i
        shell=e.spin((0,0),[(0,0),(.096,0),(.105,.012),(.105,.035),(.086,.042),
                  (.087,.059),(.098,.067),(.097,.329),(.092,.347),(0,.347)],'brass',tag)
        e.hosts.append(shell.name)
        e.ring('rim',(0,0,.043),(0,0,1),.077,.094,.016,'copper',tag)
        e.spin((0,0),[(0,.339),(.09,.339),(.085,.401),(.067,.456),(.038,.51),
              (.018,.532),(0,.537)],'copper',8+i)
        e.rod((-.076,-.061,.068),(-.076,-.061,.319),.008,'light',tag)
        e.layout(prior,(0,0,0),pi/2,'Y')
        e.layout(prior,(x,y,.174 if i==0 else .106),angle)
    return e.done('Olive tin with a paired gold stencil and three loose brass rounds',[])


def build_large_munitions():
    e=MarketGoods('large_munitions',19,-25)
    e.block('case',(0,0,.261),(1.445,.581,.506),'khaki',1,.023)
    for i in range(3):
        e.block('plank',(0,(i-1)*.198,.547),(1.467,.192,.074),'paper',2+i,.009)
        e.block('front',(0,-.293,.086+.169*i),(1.43,.028,.163),'khaki',5+i,.007)
    for x in (-.573,.573):
        for y in (-.302,.302):
            e.block('strap',(x,y,.296),(.104,.045,.592),'slate',8,.008)
            for z in (.062,.462): e.pin('rivet',(x,y-.023,z),.015,.015,'char',8,'Y')
        e.block('tie',(x,0,.595),(.106,.643,.036),'slate',8,.006)
    prior=set(e.k.col.objects)
    e.rod((-.24,-.316,.166),(.13,-.316,.328),.074,'golden',9)
    e.oval((.133,-.316,.329),(.071,.069,.129),'golden',9,1.16,.42)
    for ob in set(e.k.col.objects)-prior:
        ob.data.transform(Matrix.Translation((0,-.31,0)) @ Matrix.Diagonal((1,.046,1,1)))
    return e.done('Long wooden case with reinforced corners and gold stencil')


def build_optics():
    e=MarketGoods('optics',15,23)
    supply_paint(e,'enamel ivory','947d69','d4bfa1','ffecd1')
    supply_paint(e,'arm teal','193947','346370','5d999c')
    supply_paint(e,'black steel','111f2b','2f4050','566775')
    supply_paint(e,'plating','5a5149','af9b82','efdfbe')
    supply_paint(e,'gleam','fff0cf')
    supply_paint(e,'coated rim','225560','619c9e','aed6c3')
    # Inclined foot and bowed cast frame with a narrow enamel highlight.
    for x in (.019,.536):
        for y in (-.202,.211):
            e.pin('rubber foot',(x,y,.037),.048,.051,'black steel',1,n=28)
    e.block('base',(.279,0,.092),(.691,.55,.09),'arm teal',1,.034,True)
    e.loft('cover',[[(.279+w*x,d*y,z) for x,y in [(-.94,-1),(.94,-1),(1,-.91),(1,.91),
               (.94,1),(-.94,1),(-1,.91),(-1,-.91)]] for z,w,d in
               [(.125,.34,.27),(.155,.34,.27),(.203,.301,.236)]],'enamel ivory',1)
    outside=[(.411,.192),(.417,.54)]+[(.177+.24*cos(a),.614+.24*sin(a))
                                    for a in (k*tau/96 for k in range(25))]
    inside=[(.177+.452*cos(a),.614+.452*sin(a)) for a in (k*tau/96 for k in range(24,-1,-1))]
    profile=outside+inside+[(.629,.444),(.536,.228),(.526,.192)]
    frame=e.loft('curved frame',[[(x,y,z) for x,z in profile] for y in (-.115,.115)],'arm teal',2)
    e.hosts.append(frame.name)
    e.pipe('enamel edge',[(x-.009,-.116,z-.012) for x,z in inside[:-1]],.008,'gleam',2)
    e.block('stage',(.143,-.02,.473),(.598,.412,.086),'black steel',3,.017)
    e.block('stage bevel',(.143,-.02,.516),(.606,.416,.012),'slate',3,.004)
    e.pin('aperture',(.044,-.035,.526),.071,.01,'char',3,n=48)
    e.pin('diaphragm',(.044,-.035,.408),.108,.056,'black steel',3,n=48)
    # Large knurled focus wheel and flush centre cap.
    wheel=set(e.k.col.objects)
    e.pin('wheel',(.537,-.157,.353),.126,.195,'black steel',4,'Y',48)
    for j in range(24):
        a=j*tau/24
        e.pin('groove',(.537+.123*sin(a),-.183,.353+.123*cos(a)),.008,.127,'slate',4,'Y',8)
    e.pin('focus cap',(.537,-.258,.353),.098,.021,'gleam',4,'Y',56)
    for ob in set(e.k.col.objects)-wheel:
        ob.data.transform(Matrix.Translation((.527,0,.353)) @ Matrix.Rotation(1.395,4,'Z') @
                          Matrix.Translation((-.537,0,-.353)))
    prior=set(e.k.col.objects)
    # Two short objectives fan out below a rotating nosepiece.
    for sign in (-1,1):
        a=Vector((sign*.086,0,-.018))
        d=Vector((sign*.339,0,-.94))
        e.rod(a,a+d*.172,.056,'plating',5)
        for h in (.097,.161):
            e.rod(a+d*h,a+d*(h+.019),.061,'black steel',5)
        e.rod(a+d*.178,a+d*.187,.042,'coated rim',5)
    e.pin('turret',(0,0,.012),.171,.066,'arm teal',6,n=56)
    e.pin('neck',(0,0,.073),.126,.061,'black steel',6,n=56)
    e.layout(prior,(.058,0,.807),.124,'Y')
    e.loft('prism body',[[(x,y,z) for x,z in [(-.13,.881),(.219,.881),(.219,1.061),
                   (.092,1.132),(-.131,.979)]] for y in (-.138,.138)],'enamel ivory',7)
    e.rod((.01,-.14,.897),(.01,-.14,.975),.008,'gleam',7)
    e.rod((.01,-.14,.975),(.168,-.14,1.075),.008,'gleam',7)
    e.rod((-.125,-.141,.978),(.09,-.141,1.129),.009,'gleam',7)
    prior=set(e.k.col.objects)
    e.pin('ocular',(0,0,.142),.091,.272,'black steel',8,n=48)
    e.pin('mount',(0,0,.033),.117,.086,'arm teal',8,n=48)
    e.pin('eye cup',(0,0,.282),.104,.042,'black steel',8,n=48)
    e.ring('eyepiece',(0,0,.305),(0,0,1),.073,.098,.009,'gleam',8)
    e.pin('glass',(0,0,.304),.067,.012,'char',8,n=48)
    e.layout(prior,(.134,0,1.111),.493,'Y')
    # Coated biconvex lens. Reflections follow the surface and taper at each end.
    prior=set(e.k.col.objects)
    alloy_finish(e,'lens tint','baddcf 95c9bf 69a5a7 417d88 88c1bc cbe1cf'.split())
    r=.426
    glass=e.spin((0,0),[(0,-.127),(.253,-.116),(.402,-.076),(r,-.057),(r,.048),
                        (.413,.072),(.351,.088),(.217,.12),(0,.14)],'lens tint',9)
    e.hosts.append(glass.name)
    for z in (-.049,.056):
        e.ring('edge',(0,0,z),(0,0,1),r-.018,r+.003,.012,'coated rim',10)
    for a,b,rad,width in [(1.026,3.064,.367,.036),(1.758,2.716,.307,.009),(4.51,6.372,.371,.021)]:
        crescent=[]
        for i in range(33):
            t=(i+.1)/32.2
            u=a+(b-a)*t
            w=width*sin(pi*t)
            crescent.append([(rr*cos(u),rr*sin(u),.148-.366*rr*rr+offset)
                             for rr,offset in [(rad-w,0),(rad+w,0),(rad+w,.003),(rad-w,.003)]])
        e.loft('reflection',crescent,'gleam',9)
    e.layout(prior,(0,0,0),1.132,'X')
    e.layout(prior,(-.283,-.488,.327),-.358,'Z')
    return e.done('Coated convex lens beside a twin-objective microscope with a curved stand',[])
