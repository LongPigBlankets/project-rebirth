"""Preserved-food poster art, rendered by the standard goods kit."""
from math import cos, sin, pi


class Preserve(Machine):
    def lathe(self, name, x, y, profile, tone, label):
        return self.soft_loft(name, [[(x+r*cos(i*pi/24), y+r*sin(i*pi/24), z)
                                      for i in range(48)] for z,r in profile],tone,label,1)

    def oval(self, name, pos, sizes, tone, label, angle=0):
        ob = self.k.sphere(name, 0, 0, 0, 1, self.mat(tone))
        ob.data.transform(Matrix.Translation(pos) @ Matrix.Rotation(angle, 4, 'Y')
                          @ Matrix.Diagonal((*sizes, 1)))
        return self.part(ob, label)

    def glint(self, x, y, profile, tone, label):
        """A tapered reflection wrapping across a curved surface."""
        loops = []
        for z,r,a,w in profile:
            loops.append([(x+(r+d)*sin(a+t*w),y-(r+d)*cos(a+t*w),z)
                          for d,order in [(-.003,range(-3,4)),(.003,range(3,-4,-1))]
                          for j in order for t in [j/3]])
        self.soft_loft('reflection',loops,tone,label,1)

    def jar(self, x, y, r, h, fill, cap, label):
        neck = h-.18
        self.lathe('glass_foot',x,y,[(0,.76*r),(.006,.89*r),(.03,.98*r),
                   (.064,r),(.108,r),(.115,.97*r)],'glass_clear',label+1)
        body = self.lathe('preserve',x,y,[(.038,.86*r),(.051,.95*r),(.092,r),
                          (.131,r),(neck-.19,r),(neck-.118,r),(neck-.072,.962*r),
                          (neck-.04,.878*r),(neck-.006,.831*r)],fill,label)
        self.hosts.append(body.name)
        self.lathe('lip',x,y,[(neck-.064,.90*r),(neck-.033,.854*r),(neck,.825*r),
                   (neck+.009,.862*r),(neck+.04,.874*r)],'glass_clear',label+1)
        # Rolled rim, recessed centre and contrasting knurling on each metal cap.
        shade,shine = {'cap_gold':('enamel_brown','label_paper'),
                       'cap_wine':('vinegar_red','thread_red'),
                       'cap_cream':('glass_clear','rice_white')}[cap]
        top = label+2
        self.lathe('twist_cap',x,y,[(h-.156,.85*r),(h-.144,.92*r),(h-.114,.922*r),
                   (h-.105,.883*r),(h-.03,.885*r),(h-.007,.898*r),(h,.85*r),
                   (h,.779*r),(h-.009,.755*r),(h-.012,.714*r)],cap,top)
        self.lathe('lower_bead',x,y,[(h-.146,.906*r),(h-.13,.927*r),
                   (h-.11,.918*r),(h-.106,.881*r)],shade,top)
        for i in range(36):
            a = i*pi/18
            self.pin('grip',(x+.883*r*cos(a),y+.883*r*sin(a),h-.065),
                     .009,.051,shade,top,n=12)
        self.glint(x,y,[(h-.143,.929*r,-.6,.09),(h-.133,.934*r,-.51,.42),
                        (h-.119,.932*r,-.49,.27)],shine,top)
        # Keep the specular band in front of the contents as the shoulder curves.
        self.glint(x,y,[(neck-.117-.30*(neck-.1),1.045*r,-.805,.022),
                        (neck-.216,1.049*r,-.799,.088),(neck-.126,1.048*r,-.736,.124),
                        (neck-.073,1.003*r,-.683,.122),(neck-.037,.909*r,-.655,.105),
                        (neck-.014,.863*r,-.62,.08)],'rice_white',label)
        self.glint(x,y,[(.024,.981*r,-.46,.02),(.041,1.005*r,-.59,.37),
                        (.057,1.012*r,-.69,.22)],'cream',label+1)

    def slice(self, x, y, r, angle, z, width, height, lean, tone, label, power=.435):
        # A curved patch seen through the glass. Keep the pulp within the jar silhouette.
        loops = []
        for j in range(21):
            v = -cos(j*pi/20)*.998
            w = width*(1-v*v)**power
            a = angle+lean*v
            if self.good == 'preserved_fruit':
                a += (.096 if lean>0 else -.096)*v*v
                w *= 1-.055*v
            else:
                a += .086*v*v+.014*sin(11*v+angle)
                w *= 1+.035*cos(24*v+angle)
            arcs = [[(x+radius*sin(t),y-radius*cos(t),z+v*height)
                     for t in (a+w*(k-4)/4 for k in range(9))]
                    for radius in (r-.024,r)]
            loops.append(arcs[0]+arcs[1][::-1])
        return self.soft_loft('produce',loops,tone,label,1)


