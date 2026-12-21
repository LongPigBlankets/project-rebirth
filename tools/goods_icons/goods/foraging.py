"""Fresh and prepared staples based on the installed foods and preserve kit."""
from math import tau, sin, cos, pi


def build_berries():
    e=MarketGoods('berries',0)
    supply_paint(e,'berry red','890822','db0c0c','f32411')
    supply_paint(e,'pips','a83218','f4a829','ffe06a')
    supply_paint(e,'sepal','2c4927','768c27','b6bb44')
    supply_paint(e,'vein','788831','e6bb45','ffe88d')
    supply_paint(e,'raspberry','4c0c2b','af0d30','d51237')
    supply_paint(e,'rose','610629','c50b2e','ed2240')
    supply_paint(e,'bloom','192849','35588e','6b8fc6')
    supply_paint(e,'crown','10132c','121a37','1a2443')
    supply_paint(e,'frost','405a89','8eabcf','c0d8e2')
    supply_paint(e,'peach','ff956a')
    supply_paint(e,'blush','fd8174')
    supply_paint(e,'sky glint','bed2e2')
    def gleam(centre,radii,paint,label,scale=1,start=1.56):
        # Crescent of reflected sky, wrapped over the lit side of the skin.
        loops=[]
        for j in range(15):
            t=j/14
            a=start+.98*t
            h=.01+.137*sin(pi*t)
            row=[]
            for u,depth in [(-h,1.023),(h,1.023),(h,.96),(-h,.96)]:
                b=.799+u*scale
                row.append(Vector(centre)+depth*Vector((radii[0]*cos(a)*sin(b),
                    -radii[1]*cos(b),radii[2]*sin(a)*sin(b))))
            loops.append(row)
        e.loft('sky reflection',loops,paint,label)
    # A tapered strawberry with a leaning tip and seeds following its skin.
    def berry(t,a,offset=0):
        radius=.328*sin(pi*t)**.57*(.60+.80*t)+offset
        return (-.199-.129*t+radius*sin(a),-.071-.87*radius*cos(a),.035+.76*t)
    fruit=e.loft('strawberry',[[berry(.001+.998*j/56,tau*i/64) for i in range(64)] for j in range(57)],'berry red',1)
    e.hosts.append(fruit.name)
    for f in fruit.data.polygons: f.use_smooth=True
    for row,(height,n) in enumerate([(.125,2),(.235,3),(.37,4),(.514,5),(.66,5),(.776,4)]):
        for j in range(n):
            t=height+.018*sin(11*j+row)
            a=(j-(n-1)/2)*.48+.14*cos(row*4)
            if row==5 and j in (0,1): continue
            seed=e.oval(berry(t,a,.005),(.015,.012,.027),'pips',1,name='achene')
            centre=Vector(berry(t,a,.005))
            axis=Vector(berry(t+.01,a))-Vector(berry(t-.01,a))
            seed.data.transform(Matrix.Translation(centre) @ axis.to_track_quat('Z','Y').to_matrix().to_4x4() @ Matrix.Translation(-centre))
    loops=[]
    for i in range(20):
        t=i/19
        a=-1.235+.47*t
        z=.61+.262*t
        w=.003+.046*sin(t*pi)
        loops.append([berry(z+u,a,d) for u,d in [(-w,.018),(w,.018),(w,-.025),(-w,-.025)]])
    e.loft('strawberry glint',loops,'peach',1)
    # Folded pointed leaves share a central crown. Keep the ribs broad at HUD scale.
    origin=Vector((-.338,-.337,.751))
    for i,(x,z,w,bend) in enumerate([(-.616,.807,.05,-.039),(-.64,.63,.046,.038),
            (-.303,.536,.059,.019),(-.067,.675,.053,.043),(-.081,.861,.042,.045),(-.244,.994,.045,.035)]):
        delta=Vector((x,-.405,z))-origin
        side=Vector((-delta.z,0,delta.x)).normalized()
        rings=[]
        for j in range(19):
            t=j/18
            width=w*(.017+sin(pi*t)**.83)
            c=origin+t*delta+side*bend*sin(pi*t)+Vector((0,-.056*sin(pi*t)-i*.002,0))
            rings.append([c+side*u*width+Vector((0,dy*width,0)) for u,dy in
                          [(-1,.39),(-.24,.08),(0,0),(1,.41),(0,.58)]])
        leaf=e.loft('strawberry calyx',rings,'sepal',2)
        leaf.data.materials.append(e.mat('vein'))
        for f in leaf.data.polygons[2:]:
            if (f.index-2)%5==1: f.material_index=1
    # Offset successive rings to keep the individual raspberry lobes visible.
    c=Vector((.238,.255,.768))
    core=e.oval(c,(.297,.258,.306),'raspberry',3,name='raspberry core')
    e.hosts.append(core.name)
    for row,(radius,n,depth,size) in enumerate([(.252,10,.121,.109),(.267,10,-.025,.11),
                                               (.218,8,-.176,.114),(.102,4,-.259,.108)]):
        for j in range(n):
            a=(j+.43*row)*tau/n
            p=c+Vector((radius*cos(a),depth+.009*sin(j*3),radius*sin(a)*1.052))
            r=size*(1+.07*sin(j*11+row))
            tag=6+2*row+j%2
            radii=(r,.945*r,1.08*r)
            e.oval(p,radii,'rose' if (j+row)%4==2 else 'raspberry',tag,name='drupelet')
            if row>0: gleam(p,radii,'blush',tag)
    # The blueberry sits in front with a five-pointed calyx.
    behind=set(e.k.col.objects)
    blue=e.oval((0,0,0),(.309,.293,.297),'bloom',4,name='blueberry')
    e.hosts.append(blue.name)
    before=set(e.k.col.objects)
    def star(r,z):
        return [((r if j%2==0 else r*.51)*cos(tau*j/10+.03),
                 (r if j%2==0 else r*.51)*sin(tau*j/10+.03),z-(.036 if j%2==0 else 0)) for j in range(10)]
    e.loft('raised sepals',[star(.164,.247),star(.164,.301),star(.151,.308)],'frost',5)
    e.loft('star hollow',[star(.14,.302),star(.144,.311)],'crown',5)
    e.pin('centre',(0,0,.312),.044,.008,'bloom',5,n=32)
    e.pin('scar',(0,0,.319),.023,.007,'crown',5,n=24)
    e.layout(before,(0,0,0),.957,'X')
    gleam((0,0,0),(.309,.293,.297),'sky glint',4,.81,2.17)
    e.layout(behind,(.182,-.473,.316),0)
    for ob in e.k.col.objects:
        ob.data.transform(Matrix.Diagonal((1,1,1.095,1)))
    return e.done('Strawberry, raspberry and blueberry with a star-shaped calyx',[1,3,4,*range(6,14)])


