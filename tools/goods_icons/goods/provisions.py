"""Market supplies. Large silhouettes and grouped ink masks keep labels legible at HUD scale."""
from math import pi, tau, cos, sin
from mathutils import Matrix, Vector


class MarketGoods(Machine):
    def __init__(self, good, elevation=23, yaw=0):
        super().__init__(good, yaw, elevation)
        self.small = globals().get('RB_CARGO', False)
        for tone, stops in {
            'vein':'976b2b dcb354 f8db7c',
            'paper':'ae9278 ebd0aa fff0d4', 'milkwhite':'b5a698 f9e7d3 fffff4',
            'husk':'83512e cc8544 ffbe68', 'golden':'af5616 f49c12 ffdb59',
            'umber':'472016 873820 c16236', 'leaf':'15422c 437936 a6bf45',
            'limegreen':'647526 b3c528 f7ed75', 'khaki':'42381a 83702c b5a149',
            'scarlet':'721d20 b52d24 f85136', 'navy':'112437 294568 4876ac',
            'sky':'0774c2 16bcf0 92eeff', 'ice':'7998b3 c2d6e6 f1ffff',
            'rolled':'35485f 7992a8 b7c8d2', 'slate':'27323b 596471 9faeb3', 'char':'151826 232c39 38485a',
            'pearl':'946445 dfa673 ffe5a9', 'amber':'63250d af550e ffad25'
        }.items():
            supply_paint(self,tone,*stops.split())

    def oval(self,c,r,t,i,tilt=0,taper=0,name='oval'):
        n=10 if self.small else 40
        rings=[]
        for j in range(n//2+1):
            a=(j/(n//2)-.5)*3.10
            w=cos(a)*(1-taper*sin(a))
            rings.append([Vector(c)+Matrix.Rotation(tilt,3,'Y') @
                          Vector((r[0]*w*cos(tau*k/n),r[1]*w*sin(tau*k/n),r[2]*sin(a))) for k in range(n)])
        ob=self.loft(name,rings,t,i)
        for f in ob.data.polygons: f.use_smooth=True
        return ob

    def spin(self,xy,profile,t,i):
        return self.part(pw_lathe_z(self.k,'turned',profile,self.mat(t),xy,16 if self.small else 64),i)

    def rod(self,a,b,w,t,i,n=24):
        v=Vector(b)-Vector(a)
        ob=self.pin('rod',(0,0,0),w,v.length,t,i,n=n)
        ob.data.transform(Matrix.Translation(Vector(a)+v*.5) @ v.to_track_quat('Z','Y').to_matrix().to_4x4())
        return ob

    def layout(self,previous,translation,angle,axis='Z'):
        for ob in set(self.k.col.objects)-previous:
            ob.data.transform(Matrix.Translation(translation) @ Matrix.Rotation(angle,4,axis))

    def done(self,description,labels=(1,)):
        parts=list(self.k.col.objects)
        base=min(v.co.z for ob in parts for v in ob.data.vertices)
        for ob in parts: ob.data.transform(Matrix.Translation((0,0,-base)))
        if not self.hosts: self.hosts.append(parts[0].name)
        return finish_biomass(self,description,list(labels))


def build_eggs():
    e=MarketGoods('eggs',15)
    for i,(x,y,z,a,t) in enumerate([(0,.28,.61,.42,'umber'),(-.35,-.12,.37,1.04,'husk'),(.23,-.4,.495,.41,'paper')]):
        e.oval((x,y,z),(.369,.37,.54),t,1+i,a,.147,'shell')
    return e.done('Three eggs with distinct shell tones',[1,2,3])


def build_honey():
    e=MarketGoods('honey',24)
    for j in range(-1,2):
        for k in range(-1,2):
            if abs(j+k)>1: continue
            x=.363*j
            y=.419*(k+j*.5)
            for l in range(6):
                def corner(a,r): return Vector((x+r*cos(a*pi/3),y+r*sin(a*pi/3),0))
                e.loft('wax',[[corner(a,r)+Vector((0,0,z)) for a,r in [(l,.172),(l,.245),(l+1,.245),(l+1,.172)]] for z in [0,.52]],'golden',1)
            e.pin('nectar',(x,y,.179),.178,.35,'amber',1,n=6)
    e.layout(set(),(-.05,.22,.393),.55,'X')
    a,b=Vector((-.38,-.65,.19)),Vector((.79,.146,.29))
    v=(b-a).normalized()
    e.rod(a,b,.056,'husk',3)
    e.oval(b,(.072,)*3,'husk',3)
    for j,r in enumerate([.134,.175,.194,.184,.154,.12]):
        p=a+v*j*.081
        e.rod(p,p+v*.056,r,'husk',4+j,40)
    e.oval((-.213,-.776,.1),(.042,.042,.115),'golden',11)
    return e.done('Filled honeycomb and grooved wooden dipper')


def frost_mark(e):
    for j in range(6):
        a=tau*j/6+pi/2
        v=Vector((cos(a),0,sin(a)))
        p=Vector((.95 if e.good=="frozen_raw_food" else .695,-.04,.535))
        e.rod(p,p+v*.31,.031,'sky',14)
        for sign in [-1,1]:
            e.rod(p+v*.15,p+v*.15+.139*Vector((cos(a+sign*.83),0,sin(a+sign*.83))),.026,'sky',14)


def build_frozen_raw_food():
    e=MarketGoods('frozen_raw_food',20)
    e.rod((-.59,.21,.1),(-.61,.24,.66),.093,'limegreen',1)
    for j in range(7):
        p=(-.61+.292*cos(tau*j/7),.2+.218*sin(tau*j/7),.61+.087*sin(j*4))
        e.rod((-.59,.21,.26),p,.042,'limegreen',1)
        e.oval(p,(.205,.17,.176),'leaf',2)
    e.oval((-.61,.21,.789),(.25,.236,.196),'leaf',2)
    e.spin((.14,.154),[(0,0),(.165,.023),(.245,.063),(.306,.146),(.322,.221),(.317,.307),(.274,.412),(.192,.536),(.153,.665),(.114,.746),(.076,.772),(0,.773)],'golden',3)
    e.rod((.14,.157,.73),(.193,.144,.94),.023,'umber',4)
    leaf_blade(e,(.181,.14,.908),(.534,.127,.91),.08,.045,'leaf',5)
    for i,(w,z,t) in enumerate([(.473,.123,'scarlet'),(.462,.208,'milkwhite'),(.433,.237,'scarlet')]):
        ob=e.oval((-.386,-.36,z),(w,w*.83,.125 if not i else .069),t,6)
    e.pipe('marbling',[(-.726,-.51,.265),(-.539,-.432,.303),(-.316,-.46,.302),(-.156,-.278,.289)],.016,'paper',6)
    e.pipe('fat',[(-.715+.031*j,-.462+.082*sin(j*.307),.291+.016*sin(pi*j/21)) for j in range(22)],.016,'milkwhite',6)
    frost_mark(e)
    return e.done('Broccoli, pear and steak with a blue ice crystal',[2,3,6])


def build_frozen_cooked_food():
    e=MarketGoods('frozen_cooked_food',28)
    for i,(x,y,z,r,t) in enumerate([(-.15,.28,.26,.443,'navy'),(-.72,-.23,0,.419,'paper')]):
        e.spin((x,y),[(0,z),(r*.45,z),(r*.91,z+.23),(r,z+.367),(r*.916,z+.366),(r*.82,z+.218),(0,z+.13)],t,i+1)
        e.pin('soup',(x,y,z+.274),r*.898,.08,'amber' if not i else 'golden',i+1,n=56)
    for j in range(8):
        a=j*tau/8
        e.oval((-.72+.224*cos(a),-.23+.18*sin(a),.36),(.112,.084,.067),'golden',3,a)
    for j in range(5):
        e.pipe('noodle',[(-.967+.024*k,-.368+j*.065+.036*sin(k*.83+j),.418+.024*cos(k*.83+j)) for k in range(21)],.027,'pearl',3)
    e.oval((-.72,-.23,.453),(.19,.124,.093),'scarlet',4)
    for i in range(2):
        p=Vector((-.65+i*.357,-.82,.112))
        v=Vector((.653,.844,0))
        e.rod(p,p+v*1.09,.018,'husk',5)
        for j,t in enumerate(['umber','husk','scarlet','leaf','umber']):
            e.block('skewer',p+(.197+j*.17)*v,(.193,.196,.187),t,6+j,.048)
    frost_mark(e)
    return e.done('Soup, pasta and grilled skewers with ice crystal',[1,5,6])


def build_rations():
    e=MarketGoods('rations',25)
    e.block('parcel',(0,0,.403),(1.28,.471,.8),'husk',1,.085)
    e.block('fold',(0,-.227,.66),(1.23,.054,.243),'pearl',2,.025)
    e.block('strap',(0,0,.407),(.281,.52,.811),'khaki',3,.017)
    e.layout(set(),(-.12,.275,.004),.246)
    for j in range(2):
        prior=set(e.k.col.objects)
        e.block('cracker',(0,0,.102),(.625,.425,.2),'pearl',4+j,.037)
        for x in (-.18,0,.18):
            for y in (-.09,.09): e.pin('dimple',(x,y,.201),.026,.004,'umber',4+j)
        e.layout(prior,(-.475,-.361,.204*j),.49-.19*j)
    x,y=.341,-.299
    e.pin('tin',(x,y,.202),.394,.391,'khaki',7,n=64)
    e.ring('rim',(x,y,.413),(0,0,1),.358,.406,.054,'paper',8)
    for i in range(5):
        a=i*tau/5
        e.oval((x+.18*cos(a),y+.18*sin(a),.413),(.119,.143,.085),['umber','amber','husk'][i%3],9+i)
    return e.done('Strapped field parcel, twin crackers and open ration tin',[1,7])


def build_tea_and_coffee():
    e=MarketGoods('tea_and_coffee',26)
    e.spin((0,0),[(0,0),(.23,0),(.272,.041),(.269,.08),(.416,.179),(.509,.401),(.543,.648),(.523,.661),(.491,.638),(.46,.489),(0,.186)],'paper',1)
    e.pin('tea',(0,0,.561),.501,.055,'amber',2,n=64)
    e.pipe('handle',[(.466+.293*sin(j*pi/22),0,.358+.197*cos(j*pi/22)+.069*sin(j*pi/22)) for j in range(25)],.043,'paper',1)
    for i in range(12):
        x=.59*cos(i*2.4)
        y=-.44-.145*sin(i*2.4)
        e.oval((x,y,.074),(.089,.066,.068),'umber',3+i,.3)
        e.pipe('cleft',[(x+.061*t,y+.014*sin(3*t),.141-.019*t*t) for t in [-1,-.5,0,.5,1]],.008,'husk',3+i)
    for x,z in [(-.931,.946),(-.599,1.16),(-.138,1.124)]:
        leaf_blade(e,(-.465,.292,.448),(x,.263,z),.122,.074,'leaf',3,.1)
    e.oval((0,0,.598),(.136,.071,.01),'leaf',4)
    return e.done('Tea cup with three leaves and split coffee beans')


def build_yeast():
    e=MarketGoods('yeast',19)
    e.block('sachet',(0,0,.452),(.709,.154,.905),'scarlet',1,.05)
    e.block('label',(0,-.069,.474),(.704,.04,.539),'paper',2,.018)
    for x,z in [(-.12,.409),(.039,.576),(.113,.363)]:
        e.oval((x,-.089,z),(.087,.017,.112),'pearl',3,-.78)
        e.oval((x+.087,-.089,z+.075),(.039,.018,.038),'pearl',3)
    for i in range(13): e.block('seal',((i-6)*.053,0,.895),(.042,.096,.086),'paper',4,.012)
    e.layout(set(),(.263,.143,.082),-.213,'Y')
    for i in range(47):
        a=i*2.4
        r=.043*(i**.5)
        e.oval((.39+r*cos(a),-.251+r*sin(a),.165-.49*r),(.031,.029,.022),'husk' if i%3 else 'paper',5)
    prior=set(e.k.col.objects)
    e.block('wrapper',(0,0,.012),(.748,.678,.024),'milkwhite',6,.01)
    e.block('fresh',(0,0,.206),(.583,.509,.391),'pearl',7,.056)
    for i in range(12): e.oval((.209+.041*sin(i*3),-.246,.063+i*.026),(.031,.023,.035),'husk',7)
    e.layout(prior,(-.448,-.211,0),-.446)
    return e.done('Yeast cake in paper, dry granules and sachet',[5,7])


def build_hops():
    e=MarketGoods('hops',11)
    for x,y,h,scale in [(-.367,.166,.773,.694),(.219,0,1.099,1)]:
        e.pipe('stem',[(x,y,h-.096),(x-.07,y,1.131),(.181,.08,1.32)],.038,'leaf',1)
        for j in range(5):
            for k in range(6):
                a=k*tau/6+.52*(j%2)
                w=[.074,.149,.213,.193,.104][j]*scale
                e.oval((x+w*sin(a),y-w*cos(a),h-(.876-j*.179)*scale),(.184*scale,.133*scale,.216*scale),'limegreen' if (k+j)%3 else 'leaf',2+j,k*.1-.21,-.65)
    leaf_blade(e,(-.286,.142,1.165),(-.695,.066,1.33),.153,.056,'leaf',8,.185)
    leaf_blade(e,(-.286,.142,1.165),(-.759,.066,.924),.123,.1,'leaf',9,.136)
    return e.done('Two overlapping cones with layered hop bracts',[2,4])


def build_tallow():
    e=MarketGoods('tallow',27)
    e.spin((.076,0),[(0,0),(.531,0),(.601,.49),(.56,.513),(.531,.355),(0,.36)],'scarlet',1)
    e.ring('lip',(.076,0,.492),(0,0,1),.556,.62,.075,'pearl',2)
    e.pin('fat',(.076,0,.437),.557,.07,'paper',3,n=64)
    e.oval((.093,0,.481),(.234,.147,.038),'pearl',3)
    e.rod((.325,-.051,.497),(.828,.241,.947),.033,'slate',4)
    e.oval((.269,-.093,.525),(.201,.118,.04),'slate',4,-.409)
    e.oval((.257,-.093,.565),(.157,.101,.056),'milkwhite',5,-.42)
    e.block('cut',(-.497,-.483,.168),(.381,.338,.338),'milkwhite',6,.04)
    e.pipe('shaving',[(-.344+.051*j,-.62,.069+.059*sin(j*.76)) for j in range(6)],.052,'paper',7)
    return e.done('Crock of rendered fat, spoon and cut block')


def build_animal_feed():
    if globals().get('RB_CARGO'):
        e=Staple('animal_feed',0,19)
        e.sack(.144,'enamel_teal')
        return e.finish('Stitched feed sack with green mill mark')
    e=MarketGoods('animal_feed',29)
    e.spin((0,0),[(0,0),(.562,0),(.601,.067),(.484,.481),(.529,.625),(.576,.658),(.602,.721),(.601,.754),(.553,.78),(.492,.731),(.446,.513),(0,.478)],'husk',1)
    e.pin('mash',(0,0,.619),.502,.154,'khaki',2,n=54)
    for j in range(53):
        a=j*2.4
        r=.062*j**.5 if j<50 else .696
        p=Vector((r*cos(a),r*sin(a),.807-.225*r if j<50 else .049))
        if j%3==0: e.oval(p,(.104,.074,.081),'golden',3,.82*j,.22)
        else: e.rod(p,p+Vector((.13*cos(4*a),.12*sin(4*a),.06)),.047,'leaf' if j%2 else 'pearl',4)
    return e.done('Open feed sack with maize, greens and pellets',[1,2])
