"""Fresh and prepared staples based on the installed foods and preserve kit."""
from math import tau, sin, cos, pi


def build_berries():
    e=MarketGoods('berries',28)
    for j in range(8):
        a=j*tau/5
        r=.388 if j<5 else .196
        x,y=r*cos(a),r*sin(a)
        z=.21 if j<5 else .481
        e.oval((x,y,z),(.221,.214,.208),'scarlet' if j%3 else 'navy',j+1)
        e.oval((x-.058,y-.154,z+.116),(.038,.024,.033),'paper',j+1)
        for k in range(5):
            a=tau*k/5
            e.oval((x+.038*cos(a),y+.038*sin(a),z+.199),(.023,.023,.011),'umber' if j%3 else 'rolled',j+1)
        e.pin('calyx',(x,y,z+.207),.046,.008,'char',j+1,n=5)
    for s in (-1,1): leaf_blade(e,(.046,.126,.571),(.572*s,.248,.833),.137,s*.12,'leaf',10)
    return e.done('Red and blue wild berries with leafy sprig',[1,4,5,6])


def mushroom(e,x,y,z,k,i,roasted):
    before=set(e.k.col.objects)
    e.spin((0,0),[(0,0),(.128,0),(.136,.074),(.082,.27),(.083,.399),(0,.407)],'paper',i)
    e.spin((0,0),[(0,.31),(.186,.309),(.342,.371),(.348,.407),(.308,.501),(.207,.607),(.106,.643),(0,.65)],'umber' if roasted else 'husk',i+1)
    for j in range(18):
        a=2.4*j
        r=.066*(j+1)**.5
        e.oval((r*sin(a),r*cos(a),.65-.16*(r/.31)**2),(.027,.016,.009),'husk' if roasted else 'pearl',i+1)
    for j in range(14):
        a=j*tau/14
        e.rod((.109*cos(a),.109*sin(a),.311),(.296*cos(a),.296*sin(a),.361),.011,'pearl',i+1)
    for ob in set(e.k.col.objects)-before:
        ob.data.transform(Matrix.Translation((x,y,z)) @ Matrix.Rotation(.27*sin(i*4),4,'Y') @ Matrix.Diagonal((k,k,k,1)))


def build_mushrooms():
    e=MarketGoods('mushrooms',12)
    mushroom(e,-.248,.163,.08,1.229,1,False)
    mushroom(e,.246,-.013,.037,.923,3,False)
    mushroom(e,-.057,-.388,.011,.547,5,False)
    return e.done('Three chestnut mushrooms with fluted gills',[2,4,6])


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
    # The cut face is a single cap and stem with two inset gill fans.
    for j,(x,y,z,a,k) in enumerate([(-.462,-.076,.177,1.42,.86),(.468,-.079,.204,-1.48,.83),
                                    (-.29,.304,.241,.274,1.08),(.281,.272,.278,-.348,1.08),
                                    (.214,-.264,.367,-.865,1.1),(-.124,-.431,.468,-.183,1.24)]):
        before=set(e.k.col.objects)
        outline=[(-.082,-.202),(-.093,.022),(-.146,.036),(-.182,-.058),(-.245,-.071),(-.295,-.014)]
        outline += [(-.303*cos(t),.039+.217*sin(t)) for t in [i*pi/24 for i in range(25)]]
        outline += [(.295,-.014),(.245,-.071),(.182,-.058),(.146,.036),(.093,.022),(.082,-.202)]
        e.soft_loft('seared slice',[[(u*f,v*f,h) for u,v in outline] for f,h in
                    [(.91,0),(1,.014),(1,.075),(.95,.094),(.91,.098)]],'amber',2+j,1)
        e.loft('cut face',[[(u*.884,v*.87,h) for u,v in outline] for h in (.091,.103)],'pearl',2+j)
        for side in (-1,1):
            arc=[(side*(.076+.161*sin(t)),.012+.089*cos(t),.108) for t in [i*.12 for i in range(17)]]
            e.pipe('gills',arc,.033,'umber',2+j)
            for i in range(2,16,3):
                p=Vector(arc[i])
                e.rod(p+Vector((-.015*side,-.027,.031)),p+Vector((.005*side,.02,.031)),.005,'husk',2+j)
            e.pipe('grain',[(side*.045,-.156,.106),(side*.026,-.072,.106),(side*.039,.002,.106)],.006,'paper',2+j)
        e.oval((-.073,.172,.104),(.079,.019,.01),'paper',2+j)
        for ob in set(e.k.col.objects)-before:
            ob.data.transform(Matrix.Translation((x,y,z)) @ Matrix.Rotation(a,4,'Z') @ Matrix.Rotation(.317,4,'X') @ Matrix.Scale(k,4))
    for x,y in [(-.366,-.342),(.007,.148),(.466,.011)]:
        for j in range(3):
            before=set(e.k.col.objects)
            e.oval((.054,0,0),(.1,.042,.027),'leaf',10,0,.18)
            e.layout(before,(x,y,.534),.33+j*1.894)
    for x in [-.114,.011]:
        e.pipe('steam',[(x+.038*sin(t*7),.599,.504+.328*t) for t in [j/20 for j in range(21)]],.018,'paper',12)
    return e.done('Skillet of sliced chestnut mushrooms with browned edges, paired gills and parsley',[1,2,3,4])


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