def build_mushrooms():
    e=MarketGoods('mushrooms',0)
    supply_paint(e,'porcini','6b230e','ab4016','db6420')
    supply_paint(e,'field cap','aa4b17','e88a24','ffbe52')
    supply_paint(e,'stem','b67539','efb960','ffe2a6')
    supply_paint(e,'stem shade','7d411f','a35d29','cc8946')
    supply_paint(e,'flesh','fff0ca')
    supply_paint(e,'gills','351611','5c2616','8e461c')
    supply_paint(e,'ribs','7c3814','ad5318','ed972b')
    supply_paint(e,'rim','a64d19','e79532','ffca69')
    for small in (False,True):
        label=3 if small else 1
        prev=set(e.k.col.objects)
        # A broad, slightly bowed bolete stem and a much narrower field mushroom stem.
        profile=([(.043,.102),(.058,.166),(.131,.215),(.252,.164),(.502,.109),
                  (.728,.117),(.85,.151)] if small else
                 [(.032,.127),(.071,.284),(.222,.397),(.365,.385),(.595,.292),
                  (.769,.226),(.974,.184),(1.113,.233)])
        def stalk(z,r,a):
            lean=.044*sin(5*z)
            return (r*cos(a)+lean,r*sin(a),z)
        stem=e.soft_loft('stem',[[stalk(z,r,tau*j/48) for j in range(48)] for z,r in profile],'stem',label)
        e.hosts.append(stem.name)
        for a in (-2.31,-1.887,-1.472,-1.219):
            path=[stalk(z,r+.002,a+.096*sin(z*8)) for z,r in profile[2:-1]]
            stick(e,'stem fibre',path,[.005,.018,.009,.001] if small else [.003,.024,.033,.019,.002],
                  'flesh' if a< -1.3 else 'stem shade',label)
        cap_start=set(e.k.col.objects)
        # A rolled lip turns under into a recessed underside with radiating gills.
        radius=.444 if small else .588
        height=.369 if small else .504
        def crown(a,t,d=0):
            r=(radius+d)*cos(t)*(1+.025*sin(3*a+.32)+.012*cos(5*a))
            return (r*cos(a),r*sin(a),height*sin(t)+.025*cos(4*a+.51)*cos(t)**3+d)
        def contour(a,r,z):
            x,y,h=crown(a,0)
            return (x*r,y*r,h*r+z)
        angles=[tau*j/80 for j in range(80)]
        rings=[[contour(a,r,z) for a in angles] for r,z in
               [(.117,.085),(.384,.053),(.733,.008),(.865,-.048),(.927,-.052),(.987,-.029)]]
        rings.extend([[crown(a,t) for a in angles] for t in [0,.092,.21,.37,.53,.72,.92,1.13,1.31,1.48,1.558]])
        cap=e.loft('rolled cap',rings,'field cap' if small else 'porcini',label+1)
        e.hosts.append(cap.name)
        cap.data.materials.append(e.mat('gills'))
        cap.data.materials.append(e.mat('rim'))
        for f in cap.data.polygons[2:]:
            row=(f.index-2)//80
            f.material_index=1 if row<3 else 2 if row<5 else 0
            f.use_smooth=True
        count=28 if small else 34
        for i in range(count):
            a=i*tau/count
            stick(e,'radial gill',[contour(a+.032*r,r,z) for r,z in
                   [(.383,.066),(.474,.023),(.72,-.016),(.875,-.049)]],
                   [.003,.012,.012,.003],'ribs',label+1,sides=8)
        # Set the glints directly into the dome, further down the tilted cap.
        for a,t,span in [(-2.04,.689,.202),(-2.37,.355,.057),(-1.528,.823,.062)]:
            t*=.55 if small else 1
            def shine(u,v,d):
                return crown(a+.143*u+v*(span/.202)**.5,t+span*u,d)
            e.loft('glint',[[shine(u,v*w,d) for v,d in
                    [(-1,-.011),(-1,.003),(1,.003),(1,-.011)]]
                    for u,w in [(-1,.001),(-.63,.049),(-.2,.093),(.33,.087),(.81,.033),(1,.001)]], 'flesh',label+1)
        for ob in set(e.k.col.objects)-cap_start:
            ob.data.transform(Matrix.Translation((0,0,.682 if small else 1.026)) @
                              Matrix.Rotation(-.487 if small else -.162,4,'X') @
                              Matrix.Rotation(.051 if small else -.211,4,'Y'))
        e.layout(prev,(.055,-.563,0) if small else (-.347,.101,.066),.426 if small else .075,'Y')
    info=e.done('Chestnut porcini and a tipped golden field mushroom with exposed gills',[1,2,3,4])
    info['stipple'].update(strength=.32,dot_radius_fraction=.0025)
    return info


