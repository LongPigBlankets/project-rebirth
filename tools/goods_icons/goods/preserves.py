"""Preserved-food poster art, rendered by the standard goods kit."""
from math import cos, sin, pi


class Preserve(Machine):
    def lathe(self, name, x, y, profile, tone, label):
        return self.loft(name, [[(x+r*cos(i*pi/32), y+r*sin(i*pi/32), z)
                                 for i in range(64)] for z, r in profile], tone, label)

    def oval(self, name, pos, sizes, tone, label, angle=0):
        ob = self.k.sphere(name, 0, 0, 0, 1, self.mat(tone))
        ob.data.transform(Matrix.Translation(pos) @ Matrix.Rotation(angle, 4, 'Y')
                          @ Matrix.Diagonal((*sizes, 1)))
        return self.part(ob, label)

    def jar(self, x, y, r, h, fill, cap, label):
        neck = h-.18
        self.lathe('glass_foot', x, y, [(0,.81*r),(.018,.94*r),(.066,.994*r)],
                   'glass_clear', label+1)
        body = self.lathe('preserve', x, y, [(.043,.89*r),(.07,.98*r),(.13,r),
                          (neck-.14,r),(neck-.085,.964*r),(neck-.03,.841*r),
                          (neck,.83*r)], fill, label)
        self.hosts.append(body.name)
        self.pin('lip', (x,y,neck), .856*r, .043, 'glass_clear', label+1, n=64)
        self.lathe('twist_cap', x, y, [(neck+.016,.84*r),(neck+.034,.89*r),
                   (h-.023,.89*r),(h,.844*r)], cap, label+2)
        self.ring('rolled_edge', (x,y,neck+.046), (0,0,1), .85*r, .91*r, .024, cap, label+2)
        for i in range(40):
            a = i*pi/20
            self.pin('grip', (x+.888*r*cos(a),y+.888*r*sin(a),h-.072),
                     .009, .066, cap, label+2, n=8)
        self.ring('seal', (x,y,h), (0,0,1), .72*r, .754*r, .009, cap, label+2)
        self.oval('reflection', (x-.716*r,y-.705*r,neck-.265),
                  (.026,.024,.182), 'cream', label, .063)

    def slice(self, x, y, r, angle, z, width, height, lean, tone, label, power=.55):
        # A curved patch seen through the glass. Keep the pulp within the jar silhouette.
        loops = []
        for j in range(17):
            v = (j-8)/8.1
            w = width*(1-v*v)**power
            a = angle+lean*v
            arcs = [[(x+radius*sin(t),y-radius*cos(t),z+v*height)
                     for t in (a+w*(k-4)/4 for k in range(9))]
                    for radius in (r-.024,r)]
            loops.append(arcs[0]+arcs[1][::-1])
        piece = self.loft('fruit_slice', loops, tone, label)
        for face in piece.data.polygons:
            face.use_smooth = True
        return piece


def build_preserved_fruit():
    e = Preserve('preserved_fruit', 0, 10)
    x, y = -.30, .21
    e.jar(x,y,.394,1.38,'vinegar_amber','cap_gold',1)
    for a,z,w,h,s in [(-.49,.337,.59,.219,-.26),(.62,.333,.54,.224,.31),
                      (-.68,.815,.54,.243,.26),(.30,.838,.47,.249,.27),(1.19,.82,.33,.20,-.1)]:
        e.slice(x,y,.397,a,z,w,h,s,'enamel_orange',1)
        e.slice(x,y,.400,a-.092,z+.019,w*.80,h*.86,s*.86,'enamel_yellow',1)
    e.jar(.425,-.42,.455,.891,'vinegar_red','cap_wine',5)
    return e.finish('Peaches in amber syrup and red jam under ribbed twist caps')


def build_preserved_vegetables():
    e = Preserve('preserved_vegetables', 0, 13)
    x, y = -.35, .21
    e.jar(x,y,.386,1.39,'enamel_olive','cap_cream',1)
    # Gherkins curve around the inside of the glass, with raised skin flecks.
    for j, a in enumerate((-.79,-.098,.645)):
        label = 4+j
        lean = .118 if j < 2 else -.035
        e.slice(x,y,.39,a,.565,.365,.452,lean,'enamel_forest',label,.32)
        e.slice(x,y,.394,a-.042,.586,.31,.419,lean,'cap_olive',label,.32)
        for i in range(8):
            t = a-.106+lean*(i-4)/4+.083*cos(i*2.6)
            e.oval('fleck', (x+.395*sin(t),y-.395*cos(t),.256+.086*i),
                   (.017,.014,.025), 'enamel_lime' if i%3 else 'enamel_forest', label, .3)
    x, y = .403, -.50
    e.lathe('crock',x,y,[(0,.395),(.029,.47),(.09,.505),(.223,.519),
             (.374,.482),(.44,.455),(.463,.507),(.501,.50)],'terracotta',7)
    e.ring('glazed_rim',(x,y,.50),(0,0,1),.451,.516,.058,'enamel_orange',8)
    e.pin('brine',(x,y,.516),.456,.012,'residue_brown',7,n=48)
    # Wide, wavy strips of cabbage with a few narrower carrot shreds.
    for i in range(13):
        depth = (i-6)*.063
        length = (.448**2-depth**2)**.5
        rise = .244-.46*abs(depth)
        loops = []
        for k in range(25):
            t = (k-12)/12
            u = x+length*t
            v = y+depth+.032*sin(5*t+i)
            h = .531+rise*(1-t*t)+.042*cos(7*t+i*4)
            dz = .025*sin(i+4*t)
            loops.append([(u,v-.031,h-dz),(u,v+.031,h+dz),
                          (u,v+.031,h+dz+.035),(u,v-.031,h-dz+.035)])
        tone = 'soda_orange' if i in (3,9) else ('label_paper' if i%2 else 'cream')
        e.loft('kraut',loops,tone,9+i%3)
    e.pipe('carrot',[(x+.09,y-.14,.719),(x-.075,y-.338,.639),
                     (x-.187,y-.49,.537),(x-.22,y-.482,.341)],.032,'soda_orange',12)
    return e.finish('Three gherkins in brine with a glazed crock of cabbage and carrots')


