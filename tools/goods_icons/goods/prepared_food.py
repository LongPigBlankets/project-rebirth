"""Bread and plated meals, matching their approved food posters."""
from math import cos, sin, pi


def crumb_patch(e, name, pos, width, depth, angle, tone, label, phase=0):
    # A low, irregular oval for blisters on the flatbread and air pockets in the crumb.
    def pt(a,r,h):
        u = r*(1+.15*sin(3*a+phase)+.13*cos(5*a))*cos(a)*width
        v = r*(1+.13*cos(4*a-phase))*sin(a)*depth
        return (pos[0]+u*cos(angle)-v*sin(angle),pos[1]+v*cos(angle)+u*sin(angle),pos[2]+h)
    e.soft_loft(name,[[pt(j*pi/12,r,h) for j in range(24)]
                for r,h in [(.88,-.008),(1,.003),(.85,.009),(.28,.014)]],tone,label,1)


def build_bread():
    e = Preserve('bread',0,29)
    # A springy, scored country loaf. Follow its dome for the torn edge and seeds.
    def dome(u,v):
        return (.123+.58*u,.418+.532*v,.122+.896*max(.001,1-u*u-v*v)**.56)

    def crust(a,r,z):
        x,y,h = dome(r*cos(a),r*sin(a))
        return (x,y,z if z is not None else h)

    loaf = e.soft_loft('boule',[[crust(i*pi/32,r,z) for i in range(64)] for r,z in
        [(.74,.008),(.94,.025),(1,.073),(1,.129)]+[(cos(i*pi/32),None) for i in range(1,16)]],
        'smoked_skin',1)
    e.hosts.append(loaf.name)
    for name,offset,width,depth,paint in [('split',.018,.157,.012,'drum_brown'),
                                         ('crumb',-.024,.119,.023,'wheat_light')]:
        loops = []
        for j in range(25):
            t = (j-12)/12
            w = width*(1.006-t*t)**.79
            row = []
            for i in range(20):
                a = i*pi/10
                v = offset+w*cos(a)+.021*sin(5*t)
                x,y,z = dome(.669*t-.42*v,-.315+.394*t+.84*v)
                row.append((x,y,z+depth+.007*sin(a)))
            loops.append(row)
        e.soft_loft(name,loops,paint,1,1)

    for u,v,turn in [(-.635,-.36,-.03),(-.493,-.194,-.945),(-.329,-.073,.177),
                     (.112,-.729,.29),(.361,-.504,.285),(.515,-.52,.88),(.343,-.738,.181)]:
        loops = []
        for t,w in [(-1,.002),(-.66,.02),(-.18,.027),(.56,.024),(1,.002)]:
            row = []
            for i in range(12):
                a = i*pi/6
                x,y,z = dome(u+.076*t*cos(turn)-w*cos(a)*sin(turn),
                             v+.08*t*sin(turn)+w*cos(a)*cos(turn))
                row.append((x,y,z+.012+.014*sin(a)))
            loops.append(row)
        e.soft_loft('oat',loops,'label_paper',1,1)

    before = set(e.k.col.objects)
    flat = e.soft_loft('flatbread',[[((w+.011*sin(4*a))*cos(a),.813*w*sin(a),z)
                        for a in (i*pi/20 for i in range(40))] for w,z in
                        [(.297,0),(.403,.023),(.439,.072),(.427,.126),(.37,.156),(.269,.17),(.119,.17)]],
                        'grain_husk',2)
    e.hosts.append(flat.name)
    for i,(x,y,w,d,a) in enumerate([(-.174,.068,.174,.098,.38),(.065,-.116,.14,.076,.23),
                                    (.17,.091,.122,.068,-.26)]):
        crumb_patch(e,'toasted',(x,y,.165),w,d,a,'smoked_skin',2,i)
    for ob in set(e.k.col.objects)-before:
        ob.data.transform(Matrix.Translation((-.324,-.467,.12)) @ Matrix.Rotation(.336,4,'X'))

    # Upright end slice, with a narrow toasted border around the cut surface.
    before = set(e.k.col.objects)
    def arch(r,h):
        return [(.335*r*cos(a),r*(.398*sin(a)-.153),h)
                for a in (i*pi/28 for i in range(29))]+[(-.288*r,-.18*r,h),(.288*r,-.18*r,h)]
    for name,tone,profile in [
        ('heel','smoked_skin',[(.72,-.136),(.94,-.118),(1,-.058),(1,.082),(.976,.12),(.92,.122)]),
        ('cut','label_paper',[(.862,.117),(.887,.126),(.847,.134),(.748,.135)])]:
        e.soft_loft(name,[arch(r,h) for r,h in profile],tone,3)
    for i,(x,y,w,d,a) in enumerate([(-.131,.043,.069,.034,.64),(.128,-.004,.053,.031,-.33),
                                   (.014,-.082,.041,.022,-.32),(-.192,-.071,.029,.018,.47)]):
        crumb_patch(e,'air_pocket',(x,y,.134),w,d,a,'jute_light',3,i)
    for ob in set(e.k.col.objects)-before:
        ob.data.transform(Matrix.Translation((.395,-.477,.228)) @ Matrix.Rotation(-.34,4,'Z')
                          @ Matrix.Rotation(1.286,4,'X'))
    return e.finish('Scored country loaf with rolled oats, blistered flatbread and a cut heel')