def fish_pair(good,cooked):
    e=Preserve(good,0,58)
    if cooked:
        e.pin('plate',(0,0,.052),.746,.096,'cream',1,n=64)
        e.ring('lip',(0,0,.102),(0,0,1),.676,.742,.063,'denim',1)
    for j in range(2):
        preserve_fish(e,(0,.214-j*.419,.247),.924,-18 if not j else 161,cooked,2+j*6)
        # Broken rows of scale glints on the flank, in fish-local coordinates.
        if not cooked:
            for k in range(13):
                x=-.272+.046*k
                for row in range(2):
                    y=.027*row+.027*sin(6*x+(-18 if not j else 161))
                    z=.106-.245*(x+.135)**2-.009*row
                    ob=e.oval('scale',(x,y,z),(.014,.009,.007),'cream',2+j*6)
                    ob.data.transform(Matrix.Translation((0,.214-j*.419,.247)) @ Matrix.Rotation(math.radians(-18 if not j else 161),4,'Z') @ Matrix.Scale(.924,4))
    if cooked:
        for j in range(3):
            e.pin('lemon',(.282+.113*j,.377-.094*j,.193),.116,.05,'canvas_gold',14,n=24)
            for k in range(6):
                a=k*tau/6
                p=Vector((.282+.113*j,.377-.094*j,.22))
                e.pipe('pith',[p,p+Vector((.091*cos(a),.091*sin(a),0))],.006,'cream',14)
    if not e.hosts: e.hosts.append(list(e.k.col.objects)[0].name)
    return e.finish('Two golden fish with lemon' if cooked else 'Pair of fresh silver fish with blue backs')