def preserve_fish(e, centre, scale, angle, smoked, label):
    """Side of a fish lying on the tray. A pale belly, dark back and forked tail."""
    before = set(e.k.col.objects)
    flank, back, fin = ('canvas_gold','tin_gold','enamel_brown') if smoked else (
        'cream','denim_light','denim')
    profile = [(-.71,.012,.008),(-.627,.091,.059),(-.52,.129,.083),(-.39,.139,.09),
               (-.08,.125,.087),(.235,.083,.065),(.453,.031,.029),(.53,.028,.019)]
    if smoked:
        profile = [(-.724,.009,.006),(-.695,.048,.037),(-.608,.113,.067),
                   (-.513,.146,.092),(-.287,.177,.112),(-.082,.154,.098),
                   (.143,.124,.076),(.371,.05,.039),(.455,.039,.028),(.54,.029,.018)]
    loft = e.soft_loft if smoked else e.loft
    body = loft('flank', [[(x,w*cos(i*pi/16),h*sin(i*pi/16))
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
        elif face.center.y > .006:
            face.material_index = 2 if face.center.y > .061 else 1
    def fan(name, outline):
        e.loft(name, [[(x,y,z) for x,y in outline] for z in (-.019,.025)],fin,label)
    if smoked:
        for side in (-1,1):
            e.soft_loft('tail',[[(x,side*y+w*cos(a),.021*sin(a))
                        for a in (i*pi/6 for i in range(12))]
                        for x,y,w in [(.413,.008,.018),(.49,.01,.037),(.588,.051,.051),
                                      (.66,.113,.031),(.703,.15,.006)]],fin,label)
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
        fan('fork',[(.42,0),(.682,.122),(.614,0),(.682,-.122)])
        fan('dorsal', [(-.24,.098),(-.125,.172),(-.005,.108)])
    e.oval('gill',(-.517,0,.049),(.135,.115,.05),flank,label+1)
    e.oval('eye',(-.535,.007,.101),(.046,.046,.014),'enamel_black',label+1)
    e.oval('iris',(-.535,.007,.114),(.028,.028,.006),'cream',label+1)
    e.oval('pupil',(-.539,.007,.119),(.017,.017,.005),'enamel_black',label+1)
    e.pipe('jaw',[(-.704,0,.023),(-.663,-.023,.065),(-.59,-.062,.101)],
           .008,'enamel_black',label+1)
    if not smoked:
        e.loft('fin', [[(-.37,-.043,z),(-.29,-.096,z),(-.141,-.077,z)]
                       for z in (.076,.088)],fin,label)
    for ob in set(e.k.col.objects)-before:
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
    e = Preserve('preserved_fish', -43, 64)

    def rim(z, radius):
        return [(x+radius*cos(a),y+radius*sin(a),z)
                for corner,(x,y) in enumerate(((.555,.301),(-.555,.301),(-.555,-.301),(.555,-.301)))
                for i in range(13) for a in [(corner+i/12)*pi/2]]

    shell = e.loft('sardine_tin',[rim(0,.234),rim(.042,.267),rim(.294,.27),
                                  rim(.312,.244),rim(.291,.22),rim(.072,.22)],'steel',1)
    e.hosts.append(shell.name)
    e.loft('hem',[rim(.282,.269),rim(.301,.283),rim(.323,.281),
                  rim(.335,.254),rim(.32,.224),rim(.288,.222)],'cream',2)
    e.loft('oil',[rim(.085,.216),rim(.300,.221)],'enamel_black',3)
    for i in range(3):
        preserve_fish(e,(-.029 if i!=1 else -.059,(i-1)*.312,.322),.973,0,False,4+2*i)
    # Roll a continuous strip of the lid back on itself at the right end.
    loops = []
    for i in range(81):
        a = -pi/2+2.94*pi*i/80
        r = .171-.115*i/80
        loops.append([(.737+s*cos(a),y,.506+s*sin(a))
                      for y,s in [(-.452,r),(.452,r),(.452,r-.021),(-.452,r-.021)]])
    e.loft('rolled_lid', loops, 'steel',10)
    for sign in (-1,1):
        e.pipe('bright_seam',[loop[0 if sign<0 else 1] for loop in loops],.013,'cream',11)
    return e.finish('An open tin holding three silver-blue sardines beneath a curled lid')
