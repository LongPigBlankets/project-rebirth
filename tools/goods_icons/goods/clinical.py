"""Clinical products. The symbol on the shipping case comes from the same scene as the UI."""
from math import sin, cos, tau


def vial(e,x,y,r,h,fill,cap='navy',glass='ice'):
    e.spin((x,y),[(r*w,h*z) for w,z in [(0,0),(.89,0),(1,.047),(1,.648),(.963,.707),(.68,.79),(.67,.893),(0,.93)]],glass,1)
    e.pin('contents',(x,y,h*.347),r*1.013,h*.47,fill,2,n=64)
    e.pin('collar',(x,y,h*.83),r*.747,h*.048,glass,3,n=48)
    e.pin('lid',(x,y,h*.937),r*.853,h*.139,cap,4,n=64)
    e.ring('neck bead',(x,y,h*.855),(0,0,1),r*.67,r*.76,.027*h,'rolled',3)
    e.ring('meniscus',(x,y,h*.577),(0,0,1),r*.94,r*1.024,h*.019,'pearl',2)
    e.ring('heel',(x,y,h*.055),(0,0,1),r*.91,r*1.013,h*.025,'rolled' if glass=='ice' else 'umber',1)
    e.ring('cap seal',(x,y,h*.884),(0,0,1),r*.82,r*.88,h*.017,'slate' if cap=='navy' else 'pearl',4)
    for i in range(32):
        a=i*tau/32
        e.pin('flute',(x+r*.853*cos(a),y+r*.853*sin(a),h*.934),r*.022,.106*h,'rolled' if cap=='navy' else 'pearl',4,n=8)


def tablet(e,x,y,z,i):
    e.spin((x,y),[(r,z+dz) for r,dz in [(0,-.06),(.178,-.06),(.211,-.045),(.218,-.023),(.218,.027),(.209,.05),(.166,.061),(0,.061)]],'paper',i)
    e.rod((x-.14,y-.129,z+.06),(x+.14,y+.129,z+.06),.009,'pearl',i)


def build_bandage():
    e=MarketGoods('bandage',21)
    supply_paint(e,'gauze','ba9b7a','e7d1b1','ffefd2')
    supply_paint(e,'adhesive','ad672e','d78e41','eba954')
    supply_paint(e,'pad','c69c69','f0c89a','ffe2b5')
    prev=set(e.k.col.objects)
    e.pin('roll',(0,.03,.553),.445,.753,'gauze',1,'Y',96)
    e.pin('cut end',(0,-.351,.553),.439,.019,'paper',2,'Y',96)
    # Lay the loose end tangent to the last turn, then wind a continuous
    # seam back into the central curl.
    e.pipe('spiral',[(.00176*j*cos(j*.091),-.367,.553+.00176*j*sin(j*.091))
                       for j in range(237)],.011,'navy',2)
    e.loft('tail',[[(x,y,z+d) for y,d in [(-.341,0),(.401,0),(.401,.043),(-.341,.043)]]
                   for x,z in [(.039,.11),(.368,.103),(.598,.164),(.744,.151),(.959,.091)]],'gauze',1)
    for i in range(3):
        a=.13+i*.103
        e.rod((.448*cos(a),.255,.553+.448*sin(a)),(.448*cos(a),.391,.553+.448*sin(a)),.006,'husk',1)
        x=.84+.033*i
        e.rod((x,.211,.41-.278*x),(x,.356,.41-.278*x),.006,'husk',1)
    for y in (.301,.35):
        e.pipe('selvedge',[(.449*cos(k*.033),y,.553+.449*sin(k*.033))
                            for k in range(1,14)],.005,'husk',1)
        e.rod((.8,y,.188),(.945,y,.147),.005,'husk',1)
    e.layout(prev,(-.102,.089,.188),-.667)
    for j in range(2):
        prev=set(e.k.col.objects)
        e.loft('adhesive strip',[[(side*.287+.176*cos(a),d,.171*sin(a))
                for side in (1,-1) for a in [tau*k/48+(0 if side==1 else pi) for k in range(-12,13)]]
                for d in (-.046,.046)],'adhesive',3+j)
        e.block('absorbent pad',(0,-.043,0),(.382,.037,.226),'pad',5+j,.018)
        e.pipe('rolled edge',[(-.281+.136*cos(k*.11),-.051,.131*sin(k*.11))
                for k in range(14,28)],.008,'paper',3+j)
        for ob in set(e.k.col.objects)-prev:
            ob.data.transform(Matrix.Translation((-.35+j*.309,-.619-j*.293,.189-j*.053)) @
                Matrix.Rotation(-.361+j*.167,4,'Y') @ Matrix.Rotation(-.26,4,'X'))
    return e.done('Cream gauze with a visible spiral, loose end and paired adhesive plasters',[])