def build_fish():
    e=MarketGoods('fish',0)
    for name,tones in {
        'trout back':'0d2734 205352 31675d','olive':'41452e 787133 9b9347',
        'silver':'839398 c8c5a8 f9e6bf','belly':'718698 e9cfaa ffecc7',
        'lateral stripe':'ab4136 ed7155 ff9871','ink':'112335',
        'fin':'9a4527 e67729 fda340','ray':'603825 854227 b45021',
        'iris':'aa5915 f5a228 ffc450','gleam':'fff3cd',
    }.items():
        supply_paint(e,name,*tones.split())
    # The flank is swept along a bowed spine. Spots, jaw and gills use the
    # same cross sections so that the markings follow the taper of the fish.
    def spine(x):
        return .15-.245*(x+.235)**2

    stations=[(-.977,.01),(-.975,.034),(-.957,.064),(-.913,.104),(-.881,.128),(-.748,.193),(-.574,.235),
              (-.347,.267),(-.127,.271),(.123,.245),(.322,.187),(.485,.096),(.587,.083)]
    def flank(x,h,relief=0):
        a,b=next((a,b) for a,b in zip(stations,stations[1:]) if a[0]<=x<=b[0])
        r=a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
        jaw=max(0,(-.815-x)/.162)
        return (x,-.61*r*math.sqrt(max(0,1-h*h))-relief,spine(x)+r*h+(.054-.033*h)*jaw)

    rings=[]
    for (x0,_),(x1,_) in zip(stations,stations[1:]):
        for i in range(5):
            x=x0+(x1-x0)*i/5
            ring=[]
            for j in range(64):
                a=j*tau/64
                _,y,z=flank(x,sin(a))
                ring.append((x,y if cos(a)>=0 else -y,z))
            rings.append(ring)
    rings.append([(.587,-.05*cos(j*tau/64),spine(.587)+.083*sin(j*tau/64)) for j in range(64)])
    body=e.loft('rainbow trout',rings,'belly',1)
    e.hosts.append(body.name)
    for tone in ['silver','lateral stripe','olive','trout back']:
        body.data.materials.append(e.mat(tone))
    for f in body.data.polygons[2:]:
        h=sin(((f.index-2)%64+.5)*tau/64)
        f.use_smooth=True
        f.material_index=4 if h>.77 else 3 if h>.48 else 2 if -.075<h<.37 and f.center.x>-.83 else 1 if h>-.34 else 0

    def fin(name,sections,depth,tone,tag):
        # Sections run from the base to the curved trailing edge of the fin.
        ob=e.loft(name,[[(x,y,z) for y,z in [(depth-.016,lo),(depth-.016,hi),
                    (depth+.016,hi),(depth+.016,lo)]] for x,lo,hi in sections],tone,tag)
        e.hosts.append(ob.name)

    # Flex the tail and notch the centre of the trailing edge.
    def fan(a,t):
        x=.519+t*(.306+.11*abs(a)**1.42-.055*abs(a)**22)+.126*a*t
        z=-.001+.074*a+t*(-.148+.148*a)+.064*sin(t*pi)
        return Vector((x,0,z))
    tail=e.loft('tail fan',[[fan(a,t)+Vector((0,y,0))
             for y,ids in [(-.016,range(41)),(.016,range(40,-1,-1))]
             for a in ((i-20)/20 for i in ids)] for t in [i/12 for i in range(13)]],'fin',2)
    e.hosts.append(tail.name)
    for j in range(10):
        a=(j-4.5)/5
        e.pipe('caudal ray',[fan(a,t)+Vector((0,-.019,0)) for t in (0,.25,.5,.75,.98)],.005,'ray',2)
        for t in (.3,.57,.84):
            e.oval(fan(a,t)+Vector((0,-.021,0)),(.012,.005,.009),'ink',2)
    fin('dorsal', [(-.196,.367,.388),(-.114,.331,.471),(-.053,.314,.514),(.035,.307,.565),
          (.078,.288,.571),(.124,.279,.523),(.211,.263,.345),(.245,.256,.286)],.021,'olive',3)
    for j in range(8):
        x=-.137+.044*j
        tip=(.017+.025*j,.539-.008*j-.0033*j*j)
        base=(x,.355-.255*(x+.137))
        e.rod((base[0],0,base[1]),(tip[0],0,tip[1]),.005,'trout back',3,8)
        for t in (.54,.82):
            e.oval((base[0]+t*(tip[0]-base[0]),-.018,base[1]+t*(tip[1]-base[1])),(.009,.005,.008),'ink',3)

    for x,w,z in [(-.615,.167,-.086),(-.024,.178,-.101),(.34,.137,-.09)]:
        fin('ventral',[(x,z-.014,z+.076),(x+.2*w,z-.087,z+.061),(x+.68*w,z-.154,z+.038),
                      (x+.88*w,z-.16,z+.024),(x+w,z-.022,z+.017)],.017,'fin',4)
        for j in range(3):
            e.rod((x+.024+.025*j,-.004,z),(x+.71*w+.012*j,-.004,z-.126+.028*j),.005,'ray',4,8)
    # Irregular rows of dark spots above and below the pink lateral line.
    for row,(h,n) in enumerate([(.846,22),(.647,24),(.434,21),(.167,17),(-.102,16)]):
        for i in range(n):
            x=-.826+1.347*(i+.23*sin(11*i+row))/(n-1)
            if x<-.603 and h<.69: continue
            r=(.008+.005*(1+sin(13*i+row))*.5)*(1.15-.37*x)
            e.oval(flank(x,h+.047*sin(i*3.81+row),.003),(r,.006,r*.91),'ink',1)
    for x,start in [(-.625,.583),(-.722,.345)]:
        e.pipe('operculum',[flank(x+.092*sin(pi*t),start-(start+.84)*t,.009)
                            for t in (j/20 for j in range(21))],.008,'ink',1)
    jaw=e.soft_loft('lower jaw',[[(x,.064*f*cos(tau*j/16),z+.061*f*sin(tau*j/16)) for j in range(16)]
                for x,z,f in [(-.96,-.047,.08),(-.95,-.067,.39),(-.891,-.068,.67),(-.824,-.052,1),(-.743,.007,.53)]],'belly',1)
    e.hosts.append(jaw.name)
    e.pipe('upper lip',[flank(x,h,.01) for x,h in [(-.961,-.38),(-.936,-.35),(-.903,-.31),(-.855,-.26),(-.827,-.335),(-.815,-.449)]],.008,'ink',1)
    e.pipe('jaw line',[(-.945,-.03,-.057),(-.91,-.058,-.048),(-.846,-.07,-.043),(-.796,-.106,-.004)],.007,'iris',1)
    x,y,z=flank(-.776,.319)
    for r,d,tone in [(.058,.024,'ink'),(.043,.035,'iris'),(.029,.041,'ink')]:
        e.pin('eye',(x,y-d,z),r,.019,tone,1,'Y',48)
    e.oval((x-.008,y-.057,z+.014),(.009,.005,.009),'gleam',1)
    fin('pectoral',[(-.547,.024,.029),(-.463,-.054,.054),(-.346,-.081,.048),
                     (-.257,-.054,.012),(-.221,-.032,-.023)],-.174,'fin',5)
    for j in range(5):
        e.rod((-.519,-.196,.022),(-.321+.009*j,-.196,-.049+.018*j),.004,'ray',5,8)
    e.layout(set(),(0,0,0),.75,'Y')
    return e.done('One rainbow trout with a pink lateral stripe, speckled back and forked tail',[1,2,3])


