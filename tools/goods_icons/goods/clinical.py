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
    e=MarketGoods('bandage',22,-33)
    e.pin('roll',(-.132,.063,.527),.446,.728,'paper',1,'Y',56)
    for j in range(11):
        e.ring('selvedge',(-.132,-.255+j*.064,.527),(0,1,0),.44,.451,.008,'pearl',1)
    e.pipe('gauze',[(-.132+.0037*j*cos(.157*j),-.306,.527+.0037*j*sin(.157*j)) for j in range(120)],.012,'pearl',2)
    e.loft('tail',[[(x,y,z+d) for y,d in [(-.297,0),(.432,0),(.432,.043),(-.297,.043)]] for x,z in [(-.152,.081),(.284,.068),(.489,.144),(.769,.143),(.928,.069)]],'paper',1)
    for j in range(2):
        x=-.447+j*.48
        y=-.556-.166*j
        e.block('plaster',(x,y,.103),(.795,.164,.202),'husk',3+j,.08)
        e.block('pad',(x,y-.081,.103),(.269,.021,.142),'paper',5+j,.009)
        for s in [-1,1]:
            for k in range(3):
                for h in (-.036,.036):
                    e.pin('perforation',(x+s*(.18+.061*k),y-.083,.103+h),.012,.008,'umber',3+j,'Y')
    return e.done('Rolled gauze with two adhesive plasters')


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
    e=MarketGoods('antibacterials',17)
    vial(e,-.331,.209,.225,1,'golden')
    e.rod((-.11,-.307,.269),(.76,-.106,1.076),.062,'pearl',6)
    e.oval((-.28,-.438,.217),(.182,.099,.354),'paper',6,.801)
    e.oval((-.304,-.524,.195),(.137,.027,.249),'golden',7,.801)
    return e.done('Yellow medicine in a vial and dosing spoon')


def build_iodine():
    e=MarketGoods('iodine',18)
    vial(e,-.236,.179,.367,1.386,'umber')
    supply_paint(e,'crystal','292139','54516d','9a8eba')
    for i in range(7):
        x=.293+.306*sin(i*2.4)
        y=-.368+.147*cos(i*2.4)
        e.loft('crystal',[[(x+w*cos(tau*j/5)+h*.456,y+.724*w*sin(tau*j/5),h+.062*(i%3)) for j in range(5)] for w,h in [(.119,0),(.236,.103),(.072,.232)]],'crystal',6+i)
    return e.done('Violet iodine crystals and a bottle of tincture',[2,6,8])


def build_painkillers():
    e=MarketGoods('painkillers',14)
    arm=stick(e,'arm',[(-.408,0,1.114),(-.546,0,.873),(-.56,0,.551),(-.48,0,.352),(-.343,0,.32),(.039,0,.585),(.27,0,.973),(.359,0,1.098)],
          [.112,.179,.142,.111,.122,.107,.061,.084],'husk',1,sides=32)
    sub=arm.modifiers.new('Rounded elbow','SUBSURF')
    sub.levels=2
    bpy.context.view_layer.objects.active=arm
    bpy.ops.object.modifier_apply(modifier=sub.name)
    for f in arm.data.polygons: f.use_smooth=True
    e.oval((-.524,-.044,.756),(.163,.137,.234),'husk',1,.34)
    e.pipe('crease',[(-.408,-.12,.72),(-.48,-.176,.588),(-.51,-.115,.532)],.009,'umber',1)
    e.oval((.421,-.038,1.094),(.115,.065,.046),'husk',1,.48)
    for j in range(4):
        e.pipe('finger',[(.305,0,1.079),(.45,-.021*j,1.229-.06*j),(.561,-.024*j,1.211-.061*j),(.593,-.021*j,1.166-.059*j)],.026,'husk',1)
    for j in range(3):
        e.pipe('pulse',[(-.763-.067*j+.049*cos(k*.31),0,.383+(k-10)*(.012+j*.005)) for k in range(21)],.015,'scarlet',2)
        tablet(e,.177+.256*cos(2.094*j),-.298+.243*sin(2.094*j),.068,3+j)
    return e.done('Pain pulses at a flexed elbow above scored tablets')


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
    e=MarketGoods('field_supplies',24,-17)
    e.block('bag',(0,0,.282),(1,.497,.554),'khaki',1,.094)
    e.block('flap',(0,.176,.708),(.981,.128,.527),'khaki',2,.062)
    e.block('liner',(0,0,.519),(.923,.415,.101),'char',3,.038)
    e.block('strap',(0,-.249,.304),(.147,.04,.574),'husk',4,.019)
    e.block('clasp',(0,-.275,.355),(.189,.051,.124),'slate',5,.024)
    e.pin('roll',(-.244,0,.631),.162,.288,'paper',6,'Y',40)
    e.pipe('spiral',[(-.244+.0017*j*cos(j*.231),-.152,.63+.0017*j*sin(j*.231)) for j in range(82)],.008,'umber',6)
    e.block('cloth',(.047,-.041,.588),(.329,.262,.153),'navy',7,.054)
    e.rod((.201,0,.516),(.461,0,.884),.045,'slate',8)
    e.ring('spanner',(.457,0,.864),(0,1,0),.059,.113,.052,'slate',8)
    for s in [-1,1]:
        e.block('patch pocket',(.271*s,-.238,.276),(.291,.099,.333),'khaki',9,.035)
        e.block('pocket flap',(.271*s,-.277,.377),(.304,.07,.112),'husk',10,.022)
        e.pin('snap',(.271*s,-.315,.36),.028,.013,'slate',10,'Y')
    return e.done('Open field satchel with gauze, folded cloth and spanner')