def build_antibiotics():
    e=MarketGoods('antibiotics',19)
    vial(e,-.046,.208,.402,1.057,'amber','paper','amber')
    for j in range(2):
        c=Vector((-.307+j*.612,-.238,.16))
        v=Vector((.217,0,.081*(1-j*2)))
        for d,t in [(-1,'scarlet'),(1,'paper')]:
            e.rod(c,c+d*v,.11,t,5+j*2+d)
            e.oval(c+d*v,(.11,)*3,t,5+j*2+d)
    tablet(e,.037,-.478,.061,10)
    return e.done('Amber pharmacy bottle, two capsules and a scored tablet',[2])


def build_antibacterials():
    e=MarketGoods('antibacterials',10)
    medicine_bottle(e,-.309,.15,.224,.997)
    supply_paint(e,'birch','ca9256','ebbc82','ffe7bc')
    supply_paint(e,'dose','e9ba57','f6d681','fff0b3')
    # One continuous handle, throat and bowl with a rounded tip.
    prev=set(e.k.col.objects)
    def section(z,w,d,y):
        return [(w*cos(a),y+d*sin(a),z) for a in (tau*i/48 for i in range(48))]
    e.soft_loft('measuring spoon',[section(*q) for q in [
        (-.345,.037,.019,0),(-.313,.117,.044,.005),(-.211,.176,.064,.009),
        (-.063,.191,.074,.026),(.088,.159,.069,.016),(.207,.085,.04,.003),
        (.306,.061,.036,0),(.515,.057,.036,0),(1.578,.076,.046,0),
        (1.629,.064,.04,0),(1.662,.024,.022,0)]],'birch',6)
    e.oval((0,-.051,-.052),(.157,.037,.253),'dose',6)
    e.oval((-.077,-.081,-.097),(.035,.011,.117),'milkwhite',6)
    e.layout(prev,(-.415,-.307,-.172),.811,'Y')
    return e.done('Glass vial of pale yellow solution and a rounded measuring spoon',[])


def medicine_bottle(e,x,y,r,h,dark=False):
    # Shared glass profile. Carry the highlight through the fill and roll
    # the thick glass base under a slightly recessed meniscus.
    supply_paint(e,'clear glass','8399b0','b2c6d9','e1ecf5')
    supply_paint(e,'tincture','611407','942000','cd4111')
    supply_paint(e,'solution','c7a750','e1c361','ffdf86')
    supply_paint(e,'liquid rim','ed9208' if dark else 'f3ad19')
    supply_paint(e,'liquid face','a32902' if dark else 'fff2aa')
    supply_paint(e,'closure','425775','627f9f','9abad8')
    supply_paint(e,'reflection','ff8150' if dark else 'fff5b5')
    def turn(rows,tone,label):
        return e.spin((x,y),[(w*r,h*z) for w,z in rows],tone,label)
    turn([(0,0),(.81,0),(.963,.022),(1,.071),(1,.554),(.99,.577),(.94,.61),(.87,.627),
          (.607,.667),(.571,.688),(.555,.765),(.683,.789),(.692,.821),(0,.831)],'clear glass',1)
    # Palette bands follow the curved wall. Arc the fill line on the
    # surface so that the near and far lips remain visible at icon size.
    for a,b,t,offset in [(-1.12,1.12,'tincture' if dark else 'solution',1.004),
                         (-.849,-.604,'reflection',1.012)]:
        def point(u,d,top):
            z=.489-.033*cos(1.4*u) if top else .066+.023*abs(u)**4
            return (x+r*d*sin(u),y-r*d*cos(u),h*z)
        e.loft('liquid window',[[point(a+(b-a)*j/48,d,top)
                for d,top in [(offset,False),(offset,True),(.97,True),(.97,False)]]
                for j in range(49)],t,1)
    for w,d,t in [(.903,1.016,'liquid rim'),(.859,1.03,'liquid face')]:
        e.oval((x,y-r*d,h*.488),(r*w,r*.045,h*(.039 if d<1.02 else .031)),t,1)
    turn([(0,.795),(.689,.795),(.794,.818),(.795,.941),(.745,.976),(.619,.999),(0,1)],'closure',3)
    e.ring('stopper lip',(x,y,h*.817),(0,0,1),.77*r,.798*r,.023*h,'navy',3)
    e.pipe('glass glint',[(x-.603*r,y-.813*r,h*.521),(x-.603*r,y-.817*r,h*.584),
             (x-.312*r,y-.494*r,h*.679),(x-.312*r,y-.49*r,h*.752)],r*.066,'milkwhite',1)


