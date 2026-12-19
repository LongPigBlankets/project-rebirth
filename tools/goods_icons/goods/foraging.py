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


def build_fish(): return fish_pair('fish',False)
def build_cooked_fish(): return fish_pair('cooked_fish',True)


def game_leg(good,cooked):
    e=MarketGoods(good,28)
    for j in range(2):
        prior=set(e.k.col.objects)
        e.rod((-.549,0,0),(.316,0,0),.067,'paper',j+1)
        for y in [-.053,.053]:
            e.oval((-.549,y,0),(.064,.065,.093),'milkwhite',j+1)
        e.oval((.098,0,0),(.32,.313,.476),'husk' if cooked else 'scarlet',3+j,pi/2,-.381)
        for k in range(4):
            x=-.083+.107*k
            e.pipe('score',[(x+.037*sin(u),-.318*cos(u),.329*sin(u)) for u in [.34,.65,.92,1.26,1.5,1.83]],.012,'umber' if cooked else 'pearl',3+j)
        e.layout(prior,(.062*j,.134-.435*j,.391-.021*j),.661 if j else pi+.32)
    if cooked: e.pin('plate',(0,0,.057),.766,.112,'paper',6,n=64)
    return e.done('Roast joints on a plate' if cooked else 'Fresh bone-in game',[3,4])


def build_cooked_meat(): return game_leg('cooked_meat',True)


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
    e=MarketGoods('hides',37,-18)
    contour=[(-.466,.582),(-.166,.455),(.171,.459),(.491,.578),(.362,.303),(.423,.038),(.344,-.295),(.482,-.539),(.161,-.416),(0,-.539),(-.167,-.431),(-.501,-.573),(-.354,-.294),(-.437,.022),(-.326,.324)]
    for j in range(3):
        e.loft('hide',[[(x-.042*j,y+.085*j,.081*j+z+.029*sin(6*x+7*y)) for x,y in contour] for z in [0,.087]],['umber','pearl','husk'][j],j+1)
    if not e.small:
        for j in range(3):
            edge=[(x-.042*j,y+.085*j,.081*j+.08+.029*sin(6*x+7*y)) for x,y in contour]
            e.pipe('cut edge',edge+edge[:1],.011,'pearl',1+j)
        for k in range(36):
            x=.274*sin(9*k)-.07
            y=.16+.342*cos(7*k)
            e.oval((x,y,.256+.022*sin(6*x+7*y)),(.016,.029,.009),'pearl',3)
    return e.done('Raw hides with uneven natural edges',[3])