def build_preserved_fruit():
    e = Preserve('preserved_fruit', 0, 10)
    x, y = -.30, .21
    e.jar(x,y,.394,1.38,'vinegar_amber','cap_gold',1)
    for a,z,w,h,s in [(-.56,.341,.56,.236,-.32),(.51,.341,.53,.231,-.37),
                      (-.73,.822,.55,.234,.274),(.29,.813,.49,.261,.33),(1.19,.82,.33,.20,-.1)]:
        e.slice(x,y,.399,a,z,w,h,s,'enamel_orange',1)
        e.slice(x,y,.404,a-.07,z+.018,w*.78,h*.87,s*.94,'enamel_yellow',1)
        e.slice(x,y,.408,a-.21,z+.059,w*.26,h*.54,s*.54,'wheat_light',1)
    e.jar(.425,-.42,.455,.891,'vinegar_red','cap_wine',5)
    return e.finish('Peaches in amber syrup and red jam under ribbed twist caps')


def build_preserved_vegetables():
    e = Preserve('preserved_vegetables', 0, 13)
    x, y = -.35, .21
    e.jar(x,y,.386,1.39,'enamel_olive','cap_cream',1)
    # Gherkins curve around the inside of the glass, with raised skin flecks.
    for j, a in enumerate((-.79,-.098,.645)):
        lean = (.166,.145,-.047)[j]
        height = (.434,.452,.425)[j]
        e.slice(x,y,.391,a,.567,.361,height,lean,'enamel_forest',1,.34)
        e.slice(x,y,.395,a-.038,.575,.319,height-.021,lean,'cap_olive',1,.34)
        e.slice(x,y,.399,a-.199,.611,.076,height-.077,lean,'enamel_lime',1,.37)
        for i in range(15):
            v = (i-7)/9
            t = a+lean*v+.086*v*v+.144*cos(i*2.48+2*j)
            e.oval('fleck',(x+.402*sin(t),y-.402*cos(t),.568+height*v+.014*cos(j+2*i)),
                   (.012,.011,.019+.006*cos(5*i)),'enamel_lime' if i%3 else 'enamel_forest',1,.36)
    x, y = .403, -.50
    e.lathe('crock',x,y,[(0,.37),(.009,.451),(.044,.495),(.133,.519),(.228,.52),
             (.34,.496),(.423,.457),(.472,.468),(.486,.491)],'terracotta',7)
    e.lathe('glazed_rim',x,y,[(.434,.459),(.447,.502),(.471,.521),(.51,.517),
             (.535,.49),(.532,.453),(.507,.44)],'smoked_skin',8)
    e.glint(x,y,[(.074,.515,-.8,.021),(.098,.523,-.809,.122),(.275,.522,-.787,.089),
                 (.372,.492,-.74,.107),(.409,.48,-.676,.07)],'enamel_orange',7)
    e.glint(x,y,[(.478,.524,-.87,.23),(.495,.525,-.8,.497),(.512,.517,-.69,.205)],
            'terracotta',8)
    e.pin('brine',(x,y,.516),.454,.012,'residue_brown',8,n=64)
    # Cross the ribbons in loose folds. Keep each colour together in the ink pass.
    e.oval('cabbage',(x,y,.501),(.429,.429,.228),'wheat_light',9)
    for i in range(18):
        depth = ((i*7)%18-8.5)*.044
        length = (.439**2-depth**2)**.5
        rise = .233-.47*depth**2+.039*sin(8*i)
        loops = []
        angle = .82*sin(i*2.78)
        for k in range(24):
            t = 2*k/23-1
            u = length*t
            v = depth+.033*sin(6*t+i)*(1-t*t)
            h = .52+rise*(1-t*t)+.041*cos((6+i%4)*t+i*4)
            twist = sin(i+6*t)
            w = (.052 if i%5 else .034)*(1-.24*twist**2)
            loops.append([(x+u*cos(angle)-(v+s*w)*sin(angle),
                           y+u*sin(angle)+(v+s*w)*cos(angle),h+s*.04*twist+dz)
                          for s,dz in [(-1,0),(1,0),(1,.027),(-1,.027)]])
        tone = 'soda_orange' if i%5==0 else ('flour_white' if i%2 else 'label_paper')
        e.soft_loft('kraut',loops,tone,9,1)
    e.soft_loft('carrot',[[(x+u+.032*cos(a),y+v+.016*sin(a),z+.015*sin(a))
                for a in (j*pi/5 for j in range(10))] for u,v,z in
                [(-.009,-.162,.732),(-.072,-.274,.776),(-.175,-.36,.744),
                 (-.202,-.47,.603),(-.189,-.502,.439),(-.242,-.501,.352)]],
                'soda_orange',9)
    return e.finish('Three gherkins in brine with a glazed crock of cabbage and carrots')