def build_iodine():
    e=MarketGoods('iodine',10)
    medicine_bottle(e,-.299,.127,.338,1.322,True)
    supply_paint(e,'crystal','27233a','524866','84799c')
    supply_paint(e,'cleavage','4c4159','9384aa','c1b4d6')
    for i,(x,y,z,w,d,h) in enumerate([(.187,-.415,.014,.24,.165,.144),
                (-.146,-.49,0,.213,.147,.174),(.524,-.302,.046,.264,.192,.262),
                (.079,-.248,.07,.253,.155,.228),(.093,-.632,.003,.157,.108,.111),
                (.209,-.468,.154,.338,.181,.348)]):
        ob=e.loft('cleaved crystal',[[(x+w*(cos(a)*r+.52*t),y+d*sin(a)*r,z+h*(t+.145*cos(a)*r))
                for a in (tau*j/7+.16*i for j in range(7))] for r,t in
                [(.76,.118),(1,.32),(.721,.811),(.421,.925)]],'crystal',6+i)
        ob.data.materials.append(e.mat('cleavage'))
        for f in ob.data.polygons:
            if f.index in (12,18,19): f.material_index=1
    return e.done('Iodine tincture with a stack of violet cleaved crystals',[])


def build_painkillers():
    e=MarketGoods('painkillers',0)
    supply_paint(e,'skin','b35323','e58d40','f8aa55')
    supply_paint(e,'sunlit skin','f3a24e','ffbf73','ffcf88')
    supply_paint(e,'flex','a74b24')
    supply_paint(e,'pulse red','d11d1d')
    supply_paint(e,'pressed chalk','c9a97c','e3c99f','fff0cf')
    # Cross-sections run from the outside to the inside contour of the
    # bent arm. Rotate these through the elbow and narrow at the wrist.
    def sculpt(name,profile,tone='skin'):
        rings=[]
        for x,z,u,w,y,r in profile:
            rings.append([((x+u+(x-u)*cos(a))*.5,y+r*sin(a),(z+w+(z-w)*cos(a))*.5)
                          for a in [tau*j/40 for j in range(40)]])
        return e.soft_loft(name,rings,tone,1)
    sculpt('deltoid and upper arm',[
        (-.408,1.165,-.39,1.161,0,.025),(-.447,1.129,-.292,1.143,0,.083),
        (-.548,1.012,-.149,1.007,0,.17),(-.553,.853,-.188,.827,0,.167),
        (-.555,.821,-.255,.806,0,.156),(-.596,.666,-.135,.686,0,.191),
        (-.567,.482,-.203,.555,0,.179),(-.489,.292,-.335,.447,0,.147),
        (-.407,.158,-.321,.372,0,.119),(-.312,.153,-.287,.296,0,.081)])
    sculpt('forearm to wrist',[
        (-.39,.235,-.343,.353,-.023,.071),(-.352,.146,-.352,.451,-.017,.132),
        (-.208,.227,-.216,.596,-.013,.154),(-.008,.38,-.067,.659,0,.165),
        (.157,.595,.043,.773,0,.112),(.227,.801,.121,.904,0,.079),
        (.276,.963,.175,1.013,0,.074),(.307,1.052,.204,1.135,0,.061)])
    before=set(e.k.col.objects)
    sculpt('palm',[(.202,.934,.282,.884,0,.056),(.246,1.07,.318,.922,0,.081),
                  (.327,1.21,.403,.968,0,.077),(.381,1.25,.444,1.096,0,.057),
                  (.425,1.22,.447,1.154,0,.038)])
    # Three visible knuckles, staggered fingertips and creases at the joints.
    for j,path in enumerate([
        [(.326,1.103),(.372,1.23),(.491,1.312),(.512,1.312),(.628,1.303),(.681,1.263)],
        [(.34,1.079),(.397,1.166),(.512,1.215),(.561,1.236),(.645,1.196),(.69,1.125)],
        [(.364,1.041),(.413,1.094),(.534,1.139),(.559,1.142),(.615,1.102),(.639,1.047)]]):
        depth=-.024-j*.038
        radii=[.058,.048,.037,.036,.035,.026]
        stick(e,'knuckle',[(x,depth,z) for x,z in path],radii,'skin',1,sides=24)
        for (x,z),r in zip(path[1:-1],radii[1:-1]):
            e.oval((x,depth,z),(r,)*3,'skin',1)
        x,z=path[-1]
        e.oval((x,depth,z),(.026,)*3,'skin',1)
        if j:
            stick(e,'finger crease',[(x,depth-.038,z+.027) for x,z in path[1:-1]],
                  [.002,.009,.009,.002],'flex',1)
    e.layout(before,(-.048,0,.038),0)
    # Taper the shadow inside the elbow and carry the light over the biceps.
    def accent(name,points,widths,tone):
        stick(e,name,[(x,-.199,z) for x,z in points],widths,tone,1)
    accent('shoulder light',[(-.49,.841),(-.45,.95),(-.375,1.038),(-.329,1.065),(-.255,1.013)],
           [.002,.027,.048,.04,.002],'sunlit skin')
    accent('biceps light',[(-.483,.708),(-.508,.623),(-.498,.544),(-.474,.503)],
           [.002,.021,.015,.002],'sunlit skin')
    accent('elbow fold',[(-.201,.562),(-.246,.527),(-.311,.412)],
           [.003,.009,.002],'flex')
    accent('elbow shadow',[(-.361,.29),(-.268,.298),(-.154,.351)],
           [.002,.018,.002],'flex')
    for j in range(3):
        r=.076+.084*j
        angles=[k*.081 for k in range(-11,12)]
        stick(e,'pain arc',[(-.591-r*cos(a),0,.673+r*1.27*sin(a)) for a in angles],
              [.003+.022*cos(a*1.73) for a in angles],'pulse red',2)
    # Tip the medication toward the reader, exposing the two score lines.
    for j,(x,y,z) in enumerate([(-.016,-.264,.142),(.536,-.277,.246),(.26,-.704,-.045)]):
        prev=set(e.k.col.objects)
        if j:
            e.spin((0,0),[(0,-.067),(.204,-.067),(.223,-.06),(.232,-.047),
                   (.232,.045),(.222,.067),(.198,.073),(0,.073)],'pressed chalk',3+j)
            e.rod((-.16,-.134,.074),(.16,.134,.074),.011,'pearl',3+j)
        else:
            e.loft('oblong caplet',[[(side*.177+.113*cos(a),.113*sin(a),h)
                  for side in (1,-1) for a in [tau*k/48+(0 if side==1 else pi) for k in range(-12,13)]]
                  for h in (-.068,.068)],'pressed chalk',3)
        for ob in set(e.k.col.objects)-prev:
            ob.data.transform(Matrix.Translation((x,y,z)) @ Matrix.Rotation(.66,4,'X') @
                              Matrix.Rotation(0 if j else .648,4,'Z'))
    return e.done('Bent arm with pain arcs, a caplet and two scored tablets',[])


