"""Market supplies. Large silhouettes and grouped ink masks keep labels legible at HUD scale."""
from math import pi, tau, cos, sin
from mathutils import Matrix, Vector


def print_finish(e):
    """Keep two extra shadow values on curved surfaces and narrow glints on polished materials.
    Work on the actual Blender shaders. Freight keeps the original game palette and geometry.
    """
    if e.small:
        return
    glossy = {'navy','scarlet','ice','slate','rolled','amber','jade','crystal','glaze',
              'coffee','beef','enamel','steel'}
    for key,mat in e.materials.items():
        if not mat.users:
            continue
        ramp = next((n for n in mat.node_tree.nodes if n.type == 'VALTORGB'),None)
        if not ramp or len(ramp.color_ramp.elements)!=3:
            continue
        stops = ramp.color_ramp.elements
        shade,mid,lit = [tuple(s.color[:3]) for s in stops]
        if shade == lit:
            continue
        stops.new(.36).color = (*shade,1)
        stops[0].color = (*(v*.61 for v in shade),1)
        stops.new(.795).color = (*(a*.64+b*.36 for a,b in zip(mid,lit)),1)
        if key in ('latex','velvet','gum'):
            rb_reflections(mat, ('edge',), RB_CREAM, False)
        if key in glossy:
            # The kit's shoulder and edge bars avoid washing out whole faces.
            rb_reflections(mat, ('shoulder','edge','wall'), RB_CREAM, False)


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
        print_finish(self)
        info = finish_biomass(self,description,list(labels))
        info['revision'] = self.good+'_v2'
        dots = info['stipple']
        dots.update(spacing_fraction=.013, dot_radius_fraction=.0031, strength=.44)
        return info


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


def botanical_leaf(e, base, tip, width, bend, label, tone='leaf', teeth=.052):
    """A cupped leaf with a backbone, lateral veins and a serrated margin."""
    stem = Vector(base)
    axis = Vector(tip)-stem
    side = Vector((-axis.z,0,axis.x)).normalized()
    def uv(t,v):
        w = width*(.012+sin(pi*t)**.79)*(1+.13*sin(2*pi*t))
        w *= 1+teeth*abs(v)**3*sin(18*pi*t)
        return (stem + t*axis + side*(w*v+bend*sin(pi*t))
                + Vector((0, w*(.32*abs(v)-.14+.14*v*sin(t*5)),0)))
    rings=[]
    for j in range(55):
        rings.append([uv(j/54,k/4)+Vector((0,h,0))
                      for h,steps in [(0,range(-4,5)),(.009,range(4,-5,-1))] for k in steps])
    e.loft('blade',rings,tone,label)
    stick(e,'midrib',[uv(j/25,0) for j in range(26)],[.014-.012*j/25 for j in range(26)],'vein',label)
    for sign in (-1,1):
        for i in range(4):
            t=.127+i*.164+.046*sign
            stick(e,'vein',[uv(t+.165*k/8,sign*.81*(k/8)**.71) for k in range(9)],
                  [.006-.005*k/8 for k in range(9)],'limegreen',label,sides=7)