def preserve_fish(e, centre, scale, angle, smoked, label):
    """Side of a fish lying on the tray. A pale belly, dark back and forked tail."""
    before = set(e.k.col.objects)
    flank, back, fin = ('canvas_gold','tin_gold','enamel_brown') if smoked else (
        'cream','denim','denim')
    profile = [(-.715,.011,.006),(-.691,.063,.042),(-.611,.111,.071),
               (-.52,.134,.083),(-.357,.15,.092),(-.104,.141,.089),
               (.099,.122,.081),(.278,.081,.061),(.416,.042,.027),(.503,.031,.023)]
    if smoked:
        profile = [(-.724,.009,.006),(-.695,.048,.037),(-.608,.113,.067),
                   (-.513,.146,.092),(-.287,.177,.112),(-.082,.154,.098),
                   (.143,.124,.076),(.371,.05,.039),(.455,.039,.028),(.54,.029,.018)]
    body = e.soft_loft('flank', [[(x,w*cos(i*pi/16),h*sin(i*pi/16))
                      for i in range(32)] for x,w,h in profile],flank,label)
    # Give the upper flank and the spine separate bands of colour.
    body.data.materials.append(e.mat(back))
    body.data.materials.append(e.mat(fin))
    for face in body.data.polygons:
        if smoked:
            x,y,z = face.center
            edge = y+.067*x+.005*cos(53*x)
            if edge > .021:
                face.material_index = 2 if edge > .072 else 1
        elif face.center.y > 0:
            face.material_index = 2 if face.center.y > .081 else 1
    def fan(name, outline):
        e.loft(name, [[(x,y,z) for x,y in outline] for z in (-.019,.025)],fin,label)
    for side in (-1,1):
        spread = side*(1 if smoked else .66)
        e.soft_loft('tail',[[(x,spread*y+w*cos(a),.021*sin(a))
                    for a in (i*pi/6 for i in range(12))]
                    for x,y,w in [(.413,.008,.018),(.49,.01,.037),(.588,.051,.051),
                                  (.66,.113,.031),(.703,.15,.006)]],fin,label)
    if smoked:
        fan('spine',[(-.313,.142),(-.22,.198),(-.16,.197),(-.066,.17),(.024,.131)])
        fan('ventral',[(-.18,-.139),(-.128,-.18),(-.032,-.184),(.024,-.159),(-.066,-.127)])
        for x,y,r in [(-.347,.049,.021),(-.289,.058,.012),(-.24,.041,.017),
                      (-.21,.071,.009),(-.121,.044,.011),(-.08,.033,.015),
                      (.049,.025,.009),(.12,.026,.007)]:
            h = .111-.031*(x+.25)-.15*(x+.25)**2
            e.oval('fleck',(x,y,h),(r,.62*r,.006),'label_paper',label)
        e.pipe('operculum',[(-.408+.043*cos(a),.132*sin(a),.109-.04*sin(a)**2)
               for a in (pi*(i-8)/20 for i in range(17))],.006,fin,label)
        e.soft_loft('pectoral',[[(x,y+w*cos(a),z+.009*sin(a)) for a in
                    (i*pi/6 for i in range(12))] for x,y,w,z in
                    [(-.381,-.044,.005,.11),(-.329,-.061,.032,.115),
                     (-.248,-.084,.026,.11),(-.169,-.095,.003,.103)]],fin,label)
    else:
        # A silver lateral stripe and pectoral fin sit just above the curved flank.
        for name,paint,points in [
            ('stripe','lamp_steel',[(-.46,.043,.004,.089),(-.371,.017,.04,.099),
                               (-.096,.044,.042,.096),(.169,.017,.038,.088),
                               (.31,.009,.026,.062),(.449,.002,.003,.034)]),
            ('fin',fin,[(-.361,-.038,.006,.091),(-.318,-.055,.038,.096),
                        (-.217,-.05,.024,.094),(-.148,-.032,.002,.093)])]:
            e.soft_loft(name,[[(x,y+w*cos(a),z+.007*sin(a))
                        for a in (i*pi/6 for i in range(12))] for x,y,w,z in points],paint,label)
        e.pipe('gill_arc',[(-.469+.077*cos(a),.114*sin(a),.097-.032*sin(a)**2)
               for a in (pi*(i-9)/20 for i in range(19))],.009,fin,label)
    e.oval('gill',(-.517,0,.049),(.135,.115,.05),flank,label+1 if smoked else label)
    e.oval('eye',(-.535,.007,.101),(.046,.046,.014),'enamel_black',label+1)
    e.oval('iris',(-.535,.007,.114),(.028,.028,.006),'cream',label+1)
    e.oval('pupil',(-.539,.007,.119),(.017,.017,.005),'enamel_black',label+1)
    e.pipe('jaw',[(-.704,0,.023),(-.663,-.023,.065),(-.59,-.062,.101)],
           .008,'enamel_black',label+1 if smoked else label)
    for ob in set(e.k.col.objects)-before:
        if not smoked:
            for v in ob.data.vertices:
                v.co.y += .027*sin(6*v.co.x+angle)
        ob.data.transform(Matrix.Translation(centre) @ Matrix.Rotation(math.radians(angle),4,'Z')
                          @ Matrix.Scale(scale,4))