def syringe(e,p,q):
    v=Vector(q)-Vector(p)
    def at(f): return Vector(p)+f*v
    for i,(a,b,r,t) in enumerate([(0,.147,.014,'slate'),(.143,.346,.061,'navy'),(.336,.83,.084,'ice'),
                                    (.819,.86,.131,'slate'),(.856,1,.041,'ice'),(.987,1.036,.106,'navy')]):
        e.rod(at(a),at(b),r,t,8+i)
    for j in range(4):
        a=.415+j*.101
        e.rod(at(a),at(a+.016),.087,'slate',10)


def build_anaesthetics():
    e=MarketGoods('anaesthetics',12)
    for y,t,w,i in [(0,'navy',.42,1),(-.074,'ice',.373,2)]:
        e.oval((.195,y,.768),(w,.147,w*1.18),t,i,.042,.297)
    e.rod((.195,-.168,.739),(.195,-.333,.739),.157,'slate',3)
    for j in range(21):
        a=j*.106
        b=a+.108
        def arc(u): return (.195+.482*sin(u),-.326-.202*sin(u),.225+.514*cos(u))
        e.rod(arc(a),arc(b),.083,'ice' if j%3 else 'navy',4)
    syringe(e,(-.347,-.014,.055),(-.713,0,1.018))
    return e.done('Anaesthetic mask with corrugated breathing tube and syringe')


def build_vaccines():
    e=MarketGoods('vaccines',16)
    vial(e,-.112,.097,.457,1.316,'paper')
    e.loft('shield',[[(-.112-w,y,z),(-.112+w,y,z),(-.112+w,y-.019,z),(-.112-w,y-.019,z)] for w,z in [(.006,.296),(.13,.39),(.191,.518),(.2,.686),(.09,.704),(.008,.743)] for y in [-.371]],'navy',5)
    e.block('medical cross',(-.112,-.404,.539),(.056,.014,.215),'milkwhite',5)
    e.block('medical cross',(-.112,-.404,.539),(.198,.014,.054),'milkwhite',5)
    syringe(e,(-.115,-.541,.064),(.857,-.352,.392))
    return e.done('Shield-labelled vial and syringe')