def build_cooked_fish(): return fish_pair('cooked_fish',True)


def build_cooked_meat():
    e=MarketGoods('cooked_meat',79)
    for name,tones in {
        'porcelain':'ad7958 e7c799 ffeac6','cobalt':'14244b 213869 284884',
        'crust':'340d11 641407 951d06',
        'bone':'a75323 e5a559 ffdb9a','salt':'fff2c6','pepper':'271617','shade':'65403b b07956 c19369',
        'glaze':'ffe196','sprig':'163626 47702d 90a73b','twig':'603024 bf7734 dca256'
    }.items():
        supply_paint(e,name,*tones.split())
    # A continuous browning pattern follows the curved skin across the scores.
    colors='340f13 6f1a0a 912407 bd3906 de5505 f77c09 ffaa29 ffd990'
    steps=[(t,rb_lin(bytes.fromhex(c))) for t,c in zip((.38,.53,.65,.746,.824,.892,.941,1),colors.split())]
    roast=pw_toon_rgb('caramelised skin',steps)
    e.materials['roast']=roast
    nodes,links=roast.node_tree.nodes,roast.node_tree.links
    ramp=next(n for n in nodes if n.type=='VALTORGB')
    shading=ramp.inputs['Fac'].links[0].from_socket
    noise=nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=7
    noise.inputs['Detail'].default_value=5
    noise.inputs['Roughness'].default_value=.67
    mix=nodes.new('ShaderNodeMixRGB')
    mix.inputs[0].default_value=.43
    links.new(shading,mix.inputs[1])
    links.new(noise.outputs['Fac'],mix.inputs[2])
    links.new(mix.outputs[0],ramp.inputs['Fac'])
    plate=e.spin((0,0),[(0,0),(.71,0),(.746,.017),(.91,.066),(.983,.109),
          (1,.136),(.987,.15),(.951,.151),(.853,.112),(.731,.078),(0,.078)],'porcelain',1)
    e.hosts.append(plate.name)
    e.ring('blue glaze',(0,0,.15),(0,0,1),.937,.959,.008,'cobalt',1)
    for x,y in [(-.278,.24),(.216,-.207)]:
        prev=set(e.k.col.objects)
        e.oval((0,0,0),(.557,.348,.012),'shade',1,name='contact shadow')
        e.layout(prev,(x,y,.084),.55)
    # Roast two tapered joints with the bones pointing to opposite corners.
    for j in range(2):
        prev=set(e.k.col.objects)
        tag=2+2*j
        def bone_ring(x,r):
            return [(x,r*cos(tau*i/24),.017+r*.83*sin(tau*i/24)) for i in range(24)]
        e.loft('shank',[bone_ring(x,r) for x,r in [(-.946,.074),(-.905,.123),
               (-.824,.098),(-.714,.069),(-.534,.068),(-.437,.049)]],'bone',tag+1)
        for side in (-1,1):
            e.oval((-.911,side*.062,.031),(.097,.092,.099),'bone',tag+1)
        cuts=[-.092,.164,.399]
        def cut_x(x,a):
            return x+.142*sin(a-.14)-.089
        def surface(x,a,offset=0):
            t=min(1,max(0,(x+.576)/1.307))
            r=.133+.268*(.5-.5*cos(min(1,t/.646)*pi))
            r*=math.sqrt(max(.001,1-((max(0,t-.682)/.318)**2)))
            r*=1+.024*sin(6*a+7*x+j)+.014*cos(11*a-6*x)+.019*sin(26*x+2*a)
            r+=.021*math.exp(-((x+.49)/.034)**2)
            if .26<a<2.89:
                for xc in cuts:
                    r-=.029*math.exp(-((x-cut_x(xc,a))/.025)**2)*sin(a)**2
            return (x,.029*sin(6*x+j)+(r+offset)*cos(a),(.82*r+offset)*sin(a)-.042*x)
        sections=[-.59,-.586]+[-.576+1.307*i/134 for i in range(135)]
        ob=e.loft('scored roast',[[surface(x,i*tau/64) for i in range(64)] for x in sections],'roast',tag+1)
        e.hosts.append(ob.name)
        for f in ob.data.polygons[2:]:
            f.use_smooth=True
        # Wrap tapered scores, caramelised edges and reflections onto the skin.
        def stripe(name,fn,tone):
            loops=[]
            for k in range(33):
                t=k/32
                x,a,w=fn(t)
                loops.append([surface(x+u*w,a,h) for u,h in
                              [(-1,.007),(1,.007),(1,-.014),(-1,-.014)]])
            e.loft(name,loops,tone,tag+1)
        for i,xc in enumerate(cuts):
            def score(t):
                a=.893+1.579*t+.044*i
                return cut_x(xc,a),a,.002+.026*sin(t*pi)**1.6
            stripe('caramelised score',score,'crust')
            def highlight(t):
                x,a,w=score(.17+.58*t)
                return x-w-.017,a,.001+.007*sin(pi*t)**2
            stripe('score glint',highlight,'glaze')
        for i,(x,a) in enumerate([(-.346,1.942),(.04,1.786),(.305,1.662),(.488,1.825)]):
            stripe('roast shine',lambda t:(x+.033*sin(t*pi),a-.17+.36*t,.001+.015*sin(pi*t)*(1+.45*cos(27*t))),'glaze')
        for k in range(39):
            x=.087+.387*cos(17.3*k+j)
            a=1.62+.874*sin(4.37*k+.9*j)
            if any(abs(x-cut_x(xc,a))<.067 for xc in cuts): continue
            r=.01+.008*sin(1.4*k)**2
            e.oval(surface(x,a,.008),(r,r*.874,r*.9),'pepper' if k%4 else 'salt',tag+1)
        pos=(-.161,.33,.403) if j==0 else (.081,-.205,.419)
        e.layout(prev,pos,pi+.538 if j==0 else .572)
    # A single small rosemary sprig follows the rim.
    def stem(t):
        return (.132+.574*t,-.693+.073*t+.328*t*t,.13+.021*t)
    e.pipe('stem',[stem(i/16) for i in range(17)],.012,'twig',6)
    for k in range(6):
        base=Vector(stem(.116+.146*k))
        for s in (-1,1):
            a=.25+.121*k+.554*s
            d=Vector((cos(a),sin(a),.048))
            v=Vector((-sin(a),cos(a),0))
            length=.247-.015*k
            e.loft('rosemary',[[base+d*length*t+v*u*w+Vector((0,0,z+.024*sin(pi*t))) for u,z in
                    [(-1,0),(0,.012),(1,0),(0,-.008)]] for t,w in [(0,.003),(.41,.024),(.78,.016),(1,.002)]],'sprig',6)
    return e.done('Two glazed roast drumsticks on blue-rimmed stoneware with rosemary',[3,5])


