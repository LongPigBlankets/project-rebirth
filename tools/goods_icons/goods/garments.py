"""Bales, technical textiles, and garments."""
from math import pi, sin, cos, tau


def build_fibre_crops():
    e=MarketGoods('fibre_crops',12)
    if e.small: return bale(e,'paper')
    for j,(x,z) in enumerate([(-.436,.88),(-.208,.41),(.184,1.24),(.496,1.24),(.693,.996)]):
        e.rod((-.385,0,0),(x,0,z),.022,'husk',1)
        e.oval((x,0,z),(.109,.093,.133),'golden',2,-.4)
        if j<2:
            for k in range(5):
                e.oval((x+.16*sin(tau*k/5),-.161,z+.127*cos(tau*k/5)),(.184,.17,.194),'milkwhite',3+j)
            for s in [-1,1]:
                leaf_blade(e,(x,-.203,z-.26),(x+s*.34,-.152,z),.046,-.092*s,'umber',6+j)
    for j in range(8):
        e.pipe('flax',[(-.467+.133*k,-.396+.008*j,.053+.011*j+.0035*j*k+.17*sin(.46*k-.45*j)*k/9) for k in range(10)],.031,'paper' if j%2 else 'pearl',9+j%2)
    return e.done('Cotton bolls, seed heads and strands of flax')


def build_silk():
    supply={'velvet':('431352','8238a5','bc76df'),'selvedge':('84229d','c883ea','f5cff9'),'plum':('260d43','50116b','6c2589')}
    if globals().get('RB_CARGO'): return textile_bolt('silk',*supply,paints=supply)
    e=MarketGoods('silk',22,38)
    for key,values in supply.items(): supply_paint(e,key,*values)
    e.pin('roll',(0,0,.34),.326,.832,'velvet',1,'X',64)
    line=[]
    for j in range(132):
        a=tau*j/52
        r=.037+.00218*j
        line.append((.418,r*cos(a),.34+r*sin(a)))
    e.pipe('coil',line,.024,'plum',2)
    e.loft('drape',[[(-.416,-t,z),(.416,-t,z),(.416,-t,z+.039),(-.416,-t,z+.039)] for t,z in [(0,.012),(.36,.065),(.58,.085),(.784,.064),(.94,0)]],'velvet',3)
    return e.done('Purple silk, unfurling from a wound bolt')


def build_aramid():
    if globals().get('RB_CARGO'): return textile_bolt('aramid','enamel_gold','canvas_gold','residue_brown')
    e=MarketGoods('aramid',45,19)
    for axis in [0,1]:
        for i in range(9):
            rows=[]
            for j in range(55):
                a=(i-4)*.125
                b=(j-27)/48
                x,y=(a,b) if axis else (b,a)
                z=.052+.026*cos(pi*(i+j/6+axis+.5))+.48*x*x+.146*y
                rows.append([(x+axis*s,y+(1-axis)*s,z+t) for s,t in [(-.061,0),(.061,0),(.061,.029),(-.061,.029)]])
            e.loft('weave',rows,'golden' if axis else 'husk',1)
    for s in (-1,1):
        e.pipe('binding',[(s*.571,y,.226+.146*y) for y in (-.563,.563)],.028,'golden',2)
    return e.done('Gold aramid sample with interlaced warp and weft')


def work_boot(e,x,y,t,i):
    prior=set(e.k.col.objects)
    e.block('sole',(0,0,.047),(.237,.498,.085),'char',i,.042)
    e.oval((0,-.046,.121),(.118,.223,.094),t,i)
    e.pin('shaft',(0,.115,.259),.108,.331,t,i,n=32)
    e.ring('cuff',(0,.115,.423),(0,0,1),.092,.119,.039,'slate',i+1)
    e.pin('lining',(0,.115,.427),.09,.007,'char',i+1)
    for j in range(4): e.rod((-.06,.003,.183+.047*j),(.06,.003,.183+.047*j),.01,'husk',i)
    e.layout(prior,(x,y,0),-.78)


def build_rubber():
    e=MarketGoods('rubber',23,31)
    for i in range(3):
        e.block('sheet',(0,0,.072+.139*i),(.797,.534,.139),'char',1+i,.063)
        if not e.small:
            e.pipe('fold',[(-.291,-.269,.084+.139*i),(.31,-.269,.084+.139*i)],.006,'slate',1+i)
    if e.small:
        for x in [-.245,.245]: e.block('band',(x,0,.224),(.037,.546,.408),'khaki',5,.012)
    else:
        for i in range(2): work_boot(e,-.784+.24*i,.593,'slate',5+i*2)
        e.block('latex',(.077,.526,.337),(.34,.291,.34),'amber',9,.048)
    return e.done('Folded rubber sheets, boots and raw gum')


