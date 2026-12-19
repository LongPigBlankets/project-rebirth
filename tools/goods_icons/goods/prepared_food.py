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
        return (.107+.585*u,.344+.553*v,.096+.533*max(.001,1-u*u-v*v)**.53)

    def crust(a,r,z):
        x,y,h = dome(r*cos(a),r*sin(a))
        return (x,y,z if z is not None else h)

    loaf = e.soft_loft('boule',[[crust(i*pi/32,r,z) for i in range(64)] for r,z in
        [(.74,.008),(.94,.025),(1,.057),(1,.099)]+[(cos(i*pi/32),None) for i in range(1,16)]],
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
                x,y,z = dome(.606*t-.47*v,-.373+.409*t+.84*v)
                row.append((x,y,z+depth+.007*sin(a)))
            loops.append(row)
        e.soft_loft(name,loops,paint,1,1)

    for u,v,turn in [(-.636,-.39,.31),(-.488,-.247,-.934),(-.322,-.093,.384),
                     (.138,-.662,.36),(.396,-.381,.519),(.551,-.491,.374),(.327,-.764,.415)]:
        loops = []
        for t,w in [(-1,.002),(-.66,.02),(-.18,.027),(.56,.024),(1,.002)]:
            row = []
            for i in range(12):
                a = i*pi/6
                x,y,z = dome(u+.076*t*cos(turn)-w*cos(a)*sin(turn),
                             v+.08*t*sin(turn)+w*cos(a)*cos(turn))
                row.append((x,y,z+.012+.021*sin(a)))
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
        ob.data.transform(Matrix.Translation((-.229,-.93,.155)) @ Matrix.Rotation(.505,4,'X'))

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
        ob.data.transform(Matrix.Translation((.343,-.71,.228)) @ Matrix.Rotation(-.50,4,'Z')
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
    # Broad, folded tagliatelle. Each centreline turns back into the dish.
    # The last coordinate rolls the band about its direction of travel.
    def ribbon(path):
        loops,edge = [],[]
        for i,(u,v,h,roll) in enumerate(path):
            p = Vector(path[max(0,i-1)][:3])
            q = Vector(path[min(len(path)-1,i+1)][:3])
            along = (q-p).normalized()
            side = Vector((-along.y,along.x,0)).normalized()
            up = along.cross(side)
            across = up*cos(roll)+side*sin(roll)
            normal = side*cos(roll)-up*sin(roll)
            centre = Vector((x+u,y+v,h))
            loops.append([centre+across*w+normal*d for w,d in [
                (-.068,0),(-.065,-.009),(.065,-.009),(.068,0),(.065,.009),(-.065,.009)]])
            edge.append([centre+across*(.067+.005*cos(a))+normal*(.006*sin(a))
                         for a in (j*pi/4 for j in range(8))])
        e.soft_loft('tagliatelle',loops,'egg_pasta',5,3)
        e.soft_loft('cut_edge',edge,'label_paper',5,3)

    e.oval('pasta',(x,y,.206),(.414,.401,.142),'egg_pasta',5)
    # A loop raised behind the sauce and two lower curls at the plate edges.
    ribbon([(-.285,.026,.266,-.4),(-.212,.161,.312,.06),(-.17,.25,.485,.94),
            (-.064,.215,.478,1.36),(.04,.173,.376,.04),(.131,.091,.304,-.36)])
    ribbon([(-.113,.096,.338,-.27),(-.083,.307,.368,.8),(.031,.296,.479,.55),
            (.199,.233,.457,1.39),(.234,.147,.309,1.78),(.078,.097,.316,.46)])
    ribbon([(-.156,.142,.266,.43),(-.27,.164,.373,.67),(-.359,.085,.378,-.51),
            (-.39,-.024,.32,-.84),(-.286,-.136,.201,-.99),(-.149,-.117,.243,.38)])
    ribbon([(.086,.108,.278,.1),(.263,.141,.378,.81),(.353,.117,.386,.98),
            (.388,.061,.293,-.12),(.378,-.057,.224,-.57),(.327,-.147,.332,-.68),
            (.262,-.148,.312,.05),(.224,-.13,.232,.67)])
    # A second turn dips into the plate, visible beneath the raised bands.
    ribbon([(-.311,.155,.248,-.32),(-.342,.053,.336,.79),(-.34,-.098,.355,1.26),
            (-.21,-.151,.23,.48),(-.181,-.28,.21,.05),(-.145,-.317,.211,-.62),
            (-.012,-.329,.221,-1.07),(.127,-.308,.193,-.27),(.156,-.287,.278,.49),
            (.306,-.158,.284,.62),(.325,.001,.306,-.25),(.267,.064,.198,-.76)])
    # Two open arches show the darker underside of the ribbon under the front fold.
    ribbon([(-.311,.05,.242,-.11),(-.313,-.122,.237,-.98),(-.273,-.167,.399,-1.13),
            (-.164,-.211,.476,1.04),(-.103,-.211,.319,.54),(.065,-.231,.321,.54),
            (.231,-.209,.482,1.35),(.319,-.187,.321,1.64),(.339,-.112,.218,.34)])
    ribbon([(-.2,-.083,.301,-.1),(-.235,-.236,.397,-.61),(-.327,-.211,.256,-.59),
            (-.255,-.282,.237,.06),(-.147,-.336,.302,.21),(-.029,-.353,.375,1.09),
            (.05,-.326,.256,-.45),(.137,-.287,.236,-.79),(.214,-.151,.198,.43)])
    ribbon([(.044,-.14,.235,.2),(.062,-.207,.344,.78),(.142,-.243,.38,.08),
            (.218,-.235,.339,-1.15),(.185,-.319,.273,-1.61),(.081,-.32,.209,-2.49),
            (-.079,-.299,.184,-3.02)])

    # Let the sauce and noodles share an ink mask so the interior contours
    # come from their colours, as they do in the approved illustration.
    for i in range(9):
        a = i*2*pi/9
        e.oval('tomato',(x+.151*cos(a),y+.11*sin(a),.426+.024*cos(4*a)),
               (.106,.093,.076),'can_red',5)
    e.oval('sauce',(x,y,.462),(.216,.154,.087),'can_red',5)
    for u,v,h in [(-.108,.017,.533),(.038,-.075,.536)]:
        crumb_patch(e,'sheen',(x+u,y+v,h),.071,.019,.46,'thread_red',5)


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


def build_cooked_food(good='cooked_food'):
    e = Preserve(good,0,34)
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
    # Keep the soup, glazed ceramic and pasta folds clear at inventory size.
    for label in (1,2,3,5):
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
