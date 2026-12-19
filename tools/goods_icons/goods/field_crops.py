"""Field crops. Show the growing plant on labels and harvested material in transit."""
from math import sin, cos, tau, pi


def bale(e,t,stalk=False):
    if stalk:
        for j in range(5):
            for k in range(7-j%2):
                y=(k-3+.5*(j%2))*.072
                z=j*.06+.036
                w=.39+.018*sin(5*j+k)
                e.rod((-w,y,z),(w,y,z),.036,'leaf' if k%3 else 'khaki',1,9)
                e.rod((w-.003,y,z),(w+.002,y,z),.031,'paper',2,9)
                for x in [-.32,.01,.293]: e.rod((x,y,z),(x+.012,y,z),.038,'husk',2,9)
    else:
        e.block('compressed',(0,0,.172),(.799,.529,.34),t,1,.041)
        for j in range(26):
            y=(j-13)*.019
            e.rod((-.39,y,.343),(.39,y+.013,.343),.008,t if j%3 else 'husk',1,7)
            for side in (-1,1):
                z=.028+j*.011
                e.rod((-.373,side*.264,z),(.373,side*.264,z+.01*sin(j)),.007,t if j%4 else 'khaki',1,6)
    half,high=(.25,.31) if stalk else (.267,.357)
    for x in (-.242,.242):
        for z in (.006,high): e.block('tie',(x,0,z),(.045,2*half+.012,.015),'umber',3)
        for y in (-half,half): e.block('tie',(x,y,high*.5),(.045,.013,high),'umber',3)
    return e.done('Double-bound harvest bundle')


def build_grasses():
    e=MarketGoods('grasses',10)
    if e.small: return bale(e,'khaki')
    for i,(x,z) in enumerate([(-.364,.907),(.178,1.175),(.626,.928),(.808,.567),(.7,.322),(.477,.132)]):
        leaf_blade(e,(-.607+i*.041,-.03*i,.008),(x,0,z),.102,.178+.021*i,'leaf',1+i)
    return e.done('Fan of freshly cut pasture blades')


def build_sugarcane():
    e=MarketGoods('sugarcane',27)
    if e.small: return bale(e,None,True)
    for j in range(2):
        p=Vector((-.758+.516*j,-.563,.196))
        v=Vector((1.195-.342*j,1.28-.405*j,.024)).normalized()
        w=.189-.046*j
        e.rod(p,p+v*(1.73-j*.543),w,'khaki',1+j,48)
        e.rod(p-v*.01,p,w*.93,'paper',3+j,48)
        for k in range(2-j):
            a=p+v*(.51+k*.583)
            e.rod(a,a+.081*v,w*1.08,'husk',5+k,40)
            e.rod(a+.012*v,a+.032*v,w*1.09,'golden',5+k,40)
    leaf_blade(e,(.391,.674,.337),(-.74,.323,.485),.062,-.382,'leaf',9)
    return e.done('Cut cane, two jointed lengths and leaf')


def build_sugar_beets():
    e=MarketGoods('sugar_beets',9)
    e.spin((0,0),[(0,0),(.021,.034),(.056,.139),(.117,.351),(.234,.639),(.319,.789),(.327,.887),(.274,.99),(.154,1.05),(0,1.05)],'paper',1)
    for i in range(5):
        w=.082+i*.045
        e.pipe('nick',[(-w,-.035,.235+i*.134),(-w*.83,-w*.527,.261+i*.134),(-.44*w,-w*.874,.264+i*.134)],.008,'husk',1)
    e.layout(set(),(.36,0,0),-.367,'Y')
    for i,(x,z) in enumerate([(-.709,1.059),(-.343,1.473),(.326,1.438),(.722,1.139)]):
        leaf_blade(e,(0,.041*i,.94),(x,0,z),.137,.193 if i>1 else -.163,'leaf',i+2,.16)
    return e.done('Pale tapered beet with clipped root hairs and crinkled leaves')