def smoked_hock(e):
    # Work perpendicular to the cut, with a common outline for the rind and meat.
    def section(z, r, lean=False):
        row = []
        for j in range(48):
            a = j*pi/24
            w = r*(1+.059*cos(3*a+.4)+.027*sin(5*a-z)+.018*cos(8*a+z))
            if lean:
                w -= .032+.013*sin(a)+.011*cos(4*a)+.006*sin(13*a)
            row.append((w*cos(a)-.039*z,.91*w*sin(a)+.037*cos(a),z))
        return row

    skin = e.soft_loft('smoked_hock',[section(z,r) for z,r in [
        (-1.05,.057),(-1.034,.091),(-.98,.094),(-.953,.071),(-.89,.094),
        (-.717,.139),(-.622,.312),(-.51,.401),(-.308,.45),(-.144,.438),
        (-.044,.423),(-.005,.415),(.002,.402)]],'smoked_skin',1)
    e.hosts.append(skin.name)
    e.pipe('tie',section(-.929,.096)+section(-.929,.096)[:2],.012,'canvas_gold',2)
    # Narrow bands of reflected light follow the curved grain of the skin.
    for angle,offset in [(2.13,0),(2.45,.078)]:
        loops = []
        for z,r,w in [(-.563,.39,.006),(-.504,.415,.045),(-.457,.431,.036),
                      (-.402,.447,.09),(-.34,.45,.044),(-.285,.455,.074),
                      (-.213,.454,.023),(-.138,.45,.006)]:
            a = angle+.09*sin(7*z)
            t = z+offset
            v = r-.018*offset
            loops.append([((v+.005*sin(b))*cos(a+w*cos(b))-.039*t,
                           .91*(v+.005*sin(b))*sin(a+w*cos(b))+.037*cos(a),t)
                          for b in (i*pi/6 for i in range(12))])
        e.soft_loft('smoke_gloss',loops,'terracotta',1)
    for name,lean,tone,z in [('rind',False,'label_paper',.008),('ham',True,'cured_ham',.015)]:
        e.soft_loft(name,[section(h,r,lean) for h,r in [
            (z-.018,.407),(z-.003,.412),(z,.408),(z,.388)]],tone,3)

    # Taper each vein into the lean, widening at the seams between muscles.
    for path in [
        [(-.352,-.092,.009),(-.326,-.068,.021),(-.26,-.046,.008),(-.191,-.064,.009),
         (-.132,-.026,.014),(-.048,.004,.021),(.018,.011,.007),(.107,.009,.011),
         (.166,.052,.009),(.198,.052,.019),(.284,.091,.006),(.35,.079,.015)],
        [(-.039,.003,.019),(-.079,.05,.009),(-.101,.109,.008),
         (-.147,.133,.009),(-.147,.196,.003),(-.203,.255,.001)],
        [(-.265,-.055,.011),(-.237,.022,.007),(-.233,.076,.007),(-.176,.124,.001)],
        [(.201,.057,.014),(.191,.114,.007),(.216,.143,.003),(.221,.186,.001)],
        [(-.175,-.05,.012),(-.134,-.102,.013),(-.12,-.137,.005),(-.098,-.22,.008),
         (-.048,-.251,.014),(.052,-.281,.012),(.153,-.262,.006),(.25,-.219,.001)]]:
        loops = []
        for j,(x,y,r) in enumerate(path):
            p = Vector(path[max(j-1,0)][:2])
            q = Vector(path[min(j+1,len(path)-1)][:2])
            n = (q-p).normalized().orthogonal()
            loops.append([(x+n.x*r*cos(a),y+n.y*r*cos(a),.017+.005*sin(a))
                          for a in (k*pi/4 for k in range(8))])
        e.soft_loft('marbling',loops,'label_paper',3)
    # Present the cut to the light, preserving a long taper to the tied end.
    orient = (Matrix.Translation((-.111,.184,.045)) @ Matrix.Rotation(.29,4,'X')
              @ Matrix.Rotation(.405,4,'Y') @ Matrix.Shear('XY',4,(.154,-.214)))
    for ob in e.k.col.objects:
        ob.data.transform(orient)