def build_iv_fluid():
    e=MarketGoods('iv_fluid',4)
    for key,shades in {
        'seam':'045366 078798 55c6c7','pouch':'668fa8 92b0ca b8cde2',
        'solution':'427d99 74b7db a6dbf4','clear':'eefaff',
        'tube':'6994a8 9cc7dc deeaf2','fitting':'a29e96 f0d9b7 fff3db',
        'shine':'fff0d7','seal':'264157'
    }.items():
        supply_paint(e,key,*shades.split())
    # Matched sections give the film a narrow welded edge, a filled belly
    # and continuous shoulders running right up to the hanging eye.
    sections = [(.608,.046,.016),(.627,.073,.031),(.642,.188,.061),
                (.667,.247,.086),(.701,.272,.11),(.748,.282,.125),
                (.862,.286,.137),(.958,.286,.139),(1.096,.284,.128),
                (1.156,.272,.109),(1.192,.249,.096),(1.221,.208,.077),
                (1.262,.128,.056),(1.318,.086,.024),(1.369,.052,.012),
                (1.378,.027,.009)]
    angles=[tau*j/64 for j in range(64)]
    def shell(name,extra,offset,depth,paint):
        rings=[[(cos(a)*(w+extra),offset+sin(a)*d*depth,z) for a in angles]
               for z,w,d in sections]
        return e.soft_loft(name,rings,paint,1,1)
    shell('heat seal',.049,.018,.29,'seam')
    shell('clear rim',.015,.002,.61,'clear')
    film=shell('pouch',0,0,1,'pouch')
    # The lower portion of the same curved surface is tinted. Its meniscus
    # is an elliptical glint, avoiding a second glass shell or a floating box.
    film.data.materials.append(e.mat('solution'))
    for face in film.data.polygons:
        if face.center.z < .958:
            face.material_index=1
    for edge in (-1,1):
        e.pipe('meniscus',[(.283*cos(a),-.011-.139*sin(a),.958+edge*.017*sin(a))
                 for a in [pi*j/42 for j in range(43)]],.004,'clear',1)
    # Curved reflections taper at both ends and track the swollen pouch.
    def reflection(name,spans,tone):
        ob=e.soft_loft(name,[[(x+r*cos(a),y+.005*sin(a),z) for a in angles[::4]]
                          for z,x,y,r in spans],tone,1,2)
        return ob
    reflection('shoulder reflection',[(.99,-.235,-.088,.005),(.997,-.234,-.091,.02),
            (1.075,-.214,-.106,.027),(1.134,-.181,-.10,.032),(1.174,-.123,-.098,.025),
            (1.216,-.048,-.087,.012),(1.233,-.019,-.075,.002)],'shine')
    reflection('lower reflection',[(.731,-.22,-.092,.002),(.785,-.235,-.091,.013),
               (.913,-.234,-.099,.019),(.933,-.235,-.096,.003)],'shine')
    e.pipe('bottom glint',[(.175*cos(j*pi/28),-.089-.032*sin(j*pi/28),
           .716+.021*sin(j*pi/28)) for j in range(29)],.012,'clear',1)
    # Grommet and hanging hook.
    e.pin('grommet',(0,-.057,1.322),.069,.039,'fitting',2,'Y',40)
    e.pin('eye',(0,-.08,1.322),.036,.013,'seal',2,'Y',32)
    path=[(0,-.092,1.323),(0,-.098,1.41),(.009,-.098,1.441)]
    path.extend([(.084*cos(a),-.098,1.527+.084*sin(a)) for a in
                 [-1.24+4.37*j/36 for j in range(37)]])
    e.pipe('hook',path,.024,'tube',3)
    e.oval(path[-1],(.024,.024,.024),'tube',3)
    e.pipe('hook highlight',[(x-.006,y-.021,z+.004) for x,y,z in path[4:]],.005,'clear',3)
    # Ribbed connector, clear drip chamber and a flexible return line.
    e.spin((0,0),[(0,.466),(.047,.466),(.06,.558),(.08,.572),(.08,.604),
                  (.063,.618),(0,.618)],'fitting',4)
    e.pin('socket band',(0,0,.525),.062,.021,'seal',4,n=40)
    e.spin((0,0),[(0,.264),(.048,.264),(.063,.301),(.063,.459),(.053,.484),
                  (0,.484)],'pouch',5)
    e.pin('chamber fluid',(0,0,.336),.064,.084,'solution',5,n=48)
    e.oval((0,-.014,.377),(.061,.052,.006),'clear',5)
    e.rod((-.027,-.058,.309),(-.027,-.058,.438),.007,'clear',5)
    for z in (.47,.285):
        e.pin('chamber collar',(0,0,z),.068,.022,'clear',4,n=40)
    e.pin('tube fitting',(0,0,.247),.039,.062,'fitting',4,n=28)
    line=[(0,0,.224),(0,0,.181)]
    line.extend([(.161-.161*cos(a),0,.172-.149*sin(a)) for a in
                 [j*pi/40 for j in range(41)]])
    e.pipe('return tube',line,.018,'tube',6)
    e.pipe('line glint',[(x,-.016,z+.003) for x,y,z in line[2:]],.004,'clear',6)
    e.oval(line[-1],(.018,.018,.018),'tube',6)
    e.hosts.extend([film.name,'heat seal','hook','return tube'])
    info=goods_finish(e,'Sealed IV pouch with fluid line, hanging eye, drip chamber and tubing',[3])
    info['revision']='iv_fluid_v3'
    return info


