"""Use the palettes and fracture types of the existing loose freight models."""
from math import tau, sin, cos, pi
from random import Random


def fragments(e,t,low=False):
    rng=Random(774)
    for j,(x,y,z,r) in enumerate([(-.24,.193,.01,.398),(.291,.138,0,.347),(.03,.099,.346,.382),
                                  (-.442,-.331,.011,.181),(-.076,-.26,.021,.226),(.322,-.305,0,.203)]):
        n=6+j%3
        angles=[(i+rng.uniform(-.17,.17))*tau/n for i in range(n)]
        loops=[]
        for h,f in [(0,.71),(.531,1),(1.027,.757),(1.382,.327)]:
            loops.append([(x+r*f*rng.uniform(.816,1.127)*cos(a),y+r*f*sin(a),z+r*h*(.48 if low else 1)*rng.uniform(.932,1.068)) for a in angles])
        obj=e.loft('fragment',loops,t[j%len(t)],1+j)
        obj.data.materials.append(e.mat(t[-1]))
        for f in obj.data.polygons:
            if f.index%11==3: f.material_index=1
        for k in range(3):
            start=Vector(loops[1][k])
            end=Vector(loops[2][k])
            e.rod(start.lerp(end,.09),start.lerp(end,.81),.006,'rolled' if k==0 else 'char',1+j,7)
        for k in range(4):
            w=r*.092
            e.oval((x+r*1.04*sin(k*1.57),y+r*1.029*cos(k*1.57),w*.46),(w,w*.74,w*.54),t[k%len(t)],1+j)
    return e.done(e.good.replace('_',' ')+' fragments',[1,3,5])


def build_coal():
    e=MarketGoods('coal',27,22)
    supply_paint(e,'shale','25201d','443b32','736759')
    return fragments(e,['shale','char','shale','slate'],True)


def build_fuel_coal():
    e=MarketGoods('fuel_coal',19)
    for j,t in enumerate(['golden','scarlet']):
        e.loft('flame',[[(x+w*cos(k*tau/14),-.045*j+.71*w*sin(k*tau/14),z) for k in range(14)]
                        for x,w,z in [(.585,.012,.611),(.599,.115-.038*j,.701),(.562,.086-.041*j,.794),(.613,.052-.041*j,.884),(.57,.005,1.011-.135*j)]],t,11+j)
    return fragments(e,['char','navy','char','rolled'])