def smoked_links(e):
    # Bow both links away from the twist. Rotate each ring across the local
    # tangent, including the open end which points towards the viewer.
    for hand in (-1,1):
        label = 5+hand
        def ring(t, r, a, dz=0):
            x = .486-.125*t**3+hand*(.07+.112*sin(t*pi)+.088*t**3)-.051*t
            y = .302-.664*t+(.061*t if hand < 0 else 0)
            z = .082+.11*t+.087*t**5-(.116*t if hand < 0 else 0)
            tilt = .94*t**5
            return (x+r*cos(a),y+r*sin(a)*sin(tilt),z+r*sin(a)*cos(tilt)+dz)
        profile = [(0,.024),(.04,.047),(.095,.109),(.184,.141),(.33,.153),
                   (.49,.158),(.65,.157),(.794,.156),(.91,.154)]
        if hand == 1:
            profile.extend([(.979,.15),(.998,.145),(1,.142)])
        else:
            profile.extend([(.976,.112),(1.012,.058),(1.026,.021)])
        e.soft_loft('link',[[ring(t,r*(1+.016*sin(5*a+6*t)),a)
                    for a in (j*pi/16 for j in range(32))] for t,r in profile],'smoked_skin',label)
        e.soft_loft('glaze',[[ring(t,.155+.004*sin(a),1.97+w*cos(a),.011) for a in
                    (j*pi/6 for j in range(12))] for t,w in
                    [(.227,.012),(.33,.143),(.426,.06),(.469,.153),(.538,.073),(.7,.011)]],
                    'terracotta',label)
    e.soft_loft('twist',[[(x,y+.023*cos(a),.095+.022*sin(a)) for a in
                (i*pi/6 for i in range(12))] for x,y in
                [(.392,.252),(.415,.326),(.448,.364),(.495,.333),(.533,.365),(.554,.306),(.582,.25)]],
                'terracotta',7)
    cut = set(e.k.col.objects)
    e.pin('salami',(0,0,0),.13,.014,'can_red',8,n=64)
    for x,y,r in [(-.052,.066,.02),(.024,.093,.011),(.064,.039,.014),(.092,-.022,.015),
                  (-.087,-.026,.012),(-.05,-.061,.021),(.004,.009,.012),(.033,-.075,.017)]:
        e.oval('fat',(x,y,.008),(r,.78*r,.005),'label_paper',8)
    for ob in set(e.k.col.objects)-cut:
        ob.data.transform(Matrix.Translation((.468,-.368,.29)) @ Matrix.Rotation(.631,4,'X'))


