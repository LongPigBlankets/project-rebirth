"""Electrical salvage. Render the approved designs and export the same geometry as loose cargo."""
from mathutils import Matrix, Vector


class Electrical:
    """Small mechanical solids with the Rebirth palette and component masks."""

    def __init__(self, good, yaw, elevation):
        RB_VIEWS[good] = {'yaw': yaw, 'elevation': elevation}
        rb_setup(good)
        self.good = good
        self.k = Kit(open_collection('ICON_'+good))
        self.hosts = []
        self.materials = {}

    def mat(self, key):
        if key not in self.materials:
            self.materials[key] = rb_toon(key, lights=(), tones=3)
        return self.materials[key]

    def part(self, ob, label, host=False):
        ob['part_label'] = label
        if host:
            self.hosts.append(ob.name)
        return noink(ob)

    def block(self, name, centre, dims, tone, label, bevel=0, host=False):
        ob = self.k.box(name, *centre, *dims, self.mat(tone))
        if bevel:
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bm.normal_update()
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=3, profile=0.5, affect='EDGES')
            bm.to_mesh(ob.data)
            bm.free()
        return self.part(ob, label, host)

    def pin(self, name, centre, r, length, tone, label, axis='Z', n=16):
        return self.part(self.k.cyl(name, *centre, r, length, self.mat(tone),
                                    axis=axis, segments=n, smooth=n>=12), label)

    def group(self, objects, name):
        if globals().get('RB_CARGO'):
            for ob in objects:
                ob['cargo_piece'] = name

    def turn(self, objects, centre, angle):
        p = Vector(centre)
        rotate = Matrix.Translation(p) @ Matrix.Rotation(math.radians(angle),4,'Z') @ Matrix.Translation(-p)
        for ob in objects:
            ob.data.transform(rotate)

    def finish(self, description):
        info = rb_contract(self.k, self.hosts, description, self.good+'_v1')
        info['outline']['id_step'] = 16
        info['stipple']['dark_below'] = 45
        return info


