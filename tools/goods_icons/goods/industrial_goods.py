"""Industrial goods. Render the same solids for the HUD and for loose game models."""
from math import cos, sin, pi, tau
from mathutils import Matrix, Vector


def _cell_outline(cx, cz, radius, limit, sides):
    """Intersect a flat-top hexagon with the round boundary inside the rim."""
    polygon = [Vector((cx+radius*cos(j*pi/3),cz+radius*sin(j*pi/3))) for j in range(6)]
    if (cx*cx+cz*cz)**.5 + radius < limit:
        return polygon
    for j in range(sides):
        normal = Vector((cos(tau*j/sides),sin(tau*j/sides)))
        clipped = []
        for i,b in enumerate(polygon):
            a = polygon[i-1]
            da,db = a.dot(normal)-limit,b.dot(normal)-limit
            if (da<0) != (db<0):
                clipped.append(a.lerp(b,da/(da-db)))
            if db<0:
                clipped.append(b)
        polygon = clipped
    return polygon


def build_ceramics():
    """Extruded honeycomb with cropped perimeter cells and a rolled ivory rim."""
    e = MarketGoods('ceramics', 28, 38)
    supply_paint(e,'porcelain','526a7b','eddbbc','fff4d6')
    supply_paint(e,'web','b89971','f6ddb1','fff1c8')
    supply_paint(e,'lip','ceb794','fff3d1','fff9db')
    supply_paint(e,'mouth','233340','485563','887e67')
    supply_paint(e,'recess','182333','293947','515953')
    supply_paint(e,'deep','101c28','132434','182a37')
    supply_paint(e,'reflection','fffbee')
    # The slight crown catches a line of light all the way around the polished edge.
    body = e.part(pw_lathe_z(e.k,'honeycomb',[(0,-.635),(.907,-.635),(.938,-.648),
                  (.965,-.647),(.988,-.632),(1,-.601),(1,.599),(.986,.627),(.955,.641),
                  (0,.641)],e.mat('porcelain'),(0,0),48 if e.small else 128),1,True)
    body.data.transform(Matrix.Rotation(-pi/2,4,'X'))
    # Use a single Boolean tool. The stepped rings split the interior into
    # a short bright entrance, a shaded recess and a dark open passage.
    bm = bmesh.new()
    # Real-time lighting needs fewer depth bands than the printed icon.
    depths = ([(-.72,1.04),(-.565,1),(-.473,.985),(.72,.985)] if e.small else
              [(-.72,1.042),(-.636,1.042),(-.612,1),(-.56,.993),(-.473,.985),(.72,.985)])
    for col in range(-3,4):
        for row in range(-3,4):
            outline = _cell_outline(.306*col,.353*(row+.5*col),.177,.902,48 if e.small else 96)
            if len(outline)<3:
                continue
            centre = sum(outline,Vector((0,0)))/len(outline)
            rings = []
            for y,scale in depths:
                rings.append([bm.verts.new((p.x,y,p.y)) for p in
                              (centre.lerp(q,scale) for q in outline)])
            bm.faces.new(rings[0])
            bm.faces.new(rings[-1][::-1])
            for a,b in zip(rings,rings[1:]):
                for i in range(len(a)):
                    bm.faces.new((a[i-1],b[i-1],b[i],a[i]))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    mesh = bpy.data.meshes.new('cell cutters')
    bm.to_mesh(mesh)
    bm.free()
    mesh.transform(Matrix.Rotation(-.296,4,'Y'))
    tool = e.k.obj('passages',mesh)
    mod = body.modifiers.new('Open channels','BOOLEAN')
    mod.object, mod.operation, mod.solver = tool, 'DIFFERENCE', 'EXACT'
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool,do_unlink=True)
    body.data.materials.clear()
    for name in ('porcelain','web','lip','mouth','recess','deep'):
        body.data.materials.append(e.mat(name))
    for f in body.data.polygons:
        c = f.center
        radial = c.x*c.x+c.z*c.z
        f.use_smooth = False
        if abs(f.normal.y)>.9999:
            f.material_index=1
        elif radial>.915**2:
            f.use_smooth=True
            f.material_index=2 if c.y<-.608 else 0
        else:
            f.material_index=3 if c.y<-.56 else 4 if c.y<-.473 else 5
    if not e.small:
        e.loft('glaze highlight', [[(r*sin(a),y,r*cos(a)) for r,a in
               ((.994,.16-w),(1.012,.16-w),(1.012,.16+w),(.994,.16+w))]
               for y,w in [(-.554,.001),(-.368,.036),(.256,.096),(.38,.088),(.418,.05),(.431,.005)]],
               'reflection',1)
    info=e.done('Porcelain honeycomb with a rounded rim and recessed through-channels')
    info['revision']='ceramics_v4'
    info['stipple'].update(strength=.21,spacing_fraction=.009,dot_radius_fraction=.0017,dark_below=8)
    return info