def meal_bowl(e,x,y,r,h,paint,rim,label):
    """Turn a deep glazed bowl with a short foot and contrasting rolled lip."""
    body = e.lathe('bowl',x,y,[(z*h,w*r) for z,w in [
        (0,.306),(.008,.38),(.114,.389),(.135,.368),(.198,.518),
        (.334,.704),(.636,.92),(.94,.996),(.987,1),
        (.986,.923),(.78,.84),(.36,.517)]],paint,label)
    e.hosts.append(body.name)
    e.lathe('rim',x,y,[(h-.043,r*.978),(h-.021,r*1.003),(h,r*1.004),
            (h+.006,r*.966),(h,r*.921),(h-.049,r*.932),(h-.089,r*.91),(h-.115,r*.862),
                       (h-.12,r*.78),(h-.122,r*.64)],rim,label+1)
    return body


def pasta_plate(e,x,y):
    e.lathe('pasta_plate',x,y,[(0,.232),(.039,.306),(.149,.452),(.219,.493),
            (.251,.49),(.254,.441),(.207,.406),(.091,.261)],'flour_white',4)
    e.oval('pasta',(x,y,.196),(.408,.404,.142),'grain_husk',5)
    # Wide twisting ribbons, loosely wound around the centre.
    for j in range(7):
        loops = []
        for i in range(33):
            t = i/32
            a = j*2.41+t*pi*1.36
            b = 3*a+j*.812
            w = .366-.162*t+.024*cos(5*a)
            h = .276+.154*t+.071*cos(b)
            twist = .82*sin(b+.9)
            row = []
            for s,d in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                r = w+s*.059*sin(twist)+d*.017*cos(twist)
                row.append((x+r*cos(a),y+r*sin(a),h+s*.059*cos(twist)-d*.017*sin(twist)))
            loops.append(row)
        e.soft_loft('tagliatelle',loops,'wheat_light' if j%2 else 'enamel_yellow',5)
    for i in range(9):
        a = i*2*pi/9
        e.oval('tomato',(x+.172*cos(a),y+.136*sin(a),.447+.021*cos(4*a)),
               (.096,.1,.063),'cap_red',6)
    e.oval('sauce',(x,y,.484),(.221,.158,.085),'cap_red',6)
    for u,v in [(-.095,.071),(.025,-.063)]:
        crumb_patch(e,'sheen',(x+u,y+v,.556),.068,.022,.41,'cured_ham',6)


def skewer(e,x,y,angle,count,pepper,label):
    start = set(e.k.col.objects)
    half = .116*count
    e.pin('bamboo',(0,0,.141),.019,2*half+.364,'jute_light',label,'X',32)
    for i in range(count):
        u = .232*(i+.5)-half
        if i==count-2:
            e.block('pepper',(u,0,.14),(.224,.239,.228),pepper,label+1,.063)
            e.oval('pepper_glint',(u-.043,-.054,.249),(.021,.046,.017),
                   'wheat_light' if pepper=='enamel_green' else 'cured_ham',label+1)
            continue
        # Rounded irregular chunks with parallel sear marks over the top edge.
        loops = []
        for z,w in [(.021,.07),(.036,.115),(.164,.129),(.235,.112),(.263,.087),(.27,.033)]:
            row = []
            for j in range(24):
                a = j*pi/12
                r = w*(1+.077*sin(5*a+16*z+3*i))
                row.append((u+r*signed_power(cos(a),.38),r*signed_power(sin(a),.42),z))
            loops.append(row)
        e.soft_loft('grilled_meat',loops,'terracotta',label)
        for s in (-1,1):
            e.soft_loft('char',[[(u+s*.044+v*.31+r*cos(a),v,z+r*sin(a))
                        for a in (k*pi/6 for k in range(12))]
                        for v,z,r in [(-.122,.162,.006),(-.115,.222,.018),(-.081,.257,.02),
                                      (-.02,.271,.017),(.069,.265,.014),(.111,.228,.003)]],
                        'residue_brown',label)
    for ob in set(e.k.col.objects)-start:
        ob.data.transform(Matrix.Translation((x,y,0)) @ Matrix.Rotation(angle,4,'Z'))