def build_preserved_meat():
    e = Preserve('preserved_meat', 0, 48)
    smoked_hock(e)
    smoked_links(e)
    preserve_fish(e,(-.214,-.396,.516),.985,-29,True,9)
    # Pose the whole arrangement on the tilted presentation plane.
    for ob in e.k.col.objects:
        ob.data.transform(Matrix.Translation((0,0,1.1)) @ Matrix.Rotation(math.radians(42),4,'X'))
    info = e.finish('Cut ham with a fat cap, two cured sausages and a golden smoked fish')
    # Keep the marbling legible on the planar cut, stipple the curved casing.
    info['stipple']['groups'][0]['labels'].remove(3)
    return info


def build_preserved_fish():
    e = Preserve('preserved_fish', -46, 57)

    def rim(z, radius):
        return [(x+radius*cos(a),y+radius*sin(a),z)
                for corner,(x,y) in enumerate(((.555,.301),(-.555,.301),(-.555,-.301),(.555,-.301)))
                for i in range(13) for a in [(corner+i/12)*pi/2]]

    shell = e.soft_loft('sardine_tin',[rim(0,.211),rim(.005,.244),rim(.034,.265),
                         rim(.083,.267),rim(.276,.27),rim(.308,.26),
                         rim(.31,.24),rim(.291,.22),rim(.072,.22)],'steel',1)
    e.hosts.append(shell.name)
    e.soft_loft('hem',[rim(.275,.253),rim(.286,.282),rim(.308,.29),rim(.336,.279),
                       rim(.345,.254),rim(.34,.225),rim(.319,.213),rim(.27,.213)],'cream',2)
    e.loft('oil',[rim(.085,.216),rim(.302,.221)],'denim_dark',3)
    for i in range(3):
        preserve_fish(e,(-.03 if i!=1 else -.054,(i-1)*.319,.328),.968,
                      (1.2,-1.3,.5)[i],False,4+2*i)
    # Roll a continuous strip of the lid back on itself at the right end.
    loops = []
    for i in range(81):
        a = -pi/2+2.94*pi*i/80
        r = .204-.144*i/80
        loops.append([(.737+s*cos(a),y,.539+s*sin(a))
                      for y,s in [(-.452,r),(.452,r),(.452,r-.021),(-.452,r-.021)]])
    lid = e.loft('rolled_lid',loops,'steel',10)
    lid.data.materials.append(e.mat('cream'))
    for face in lid.data.polygons:
        face.use_smooth = True
        if .19 < face.normal.x < .56 and face.normal.z > .76:
            face.material_index = 1
    for sign in (-1,1):
        e.pipe('bright_seam',[loop[0 if sign<0 else 1] for loop in loops],.013,'cream',11)
    return e.finish('An open tin holding three silver-blue sardines beneath a curled lid')
