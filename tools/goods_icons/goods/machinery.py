"""Salvaged machinery. The illustrated and world versions share the same castings."""
from math import cos, sin, pi


class Machine(Electrical):
    def ring(self, name, centre, axis, inner, outer, thick, paint, label):
        return self.part(self.k.washer(name, centre, axis, inner, outer, thick, self.mat(paint), seg=32), label)

    def pipe(self, name, points, radius, paint, label):
        return self.part(self.k.sweep(name, points, radius, self.mat(paint), seg=12), label)

    def soft_loft(self, name, loops, paint, label, levels=2):
        """Round a closed control cage before the kit measures and renders its meshes."""
        ob = self.loft(name, loops, paint, label)
        sub = ob.modifiers.new('Rounded profile', 'SUBSURF')
        sub.levels = levels
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier=sub.name)
        for face in ob.data.polygons:
            face.use_smooth = True
        return ob

    def loft(self, name, loops, paint, label):
        # Build a closed casting from matched outlines in successive planes.
        n = len(loops[0])
        end = (len(loops)-1)*n
        faces = [list(range(n)),list(range(end,end+n))]
        for base in range(0,end,n):
            for i in range(n):
                a,b = base+i,base+(i+1)%n
                faces.append([a,b,b+n,a+n])
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([v for loop in loops for v in loop],[],faces)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        return self.part(self.k.obj(name,mesh,self.mat(paint)),label)


def bellows(e):
    # The old hand tool shares the icon, not the powered compressor's footprint.
    before = set(e.k.col.objects)
    profile = [(0,.058),(.63,.275),(.72,.291),(.83,.286),(.94,.241),
               (1.02,.173),(1.065,.085),(1.078,0)]
    profile += [(x,-y) for x,y in reversed(profile[:-1])]
    def leaf(z, slope, size=1):
        return [(x*size,y*size,z+slope*x) for x,y in profile]
    for i in range(3):
        slope=.005+i*.102
        e.loft('pleat',[leaf(.043,slope,.93),leaf(.044,slope+.051,.99),
                        leaf(.045,slope+.102,.93)],'residue_brown' if i==0 else 'steel_dark',10+i)
    for z,slope in [(0,0),(.05,.31)]:
        e.loft('ash_paddle',[leaf(z,slope),leaf(z+.041,slope)],'enamel_gold',9)
    handle=e.block('handle',(1.122,0,.414),(.50,.145,.062),'enamel_gold',9,.029)
    handle.data.transform(Matrix.Translation((1.122,0,.414)) @ Matrix.Rotation(-.30,4,'Y') @ Matrix.Translation((-1.122,0,-.414)))
    e.block('hinge',(.018,0,.052),(.143,.173,.128),'steel_dark',13,.014)
    e.pin('nozzle',(-.145,0,.048),.037,.21,'steel',13,'X')
    e.pin('nozzle_bore',(-.251,0,.048),.024,.006,'enamel_black',14,'X')
    for x,z in [(.063,.118),(.985,.412)]:
        e.pin('rivet',(x,0,z),.029,.022,'steel',14)
    for i in range(3):
        line=[]
        for j in range(21):
            x=.17+.73*j/20
            y=(i-1)*(.025+.115*j/20)+.035*sin(x*8+i)
            line.append((x,y,.091+.31*x))
        e.pipe('wood_grain',line,.007,'oiler_brass',9)
    offset=Vector((-.99,-.24,1.03))-.51*RB_VIEW['right']+.18*RB_VIEW['up']
    for ob in set(e.k.col.objects)-before:
        ob.data.transform(Matrix.Translation(offset) @ Matrix.Rotation(-.18,4,'Z'))