def build_electrical_components():
    e = Electrical('electrical_components', 0, 31 if globals().get('RB_CARGO') else 22)
    # Open fuse carrier with ceramic fuses, brass contacts and mounting screws.
    x,y = (-.535 if globals().get("RB_CARGO") else -.483),.23
    e.block('fuse_frame',(x,y,.47),(.91,.32,.94),'enamel_teal',1,.05,True)
    e.block('recess',(x,y-.163,.47),(.797,.026,.822),'tin_teal',2,.012)
    for z in (.305,.64):
        e.pin('porcelain',(x,y-.28,z),.09,.51,'cream',3,'X')
        for side in (-1,1):
            a=x+.243*side
            e.block('seat',(a,y-.211,z),(.162,.118,.207),'brass',4,.018)
            e.pin('ferrule',(a,y-.28,z),.111,.096,'wire_gold',4,'X')
            e.pin('screw',(x+.342*side,y-.23,z),.037,.068,'brass',5,'Y',10)
    for side in (-1,1):
        e.pin('lid_hole',(x+.30*side,y,.94),.038,.012,'enamel_black',2)
    e.turn(list(e.k.col.objects),(x,y,0),19)
    e.group(e.k.col.objects,'Fuses')
    # Trip switch in a two-piece bakelite shell.
    before=set(e.k.col.objects)
    x,y=(.55 if globals().get("RB_CARGO") else .507),.27
    e.block('breaker',(x,y,.55),(.82,.46,1.10),'steel_dark',6,.055,True)
    e.block('bezel',(x,y-.233,.624),(.466,.058,.64),'steel',7,.026)
    e.block('switch_well',(x,y-.268,.624),(.373,.04,.54),'enamel_black',8,.019)
    e.block('red_toggle',(x,y-.305,.65),(.21,.08,.33),'cap_red',9,.016)
    e.block('toggle_lip',(x,y-.375,.512),(.24,.20,.104),'cap_red',9,.02)
    e.block('dial_plate',(x,y-.238,.215),(.41,.026,.187),'cream',10,.012)
    e.pin('dial',(x,y-.266,.215),.063,.037,'steel_dark',8,'Y')
    e.block('pointer',(x,y-.288,.237),(.014,.01,.057),'cream',10)
    for dx in (-.26,0,.26):
        e.block('insulated_terminal',(x+dx,y,1.11),(.223,.417,.092),'enamel_black',8,.016)
        e.pin('terminal',(x+dx,y-.033,1.18),.069,.087,'steel',7,'Z',6)
        e.block('slot',(x+dx,y-.033,1.224),(.077,.014,.006),'enamel_black',8)
    for dx in (-.322,.322):
        for z in (.16,.94):
            e.pin('bolt',(x+dx,y-.23,z),.031,.032,'steel',7,'Y',8)
    e.turn(set(e.k.col.objects)-before,(x,y,0),-18)
    e.group(set(e.k.col.objects)-before,'Switch')
    if not globals().get('RB_CARGO'):
        return e.finish('Red breaker and twin ceramic fuses in a teal carrier')
    before=set(e.k.col.objects)
    # Three-post terminal strip, in front of both upright assemblies.
    strip = -.622 if globals().get('RB_CARGO') else -1.18
    e.block('mount',(0,strip,.034),(1.58,.46,.068),'plastic_ivory',11,.024,True)
    e.block('terminal_strip',(0,strip,.185),(1.24,.424,.247),'enamel_black',12,.031)
    for x in (-.704,.704):
        e.pin('mount_hole',(x,strip,.069),.044,.008,'steel_dark',12)
    for x in (-.395,0,.395):
        e.block('contact',(x,strip,.323),(.28,.291,.035),'alloy_copper',13,.011)
        e.pin('nut',(x,strip,.373),.122,.071,'cream',14,'Z',6)
        e.pin('stud',(x,strip,.462),.061,.124,'wire_copper',13)
        e.pin('tip',(x,strip,.524),.058,.009,'steel',14)
    e.group(set(e.k.col.objects)-before,'Strip')
    return e.finish('Two ceramic cartridge fuses, a red trip switch and a three-post terminal strip')


