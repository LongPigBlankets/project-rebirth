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
    body = e.loft('flank', [[(x,w*cos(i*pi/16),h*sin(i*pi/16))
                      for i in range(32)] for x,w,h in profile],flank,label)
    # Give the upper flank and the spine separate bands of colour.
    body.data.materials.append(e.mat(back))
    body.data.materials.append(e.mat(fin))
    for face in body.data.polygons:
        if face.center.y > .006:
            face.material_index = 2 if face.center.y > .061 else 1
    def fan(name, outline):
        e.loft(name, [[(x,y,z) for x,y in outline] for z in (-.019,.025)],fin,label)
    fan('fork',[(.42,0),(.682,.122),(.614,0),(.682,-.122)])
    fan('dorsal', [(-.24,.098),(-.125,.172),(-.005,.108)])
    e.oval('gill',(-.517,0,.049),(.135,.115,.05),flank,label+1)
    e.oval('eye',(-.535,.007,.101),(.046,.046,.014),'enamel_black',label+1)
    e.oval('iris',(-.535,.007,.114),(.028,.028,.006),'cream',label+1)
    e.oval('pupil',(-.539,.007,.119),(.017,.017,.005),'enamel_black',label+1)
    e.pipe('jaw',[(-.704,0,.023),(-.663,-.023,.065),(-.59,-.062,.101)],
           .008,'enamel_black',label+1)
    e.loft('fin', [[(-.37,-.043,z),(-.29,-.096,z),(-.141,-.077,z)]
                   for z in (.076,.088)],fin,label)
    for ob in set(e.k.col.objects)-before:
        ob.data.transform(Matrix.Translation(centre) @ Matrix.Rotation(math.radians(angle),4,'Z')
                          @ Matrix.Scale(scale,4))


def build_preserved_meat():
    e = Preserve('preserved_meat', 0, 48)
    # Smoked ham, tapered at the hock, with a rind and marbled cut end.
    ham = e.loft('hock', [[(r*cos(i*pi/24),y,.439+r*sin(i*pi/24)) for i in range(48)]
                for y,r in [(-.35,.394),(-.28,.416),(.063,.43),(.213,.391),
                            (.334,.29),(.419,.138),(.555,.095)]],'smoked_skin',1)
    e.hosts.append(ham.name)
    e.ring('binding',(0,.436,.439),(0,1,0),.119,.14,.04,'canvas_gold',2)
    e.pin('fat_cap',(0,-.354,.439),.391,.014,'label_paper',3,'Y',48)
    e.pin('cut',(0,-.365,.434),.338,.011,'cured_ham',3,'Y',48)
    for path in [[(-.297,.298),(-.155,.375),(-.075,.458),(.102,.456),(.255,.554)],
                 [(-.075,.458),(-.122,.591),(-.095,.715)],
                 [(.13,.459),(.183,.36),(.175,.242)]]:
        e.pipe('marbling',[(x,-.37,z) for x,z in path],.011,'label_paper',3)
    for y, r in [(-.119,.427),(.098,.428)]:
        e.ring('butcher_twine',(0,y,.439),(0,1,0),r-.007,r+.007,.018,'canvas_gold',1)
    e.turn(list(e.k.col.objects),(0,0,0),31)
    for ob in e.k.col.objects:
        ob.data.transform(Matrix.Translation((-.25,.250,.525)) @ Matrix.Rotation(-.61,4,'X')
                          @ Matrix.Translation((0,0,-.439)))
    links = set(e.k.col.objects)
    # Two curved links joined by a twist of casing.
    for side in (-1,1):
        outline = [(-.493,.144),(-.412,.159),(-.18,.166),(.147,.164),(.334,.146),(.42,.078),(.446,.023)]
        if side < 0:
            outline[0] = (-.476,.06)
        e.loft('sausage', [[(.507+side*(.195-.54*y*y)+r*cos(i*pi/16),y,.184+r*sin(i*pi/16))
                         for i in range(32)] for y,r in outline],'smoked_skin',4+side)
        e.pipe('gloss',[(.507+side*(.195-.54*y*y)-.065,y,.334-.05*y*y)
                        for y in (-.29,-.15,.04,.17)],.011,'terracotta',4+side)
    e.pipe('tie',[(.421,.425,.18),(.477,.50,.192),(.554,.499,.191),(.595,.43,.18)],
           .024,'terracotta',6)
    e.pin('salami',(.571,-.495,.184),.135,.01,'can_red',7,'Y',36)
    for x,z,r in [(-.045,.053,.021),(.055,.082,.014),(.079,-.025,.023),
                  (-.067,-.068,.016),(.009,-.064,.021)]:
        e.oval('fat',(.571+x,-.50,.184+z),(r,.007,r*.91),'label_paper',7)
    for ob in set(e.k.col.objects)-links:
        ob.data.transform(Matrix.Translation((0,-.074,.269)) @ Matrix.Rotation(-.24,4,'X')
                          @ Matrix.Translation((0,0,-.184)))
    preserve_fish(e,(-.17,-.492,.169),.984,-35,True,8)
    return e.finish('Cut ham with a fat cap, two cured sausages and a golden smoked fish')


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