def build_charcoal():
    e=MarketGoods('charcoal',29,25)
    for j in range(5):
        prior=set(e.k.col.objects)
        outline=[(-.133,0),(.128,0),(.142,.172),(.096,.238),(.061,.153),(.047,.239),(-.043,.234),(-.066,.164),(-.071,.22),(-.138,.181)]
        e.loft('split',[[(x,y,z) for y,z in outline] for x in [-.478,.478]],'char',j+1)
        for k in range(3):
            e.pipe('grain',[(-.417+i*.051,-.133,.049+.058*k+.013*sin(i*.92+k)) for i in range(17)],.005,'slate',j+1)
        e.pipe('ash',[(-.419,.098,.235),(-.274,.092,.248),(.118,.099,.235)],.009,'slate',j+1)
        e.layout(prior,(.057*sin(j),(.326*(j-1)) if j<3 else .321*(j-3.5),.247*(j//3)),.119*cos(j*4))
    return e.done('Ash tipped charcoal splits',[1,2,4])


def porous_ore(good,t,n):
    e=MarketGoods(good,25)
    rng=Random(321)
    supply_paint(e,'oxide','5d2e23','9a4b27','df8346')
    if good=='coke' and not e.small:
        supply_paint(e,'anthracite','121421','29303e','565665')
        t='anthracite'
        supply_paint(e,'pore','090b12','131520','191b27')
    for j,(x,y,z,r) in enumerate([(0,.21,0,.568),(-.311,-.29,0,.341),(.299,-.34,0,.304)]):
        rings=[]
        for h,f in [(0,.817),(.473,1),(1.029,.808),(1.388,.487),(1.519,.233)]:
            rings.append([(x+r*(f*cos(a)+h*.085),y+.806*r*f*sin(a),z+r*h*rng.uniform(.859,1.066)) for k in range(12) for a in [k*tau/12+rng.uniform(-.11,.11)]])
        e.loft('nodules',rings,t,1+j)
        if not e.small:
            edge='rolled' if good=='coke' else 'husk'
            # Short broken ridges follow the faces without striping the whole rock.
            for k in [7,9,10]:
                h=2+k%2
                a,b=Vector(rings[h][k]),Vector(rings[h][k+1])
                e.rod(a.lerp(b,.05),a.lerp(b,.69),.008,edge,1+j,7)
            for k in range(26):
                p=Vector(rings[1+k%3][6+k%6]).lerp(Vector(rings[2+k%3][6+k%6]),rng.uniform(.1,.87))
                p.y-=.009
                w=r*rng.uniform(.013,.061)
                e.oval(p,(w,w*.72,w*.53),edge if k%4==0 else 'char' if good=='coke' else 'umber',1+j)
        for k in range(n):
            a=rng.uniform(-2.66,-.643)
            w=r*rng.uniform(.096,.213) if n<22 else r*rng.uniform(.024,.085)
            h=rng.uniform(.458,1.242)
            q=1-(h-.46)*.397
            p=(x+r*(q*cos(a)+h*.085),y+.806*r*q*sin(a),z+r*h)
            if good=='coke' and not e.small:
                axis=Vector((cos(a),sin(a),.5)).normalized()
                u=Vector((-sin(a),cos(a),0))
                v=axis.cross(u)
                e.loft('cavity',[[Vector(p)+w*(u*cos(phi)*scale+v*sin(phi)*scale*.62+axis*depth)
                    for i in range(9) for phi in [tau*i/9]]
                    for scale,depth in [(1,0),(.89,.13),(.67,.065)]],'pore',1+j)
            else:
                e.oval(p,(w,w*1.17,w*.57),'char' if n<22 else 'umber',j+1,-.52)
    return e.done('Porous '+good.replace('_',' '),[1,2,3])


def build_coke(): return porous_ore('coke','slate',18)
def build_bog_iron_oxide(): return porous_ore('bog_iron_oxide','oxide',35)


def build_waste_metal():
    e=MarketGoods('waste_metal',28,24)
    for j in range(4):
        loops=[]
        for k in range(62):
            a=.135*k+j
            x,y,z=.338*sin(a+j)+.113*j,.331*cos(a)+.099*j,.009*k+.061*j
            loops.append([(x+d*cos(a),y+d*sin(a),z+w) for d,w in [(-.013,0),(.013,0),(.013,.099),(-.013,.099)]])
        e.loft('swarf',loops,['slate','rolled','umber','ice'][j],1+j)
    return e.done('Curled metal shavings and oxidised swarf')


def build_salvaged_plastic():
    e=MarketGoods('salvaged_plastic',28)
    e.block('offcut',(.087,.051,.076),(.774,.611,.106),'scarlet',1,.039)
    e.oval((-.263,.151,.311),(.43,.117,.136),'khaki',2,-.75)
    e.oval((-.275,.063,.341),(.212,.051,.058),'paper',3,-.75)
    prior=set(e.k.col.objects)
    for j in range(6):
        e.oval((.039*sin(j*4),0,.133*j),(.208,.129,.121),'ice' if j%2 else 'enamel_teal',4,.39*cos(5*j))
    e.pin('neck',(0,0,.817),.091,.172,'enamel_teal',5)
    e.ring('rim',(0,0,.906),(0,0,1),.067,.106,.046,'sky',5)
    e.layout(prior,(-.292,-.204,.141),.926,'Y')
    return e.done('Crushed bottle and offcuts',[1,4])


def build_spoil():
    e=MarketGoods('spoil',32)
    supply_paint(e,'overburden','49352c','785946','9d7b5b')
    rng=Random(410)
    e.loft('bank',[[(r*cos(a)*rng.uniform(.88,1.12),r*.591*sin(a),h*rng.uniform(.87,1.07))
                     for j in range(32) for a in [j*tau/32]]
                    for r,h in [(.933,0),(.879,.06),(.627,.179),(.414,.277),(.196,.371),(.047,.411)]],'overburden',1)
    for j in range(16):
        a=j*2.4
        r=.86 if j<8 else .619 if j<13 else .31
        e.loft('shale',[[(r*cos(a)+w*cos(b),r*.59*sin(a)+w*.608*sin(b),z+.379*(1-r)) for i in range(5) for b in [i*tau/5+a]]
                        for w,z in [(.114,0),(.142,.037),(.064,.098)]],'slate' if j%3 else 'overburden',2+j%4)
    for j in range(79):
        a=j*2.4
        r=.917*(j/79)**.5
        w=rng.uniform(.009,.034)
        e.oval((r*cos(a),r*.58*sin(a),.418*(1-r)),(w,w*.8,w*.6),'khaki' if j%2 else 'umber',1)
    if not e.small:
        for mesh in e.k.col.objects:
            for v in mesh.data.vertices:
                v.co.z *= 1.85*(1+.076*sin(v.co.x*12))
                v.co.x += .172*v.co.z
    return e.done('Low mound of disturbed soil and shale',[1,2,3])


def build_clay():
    e=MarketGoods('clay',27,21)
    supply_paint(e,'loam','784133','b96a4b','e8996a')
    for j in range(4):
        prior=set(e.k.col.objects)
        e.loft('cake',[[((.431+.022*sin(k*7+j))*signed_power(cos(k*pi/10),.55)*w,
                         .249*signed_power(sin(k*pi/10),.65)*w,z+.018*sin(k*4+j))
                        for k in range(20)] for w,z in [(.85,.01),(1,.053),(.965,.151),(.814,.227)]],'loam',1+j)
        for i in range(3):
            e.pipe('split',[(-.274+i*.184+.016*sin(k*3),-.239+.024*k,.14+.019*k) for k in range(6)],.008,'umber',1+j)
        e.layout(prior,(.041*j,.26*(1-j%2*2),.188*(j//2)),.21*sin(j*5))
    return e.done('Soft red clay with scrape marks',[1,2,3,4])


def build_dirt():
    e=MarketGoods('dirt',16)
    for i,(x,y,w,h) in enumerate([(0,.135,.624,.616),(-.363,-.219,.429,.299),(.398,-.246,.317,.231)]):
        e.spin((x,y),[(w*r,h*z) for r,z in [(0,0),(1,.002),(.762,.211),(.42,.676),(.26,.88),(.127,.969),(0,1)]],'umber' if i==0 else 'husk',i+1)
        for j in range(54):
            a=j*2.4
            r=.88*(j/54)**.5
            u=.011+.007*cos(3*j)
            e.oval((x+w*r*cos(a),y+w*r*sin(a),h*(1-r)+.009),(u,u*.83,u*.68),'husk' if i==0 else 'pearl',i+1)
    for i in range(27):
        x=.63*cos(i*2.4)
        e.oval((x,-.47+.162*sin(i*2.4),.032),(.039,.042,.026),'husk' if i%2 else 'umber',4)
    return e.done('Fine earth and scattered clods',[1,2,3])