def build_cheese():
    e=MarketGoods('cheese',32,26)
    supply_paint(e,'curd','94501e','ffb62e','ffda68')
    for j in range(2):
        before=set(e.k.col.objects)
        profile=[(-.48,-.298)]+[(.5*cos(t),.5*sin(t)) for t in [i*.056-.64 for i in range(26)]]
        for k,(a,b,tone) in enumerate([(0,.344,'curd'),(.344,.384,'golden')]):
            e.loft('wedge',[[(x,y,z) for x,y in profile] for z in (a,b)],tone,1+j*2+k)
        for x,z,r in [(-.26,.192,.041),(-.089,.096,.055),(.107,.223,.081),(.268,.101,.046)]:
            e.pin('eye',(x,-.3,z),r,.012,'amber',1+2*j,'Y',32)
            e.pin('inside',(x-.009,-.308,z-.009),r*.73,.01,'golden',1+2*j,'Y',32)
        for x,y,r in [(.073,-.139,.075),(.29,.052,.09),(.316,-.164,.037),(-.208,-.199,.044),(.093,.069,.042)]:
            e.pin('eye',(x,y,.386),r,.01,'amber',2+2*j,n=32)
        e.layout(before,(.021-.008*j,-.304+.528*j,.017+j*.186),-.181+.397*j)
    return e.done('Cut gold cheese wedges with eyes and a darker rind',[1,3])