def build_legumes():
    e=MarketGoods('legumes',18)
    if e.small:
        loose_heap(e,['umber','scarlet','amber','husk'],.014,.008,.173)
        return e.done('Loose dry beans')
    supply_paint(e,'bean','621729','9d1b22','d53622')
    supply_paint(e,'pod','30421d','609123','a8bd2a')
    supply_paint(e,'pea','425c10','8faf18','cfda36')
    # A thick, split pod with curled lips and scallops at each seed.
    def pod(t,v,d=0):
        w = (.012+sin(pi*t)**.68)*(.959+.041*cos(8*pi*t+pi))
        return Vector((-.76+1.306*t,.187,.075+1.154*t))+Vector((-.197,.0,.217))*w*v+Vector((0,.172*w*(1-v*v)+d,0))
    e.loft('pod',[[pod(k/48,v/10,d) for d,steps in [(0,range(-10,11)),(.056,range(10,-11,-1))]
                   for v in steps] for k in range(49)],'pod',1)
    for j in range(4):
        centre=pod(.189+.211*j,0,-.156)
        e.oval(centre,(.165,.165,.165),'pea',2+j)
        e.oval(centre+Vector((-.059,-.081,.117)),(.053,.037,.028),'paper',2+j,-.576)
    for v in [-1,1]:
        e.pipe('seam',[pod(i/48,v,-.019) for i in range(49)],.022,'limegreen',6)
        e.pipe('valve',[pod(i/48,v*.79,-.082) for i in range(49)],.043,'pod',6)
    e.pipe('stem',[(.517,.194,1.209),(.558,.206,1.299),(.591,.206,1.356),(.658,.212,1.361)],.029,'pod',7)
    for x,z in [(.365,1.248),(.63,1.089),(.548,.972)]:
        leaf_blade(e,(.561,.101,1.269),(x,.046,z),.052,.029,'pod',7)
    for j in range(2):
        before=set(e.k.col.objects)
        # A rounded, slightly asymmetric kidney with a shallow concave hilum.
        rings=[]
        for k in range(49):
            a=(k/48-.5)*3.136
            u=sin(a)
            radius=cos(a)**.86*(1+.065*u)
            row=[]
            for i in range(48):
                b=i*tau/48
                notch=math.exp(-10*u*u)*max(0,-sin(b))**2
                row.append((.341*u,.166*radius*cos(b),.198*radius*sin(b)+.052*notch-.044*u*u))
            rings.append(row)
        e.soft_loft('kidney',rings,'bean',8+j,1)
        e.oval((0,-.157,-.026),(.081,.021,.023),'paper',8+j,-.06)
        e.oval((-.135,-.111,.109),(.082,.024,.019),'husk',8+j,-.224)
        e.pipe('hilum',[(-.053,-.176,-.029),(0,-.178,-.022),(.054,-.176,-.023)],.006,'husk',8+j)
        e.layout(before,(.017+.417*j,-.36+.246*j,.192+.111*j),-.174+.842*j,'Y')
    return e.done('Pod with curled seams and four garden peas over two kidney beans',[1,8,9])


def build_oilseed():
    e=MarketGoods('oilseed',15)
    if e.small:
        loose_heap(e,['char','slate','khaki','paper'],.011,.004,.148)
        return e.done('Loose striped sunflower seeds')
    for j in range(13):
        a=j*tau/13
        e.oval((.46*sin(a),.24,.659+.46*cos(a)),(.137,.081,.273),'golden',1+j%3,a,.39)
    e.oval((0,.085,.659),(.458,.195,.461),'umber',4)
    for j in range(32):
        r=.07*j**.5
        e.oval((r*sin(2.4*j),.081-.204*(1-(r/.46)**2)**.5,.659+r*cos(2.4*j)),(.042,.029,.048),'char',4,.74)
    for j,(x,y,z,a) in enumerate([(-.417,-.214,.414,.492),(.371,-.34,.374,-.816),(-.146,-.539,.143,1.733)]):
        prior=set(e.k.col.objects)
        e.oval((0,0,0),(.18,.153,.352),'char',5+j,0,.343)
        e.oval((0,-.133,0),(.039,.039,.244),'paper',5+j,0,.392)
        e.layout(prior,(x,y,z),a,'Y')
    return e.done('Sunflower head behind three striped oilseeds',[4])