def build_welding_equipment():
    e = MarketGoods('welding_equipment', 5)
    supply_paint(e,'brass','8a4114','eda72c','ffdd85')
    supply_paint(e,'copper tip','803116','da6429','ffbc84')
    supply_paint(e,'rubber','152232','36404b','505560')
    supply_paint(e,'red valve','ec2625')
    supply_paint(e,'blue valve','127bd1')
    supply_paint(e,'jet','0061fa')
    supply_paint(e,'cone','03ceff')
    supply_paint(e,'core','faffff')
    # Local Z runs from the hose fittings through the grip into the paired tubes.
    for side in (-1,1):
        x = side*.066
        e.spin((x,0), [(0,0),(.028,0),(.038,.053),(.03,.056),(.04,.108),(.04,.226),(0,.226)],'brass',1)
        e.pin('union',(x,0,.143),.058,.074,'brass',1,n=6)
    e.spin((0,0),[(0,.19),(.143,.19),(.153,.235),(.151,.57),(.132,.71),(.164,.824),
                  (.163,.862),(0,.862)],'scarlet',2)
    e.oval((.052,-.044,.516),(.11,.137,.257),'rubber',3)
    for j in range(5):
        e.oval((.071,-.047,.36+.077*j),(.094,.133,.043),'char',3)
    e.pin('guard',(0,0,.865),.161,.036,'char',3,n=36)
    e.spin((0,0),[(0,.88),(.135,.88),(.09,.991),(.07,1.039),(0,1.039)],'brass',4)
    for s in (-1,1):
        base = Vector((0,0,.944))
        d = Vector((s*.75,-.53,.44)).normalized()
        e.rod(base,base+d*.21,.049,'brass',4)
        e.rod(base+d*.165,base+d*.242,.11,'brass',5)
        if not e.small:
            for j in range(16):
                v = d.to_track_quat('Z','Y') @ Vector((.106*cos(j*pi/8),.106*sin(j*pi/8),0))
                e.rod(base+d*.167+v,base+d*.24+v,.009,'amber',5,8)
        e.rod(base+d*.241,base+d*.25,.084,'red valve' if s<0 else 'blue valve',5)
        x = s*.037
        e.pipe('feed',[(x,0,1.01),(x,0,1.52),(x+.01,0,1.574),(x+.042,0,1.623),(x+.079,0,1.651)],.032,'brass',6)
    e.pin('sleeve',(0,0,1.268),.079,.065,'brass',4,n=20)
    hub = Vector((.075,0,1.65))
    axis = Vector((.638,0,.77))
    e.rod(hub-axis*.04,hub+axis*.057,.079,'copper tip',7,6)
    nozzle = e.spin((0,0),[(0,0),(.078,0),(.077,.038),(.044,.182),(0,.182)],'copper tip',7)
    nozzle.data.transform(Matrix.Translation(hub+axis*.044) @ axis.to_track_quat('Z','Y').to_matrix().to_4x4())
    if not e.small:
        for j,(size,r,tone) in enumerate([(.585,.081,'jet'),(.471,.061,'cone'),(.31,.039,'core')]):
            cone = e.spin((0,0),[(0,0),(r*.52,0),(r*.89,size*.16),(r,size*.31),(r*.78,size*.54),(0,size)],tone,8)
            cone.data.transform(Matrix.Translation(hub+axis*.22+Vector((0,-.033*j,0))) @ axis.to_track_quat('Z','Y').to_matrix().to_4x4())
    # Cold stored torches rest flat on the ground. Only the HUD shows the flame.
    e.layout(set(),(0,0,0),.524,'Y')
    if e.small:
        e.layout(set(),(0,0,0),-pi/2,'X')
    return e.done('Twin tube modern oxy-fuel torch with knurled valves and a blue-white jet',[1,2,3,4,5,6,7])