def build_tea_and_coffee():
    e=MarketGoods('tea_and_coffee',24)
    supply_paint(e,'amber_tea','672006','a93a06','d5550a')
    supply_paint(e,'coffee','391815','793219','ad532e')
    supply_paint(e,'sprig','1e4428','45702b','7aa335')
    e.spin((0,0),[(0,0),(.228,0),(.259,.014),(.267,.049),(.253,.069),(.314,.111),(.394,.198),
                  (.463,.324),(.521,.493),(.544,.625),(.532,.658),(.51,.662),(.491,.616),(.46,.489),(0,.186)],'paper',1)
    e.ring('fine rim',(0,0,.643),(0,0,1),.49,.544,.023,'milkwhite',1)
    e.pin('infusion',(0,0,.566),.499,.057,'amber_tea',2,n=80)
    e.ring('meniscus',(0,0,.597),(0,0,1),.454,.503,.016,'umber',2)
    e.pipe('glint',[(.429*cos(1.899+.057*k),.429*sin(1.899+.057*k),.602) for k in range(22)],.013,'pearl',2)
    for radius,t in [(.05,'paper'),(.017,'milkwhite')]:
        e.pipe('handle',[(.461+.313*sin(j*pi/28),-.031 if t=='milkwhite' else 0,
                         .324+.193*cos(j*pi/28)+.074*sin(j*pi/28)+(.027 if t=='milkwhite' else 0))
                         for j in range(30)],radius,t,1)
    stem = (-.414,.247,.511)
    e.pipe('sprig',[stem,(-.495,.26,.718),(-.431,.254,1.028)],.021,'sprig',3)
    for i,(x,z,w,a) in enumerate([(-.974,.976,.159,.053),(-.428,1.265,.071,.024),(.069,1.222,.155,-.057)]):
        botanical_leaf(e,(-.481,.267,.693),(x,.268,z),w,a,3+i,'sprig')
    e.soft_loft('tea leaf', [[(x,y,.608+.015*sin(a)) for a in (i*pi/6 for i in range(12))
                                  for y in [.012+w*cos(a)]] for x,w in [(-.178,.005),(-.069,.114),(.023,.089),(.145,.005)]],'sprig',6,1)
    e.rod((-.152,.017,.616),(.118,-.016,.616),.009,'vein',6)
    for i in range(13):
        prior=set(e.k.col.objects)
        x=-.606+.19*(i%7)+.056*(i//7)
        y=-.325-.186*(i//7)+.245*x*x+.054*sin(i*4.2)
        for sign in (-1,1):
            e.oval((0,sign*.035,0),(.109,.052,.067),'coffee',7+i%7,.06)
        e.pipe('split',[(.012*k,.012*sin(k*.406),.049-.00033*k*k) for k in range(-7,8)],.009,'pearl',7+i%7)
        e.layout(prior,(x,y,.078+.024*cos(i*3)),.91*sin(i*4.72+.52))
    return e.done('Amber tea, sprig with serrated leaf margins and cleft roast beans',[1,3,4,5])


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
    e=MarketGoods('hops',15)
    supply_paint(e,'bract','293d15','7e991c','c2cf2f')
    supply_paint(e,'chaff','384f16','9ab526','e0e459')
    supply_paint(e,'hopgreen','273c1b','50752a','849f29')
    e.pipe('bine',[(-.39,.06,.955),(-.36,.058,1.266),(-.19,.022,1.439),
                   (.097,.013,1.512),(.423,0,1.615)],.032,'hopgreen',1)
    e.pipe('stalk',[(.27,0,1.215),(.27,.01,1.486),(.371,0,1.596)],.038,'hopgreen',1)
    for i,(x,z,w) in enumerate([(-.435,1.686,.122),(-.802,1.593,.154),(-.712,1.093,.134)]):
        botanical_leaf(e,(-.24,-.03,1.394),(x,-.082,z),w,.048,2+i,'hopgreen',.148)
    for idx,(x,y,h,scale) in enumerate([(-.379,.111,1.044,.808),(.277,-.116,1.343,1)]):
        e.oval((x,y,h-.489*scale),(.272*scale,.26*scale,.534*scale),'hopgreen',5)
        # Scales curve away from the core, overlapping the row below in alternating ranks.
        for j,(z,r,w) in enumerate([(.857,.081,.116),(.687,.167,.18),(.48,.236,.219),(.26,.21,.209),(.074,.113,.176)]):
            for k in range(5):
                a=tau*(k+.5*(j%2))/5+.19*idx+.087*j
                n=Vector((sin(a),-cos(a),0))
                side=Vector((cos(a),sin(a),0))
                def uv(t,v,d):
                    q=(.014+sin(pi*t)**.81)*(1.23-.44*t)
                    depth=r+.022+.125*sin(pi*t*.86)+.105*t-.116*q*v*v+d
                    return Vector((x,y,h))+scale*(n*depth+side*(w*q*v)+Vector((0,0,-z+.123-.417*t-.035*q*v*v)))
                rows=[[uv(i/18,k/6,d) for d,steps in [(0,range(-6,7)),(-.017,range(6,-7,-1))] for k in steps] for i in range(19)]
                ob=e.loft('hop scale',rows,'bract' if (k+j)%3 else 'chaff',6+j*2+k%2)
                for face in ob.data.polygons: face.use_smooth=True
                if n.y<.1:
                    e.pipe('bract vein',[uv(i/20,0,.001) for i in range(7,19)],.006*scale,'limegreen',6+j*2+k%2)
                    e.pipe('bract rim',[uv(i/20,v,.003) for v,indices in [(-1,range(7,21)),(1,range(19,8,-1))] for i in indices],
                           .009*scale,'vein',6+j*2+k%2)
    return e.done('Twin hop cones with overlapping scales and serrated leaves',[5,6,8,10,12,14])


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
    e=MarketGoods('animal_feed',31)
    supply_paint(e,'sacking','86401a','d88a38','ffbc5a')
    supply_paint(e,'pellet','614127','99652c','c99142')
    # The same helical creases flow through the gathered waist and rolled lip.
    def cloth(a,r,z,amp):
        v=a+.58*z
        d=r*(1+amp*(.52*sin(4*v)+.46*cos(7*v)+.19*sin(11*v)))
        return (d*cos(a)+.045*sin(7*z),.86*d*sin(a),z+.031*r*sin(4*v)+.031*r*cos(7*v))
    profile=[(.416,0,.034),(.554,.009,.123),(.613,.085,.13),(.57,.176,.084),(.514,.328,.124),
             (.463,.443,.061),(.495,.51,.079),(.532,.587,.125),(.509,.662,.111),(.433,.725,.041),(.434,.427,.026)]
    lip=[(.456,.528,.06),(.568,.526,.075),(.584,.611,.074),(.606,.732,.098),(.588,.784,.108),
         (.553,.811,.1),(.501,.803,.09),(.472,.756,.092),(.474,.617,.081)]
    for i,rows in enumerate((profile,lip)):
        e.soft_loft('folded jute',[[cloth(j*tau/64,*q) for j in range(64)] for q in rows],'sacking',1+i,1)
    for i in range(27):
        a=i*tau/27
        e.rod(cloth(a,.587,.582,.075),cloth(a+.102,.589,.59,.075),.006,'paper',2,8)
    e.pin('mash',(0,0,.573),.437,.184,'pellet',3,n=54)
    for j in range(46):
        a=j*2.4
        r=.067*j**.5
        p=Vector((r*cos(a)-.026,.802*r*sin(a),.829-.287*r))
        if j>=41: p=Vector((.351+.093*(j-41),-.494+.067*sin(j*4),.062))
        if j%3==0:
            e.oval(p,(.092,.074,.08),'golden',4+j%6,.82*j,.29)
            e.oval(p+Vector((-.021,-.034,.058)),(.046,.033,.026),'paper',4+j%6)
        else:
            v=Vector((.156*cos(4*a),.153*sin(4*a),.064 if j<41 else .011))
            e.rod(p-v*.5,p+v*.5,.05,'leaf' if j%2 else 'pellet',6+j%7)
    return e.done('Gathered feed sack with sewn cuff, kernels, greens and split pellets',[1,2])
