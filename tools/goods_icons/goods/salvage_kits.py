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
    e=MarketGoods('munitions',19,22)
    e.block('case',(0,0,.327),(.877,.453,.642),'khaki',1,.034)
    e.block('lid',(0,0,.689),(.961,.498,.109),'khaki',2,.034)
    e.pipe('handle',[(-.218,0,.739),(-.218,0,.869),(.207,0,.869),(.207,0,.739)],.031,'slate',3)
    for s in [-1,1]:
        e.pin('stamp',(.108*s,-.232,.322),.047,.209,'golden',1)
        e.oval((.108*s,-.232,.428),(.045,.041,.094),'golden',1)
    for i in range(3):
        y=-.382-.176*i
        x=-.196+.12*i
        e.pin('case_brass',(x,y,.084),.08,.321,'golden',4+i,'X',36)
        e.oval((x+.171,y,.084),(.143,.078,.078),'umber',8+i,1.571,.257)
    for s in (-1,1):
        e.block('latch',(s*.339,-.239,.589),(.094,.051,.202),'slate',2,.014)
        e.pin('stud',(s*.339,-.269,.547),.018,.012,'ice',2,'Y',8)
    return e.done('Olive handled case and three brass rounds')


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
    e=MarketGoods('optics',17,22)
    e.block('base',(.213,0,.081),(.742,.508,.134),'ice',1,.046)
    e.pipe('frame',[(.213,0,.114),(.519,0,.316),(.522,0,.747),(.401,0,.881),(.117,0,.898)],.094,'enamel_teal',2)
    e.block('stage',(.179,-.043,.418),(.571,.362,.065),'slate',3,.012)
    e.rod((.014,0,.56),(.298,0,1.267),.103,'char',4)
    e.rod((.079,0,.691),(.204,0,.997),.174,'paper',5)
    e.pin('focus',(.519,-.112,.358),.113,.173,'slate',6,'Y')
    for r,t,i in [(.337,'paper',7),(.309,'enamel_teal',8)]:
        e.pin('lens',(-.277,-.39-.017*i,.337),r,.118,t,i,'Y',64)
    e.oval((-.31,-.599,.391),(.174,.038,.213),'ice',8,.43)
    e.pin('hub',(.519,-.204,.358),.072,.033,'ice',6,'Y')
    e.pin('screw',(.519,-.223,.358),.043,.012,'char',6,'Y',6)
    e.pin('slide',(.054,-.084,.458),.097,.018,'ice',3)
    return e.done('Microscope, focusing knob and coated lens')