def build_printed_circuit_board():
    e = Electrical('printed_circuit_board', -24, 67)
    # Bare solder mask, routed edge keys and four plated mounting holes.
    e.materials['solder'] = pw_toon_rgb('board_green', (
        (.67,rb_lin((8,50,44))),(.93,rb_lin((19,96,62))),(9,rb_lin((22,111,70)))))
    e.materials['trace'] = pw_toon_rgb('board_traces', (
        (.67,rb_lin((98,133,62))),(.93,rb_lin((146,183,92))),(9,rb_lin((183,209,112)))))
    e.materials['edge'] = pw_toon_rgb('laminate', (
        (.67,rb_lin((76,45,17))),(.93,rb_lin((150,101,40))),(9,rb_lin((214,157,71)))))
    # The square-ish board needs a little extra depth to read in the elevated view.
    outline=[(-.84,-1.06),(.84,-1.06),(.84,-.72),(.905,-.72),(.945,-.68),
             (.945,.99),(.885,1.05),(-.885,1.05),(-.945,.99),(-.945,.42),
             (-.81,.42),(-.765,.375),(-.765,.155),(-.81,.11),(-.945,.11),
             (-.945,-.68),(-.905,-.72),(-.84,-.72)]
    n=len(outline)
    mesh=bpy.data.meshes.new('Laminate')
    faces=[list(reversed(range(n))),list(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    mesh.from_pydata([(x,y,z) for z in (0,.067) for x,y in outline],[],faces)
    mesh.update()
    board=e.part(e.k.obj('pcb',mesh,e.mat('solder')),1,True)
    mesh.materials.append(e.mat('edge'))
    for face in mesh.polygons:
        if face.index>=2: face.material_index=1
    for x,y,r in [(-.74,.851,.065),(.74,.851,.065),(-.74,-.53,.05),(.74,-.53,.05),
                  (-.585,.55,.036),(-.585,.26,.036),(-.585,-.03,.036)]:
        cutter=e.k.cyl('drill',x,y,.035,r,.2,e.mat('edge'),segments=20)
        bpy.context.view_layer.objects.active=board
        mod=board.modifiers.new('Plated drill','BOOLEAN')
        mod.operation='DIFFERENCE'
        mod.object=cutter
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter,do_unlink=True)
        e.part(e.k.washer('via',(x,y,.066),(0,0,1),r,r+.029,.014,e.mat('wire_gold'),seg=20),2)
    # Connector fingers and the pads for an unpopulated square IC.
    for i in range(20):
        e.block('finger',((i-9.5)*.079,-.888,.073),(.061,.295,.014),'wire_gold',2)
    for i in range(10):
        t=(i-4.5)*.069
        for side in (-1,1):
            e.block('smd_pad',(.237+t,.3+side*.398,.073),(.044,.098,.014),'wire_gold',3)
            e.block('smd_pad',(.237+side*.398,.3+t,.073),(.098,.044,.014),'wire_gold',3)
    routes=[
        [(-.526,.55),(-.39,.55),(-.326,.61),(-.21,.61)],
        [(-.526,.26),(-.397,.26),(-.32,.337),(-.21,.337)],
        [(-.526,-.03),(-.354,-.03),(-.28,.041),(-.21,.041)],
        [(.067,-.144),(.067,-.244),(-.5,-.244),(-.5,-.53),(-.68,-.53)],
        [(.414,-.144),(.414,-.265),(.156,-.523),(-.16,-.523),(-.37,-.743)]]
    for route in routes:
        for (ax,ay),(bx,by) in zip(route,route[1:]):
            mid = ((ax+bx)/2,(ay+by)/2,.07)
            track = e.block('trace',mid,(math.hypot(bx-ax,by-ay)+.008,.031,.006),'trace',1)
            e.turn([track],mid,math.degrees(math.atan2(by-ay,bx-ax)))
    return e.finish('Notched green circuit board with plated holes, gold edge contacts and empty IC footprint')


def build_transformer():
    e = Electrical('transformer', -27, 20)
    # Cast feet and mounting lugs below a cream enamel tank.
    for x in (-.733,.733):
        e.block('foot',(x,0,.054),(.25,1.27,.108),'cream',1,.025,True)
        for y in (-.55,.55):
            e.pin('anchor_hole',(x,y,.108),.045,.006,'steel_dark',2)
    e.block('oil_tank',(0,.03,.598),(1.982,.846,.98),'plastic_ivory',3,.073,True)
    e.block('cover_seal',(0,.03,1.088),(1.997,.842,.043),'steel_dark',2,.019)
    e.block('cover',(0,.03,1.143),(2.065,.92,.101),'cream',4,.04,True)
    e.block('service_box',(.916,.233,1.064),(.317,.43,.425),'plastic_ivory',3,.041)
    e.block('service_lid',(.916,.233,1.296),(.36,.46,.068),'cream',4,.025)
    e.block('radiator',(0,-.406,.602),(1.67,.055,.906),'enamel_brown',5,.011)
    for i in range(16):
        x=(i-7.5)*.103
        e.block('cooling_fin',(x,-.508,.604),(.052,.211,.94),'enamel_brown',5,.014)
        e.block('rolled_edge',(x,-.615,.604),(.048,.009,.91),'alloy_copper',6)
    if globals().get('RB_CARGO'):
        for i in range(12):
            e.block('rear_fin',((i-5.5)*.114,.527,.576),(.056,.162,.854),'enamel_brown',5)
    # Three stepped porcelain bushings, rear terminals and front taps.
    for x in (-.604,0,.604):
        e.pin('base_flange',(x,.104,1.227),.139,.079,'steel',7)
        e.pin('porcelain_core',(x,.104,1.465),.079,.434,'enamel_brown',8)
        for i in range(3):
            z=1.309+i*.141
            e.part(e.k.cone('skirt',x,.104,z+.046,.152,.083,.094,e.mat('alloy_copper'),segments=24),9)
            e.pin('glaze_lip',(x,.104,z),.152,.022,'enamel_brown',8,n=24)
        e.pin('cap_nut',(x,.104,1.718),.089,.077,'steel',7,n=6)
        e.pin('post',(x,.104,1.817),.042,.15,'steel',7)
        e.pin('collar',(x*.7,-.231,1.223),.091,.059,'steel_dark',2)
        e.pin('lug',(x*.7,-.231,1.283),.062,.073,'steel',7,n=6)
        e.pin('tap',(x*.7,-.231,1.352),.032,.085,'steel',7)
    return e.finish('Cream transformer with copper cooling fins, three ribbed bushings, taps and drilled feet')


def build_battery():
    e = Electrical('battery', 0, 22)
    # The approved three sizes: mains backup, a nine-volt cell and a slim removable pack.
    e.block('backup',(.047,.40,.69),(1.77,.634,.97),'plastic_sage',1,.107,True)
    e.block('backup_base',(.047,.40,.118),(1.58,.513,.234),'steel_dark',2,.054,True)
    e.block('front_panel',(.047,.075,.69),(1.656,.112,.86),'enamel_black',3,.053)
    e.block('socket',(.472,.006,.718),(.561,.072,.533),'cream',4,.035)
    for dx,dz,w,h in [(0,.108,.067,.129),(-.13,-.072,.146,.063),(.13,-.072,.146,.063)]:
        e.block('socket_slot',(.472+dx,-.031,.718+dz),(w,.015,h),'enamel_black',3,.005)
    e.turn(list(e.k.col.objects),(.047,.40,0),8)
    e.group(e.k.col.objects,'Backup')
    before=set(e.k.col.objects)
    x,y=-.618,-.376
    e.block('cell',(x,y,.476),(.529,.351,.917),'enamel_gold',5,.061,True)
    for z in (.056,.913):
        e.block('crimp',(x,y,z),(.541,.36,.112),'steel_dark',6,.047)
    e.block('contact_plate',(x,y,.97),(.463,.289,.028),'enamel_black',3,.011)
    e.pin('positive',(x-.138,y,1.02),.058,.093,'brass',7)
    e.pin('positive_tip',(x-.138,y,1.073),.065,.029,'cream',4)
    e.part(e.k.washer('negative',(x+.101,y,1.027),(0,0,1),.071,.099,.095,e.mat('steel'),seg=8),8)
    e.turn(set(e.k.col.objects)-before,(x,y,0),14)
    e.group(set(e.k.col.objects)-before,'Cell')
    before=set(e.k.col.objects)
    x,y=.352,-.688
    e.block('removable_pack',(x,y,.104),(.806,1.216,.208),'enamel_black',3,.048,True)
    e.block('top_label',(x,y-.027,.212),(.742,.935,.016),'rack_teal',9,.007)
    for i in range(3):
        e.block('gold_pad',(x+.049+i*.103,y+.528,.209),(.071,.121,.013),'wire_gold',10)
    e.block('latch_slot',(x,y-.607,.09),(.268,.016,.042),'steel_dark',6)
    e.turn(set(e.k.col.objects)-before,(x,y,0),-19)
    e.group(set(e.k.col.objects)-before,'Pack')
    return e.finish('Mains backup pack with UK socket, snap-terminal cell and teal removable battery')


def build_chips():
    e = Electrical('chips', 0, 73)
    # Show both faces. The front package rests on the back one.
    e.block('substrate',(.353,.388,.056),(1.17,1.17,.071),'tin_teal',1,.034,True)
    for i in range(16):
        for j in range(16):
            if 5 <= i <= 10 and 5 <= j <= 10:
                continue
            x,y=.353+(i-7.5)*.068,.388+(j-7.5)*.068
            if globals().get('RB_CARGO'):
                # A single face per contact keeps a whole truckload affordable.
                mesh=bpy.data.meshes.new('Pad')
                mesh.from_pydata([(x+a*.025,y+b*.025,.1035) for a,b in
                                  [(-1,-1),(1,-1),(1,1),(-1,1)]],[],[(0,1,2,3)])
                e.part(e.k.obj('contact',mesh,e.mat('brass')),2)
            else:
                e.block('contact',(x,y,.097),(.05,.05,.013),'brass',2)
    for x,y in [(.261,.491),(.261,.343),(.417,.412)]:
        e.block('capacitor',(x,y,.113),(.091,.052,.049),'wire_gold',3)
    e.turn(list(e.k.col.objects),(.353,.388,0),-14)
    e.group(e.k.col.objects,'Pins')
    before=set(e.k.col.objects)
    x,y=-.337,-.43
    e.block('carrier',(x,y,.141),(1.33,1.33,.074),'tin_teal',1,.033,True)
    e.block('seal',(x,y,.185),(1.205,1.205,.05),'enamel_black',4,.023)
    e.block('heat_spreader',(x,y,.258),(1.157,1.157,.142),'steel',5,.069,True)
    e.pin('index',(x-.566,y-.566,.182),.043,.013,'brass',2,n=3)
    e.turn(set(e.k.col.objects)-before,(x,y,0),-18)
    e.group(set(e.k.col.objects)-before,'Cap')
    return e.finish('Two processors, one showing its metal cap and the other its gold contact grid')


def build_computers():
    e = Electrical('computers', 0, 27)
    e.block('base',(-.286,.04,.047),(.828,.52,.094),'steel_dark',1,.039,True)
    e.block('stand',(-.286,.108,.401),(.228,.141,.685),'alloy_dark',2,.027)
    screen_start=set(e.k.col.objects)
    e.block('monitor',(-.286,0,.872),(1.691,.157,1.052),'steel_dark',1,.056,True)
    e.block('bezel',(-.286,-.077,.872),(1.651,.064,1.001),'enamel_black',2,.026)
    e.block('screen',(-.286,-.112,.872),(1.552,.014,.925),'tin_teal',3)
    # Mesh lettering follows the face of the display, including in cargo exports.
    font=bpy.data.curves.new('Rebirth','FONT')
    font.body='Rebirth'
    font.align_x='CENTER'
    font.align_y='CENTER'
    font.offset=.014
    font.resolution_u=4
    font.extrude=.005
    text=bpy.data.objects.new('wordmark',font)
    e.k.col.objects.link(text)
    bpy.context.view_layer.update()
    mesh=bpy.data.meshes.new_from_object(text.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(text,do_unlink=True)
    mesh.transform(Matrix.Translation((-.286,-.127,.872)) @ Matrix.Rotation(math.pi/2,4,'X')
                   @ Matrix.Diagonal((.435,.539,1,1)))
    e.part(e.k.obj('lettering',mesh,e.mat('cream')),3)
    for ob in set(e.k.col.objects)-screen_start:
        ob.data.transform(Matrix.Translation((0,0,.335)))
    if globals().get('RB_CARGO'):
        # Rotated loads expose the monitor mount and its rear cooling slots.
        e.block('rear_housing',(-.286,.12,1.132),(1.04,.116,.625),'alloy_dark',4,.042)
        e.block('hinge',(-.286,.186,.9),(.313,.119,.324),'pan_steel',5,.023)
        for i in range(11):
            e.block('vent',(-.286+(i-5)*.074,.183,1.326),(.037,.018,.12),'enamel_black',2)
        e.block('rating_plate',(.034,.182,1.031),(.237,.015,.108),'steel',6)
    e.group(e.k.col.objects,'Screen')
    before=set(e.k.col.objects)
    x,y=.853,.085
    e.block('tower',(x,y,.53),(.384,.782,1.06),'alloy_dark',4,.038,True)
    e.block('face',(x,y-.401,.53),(.362,.044,1.022),'steel_dark',5,.02)
    e.pin('switch',(x,y-.428,.891),.063,.017,'steel',6,'Y')
    e.pin('power',(x,y-.44,.891),.043,.011,'enamel_black',2,'Y')
    e.block('indicator',(x,y-.451,.911),(.017,.011,.044),'cream',6)
    for z in (.728,.621):
        e.block('usb',(x,y-.426,z),(.137,.014,.061),'steel',6)
        e.block('usb_inner',(x,y-.435,z),(.114,.012,.042),'enamel_black',2)
    for i in range(4):
        e.block('intake',(x,y-.427,.164+i*.048),(.25,.016,.021),'enamel_black',2)
    if globals().get('RB_CARGO'):
        e.pin('fan',(x,y+.395,.823),.133,.016,'enamel_black',2,'Y')
        for i in range(-2,3):
            e.block('grille',(x,y+.411,.823+.048*i),(.254,.018,.016),'steel_dark',5)
        e.block('ports',(x,y+.398,.479),(.248,.021,.252),'steel',6)
        for i in range(3):
            e.block('port',(x,y+.414,.414+i*.065),(.163,.019,.034),'enamel_black',2)
    e.turn(set(e.k.col.objects)-before,(x,y,0),-17)
    e.group(set(e.k.col.objects)-before,'Tower')
    before=set(e.k.col.objects)
    e.block('keyboard',(-.286,-1.304,.042),(1.453,.532,.084),'steel_dark',5,.038,True)
    for row in range(4):
        for col in range(12):
            if not row and col in range(4,9):
                continue
            space=not row and col==3
            e.block('key',(-.286+(col-5.5)*.114+(.285 if space else 0),-1.481+row*.118,.098),
                    (.665 if space else .093,.096,.039),'alloy_dark',5,.009)
    e.group(set(e.k.col.objects)-before,'Keyboard')
    before=set(e.k.col.objects)
    e.block('mouse',(.763,-1.271,.088),(.308,.49,.173),'steel_dark',5,.082,True)
    e.block('wheel',(.763,-1.192,.178),(.037,.116,.036),'enamel_black',2,.015)
    e.group(set(e.k.col.objects)-before,'Mouse')
    return e.finish('Rebirth desktop with tower, keyboard and mouse')


def rb_electrical_fins(e, x, y, z, r, length, count, tone, label):
    for i in range(count):
        fin=e.block('fin',(x,y,z+r),(.062,length,.126),tone,label,.013)
        centre=Vector((x,y,z))
        fin.data.transform(Matrix.Translation(centre) @ Matrix.Rotation(math.tau*i/count,4,'Y')
                           @ Matrix.Translation(-centre))


def build_motor():
    # Face the drive shaft right, away from the compressor's intake.
    e = Electrical('motor', -38, 24)
    e.part(e.k.cyl('stator',0,0,.747,.56,1.228,e.mat('can_green'),axis='Y'),1,True)
    rb_electrical_fins(e,0,0,.747,.587,1.175,16,'enamel_forest',2)
    for name,y,r,d,tone,label in [
        ('rear_flange',.687,.668,.285,'alloy_core',3),('end_cap',.837,.587,.044,'enamel_grey',4),
        ('front_plate',-.637,.604,.134,'enamel_forest',2),('bearing_plate',-.719,.535,.076,'alloy_core',3),
        ('outer_race',-.768,.349,.052,'alloy_dark',4),('bearing',-.819,.22,.085,'steel',3),
        ('recess',-.86,.152,.025,'enamel_black',5),('shaft',-1.077,.113,.456,'steel',3)]:
        e.pin(name,(0,y,.747),r,d,tone,label,'Y',32)
    if globals().get('RB_CARGO'):
        # A closed bearing cap with four hex bolts. Keep the original rear
        # extent so the complete motor still occupies the same deck space.
        e.pin('bearing_cap',(0,.874,.747),.327,.046,'alloy_core',3,'Y',32)
        e.pin('plug',(0,.91,.747),.151,.035,'enamel_grey',4,'Y',24)
        for i in range(4):
            a=math.pi/4+i*math.pi/2
            e.pin('end_bolt',(.458*math.cos(a),.877,.747+.458*math.sin(a)),.06,.045,'steel_dark',4,'Y',6)
    e.block('key',(0,-1.083,.858),(.063,.308,.028),'steel_dark',4,.009)
    e.block('junction',(0,.062,1.437),(.507,.602,.298),'enamel_forest',2,.043,True)
    e.block('cover',(0,.062,1.574),(.543,.632,.094),'enamel_grey',3,.034)
    for side in (-1,1):
        for y in (-.377,.376):
            e.block('bracket',(side*.336,y,.204),(.182,.22,.352),'can_green',1,.028)
            e.block('foot',(side*.466,y,.06),(.486,.259,.12),'enamel_forest',2,.026,True)
            e.pin('bolt_hole',(side*.595,y,.121),.059,.008,'enamel_black',5)
    return e.finish('Deep green finned induction motor with steel-grey end plates, steel drive shaft, terminal box and four feet')


def build_lighting():
    e = Electrical('lighting', 0, 19)
    # A ribbed floodlight in a pivoting U-shaped yoke.
    x,y,z=.233,.147,1.037
    e.part(e.k.cyl('lamp_body',x,y,z,.555,.99,e.mat('tin_teal'),axis='Y'),1,True)
    rb_electrical_fins(e,x,y+.041,z,.562,.89,16,'rack_teal',2)
    for name,dy,r,d,tone,label in [
        ('back',.495,.53,.073,'steel_dark',3),('rim',-.459,.619,.156,'steel',4),
        ('seal',-.539,.565,.022,'enamel_black',5),('reflector',-.557,.523,.024,'brass',6),
        ('cone',-.575,.39,.019,'enamel_gold',7),('diffuser',-.59,.272,.022,'cream',8)]:
        e.pin(name,(x,y+dy,z),r,d,tone,label,'Y',40)
    e.block('diode',(x,y-.613,z),(.289,.046,.289),'enamel_gold',7,.022)
    e.block('emitter',(x,y-.641,z),(.223,.031,.223),'cream',8,.014)
    for side in (-1,1):
        e.block('arm',(x+side*.676,y,.594),(.116,.228,1.16),'rack_teal',2,.045,True)
        e.pin('boss',(x+side*.657,y,z),.141,.208,'steel_dark',3,'X')
        e.pin('pivot',(x+side*.773,y,z),.086,.081,'steel',4,'X',8)
    e.block('base',(x,y,.064),(1.464,.251,.128),'rack_teal',2,.053,True)
    e.pin('mount',(x,y,.131),.068,.009,'enamel_black',5)
    e.turn(list(e.k.col.objects),(x,y,0),-31)
    e.group(e.k.col.objects,'Lamp')
    before=set(e.k.col.objects)
    # The bulb and indicator pair sit clear of the mounting bracket.
    x,y=-.787,-.711
    e.pin('contact',(x,y,.036),.066,.072,'steel_dark',3)
    for i in range(4):
        e.pin('thread',(x,y,.078+i*.043),.096 if i%2 else .109,.045,'steel',4)
    e.part(e.k.cone('neck',x,y,.339,.091,.195,.255,e.mat('plastic_ivory')),8)
    e.part(e.k.sphere('bulb',x,y,.584,.243,e.mat('plastic_ivory')),8,True)
    e.group(set(e.k.col.objects)-before,'Bulb')
    before=set(e.k.col.objects)
    for x,tone,label in [(-.41,'cap_red',9),(-.233,'enamel_green',10)]:
        y=-.914
        for dx in (-.031,.031):
            e.pin('lead',(x+dx,y,.061),.012,.122,'steel',4)
        e.pin('lip',(x,y,.131),.078,.028,tone,label)
        e.pin('led',(x,y,.177),.067,.095,tone,label)
        e.part(e.k.sphere('lens',x,y,.219,.067,e.mat(tone)),label)
    e.group(set(e.k.col.objects)-before,'Indicators')
    return e.finish('Floodlight on a tilting bracket with screw bulb and two coloured indicator LEDs')