def build_butter():
    e=MarketGoods('butter',31,31)
    supply_paint(e,'butter','c68a35','ffd45b','ffed9b')
    e.block('paper',(0,0,.036),(1.086,.891,.025),'milkwhite',1,.011)
    for s in [-1,1]:
        e.soft_loft('wrap',[[(x,s*y,z+d) for x,d in [(-.531,0),(.531,0),(.531,.016),(-.531,.016)]]
                            for y,z in [(.3,.034),(.469,.057),(.512,.141),(.563,.08),(.656,.056)]],'ice',2)
    e.block('butter',(0,.143,.239),(.933,.503,.371),'butter',3,.048)
    for j in range(3):
        before=set(e.k.col.objects)
        e.block('pat',(0,0,.061),(.343,.262,.111),'butter',4+j,.023)
        e.layout(before,(-.181+.123*j,-.288,.046+.092*j),-.311+j*.18)
    for x in [-.349,-.236]:
        e.pipe('score',[(x,-.102,.409),(x,-.067,.426),(x,.346,.426),(x,.381,.407)],.007,'husk',3)
    return e.done('A slab of butter in folded paper with cut pats',[3,4,5,6])


def build_cooked_mushrooms():
    e=MarketGoods('cooked_mushrooms',51)
    supply_paint(e,'pan','081426','102a50','234778')
    e.spin((0,0),[(0,0),(.66,0),(.753,.055),(.835,.247),(.83,.29),(.774,.29),(.732,.132),(0,.126)],'pan',1)
    e.ring('rolled lip',(0,0,.291),(0,0,1),.784,.815,.021,'paper',1)
    e.rod((.461,.52,.192),(.737,.861,.315),.102,'pan',1)
    e.ring('loop',(.786,.92,.32),(0,0,1),.054,.133,.087,'pan',1)
    # One generous cross-section, tilted towards the viewer so the gills and stem
    # remain distinct even when the whole skillet is only 60 pixels across.
    before=set(e.k.col.objects)
    outline=[(-.211,-.529),(-.18,-.407),(-.163,-.123),(-.201,.027),(-.285,.053),
             (-.371,-.046),(-.424,-.132),(-.509,-.148),(-.596,-.103),(-.651,-.025)]
    outline += [(-.665*cos(t),.069+.498*sin(t)) for t in [i*pi/40 for i in range(41)]]
    outline += [(-x,y) for x,y in reversed(outline[:10])]
    outline.extend([(.194,-.557),(.073,-.581),(-.123,-.574)])
    e.soft_loft('seared edge',[[(u*f,v*f,h) for u,v in outline] for f,h in
                [(.91,0),(.996,.023),(1,.12),(.973,.159),(.94,.164)]],'amber',2,1)
    e.loft('golden crust',[[(u*f,v*f,h) for u,v in outline] for f,h in
            [(.95,.156),(.934,.168),(.878,.175)]],'golden',2)
    e.loft('buttery cut face',[[(u*f,v*f,h) for u,v in outline] for f,h in
            [(.885,.165),(.849,.177),(.827,.183)]],'pearl',2)
    for side in (-1,1):
        # A dark crescent under each side of the cap with radial golden ridges.
        def gill(a,r,z):
            return (side*(.172+r*.373*sin(a)),.008+r*.184*cos(a),z)
        arc=[i*1.98/28 for i in range(29)]
        e.loft('gill fan',[[gill(a,r,h) for r,h in [(.69,.181),(1,.181),(1,.198),(.69,.198)]]
                           for a in arc],'umber',3)
        for a in arc[2::4]:
            e.rod(gill(a,.73,.201),gill(a,1,.201),.011,'husk',3)
        e.pipe('stem fibre',[(side*.119,-.436,.185),(side*.081,-.237,.185),(side*.097,.014,.185)],.012,'paper',2)
    e.pipe('cap sheen',[(.51*cos(t),.063+.352*sin(t),.187) for t in [1.65+j*.045 for j in range(20)]],.021,'paper',2)
    for j in range(17):
        a=.37+.143*j
        e.oval((.491*cos(a),.052+.334*sin(a),.184),(.012+.007*sin(j*4),.009,.003),'husk',2)
    pose=Matrix.Translation((-.009,-.072,.272)) @ Matrix.Rotation(-.115,4,'Z') @ Matrix.Rotation(.197,4,'X')
    for ob in set(e.k.col.objects)-before: ob.data.transform(pose)
    for x in [-.158,.011]:
        e.pipe('steam',[(x+.042*sin(t*7),.595,.522+.362*t) for t in [j/24 for j in range(25)]],.02,'paper',4)
    return e.done('Single oversized golden mushroom slice in a steaming skillet',[1,2,3])