def build_integrated_electronics():
    e = MarketGoods('integrated_electronics', 76, -16)
    supply_paint(e,'mask','08302c','0e5946','127455')
    supply_paint(e,'trace','92501c','e99f19','ffca46')
    supply_paint(e,'package','0d1521','1b2330','242635')
    supply_paint(e,'solder','63584c','b5aa90','fce9c7')
    supply_paint(e,'socket','aa7646','ebc180','fff0c8')
    e.block('substrate',(0,0,.005),(2,2.09,.112),'mask',1,.046,True)
    for x in (-.894,.894):
        for y in (-.936,.936):
            e.pin('via',(x,y,.064),.077,.01,'trace',1,n=24)
            e.pin('bore',(x,y,.071),.043,.009,'char',1,n=20)
    # Clipped corner, moulded package and gull-wing leads on all four edges.
    e.loft('processor', [[(x*r,y*r+.064,z) for x,y in
                        ((-1,-1),(1,-1),(1,1),(-.82,1),(-1,.82))]
                        for r,z in ((.412,.086),(.431,.139),(.395,.236))],'package',2)
    e.pipe('key',[(-.39,-.32,.238),(-.39,.38,.238),(-.32,.454,.238),(.39,.454,.238)],.009,'solder',2)
    def xy(side,x,y,z):
        a = side*pi/2
        return (x*cos(a)-y*sin(a),.064+x*sin(a)+y*cos(a),z)
    for side in range(4):
        for j in range(8):
            x = (j-3.5)*.09
            e.loft('lead',[[xy(side,x+dx,y,z+dz) for dx,dz in
                          ((-.023,0),(.023,0),(.023,.025),(-.023,.025))]
                          for y,z in ((.422,.137),(.458,.137),(.495,.063),(.545,.063))],'solder',3)
        for j in range(3):
            x = (j-1)*.09
            u = x+.112 if side!=2 else x-.106
            y = .795+.052*j if side!=2 else .772
            bend = .622-.032*j if side!=2 else .556+.032*j
            e.pipe('trace',[xy(side,a,b,.065) for a,b in
                            [(x,.518),(x,bend),(u,bend+abs(u-x)),(u,y)]],.018,'trace',1)
            e.pin('pad',xy(side,u,y,.069),.035,.014,'trace',1)
    for x,y,r,h in ((.525,.745,.142,.298),(.778,.473,.123,.234),(-.783,-.392,.131,.276)):
        e.block('capacitor base',(x,y,.096),(r*2.19,r*2.19,.07),'char',4,.018)
        e.pin('capacitor',(x,y,.119+h/2),r,h,'solder',4,n=28)
        e.pin('cap lid',(x,y,.12+h),r*.86,.012,'ice',4,n=24)
        e.rod((x-r*.54,y-r*.54,.135+h),(x+r*.54,y+r*.54,.135+h),.012,'milkwhite',4)
    for x,y in ((-.56,.796),(-.818,.55),(-.785,-.69),(.745,-.453),(.775,-.222),(-.259,.861)):
        e.block('resistor',(x,y,.116),(.18,.094,.098),'package',5,.009)
        for s in (-1,1):
            e.block('contact',(x+.079*s,y,.116),(.043,.1,.103),'solder',5)
    e.block('header floor',(.066,-.841,.108),(1.203,.344,.091),'umber',6)
    for y in (-.695,-.99):
        e.block('connector wall',(.066,y,.184),(1.23,.062,.239),'socket',6,.011)
    for x in (-.525,.657):
        e.block('end key',(x,-.842,.173),(.064,.273,.215),'socket',6,.012)
    for i in range(11):
        e.block('pin',(-.414+.096*i,-.834,.20),(.032,.044,.174),'trace',6)
    return e.done('Populated controller board with keyed processor and 11-way socket',[1,2,3,4,5,6])