def monitor_mask(e):
    # A tapered nose bridge and broad cushion with a wraparound strap.
    x,y,z = (-.449,-.321,.512) if e.small else (-.637,-.22,.49)
    if e.small:
        # Side hanger keeps the mask in the trolley envelope when parked or loaded.
        e.rod((-.337,-.239,.611),(-.441,-.303,.595),.021,'steel',8)
    size = .73 if e.small else 1
    def point(dx,dy,dz):
        return Vector((x+size*dx,y+size*dy,z+size*dz))
    for radius,dy,tone in [(1.14,.017,'cushion'),(1.,0,'mask')]:
        rings=[]
        for h,w,d in [(-.136,.046,.024),(-.107,.133,.063),(-.037,.153,.092),
                      (.035,.129,.095),(.182,.049,.032),(.192,.016,.014)]:
            rings.append([point(w*radius*cos(a),dy+d*sin(a),h*radius) for a in
                          [tau*i/18 for i in range(18)]])
        e.soft_loft('mask seal' if dy else 'mask shell',rings,tone,8,1)
    e.pipe('head strap',[point(.191*cos(j*pi/20),.138*sin(j*pi/20),-.004+.075*sin(j*pi/20))
                        for j in range(21)],.019*size,'cushion',9)
    for side in (-1,1):
        e.rod(point(side*.2,0,0),point(side*.118,-.036,0),.021*size,'cushion',9)
        e.block('buckle',point(side*.149,-.055,0),(.033*size,.03,.067*size),'ivory',9,.009)
    if not e.small:
        e.pipe('mask reflection',[point(-.093,-.062,.009),point(-.057,-.075,.085),
                                  point(-.028,-.056,.134)],.011,'ivory',8)
    e.rod(point(0,-.064,-.064),point(0,-.125,-.064),.067*size,'hose',9)
    e.rod(point(0,-.115,-.064),point(0,-.159,-.064),.05*size,'ivory',9)
    return point(0,-.152,-.064)