def build_hides():
    e=MarketGoods('hides',52,29)
    for name,tones in {
        'russet':'501b15 94351d bc4e28','sand':'9f5628 db904a ffc87b',
        'chestnut':'4b1f12 9c4215 bf601d','fur':'bd7033 ffd694 ffe4b6',
        'crease':'461e16 743113 9e461c','tuft':'cf7429 ffbd69 ffe8b6'
    }.items():
        supply_paint(e,name,*tones.split())
    # Rounded hocks, flared shoulders and uneven scallops on the two flanks.
    contour=[(-.597,.581),(-.532,.67),(-.422,.674),(-.327,.606),(-.223,.568),
        (-.08,.56),(.043,.58),(.148,.553),(.302,.571),(.446,.677),(.533,.69),
        (.606,.616),(.609,.548),(.485,.417),(.45,.294),(.502,.148),(.509,.043),
        (.464,-.112),(.488,-.259),(.592,-.432),(.614,-.529),(.582,-.601),
        (.504,-.635),(.366,-.555),(.244,-.505),(.102,-.526),(-.004,-.482),
        (-.13,-.505),(-.226,-.601),(-.324,-.609),(-.38,-.526),(-.476,-.501),
        (-.567,-.565),(-.639,-.522),(-.646,-.434),(-.537,-.302),(-.449,-.13),
        (-.46,.002),(-.514,.163),(-.473,.312),(-.478,.435),(-.568,.51)]
    def outline(t):
        i=int(t)
        u=t-i
        a,b,c,d=[Vector(contour[k%len(contour)]) for k in range(i-1,i+3)]
        return b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a)))

    # All layers follow the same broad folds, with a little independent curl
    # at the tips. The flatter freight version stays within its bed slot.
    def relief(x,y):
        fold=x+.074*sin(6*y+.9)
        return (.041*cos(17*fold+.36)+.012*sin(17*y+5*x)
                +.023*sin(8*x-9*y)+.048*math.exp(-((fold-.202)/.065)**2))
    shift=.045 if e.small else .115
    rise=.056 if e.small else .091
    wave=.53 if e.small else 1.04
    def point(x,y,layer,dh=0):
        X=x-(.024 if e.small else .105)*layer
        Y=y+shift*layer
        z=rise*(layer+1)+wave*relief(X,Y)
        z+=wave*(x*x+y*y)**2*.048*sin(10*y+7*x+layer)
        return Vector((X,Y,z+dh))

    n=len(contour)*(2 if e.small else 6)
    for layer,tone in enumerate(['russet','sand','chestnut']):
        edge=[]
        a=(layer-1)*.041+.085
        for i in range(n):
            x,y=outline(i*len(contour)/n)
            edge.append((x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)))
        steps=([.012,.46,.81] if e.small else [.012]+[j/29 for j in range(1,26)])
        # Turn the cut edge back under to avoid a square-sided extrusion.
        levels=[(r,-rise) for r in steps]+[(.973,-rise*.82),(1,-rise*.48),(.985,-rise*.21),(.926,0)]
        fringe=len(levels)-3
        levels.extend((r,0) for r in reversed(steps))
        loops=[]
        for row,(r,h) in enumerate(levels):
            ring=[]
            for i,(x,y) in enumerate(edge):
                k=r
                if row==fringe+2:
                    k+=.029*sin(2.73*i+layer)+.016*cos(i*.13)
                ring.append(point(x*k,y*k,layer,h))
            loops.append(ring)
        hide=e.loft('draped hide',loops,tone,layer+1)
        e.hosts.append(hide.name)
        hide.data.materials.append(e.mat('fur'))
        for f in hide.data.polygons[2:]:
            f.use_smooth=True
            row=(f.index-2)//n
            if row in (fringe,fringe+1): f.material_index=1

    # Pale markings follow the spine, not a regular grid.
    for j in range(12):
        x=.066+.092*(-1)**j+.037*sin(7*j)
        y=-.39+.078*j
        p=point(x,y,2)
        r=.023+.005*cos(4*j)
        if j==6:r=.038
        tuft=e.oval(p,(r,r*1.34,.015 if e.small else .012),'fur',3,name='fawn spot')
        normal=(point(x+.01,y,2)-p).cross(point(x,y+.01,2)-p)
        rotation=Vector((0,0,1)).rotation_difference(normal.normalized())
        tuft.data.transform(Matrix.Translation(p+Vector((0,0,.004))) @
                            rotation.to_matrix().to_4x4() @ Matrix.Translation(-p))
    if not e.small:
        for x,y,tone in [(-.344,.255,'crease'),(-.276,.103,'tuft'),(-.336,-.231,'crease'),
                         (.298,.316,'tuft'),(.321,.063,'crease'),(.344,-.293,'tuft'),
                         (.215,-.358,'crease'),(-.37,.428,'tuft'),
                         (-.16,.288,'crease'),(.271,.237,'tuft'),(-.247,-.318,'tuft')]:
            for j in range(4):
                loops=[]
                for i in range(13):
                    t=i/12
                    w=.001+.008*sin(pi*t)
                    u=x+.022*j+.021*sin(2.7*t+j*.3)
                    v=y+(.114+.027*sin(7*j))*(t-.46)+.017*sin(j*3)
                    loops.append([point(u+s*w,v,2,h) for s,h in [(-1,.008),(1,.008),(1,-.012),(-1,-.012)]])
                e.loft('fur accent',loops,tone,3)
    return e.done('Stack of three raw hides with curled edges, soft folds and pale markings',[1,2,3])