def build_paint():
    e = MarketGoods('paint', 27)
    supply_paint(e,'vermilion','871319','e12213','ff3720')
    supply_paint(e,'tin','243647','817d74','dac7a6')
    supply_paint(e,'varnish','86370d','e3871d','ffce69')
    supply_paint(e,'glint','fff4d5')
    e.pin('tin',(0,0,.583),1,1.16,'tin',1,n=32 if e.small else 96)
    e.pin('paper band',(0,0,.586),1.006,.564,'paper',1,n=32 if e.small else 96)
    for z in (.049,1.281):
        e.ring('rolled seam',(0,0,z),(0,0,1),.901,1.039,.075,'ice',2)
    e.ring('wall',(0,0,1.201),(0,0,1),.911,1,.162,'slate',1)
    for side in (-1,1):
        e.pin('lug',(side*1.013,0,.922),.122,.135,'tin',3,'X',24)
        e.pin('pivot',(side*1.085,0,.922),.065,.073,'ice',3,'X')
    e.pipe('bail',[(1.109*cos(a*pi/48),-1.11*sin(a*pi/48),.919-.607*sin(a*pi/48)) for a in range(49)],.034,'ice',3)
    if e.small:
        e.pin('sealed lid',(0,0,1.26),.918,.062,'vermilion',4,n=32)
        e.pin('swatch',(0,0,.586),1.012,.312,'vermilion',4,n=32)
        return e.done('Sealed colour-coded paint tin')
    e.pin('wet paint',(0,0,1.131),.932,.139,'vermilion',4,n=96)
    # Spill over the rolled rim with a scalloped lip and three unequal drops.
    for a,low,r in [(-.513,.658,.059),(-.193,.521,.085),(-.034,1.032,.058),(.19,.746,.065)]:
        x,y = sin(a),-cos(a)
        e.pipe('drip',[(x*d,y*d,z) for d,z in [( .846,1.167),(.927,1.272),(.986,1.291),
               (1.028,1.246),(1.026,1.13),(1.019,low)]],r,'vermilion',4)
        e.oval((x*1.006,y*1.006,1.231),(r*1.55,r, .142),'vermilion',4)
        e.oval((x*1.018,y*1.018,low),(r*1.13,r*1.13,r*1.4),'vermilion',4)
        e.oval((x*1.018-r*.32,y*1.018-r,low+.055),(.013,.013,.057),'glint',4)
    e.pipe('overrun',[(.989*sin(i*.022),-.989*cos(i*.022),1.284) for i in range(-32,17)],.075,'vermilion',4)
    for r,offset in [(.73,2.66),(.52,3.1)]:
        e.pipe('glint',[(r*cos(offset+i*.068),r*sin(offset+i*.068),1.201) for i in range(18)],.013,'glint',4)
    e.pipe('lip glint',[(1.014*sin(i*.022),-1.014*cos(i*.022),1.356) for i in range(-24,-4)],.012,'glint',4)
    before = set(e.k.col.objects)
    e.block('bristles',(0,0,.178),(.667,.169,.39),'husk',5,.026)
    for j in range(17):
        x = (j-8)*.038
        h = .216+.022*cos(7*j)
        e.block('wet ends',(x,-.013,h/2),(.041,.176,h),'vermilion',4)
        e.rod((x,-.092,h),(x+.016,-.089,.356),.006,'amber',5)
    e.block('ferrule',(0,0,.448),(.697,.205,.234),'tin',6,.02)
    for z in (.351,.526):
        e.block('fold',(0,0,z),(.706,.216,.029),'ice',6,.009)
    for x in (-.228,.228):
        e.pin('rivet',(x,-.115,.444),.032,.025,'ice',6,'Y')
    e.soft_loft('beech handle', [[(w*cos(a*pi/12),.092*sin(a*pi/12),z) for a in range(24)]
                for w,z in ((.337,.507),(.337,.587),(.28,.64),(.143,.689),(.136,.815),
                            (.211,1.052),(.165,1.185),(.092,1.24),(.011,1.252))],'varnish',7)
    e.pin('eyelet',(0,0,1.084),.054,.19,'umber',7,'Y',32)
    e.pin('hole',(0,0,1.084),.039,.197,'char',7,'Y',32)
    e.layout(before,(.043,.032,1.135),.83,'Y')
    return e.done('Vermilion paint with wet brush and wire bail',[1,2,3,4,5,6,7])