def build_compressor():
    e = Machine('compressor',-49,18)
    z=.405
    # The motor jacket and its cast ribs sit on a pair of bolted feet.
    e.pin('jacket',(.095,0,z),.308,.885,'enamel_teal',1,'X',48)
    e.pin('rear_cap',(.547,0,z),.292,.068,'tin_teal',2,'X',40)
    for i in range(10):
        a=2*pi*i/10
        rib=e.block('rib',(.105,.313,0),(.795,.04,.052),'cap_soda_teal',1,.008)
        rib.data.transform(Matrix.Translation((0,0,z)) @ Matrix.Rotation(a,4,'X'))
    for side in (-1,1):
        e.block('foot',(.07,side*.274,.024),(.76,.172,.048),'steel',3,.008,True)
        for x in (-.185,.325):
            e.block('saddle',(x,side*.195,.136),(.137,.15,.196),'steel_dark',3,.018)
            e.pin('stud',(x,side*.31,.062),.036,.029,'steel_dark',4,'Z',6)
    for x,r,d,tone,label in [(-.345,.346,.095,'tin_teal',2),(-.421,.352,.095,'steel',5),
                              (-.469,.312,.02,'steel_dark',6),(-.494,.291,.05,'galvanised',5)]:
        e.pin('scroll_housing',(x,0,z),r,d,tone,label,'X',48)
    for i in range(4):
        a=pi/4+i*pi/2
        e.pin('cover_bolt',(-.492,.308*cos(a),z+.308*sin(a)),.032,.057,'cream',4,'X',8)
    spiral=[]
    for i in range(45):
        a=i*.18+.7
        r=.015+.025*i*.18
        spiral.append((-.542,r*cos(a),z+r*sin(a)))
    e.pipe('scroll',spiral,.039,'cream',7)
    e.pin('intake',(-.408,0,.791),.093,.18,'steel',5,'Z',32)
    e.ring('mouth',(-.408,0,.897),(0,0,1),.092,.122,.055,'cream',7)
    e.pin('intake_bore',(-.408,0,.879),.094,.01,'enamel_black',8,'Z',32)
    e.pin('boss',(.195,0,.725),.099,.074,'tin_teal',2)
    elbow=[(.195,0,.736)]+[(.295-.10*cos(i*pi/16),0,.80+.10*sin(i*pi/16)) for i in range(9)]
    e.pipe('discharge',elbow+[(.44,0,.90)],.062,'steel',5)
    e.ring('lip',(.441,0,.90),(1,0,0),.052,.077,.043,'cream',7)
    e.pin('bore',(.448,0,.90),.052,.005,'enamel_black',8,'X')
    if not globals().get('RB_CARGO'):
        bellows(e)
    return e.finish('Hand bellows above a teal ribbed compressor with scroll cover and return elbow')


def build_engine():
    return engine_casting('engine',27)


def build_car_engine():
    return engine_casting('car_engine',-24)


def engine_casting(good,yaw):
    e = Machine(good,yaw,40)
    if good=='car_engine': e.materials['cap_red']=e.mat('galvanised')
    # A V8, seen from the crank pulley. The sump has a flat transport base.
    def casting(name, outline, front, back, tone, label):
        return e.loft(name,[[(x,y,z) for x,z in outline] for y in (front,back)],tone,label)
    casting('sump',[(-.315,0),(.315,0),(.387,.203),(-.387,.203)],-.342,.344,'pan_steel',1)
    e.block('sump_flange',(0,0,.203),(.807,.73,.045),'steel',2,.012,True)
    casting('block',[(-.38,.216),(.38,.216),(.416,.49),(.213,.727),(-.213,.727),
                       (-.416,.49)],-.35,.35,'steel_dark',3)
    casting('timing_cover',[(-.28,.244),(.28,.244),(.356,.48),(.187,.673),
                            (-.187,.673),(-.356,.48)],-.387,-.344,'pan_steel',4)
    for side in (-1,1):
        def bank(name,x,z,dims,tone,label,bevel):
            ob=e.block(name,(0,0,0),dims,tone,label,bevel)
            ob.data.transform(Matrix.Translation((x*side,0,z)) @ Matrix.Rotation(.53*side,4,'Y'))
        bank('cylinder_head',.319,.635,(.29,.747,.292),'steel_dark',3,.016)
        bank('gasket',.385,.749,(.285,.783,.043),'enamel_black',5,.012)
        bank('cover_lip',.396,.771,(.291,.787,.028),'cap_red',6,.012)
        bank('rocker_cover',.426,.825,(.245,.757,.156),'cap_red',6,.062)
        # Four curved branches merge into the log on each side of the block.
        e.pin('collector',(.493*side,-.02,.432),.051,.747,'galvanised',7,'Y')
        for y in (-.258,-.087,.084,.255):
            points=[(.389*side,y,.596),(.467*side,y,.579),(.507*side,y,.538),
                    (.511*side,y-.01,.493),(.493*side,y-.04,.434)]
            e.pipe('exhaust',points,.044,'galvanised',7)
        e.ring('exhaust_rim',(.493*side,-.397,.432),(0,1,0),.042,.055,.027,'steel',7)
        e.pin('exhaust_bore',(.493*side,-.396,.432),.042,.007,'enamel_black',8,'Y')
    casting('valley',[(-.204,.684),(.204,.684),(.269,.769),(-.269,.769)],
            -.334,.324,'cream',9)
    for side in (-1,1):
        for sign in (-1,1):
            # Cast runners slope down from the central intake throat.
            e.loft('runner', [[(side*x,sign*y,z) for x,y in ring] for ring,z in [
                ([(.015,.054),(.213,.075),(.229,.301),(.10,.30)],.76),
                ([(.015,.054),(.095,.045),(.114,.10),(.04,.116)],.926)]],'cream',9)
    e.block('plenum',(0,0,.854),(.259,.26,.17),'cream',9,.029)
    e.ring('intake',(0,0,.976),(0,0,1),.092,.126,.083,'steel',10)
    e.pin('throat',(0,0,.947),.092,.015,'enamel_black',8)
    for y,r,d,tone,label in [(-.397,.245,.048,'steel',10),(-.434,.241,.046,'enamel_black',5),
                             (-.47,.248,.029,'steel',10),(-.488,.208,.015,'pan_steel',4),
                             (-.502,.121,.033,'enamel_black',5),(-.531,.066,.048,'tin_plate',11)]:
        e.pin('pulley',(0,y,.302),r,d,tone,label,'Y',48)
    e.ring('pulley_face',(0,-.504,.302),(0,1,0),.13,.234,.02,'steel',10)
    e.ring('machined_rim',(0,-.516,.302),(0,1,0),.222,.236,.008,'cream',10)
    return e.finish('V8 engine with scarlet rocker covers, alloy intake, eight headers and a belt pulley')