def build_medical_equipment():
    e=MarketGoods('medical_equipment',7,25)
    for key, shades in {
        'ivory':'ad9880 f2dcb7 ffebc8','casing':'254153 507487 91a7a5',
        'mask':'5386a0 96c7db bfe5ed','cushion':'102437 284958 527283',
        'hose':'132631 213949 3b5461','dial':'665f50 b8ab90 f4e1b9',
        'phosphor':'d6fa73','ecg glass':'033947','signal':'cb5035 eb684b ff9a65'
    }.items():
        supply_paint(e,key,*shades.split())
    # Broad rubber tyres, hub faces and swivel forks under a rolled trolley shelf.
    for s in (-1,1):
        for t in (-1,1):
            x,y=.323*s,.193*t
            e.pin('caster',(x,y,.082),.082,.083,'hose',1,'Y',24)
            for dy in (-.044,.044):
                e.pin('hub',(x,y+dy,.082),.048,.012,'dial',1,'Y',20)
            e.pin('stem',(x,y,.182),.028,.132,'casing',1)
            e.block('fork',(x,y,.162),(.141,.128,.035),'casing',1,.014)
    wheels=set(e.k.col.objects)
    e.block('trolley',(0,0,.226),(.847,.524,.087),'casing',2,.036,True)
    e.block('tray lip',(0,0,.269),(.824,.502,.028),'ivory',2,.013)
    e.block('stand',(0,0,.41),(.471,.291,.294),'casing',3,.025)
    e.block('stand inset',(0,-.15,.418),(.32,.016,.239),'casing',3,.006)
    e.block('monitor base',(0,0,.581),(.884,.529,.124),'cushion',4,.046)
    e.block('console',(0,.002,.712),(.876,.529,.251),'casing',4,.039,True)
    goods_rim(e,'switch plate',(0,-.265,.717),(.839,.036,.229),.03,'ivory',4)
    # The hood slopes back from the fascia. Panel details share its local plane.
    e.loft('hood', [[(x,y,z) for y,z in [(-.265,.815),(-.112,1.226),
            (-.09,1.241),(.204,1.241),(.264,1.18),(.264,.815)]]
            for x in (-.423,.423)],'casing',4)
    before=set(e.k.col.objects)
    goods_rim(e,'bezel',(0,0,0),(.854,.056,.448),.052,'ivory',4)
    goods_rim(e,'monitor seal',(0,-.026,0),(.746,.043,.357),.039,'cushion',5)
    goods_rim(e,'ECG display',(0,-.048,0),(.692,.021,.302),.033,'ecg glass',5)
    trace=[(-.306,-.032)]
    for q in (-.156,.121):
        trace.extend([(q+x,z) for x,z in [(-.058,-.032),(-.031,.021),(-.011,.069),
                     (.003,.075),(.016,-.045),(.03,-.062),(.055,-.032)]])
    trace.append((.315,-.032))
    # Ease the sharp corners without losing the two distinct peaks.
    for _ in range(2):
        trace=[trace[0]]+[(a[0]*t+b[0]*(1-t),a[1]*t+b[1]*(1-t))
              for a,b in zip(trace,trace[1:]) for t in (.75,.25)]+[trace[-1]]
    e.pipe('pulse trace',[(x,-.063,z) for x,z in trace],.009,'phosphor',5)
    e.layout(before,(0,-.191,1.026),-.354,'X')
    for x in (-.33,-.187):
        e.pin('alarm rim',(x,-.29,.715),.058,.022,'signal',6,'Y',28)
        e.pin('alarm key',(x,-.305,.715),.035,.021,'hose',6,'Y',24)
    for x in (.031,.255):
        e.pin('socket',(x,-.302,.719),.096,.057,'hose',6,'Y',28)
        e.pin('control',(x,-.337,.719),.077,.028,'dial',6,'Y',32)
    e.rod((.031,-.356,.733),(.067,-.356,.786),.009,'hose',6)
    e.pin('hose outlet',(.255,-.36,.706),.048,.073,'cushion',7,'Y',20)
    if e.small:
        for s in (-1,1):
            for j in range(5):
                e.block('vent',(s*.425,.129,.897+.048*j),(.018,.156,.019),'hose',4)
        # Rear panel maintains the 554 mm shipping depth with the mask stowed.
        e.block('battery access',(0,.266,.779),(.616,.042,.286),'cushion',4,.011)
    # Continuous curved hose with a lighter rib at intervals.
    start = monitor_mask(e)
    end=Vector((.255,-.384,.697))
    a=start+Vector((.012,-.06,-.26))
    b=end+Vector((-.031,-.078,-.532))
    n = 22 if e.small else 64
    points=[start*(1-t)**3+3*a*t*(1-t)**2+3*b*t*t*(1-t)+end*t**3
            for t in [i/n for i in range(n+1)]]
    e.pipe('mask hose',points,.035,'hose',7)
    for j in range(1,n,3 if e.small else 4):
        d=(points[j+1]-points[j-1]).normalized()*.004
        e.rod(points[j]-d,points[j]+d,.037,'rolled',7,12)
    e.layout(wheels,(0,0,.041),0)
    info = goods_finish(e,'Sloped ECG monitor with mask and ribbed hose on a four-caster trolley',[3,4,7,8])
    info['revision']='medical_equipment_v3'
    return info


