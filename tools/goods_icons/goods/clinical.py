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
    e=MarketGoods('iv_fluid',8)
    e.block('bag',(0,0,.665),(.572,.219,.594),'ice',1,.104)
    e.block('fluid',(0,-.036,.541),(.535,.183,.26),'sky',1,.07)
    e.pipe('shoulder',[(-.254,0,.899),(-.039,0,1.109),(.034,0,1.109),(.254,0,.899)],.042,'ice',1)
    e.ring('eye',(0,0,1.089),(0,1,0),.042,.082,.074,'slate',2)
    e.pipe('hook',[(0,0,1.094),(0,0,1.191)]+[(.078*sin(.168*j),0,1.267-.078*cos(.168*j)) for j in range(29)],.019,'slate',3)
    for j in range(7):
        e.block('graduation',(-.145,-.136,.474+.059*j),(.113 if j%2==0 else .06,.012,.013),'navy',1)
    e.rod((.099,-.121,.492),(.099,-.121,.824),.013,'milkwhite',1)
    e.pin('drip',(0,0,.284),.064,.222,'ice',4)
    e.pin('coupling',(0,0,.361),.077,.049,'navy',4)
    e.pin('drip fluid',(0,0,.218),.065,.057,'sky',4)
    e.pipe('line',[(0,0,.214)]+[(.133-.133*cos(.144*j),0,.121-.128*sin(.144*j)) for j in range(23)],.018,'navy',5)
    return e.done('Hanging IV bag, drip chamber and return loop')


def build_medical_equipment():
    e=MarketGoods('medical_equipment',16,19)
    for s in (-1,1):
        for side in (-1,1):
            e.pin('caster',(.338*s,.215*side,.096),.093,.087,'char',1,'X')
            e.rod((.338*s,.215*side,.096),(.338*s,.215*side,.233),.027,'slate',1)
    e.block('trolley',(0,0,.239),(.858,.55,.106),'ice',2,.038)
    e.block('post',(0,0,.445),(.278,.183,.421),'slate',3,.037)
    e.block('monitor',(0,0,.917),(.882,.478,.678),'paper',4,.064)
    e.block('screen',(0,-.24,1.03),(.722,.048,.324),'navy',5,.022)
    e.pipe('ecg',[(x,-.276,.99+z) for x,z in [(-.311,0),(-.222,0),(-.176,.067),(-.152,0),(-.093,0),(-.057,.142),(-.022,-.047),(.012,0),(.104,0),(.163,.062),(.192,0),(.302,0)]],.014,'limegreen',5)
    for j,t in enumerate(['scarlet','scarlet','slate','navy']):
        e.pin('switch',(-.31+.196*j,-.254,.737),.056 if j<2 else .079,.054,t,6,'Y')
    if not e.small:
        for j in range(6):
            e.block('vent',(.442,-.073,.799+.048*j),(.012,.186,.017),'slate',4)
        for x in [-.308,-.118,.088,.283]:
            e.pin('button',(x,-.284,.739),.021,.01,'paper',6,'Y')
    e.pipe('hose',[(.286,-.282,.741),(.252,-.363,.493),(.139,-.396,.393),(-.201,-.396,.357),(-.432,-.331,.428),(-.503,-.178,.674)],.031,'slate',7)
    return e.done('ECG trolley on four castors with bright trace and hose',[4])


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