def build_hydraulic_equipment():
    e = Machine('hydraulic_equipment',44,28)
    cargo=globals().get('RB_CARGO')
    z=.211
    e.block('pump_body',(0,-.027,z),(.349,.348,.362),'enamel_yellow',1,.056,True)
    e.block('back_plate',(0,.149,z),(.366,.057,.373),'steel_dark',2,.027)
    e.block('spine',(0,-.018,z+.177),(.112,.337,.047),'enamel_yellow',1,.018)
    for side in (-1,1):
        e.block('pump_foot',(side*.123,-.03,.032),(.093,.289,.064),'steel_dark',2,.009)
        e.pin('bolt',(side*.126,.111,z+.146),.025,.027,'steel',4,'Y',6)
    # Lobed mounting flange with two ears and a stepped shaft seal.
    outline=[]
    for i in range(64):
        a=2*pi*i/64
        r=.186+.057*cos(a)**14
        outline.append((r*cos(a),z+r*sin(a)))
    e.loft('mounting_flange',[[(x,y,h) for x,h in outline] for y in (-.19,-.235)],'steel',3)
    for x in (-.197,.197):
        e.pin('hole',(x,-.236,z),.024,.006,'enamel_black',5,'Y')
    for y,r,d,tone,label in [(-.248,.125,.028,'galvanised',3),(-.268,.093,.02,'steel_dark',2),
                            (-.284,.076,.02,'enamel_black',5),(-.36,.052,.164,'steel',3)]:
        e.pin('shaft',(0,y,z),r,d,tone,label,'Y',32)
    for i in range(8):
        spline=e.block('spline',(0,-.362,.052),(.014,.14,.008),'tin_plate',3)
        spline.data.transform(Matrix.Translation((0,0,z)) @ Matrix.Rotation(i*pi/4,4,'Y'))
    # A retracted ram and flexible line travel with the pump. In the icon the
    # ram is raised behind it so the rod eye and hose remain legible at 60 px.
    ram_z=.227 if cargo else .453
    ram_x=0 if cargo else -.074
    def ram(y): return (ram_x,y,ram_z)
    for y,r,d,tone,label in [(.338,.070,.298,'pan_steel',6),(.196,.072,.024,'steel_dark',2),
                             (.479,.081,.055,'steel',4),(.446,.076,.018,'enamel_black',5),
                             (.577,.035,.172,'steel',3)]:
        e.pin('ram',ram(y),r,d,tone,label,'Y',32)
    e.ring('rod_eye',ram(.72),(1,0,0),.036,.064,.045,'steel',4)
    if cargo:
        for y in (.25,.416):
            e.block('ram_stand',(0,y,.087),(.17,.053,.174),'steel_dark',2,.009)
    for x,r,d,tone,n in [(.185,.081,.032,'galvanised',24),(.207,.071,.017,'enamel_black',24),
                          (.24,.063,.056,'steel',6),(.29,.042,.062,'steel',16),(.322,.05,.028,'tin_plate',16)]:
        e.pin('pump_union',(x,-.047,z),r,d,tone,4,'X',n)
    for x,r,d,tone,n in [(.065,.043,.048,'steel_dark',24),(.115,.046,.065,'steel',6),
                          (.153,.032,.035,'tin_plate',24),(.187,.04,.048,'steel',16)]:
        e.pin('ram_union',(x+ram_x,.323,ram_z),r,d,tone,4,'X',n)
    hose=[]
    for i in range(25):
        t=i/24
        a=pi*t
        ease=(1-cos(a))/2
        hose.append((.329+(.202+ram_x-.329)*ease+.163*sin(a),
                     -.047+.370*ease,z+(ram_z-z)*ease))
    e.pipe('hose',hose,.031,'enamel_black',5)
    return e.finish('Yellow hydraulic gear pump, splined drive, looped rubber line and steel ram with rod eye')