def build_field_supplies():
    e=MarketGoods('field_supplies',17,-16)
    supply_paint(e,'canvas','31301e','70693d','b19e62')
    supply_paint(e,'binding','403c27','847948','d4bf80')
    supply_paint(e,'inside','262417','3e3929','514a31')
    supply_paint(e,'webbing','632b18','ad5424','e48639')
    supply_paint(e,'brass','856743','c7a067','f5d693')
    supply_paint(e,'denim','263f59','456184','89a3bb')
    supply_paint(e,'gauze','b77d53','efc394','ffe7c8')
    supply_paint(e,'steel edge','544942','9d8e7c','ddc8b6')
    # Bowed gussets and a dipped rim leave the mouth open around the kit.
    def section(w,d,z,bow=0):
        def curve(q):
            return abs(q)**.43*(1 if q>=0 else -1)
        return [(w*curve(cos(a)),d*curve(sin(a)),z-bow*sin(a)**2)
                for a in (tau*i/48 for i in range(48))]
    outer=[(.445,.208,.034),(.49,.261,.068),(.508,.269,.136),
           (.469,.237,.438),(.485,.26,.594,.038),(.508,.278,.671,.059)]
    inner=[(.469,.238,.667,.057),(.446,.224,.578,.046),(.447,.207,.24)]
    bag=e.loft('satchel',[section(*r) for r in outer+inner],'canvas',1)
    e.hosts.append(bag.name)
    for key in ['binding','inside']:
        bag.data.materials.append(e.mat(key))
    for f in bag.data.polygons:
        f.material_index=2 if f.index==1 or f.index>=290 else 1 if f.index>=146 else 0
        f.use_smooth=f.index>1
    seam=section(.507,.278,.674,.059)
    e.pipe('welt',seam+[seam[0]],.011,'binding',2)
    # Raised flap with reinforcement patches and crossed stitching.
    flap=e.soft_loft('lid',[[(w*u,y+.05*(1-u*u)+depth,z) for depth,us in
                      [(0,range(-5,6)),(.086,range(5,-6,-1))] for u in [k/5 for k in us]]
                      for w,y,z in [(.45,.176,.572),(.521,.2,.72),(.544,.188,.933),
                      (.502,.175,1.095),(.432,.174,1.144),(.399,.174,1.161)]],'canvas',2)
    e.hosts.append(flap.name)
    flap.data.materials.append(e.mat('inside'))
    flap.data.materials.append(e.mat('binding'))
    for face in flap.data.polygons:
        if face.center.z<.936: face.material_index=1
        if face.center.z>1.085: face.material_index=2
    for s in (-1,1):
        x=s*.394
        e.block('reinforcement',(x,.182,1.025),(.094,.017,.092),'binding',2,.009)
        for k in [-1,1]:
            e.rod((x-.038,.169,1.025-.034*k),(x+.038,.169,1.025+.034*k),.004,'inside',2)
        e.block('rim tab',(s*.436,-.227,.519),(.091,.067,.183),'canvas',3,.021)
        e.pin('stud',(s*.436,-.266,.483),.027,.016,'brass',3,'Y',32)
    # Continuous curled dressing with a proud hem at the exposed end.
    prior=set(e.k.col.objects)
    e.pin('rolled dressing',(0,0,0),.186,.329,'gauze',4,'Y',64)
    e.pipe('roll edge',[(.18*cos(a),-.165,.18*sin(a)) for a in
              (j*tau/64 for j in range(65))],.008,'gauze',4)
    for off,tone in [(0,'inside'),(.008,'paper')]:
        e.pipe('gauze spiral',[((.012+.0067*a+off)*cos(a),-.169,(.012+.0067*a+off)*sin(a))
                for a in (j*.122 for j in range(202))],.005,tone,4)
    e.layout(prior,(-.258,-.021,.758),-.531)
    for j in range(2):
        e.block('cloth fold',(.084,-.084+j*.036,.65+j*.103),
                (.452-j*.019,.271,.159),'denim',5,.078)
        e.pipe('fold edge',[(-.104,-.204+j*.036,.619+j*.103),(-.04,-.226+j*.036,.646+j*.103),
                (.198,-.226+j*.036,.634+j*.103),(.274,-.198+j*.036,.609+j*.103)],.011,'navy',5)
    prior=set(e.k.col.objects)
    wrench=[(-.04,-.234),(-.042,.032),(-.113,.099),(-.129,.164),(-.097,.228),(-.057,.259),
            (-.058,.137),(-.035,.12),(.035,.12),(.058,.137),(.058,.259),
            (.1,.227),(.131,.158),(.104,.09),(.044,.032),(.044,-.234)]
    e.loft('open spanner',[[(x,y,z) for x,z in wrench] for y in (-.041,.04)],'steel edge',6)
    e.pipe('steel glint',[(-.03,-.044,-.129),(-.03,-.044,.038),(-.1,-.044,.108),
            (-.113,-.044,.16),(-.089,-.044,.216)],.008,'paper',6)
    e.layout(prior,(.367,-.064,.736),.374,'Y')
    # Leather tongue and rectangular brass keeper.
    e.loft('tongue',[[(.024+w*u,y+.036*v,z) for u,v in
                    [(-1,0),(1,0),(1,1),(-1,1)]] for w,y,z in
                    [(.008,-.316,.024),(.062,-.338,.077),(.075,-.342,.121),
                     (.078,-.316,.388),(.081,-.329,.594),(.081,-.295,.642),(.079,-.238,.656)]],
                     'webbing',7)
    for z in (.157,.241):
        e.pin('hole',(.025,-.346,z),.016,.011,'char',7,'Y',24)
    e.pipe('buckle',[(.024+x,-.362,z) for x,z in [(-.071,.418),(-.098,.418),
           (-.111,.406),(-.111,.332),(-.097,.322),(.097,.322),(.111,.332),
           (.111,.408),(.098,.418),(.071,.418)]],.017,'brass',8)
    e.block('keeper',(.024,-.336,.392),(.162,.028,.052),'inside',7,.009)
    for ob in e.k.col.objects:
        ob.data.transform(Matrix.Diagonal((1.096,1,.968,1)))
    return e.done('Open canvas satchel with rolled gauze, folded cloth, open spanner and brass buckle',[1,2,5])
