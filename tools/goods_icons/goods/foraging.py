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
        e.pin('calyx',(x,y,z+.207),.046,.008,'char',j+1,n=5)
    for s in (-1,1): leaf_blade(e,(.046,.126,.571),(.572*s,.248,.833),.137,s*.12,'leaf',10)
    return e.done('Red and blue wild berries with leafy sprig',[1,4,5,6])


def mushroom(e,x,y,z,k,i,roasted):
    before=set(e.k.col.objects)
    e.spin((0,0),[(0,0),(.128,0),(.136,.074),(.082,.27),(.083,.399),(0,.407)],'paper',i)
    e.spin((0,0),[(0,.31),(.186,.309),(.342,.371),(.348,.407),(.308,.501),(.207,.607),(.106,.643),(0,.65)],'umber' if roasted else 'husk',i+1)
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
    if cooked:
        for j in range(3):
            e.pin('lemon',(.282+.113*j,.377-.094*j,.193),.116,.05,'canvas_gold',14,n=24)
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
        for k in range(3):
            x=.038+.116*k
            e.pipe('score',[(x+.037*sin(u),-.294*cos(u),.31*sin(u)) for u in [.34,.65,.92,1.26,1.5,1.83]],.012,'umber' if cooked else 'pearl',3+j)
        e.layout(prior,(.062*j,.134-.435*j,.391-.021*j),.661 if j else pi+.32)
    if cooked: e.pin('plate',(0,0,.057),.766,.112,'paper',6,n=64)
    return e.done('Roast joints on a plate' if cooked else 'Fresh bone-in game',[3,4])


def build_wild_game(): return game_leg('wild_game',False)
def build_cooked_meat(): return game_leg('cooked_meat',True)


def build_dairy_products():
    e=MarketGoods('dairy_products',21)
    e.spin((-.236,.184),[(0,0),(.24,0),(.258,.06),(.258,.634),(.229,.761),(.139,.883),(.128,1.087),(0,1.087)],'milkwhite',1)
    e.pin('cap',(-.236,.184,1.076),.155,.074,'navy',2,n=40)
    e.pin('label',(-.236,.184,.411),.26,.268,'ice',1,n=48)
    e.loft('wedge',[[(-.117,-.421,z),(.597,-.421,z),(.563,.126,z),(.281,.092,z)] for z in [.014,.352]],'golden',3)
    for x,z in [(.055,.218),(.282,.149),(.416,.246),(.494,.101)]:
        e.pin('hole',(x,-.423,z),.041,.012,'husk',3,'Y',22)
    return e.done('Milk bottle and cheese wedge',[1,3])


def build_cooked_mushrooms():
    e=MarketGoods('cooked_mushrooms',39)
    e.spin((0,0),[(0,0),(.31,0),(.544,.097),(.628,.29),(.566,.267),(0,.174)],'navy',1)
    for j in range(5):
        a=j*tau/5
        mushroom(e,.351*cos(a),.343*sin(a),.126,.613,2+2*j,True)
    leaf_blade(e,(-.053,0,.466),(.271,0,.612),.076,.056,'leaf',13)
    return e.done('Bowl of browned mushrooms with herbs')


def build_beeswax():
    e=MarketGoods('beeswax',27,25)
    for j in range(3):
        e.block('wax',((j-.5)*.442 if j<2 else 0,0,.128+.245*(j//2)),(.427,.857,.251),'golden',1+j,.047)
    for j in range(3):
        e.pin('impression',((j-1)*.089,0,.498),.048,.005,'husk',3,n=6)
    return e.done('Three cast golden wax bars')


def build_hides():
    e=MarketGoods('hides',37,-18)
    contour=[(-.466,.582),(-.166,.455),(.171,.459),(.491,.578),(.362,.303),(.423,.038),(.344,-.295),(.482,-.539),(.161,-.416),(0,-.539),(-.167,-.431),(-.501,-.573),(-.354,-.294),(-.437,.022),(-.326,.324)]
    for j in range(3):
        e.loft('hide',[[(x-.042*j,y+.085*j,.081*j+z+.029*sin(6*x+7*y)) for x,y in contour] for z in [0,.087]],['umber','pearl','husk'][j],j+1)
    return e.done('Raw hides with uneven natural edges',[3])