def build_cooked_food():
    e = Preserve('cooked_food',0,34)
    x,y = .317,.545
    meal_bowl(e,x,y,.481,.578,'denim','cream',1)
    e.pin('soup_edge',(x,y,.534),.441,.042,'smoked_skin',3,n=96)
    e.pin('soup',(x,y-.022,.557),.412,.008,'soda_orange',3,n=96)
    e.glint(x,y,[(.182,.309,-.73,.035),(.224,.371,-.731,.152),
                  (.359,.451,-.712,.168),(.493,.479,-.686,.118)],'tray_blue',1)
    crumb_patch(e,'broth_glint',(x-.256,y+.173,.563),.122,.023,.578,'enamel_yellow',3)
    pasta_plate(e,-.323,-.064)
    skewer(e,.124,-.554,.694,5,'cap_red',7)
    skewer(e,.434,-.878,.696,3,'enamel_green',9)
    info = e.finish('Tomato tagliatelle, a blue bowl of soup and two grilled pepper and meat skewers')
    # The highlights on the soup and glazed ceramic are clear bands of colour.
    for label in (1,2,3):
        info['stipple']['groups'][0]['labels'].remove(label)
    return info


def build_cooked_rice():
    from random import Random
    e = Preserve('cooked_rice',0,15)
    meal_bowl(e,0,0,.734,.585,'yarn_teal','cap_soda_teal',1)

    # A soft body behind the clumps keeps the rim filled from edge to edge.
    profile = [(.503,.59),(.535,.663),(.59,.661),(.735,.503),
               (.858,.373),(.948,.219),(.986,.101),(.993,.03)]
    e.lathe('rice',0,0,profile,'flour_white',3)
    rng = Random(32)
    for i,(z,r,n) in enumerate([(.58,.574,30),(.656,.514,26),(.725,.434,22),
                               (.798,.342,18),(.876,.251,14),(.924,.158,9),(.967,.068,5)]):
        for j in range(n):
            a = (j+rng.uniform(-.23,.23))*2*pi/n+i*.516
            u = r+rng.uniform(-.035,.006)
            e.oval('clump',(u*cos(a),u*sin(a),z+rng.uniform(-.022,.021)),
                   (rng.uniform(.078,.128),.072,rng.uniform(.045,.067)),
                   'rice_white' if rng.random()<.47 else 'flour_white',3,rng.uniform(-.48,.48))
    # Only a few individual cooked grains catch the light at the crown.
    for x,y,z,a in [(-.142,-.26,.933,-.51),(-.014,-.247,.958,-.31),
                    (.129,-.238,.963,.51),(-.026,-.12,1.026,-.23),
                    (-.197,-.338,.883,-.83),(-.052,-.346,.903,-.78),
                    (.073,-.343,.888,-.29),(.103,-.161,1.004,.21)]:
        e.oval('kernel',(x,y,z),(.069,.039,.031),'rice_white',3,a)

    # Two tapered wisps keep the cooked bowl distinct from the loose rice heap.
    for x,z,size in [(-.102,1.101,.91),(.126,1.093,.64)]:
        e.soft_loft('steam',[[(x+size*(u+w*cos(a)),.016*sin(a),z+size*h)
                    for a in (i*pi/8 for i in range(16))] for u,h,w in
                    [(0,0,.003),(-.081,.069,.038),(-.069,.136,.056),(.066,.233,.043),
                     (.059,.311,.038),(.014,.364,.026),(-.051,.399,.004)]],'steel',4)
    info = e.finish('Steaming mound of cooked rice in a footed teal bowl')
    for label in (3,4):
        info['stipple']['groups'][0]['labels'].remove(label)
    return info