def jacket(good,t):
    e=MarketGoods(good,10)
    winter=good=='cold_weather_clothing'
    high=good=='industrial_protective_equipment'
    hem='navy' if high else t
    e.loft('body',[[(w*cos(i*tau/28),d*sin(i*tau/28),z) for i in range(28)]
        for z,w,d in [(.16,.417,.242),(.44,.39,.216),(.792,.42,.222),(1.052,.378,.2),(1.171,.193,.157)]],t,1)
    if high:
        for z,h,tone in [(.326,.309,'navy'),(.592,.072,'ice'),(.719,.074,'ice')]:
            e.block('panel',(0,-.144,z),(.783,.18,h),tone,2,.033)
    for s in (-1,1):
        a=Vector((s*.321,0,.977))
        b=Vector((s*.562,-.087,.247))
        e.rod(a,b,.13,t,3)
        e.oval(a,(.13,)*3,t,3)
        for f in ([.48,.67,1] if high else [1]):
            e.rod(a.lerp(b,f-.083),a.lerp(b,f),.134,hem if f==1 else 'ice',4)
        e.pipe('pocket',[(s*.307,-.194,.259),(s*.241,-.217,.472)],.018,'char',1)
        e.loft('lapel',[[(s*.186,y,1.202),(s*.31,y,.997),(s*.184,y,1.023),(0,y,.876)] for y in (-.217,-.196)],'paper' if winter else t,5)
    e.rod((0,-.245,.169),(0,-.245,1.013),.016,'paper' if winter else 'char',6)
    if winter:
        e.oval((0,.027,1.176),(.321,.215,.241),'khaki',7)
        e.oval((0,-.16,1.173),(.255,.121,.177),'paper',8)
        e.oval((0,-.196,1.16),(.19,.113,.138),'umber',9)
        e.pipe('scarf',[(.172,-.19,1.204),(.437,-.179,1.144),(.56,-.13,.877),(.684,-.067,.537)],.073,'scarlet',10)
    if high or winter:
        for j in range(2):
            x=-.475+.21*j
            e.oval((x,-.386,.133),(.117,.14,.103),'husk',11+j)
            for i in range(4):
                e.rod((x+(i-1.5)*.05,-.417,.133),(x+(i-1.5)*.055,-.626,.048),.026,'husk',11+j)
        if high:
            e.block('goggles',(.318,-.397,.089),(.499,.188,.154),'ice',13,.068)
            e.block('rim',(.318,-.397,.165),(.522,.199,.037),'char',14,.015)
    else:
        for j in range(2): work_boot(e,.241+j*.302,-.462,'umber',8+j*2)
    return e.done('Utility jacket with cuffs, lapels, zip and matching accessories',[1,3])


def build_leather_goods(): return jacket('leather_goods','husk')
def build_cold_weather_clothing(): return jacket('cold_weather_clothing','khaki')
def build_industrial_protective_equipment(): return jacket('industrial_protective_equipment','limegreen')


def build_luxury_clothing():
    e=MarketGoods('luxury_clothing',11)
    supply_paint(e,'jade','092721','085438','168258')
    e.loft('gown',[[(w*cos(i*tau/64)*(1+f*sin(i*tau/8)),w*.58*sin(i*tau/64)*(1+f*sin(i*tau/8)),z)
                    for i in range(64)] for z,w,f in [(0,.446,.099),(.294,.301,.073),(.589,.204,.044),(.878,.18,.025),
                    (.984,.134,.016),(1.092,.098,0),(1.32,.205,.016),(1.402,.212,.02)]],'jade',1)
    e.oval((0,0,1.397),(.177,.101,.018),'char',2)
    e.loft('tie',[[ (.556+w,y,z),(.556-w,y,z),(.556-w,y+.041,z),(.556+w,y+.041,z)]
                  for z,w,y in [(.264,.006,-.057),(.371,.113,-.049),(1.006,.051,-.021),(1.076,.081,-.022),(1.14,.083,-.018)]],'scarlet',3)
    e.ring('loop',(.556,0,1.186),(0,1,0),.075,.103,.047,'scarlet',4)
    return e.done('Pleated emerald dress and red necktie')


def build_thermoplastic():
    e=MarketGoods('thermoplastic',14)
    e.spin((-.399,.17),[(0,0),(.282,0),(.296,.049),(.295,.84),(.153,1.028),(.149,1.118),(0,1.118)],'ice',1)
    for j in range(4): e.ring('rib',(-.399,.17,.156+.186*j),(0,0,1),.287,.314,.037,'milkwhite',1)
    e.pin('cap',(-.399,.17,1.148),.183,.129,'slate',2,n=40)
    for i in range(14):
        a=tau*i/14
        e.pin('knurl',(-.399+.181*sin(a),.17+.181*cos(a),1.148),.009,.121,'milkwhite',2)
    e.rod((-.014,.216,.632),(.798,-.121,.336),.237,'ice',3,48)
    e.rod((.793,-.119,.338),(.81,-.127,.329),.203,'slate',4,48)
    for j in range(23):
        r=.094*j**.5
        e.pin('pellet',(.082+r*sin(j*2.4),-.388+.502*r*cos(j*2.4),.211-.339*r),.073,.087,'navy',5+j%3,n=24)
    return e.done('Blown bottle, pipe and blue polymer pellets',[1,3])


def build_thermoset_plastic():
    e=MarketGoods('thermoset_plastic',23)
    e.oval((-.39,.212,.518),(.496,.43,.476),'golden',1)
    e.oval((-.42,.126,.521),(.556,.579,.066),'golden',2)
    e.oval((-.39,.212,.532),(.088,.447,.51),'golden',2)
    e.block('bakelite',(.292,0,.206),(.792,.561,.38),'umber',3,.089)
    e.pipe('receiver',[(.292+.451*sin(a),0,.482+.332*cos(a)) for a in [(j-10)*.149 for j in range(21)]],.084,'char',4)
    for s in (-1,1): e.pin('cup',(.292+s*.423,0,.513),.13,.127,'umber',5)
    e.pin('dial',(.292,-.277,.345),.197,.035,'paper',6,'Y',48)
    for j in range(10):
        a=tau*j/10
        e.pin('hole',(.292+.139*cos(a),-.298,.345+.139*sin(a)),.028,.011,'char',6,'Y')
    e.ring('flange',(-.169,-.508,.053),(0,0,1),.079,.238,.083,'slate',7)
    e.ring('neck',(-.169,-.508,.158),(0,0,1),.079,.111,.235,'char',8)
    return e.done('Hard hat, rotary telephone and moulded flange')
