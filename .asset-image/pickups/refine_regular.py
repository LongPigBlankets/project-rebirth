"""Regular pickup second modelling pass. Called by build_pickup.py -- regular --mockup-pass."""
from math import sin, cos, pi, tau, exp, sqrt

def discard(*prefixes):
    for ob in list(coll.objects):
        if ob.name.startswith(prefixes):
            bpy.data.objects.remove(ob,do_unlink=True)

def surface(name, rows, material, smooth=False):
    n=len(rows[0])
    verts=[tuple(v) for row in rows for v in row]
    faces=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j)
           for i in range(len(rows)-1) for j in range(n-1)]
    ob=mesh(name,verts,faces,material)
    if smooth:
        for f in ob.data.polygons: f.use_smooth=True
    return ob

def nodes_for(m):
    return m.node_tree, m.node_tree.nodes.get('Principled BSDF')

def connect(tree,v,node,slot):
    if isinstance(v,(float,int)):
        node.inputs[slot].default_value=v
    else:
        tree.links.new(v,node.inputs[slot])

def calc(tree,op,a,b):
    n=tree.nodes.new('ShaderNodeMath')
    n.operation=op
    connect(tree,a,n,0)
    connect(tree,b,n,1)
    return n.outputs[0]

def pigment(tree,fac,stops):
    ramp=tree.nodes.new('ShaderNodeValToRGB')
    rr=ramp.color_ramp
    rr.elements.remove(rr.elements[1])
    for i,(pos,c) in enumerate(stops):
        el=rr.elements.new(pos) if i else rr.elements[0]
        el.position=pos
        el.color=(*c,1)
    tree.links.new(fac,ramp.inputs[0])
    return ramp.outputs[0]

def weather_noise(tree,scale,detail=4,stretch=None):
    coord=tree.nodes.new('ShaderNodeTexCoord')
    coord.object=root
    source=coord.outputs['Object']
    if stretch:
        vec=tree.nodes.new('ShaderNodeVectorMath')
        vec.operation='MULTIPLY'
        tree.links.new(source,vec.inputs[0]); vec.inputs[1].default_value=stretch
        source=vec.outputs[0]
    n=tree.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value=scale
    n.inputs['Detail'].default_value=detail
    tree.links.new(source,n.inputs[0])
    return n.outputs['Fac']

def mix_color(tree,fac,a,b):
    n=tree.nodes.new('ShaderNodeMixRGB')
    connect(tree,fac,n,0)
    for i,x in [(1,a),(2,b)]:
        if isinstance(x,tuple): n.inputs[i].default_value=(*x,1)
        else: tree.links.new(x,n.inputs[i])
    return n.outputs[0]

# Worn slate-blue enamel. A mesh attribute locates wear on hems, arch lips,
# panel shoulders and load-bearing bed edges. Noise breaks up those edges.
tree,bs=nodes_for(paint)
slow=weather_noise(tree,2.7,5)
grit=weather_noise(tree,83,3)
scratches=weather_noise(tree,17,3,(2.8,.21,5.1))
tone=pigment(tree,slow,[(.22,(.058,.072,.100)),(.53,(.106,.133,.178)),(.82,(.153,.173,.204))])
stroke=pigment(tree,scratches,[(.49,(0,0,0)),(.63,(.055,.055,.055)),(.72,(.38,.38,.38))])
tone=mix_color(tree,stroke,tone,(.32,.29,.255))
attr=tree.nodes.new('ShaderNodeAttribute')
attr.attribute_name='Enamel wear'
amount=calc(tree,'ADD',attr.outputs['Fac'],calc(tree,'MULTIPLY',grit,.98))
flake=pigment(tree,amount,[(.68,(0,0,0)),(.87,(0,0,0)),(.96,(.84,.84,.84)),(1,(1,1,1))])
patina=pigment(tree,weather_noise(tree,34,4),[(.18,(.037,.023,.018)),(.39,(.116,.071,.046)),(.53,(.245,.139,.066)),(.62,(.29,.241,.184)),(.75,(.30,.31,.30))])
tree.links.new(mix_color(tree,flake,tone,patina),bs.inputs['Base Color'])
tree.links.new(calc(tree,'ADD',.34,calc(tree,'MULTIPLY',slow,.49)),bs.inputs['Roughness'])
bs.inputs['Metallic'].default_value=.36

def edge_attr(obj,values):
    attr=obj.data.attributes.new('Enamel wear','FLOAT','POINT')
    attr.data.foreach_set('value',values)

bedmetal=mat('Rubbed zinc and dark grooves',(.24,.239,.22),.70,.62,
    [(.22,(.103,.101,.096)),(.47,(.19,.184,.17)),(.66,(.29,.287,.263)),(.82,(.39,.37,.32))],19,.35)
rimsteel=mat('Warm stamped wheel steel',(.235,.216,.183),.66,.52,
    [(.12,(.07,.056,.044)),(.38,(.19,.174,.145)),(.54,(.24,.223,.190)),(.8,(.28,.26,.23))],52,.17)
bumpsteel=mat('Aged bumper chrome',(.31,.29,.266),.70,.45,
    [(.19,(.085,.06,.043)),(.37,(.237,.211,.182)),(.55,(.34,.32,.29)),(.76,(.41,.398,.369))],34,.17)
primer=mat('Buff primer on fuel repair',(.40,.331,.226),.25,.65,
    [(.17,(.18,.126,.077)),(.40,(.35,.273,.185)),(.79,(.47,.403,.30))],21,.36)
tyre=mat('Road tyre with grey road dust',(.032,.03,.026),.01,.84,
    [(.19,(.016,.015,.014)),(.60,(.034,.033,.030)),(.85,(.067,.059,.046))],21,.39)
sole=mat('Worn tread rubber',(.043,.041,.036),.01,.86,grain=.32)
gasket=mat('Weathered window rubber',(.018,.019,.021),.025,.68)
lensmat=mat('Clear patterned headlamp glass',(.72,.73,.68),0,.146)
nodes_for(lensmat)[1].inputs['Transmission Weight'].default_value=.92
reflector=mat('Aluminised lamp reflector',(.69,.68,.62),.91,.17)
# Closer, higher crown on the fenders, squared arch flanks and two stamped body folds.
discard('Pressed bedside','Cab or wing pressed skin','Rolled wheel opening','Local sill chip',
        'Inner arch liner','Inboard splash shield','Door shut line','Sculpted bonnet','Bonnet edge seam')
R=.416 if proportion_pass else .401
def arch(y,axle):
    u=abs(y-axle)/.474
    return max(.488,.44+.43*(max(0,1-u**2.72)**(1/2.72))) if u<1 else .488

def width_at(y):
    return width-.060*max(0,1-(y-nose)/.19)**2-.038*max(0,1-(tail-y)/.14)**2
def side_profile(y,low,interior=False):
    w=width_at(y)
    # The middle crease rises through the presswork below the handle.
    top=belt+.017+.020*max(0,min(1,(y-nose)/1.04))
    ridges=[(.488,-.081),(.524,-.058),(.59,-.031),(.738,-.012),
            (.772,-.002),(.788,.006),(.805,.006),(.818,.001),(.951,.006),
            (.991,.010),(1.006,.014),(1.021,.010),(1.043,.002),(top-.049,-.007),(top-.023,-.021),(top,-.054)]
    def interp(z):
        for (za,wa),(zb,wb) in zip(ridges,ridges[1:]):
            if z<=zb:
                return wa+(wb-wa)*max(0,min(1,(z-za)/(zb-za)))
        return ridges[-1][1]
    # Keeping all rows at a stable vertex count makes the long highlights continuous.
    return [(w+interp(max(z,low+.00008*i)),max(z,low+.00008*i)) for i,(z,_) in enumerate(ridges)]
for sy in (-1,1):
    for start,end,ax in [(nose,firewall-.006,front_axle),(firewall+.005,cabend,None),(cabend+.028,tail,rear_axle)]:
        ys=[start+(end-start)*j/64 for j in range(65)]
        if ax is not None:
            ys.extend(ax+.474*cos(j*pi/54) for j in range(55) if start<ax+.474*cos(j*pi/54)<end)
        ys=sorted(set(ys))
        rows=[]; values=[]
        for y in ys:
            low=arch(y,ax) if ax is not None else .488
            outer=side_profile(y,low)
            row=[(sy*x,y,z) for x,z in outer]+[(sy*(outer[-1][0]-.043),y,outer[-1][1]-.009),(sy*(outer[0][0]-.037),y,low)]
            rows.append(row)
            values.extend([max(.55*exp(-max(0,z-low)/.031),.12 if i in (6,9,10) else 0) for i,(x,z) in enumerate(outer)]+[.33,.48])
        ob=loft('Swaged door skin' if ax is None else 'Pressed quarter with rolled arch',rows,paint,.002)
        edge_attr(ob,values)
        if ax is not None:
            lip=[]; lining=[]
            for j in range(65):
                y=ax-.474*cos(j*pi/64); z=arch(y,ax)
                x=side_profile(y,z)[0][0]
                lip.append([(sy*(x+dx),y,z+dz) for dx,dz in [(-.024,-.008),(.001,0),(.007,.010),(.007,.021),(.003,.030)]])
                lining.append([(sy*(x-.014),y,z-.009),(sy*(width-.34),y,z-.009)])
            ob=surface('Rolled fender hem',lip,paint,True)
            edge_attr(ob,[v for row in lip for v in (.72,.56,.34,.13,.04)])
            surface('Wheelhouse return',lining,black,True)
            pts=[tuple(p[-1]) for p in lining]
            slab('Inboard wheelhouse',pts,(-sy*.012,0,0),black,.001)
    # Door shut line follows the pressed side, with softer lower corners.
    def side_x(z):
        section=side_profile(0,.488)
        for (xa,za),(xb,zb) in zip(section,section[1:]):
            if z<=zb: return xa+(xb-xa)*(z-za)/(zb-za)
        return section[-1][0]
    ys_z=[(firewall+.012,1.162),(firewall+.010,.99),(firewall+.019,.77),(firewall+.046,.57),(firewall+.072,.523),
          (firewall+.107,.515),(cabend-.111,.515),(cabend-.070,.536),(cabend-.049,.59),(cabend-.047,.785),(cabend-.050,.99),(cabend-.065,1.17)]
    line('Flush door perimeter',[(sy*(side_x(z)+.002),y,z) for y,z in ys_z],.0035,gasket)
# Rounded drawn bonnet, rolled front lip and two subtle longitudinal stampings.
rows=[]; weights=[]
for i in range(37):
    t=i/36
    y=nose-.023+(firewall-nose-.004)*t
    w=width_at(y)-.055
    xs=[-1,-.987,-.964,-.91,-.80,-.72,-.685,-.64,-.46,-.22,0,.22,.46,.64,.685,.72,.80,.91,.964,.987,1]
    row=[]
    for u in xs:
        z=1.187+.056*t+.019*(1-u*u)-.039*abs(u)**12-.054*exp(-t/.027)
        z+=.010*exp(-((abs(u)-.67)/.052)**2)
        row.append((w*u,y,z))
    rows.append(row+[(w,y,row[-1][2]-.018),(-w,y,row[0][2]-.018)])
    weights.extend([.30 if i<2 or i>35 or abs(u)>.983 else .025 for u in xs]+[.40,.40])
hood=loft('Crowned single-piece bonnet pressing',rows,paint,.005)
edge_attr(hood,weights)
for sy in (-1,1):
    line('Fine bonnet shut line',[(row[0 if sy<0 else 20][0],row[0][1],row[0 if sy<0 else 20][2]-.004) for row in rows],.0037,gasket)
# Zinc lining is corrugated as a pressed sheet, with rubbed tops and dirt between ribs.
discard('Load bed floor','Longitudinal press rib','Bedside inner stamp','Bed rail crown')
for sy in (-1,1):
    rows=[]
    for y in [bedstart+i*(tail-bedstart-.042)/180 for i in range(181)]:
        f=(1+cos((y-bedstart)*tau/.098))*.5
        x=width-.108-.023*f**4
        rows.append([(sy*(x+.013),y,.753),(sy*x,y,.797),(sy*x,y,1.136),(sy*(x+.010),y,1.163)])
    surface('Galvanised pressed inner bedside',rows,bedmetal,True)
    rows=[]
    for i in range(42):
        y=bedstart+(tail-.024-bedstart)*i/41; x=width_at(y)
        rows.append([(sy*(x-.114),y,1.164),(sy*(x-.114),y,1.181),(sy*(x-.102),y,1.195),(sy*(x-.048),y,1.195),(sy*(x-.034),y,1.183)])
    ob=surface('Bed rail folded top edge',rows,paint,True)
    edge_attr(ob,[v for row in rows for v in (.51,.64,.73,.57,.31)])
rows=[]
for i in range(191):
    x=(2*i/190-1)*(width-.103)
    f=(1+cos(x*tau/.105))*.5
    z=.747+.019*f**3
    rows.append([(x,bedstart,z),(x,tail-.057,z)])
surface('Pressed bed floor with load runners',rows,bedmetal,True)
for y in [bedstart+.045,tail-.087]:
    rows=[]
    for i in range(161):
        x=(2*i/160-1)*(width-.103)
        dy=.019*((1+cos(x*tau/.097))*.5)**3
        sign=1 if y<1 else -1
        rows.append([(x,y+sign*dy,.76),(x,y+sign*dy,1.157),(x,y,1.166)])
    surface('Pressed zinc end lining',rows,bedmetal,True)
for ob in coll.objects:
    if ob.name.startswith('Inner wheelhouse'): ob.data.materials[0]=bedmetal
if proportion_pass:
    # Press the wheel tubs into the deck. A flat sheet beneath a separate
    # cosmetic tub is visible across the rear tyre from the side elevation.
    discard('Pressed bed floor with load runners','Inner wheelhouse','Galvanised pressed inner bedside')
    def tub_height(x,y):
        shoulder=max(0,min(1,(abs(x)-.519)/.079))
        blend=shoulder*shoulder*(3-2*shoulder)
        cap=max(0,arch(y,rear_axle)+.031-.747)
        return blend*cap
    rows=[]
    for i in range(191):
        x=(2*i/190-1)*(width-.103)
        rib=.019*((1+cos(x*tau/.105))*.5)**3
        row=[]
        for j in range(85):
            y=bedstart+(tail-.057-bedstart)*j/84
            rise=tub_height(x,y)
            row.append((x,y,.747+rise+rib*max(0,1-rise/.05)))
        rows.append(row)
    surface('Pressed bed floor with load runners and integral tubs',rows,bedmetal,True)
    for sy in (-1,1):
        rows=[]
        for j in range(181):
            y=bedstart+j*(tail-bedstart-.042)/180
            f=(1+cos((y-bedstart)*tau/.098))*.5
            x=width-.108-.023*f**4
            foot=.747+tub_height(x,y)
            rows.append([(sy*(x+.013),y,foot),(sy*x,y,foot+.03),(sy*x,y,1.136),(sy*(x+.010),y,1.163)])
        surface('Wheel-clear pressed inner bedside',rows,bedmetal,True)
# Road tyres sit on pressed eight-hole wheels. The holes are in the steel dish itself.
for pivot in [ob for ob in coll.objects if ob.name.endswith('wheel pivot')]:
    for child in list(pivot.children):
        bpy.data.objects.remove(child,do_unlink=True)
    pivot.location.z=R
    if proportion_pass:
        pivot.scale.y=pivot.scale.z=R/.401
    sy=1 if pivot.location.x>0 else -1
    before=set(coll.objects)
    profile=[(-.105,.208),(-.125,.22),(-.137,.247),(-.143,.285),(-.143,.325),(-.132,.359),
             (-.119,.383),(-.10,.395),(-.072,.398),(.072,.398),(.10,.395),(.119,.383),
             (.132,.359),(.143,.325),(.143,.285),(.137,.247),(.125,.22),(.105,.208)]
    revolve_x('Rounded tyre carcass',0,0,0,profile,tyre,96)
    for rr,xx in [(.233,.136),(.246,.138),(.307,.144),(.345,.138)]:
        revolve_x('Mould seam on tyre sidewall',0,0,0,[(sy*(xx+d),rr+dr) for d,dr in [(0,-.0018),(.0013,0),(0,.0018),(-.0012,0)]],tyre,96)
    verts=[]; faces=[]
    for j in range(76):
        for channel,(mid,span,rr) in enumerate([(-.097,.037,.396),(-.044,.054,.399),(.019,.052,.4),(.085,.051,.397)]):
            phase=tau*(j+(channel%2)*.38)/76
            slope=(1 if mid>0 else -1)*.016
            idx=len(verts)
            for lift in (-.004,.002):
                for dx,ang in [(-span/2,-.030-slope),(span/2,-.027+slope),(span/2,.026+slope),(-span/2,.027-slope)]:
                    r=rr+lift-max(0,abs(mid+dx)-.08)*.27
                    verts.append((mid+dx,r*cos(phase+ang),r*sin(phase+ang)))
            faces.extend([tuple(idx+k for k in face) for face in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]])
    mesh('Four rows of broken road tread',verts,faces,sole,.0007)
    revolve_x('Turned rim with double rolled lip',0,0,0,[(sy*x,r) for x,r in [(-.098,.168),(-.096,.214),(.099,.217),(.14,.225),(.149,.223),(.152,.216),(.142,.210),(.132,.207),(.133,.195),(.124,.186),(.105,.165),(.081,.163),(.08,.078),(-.096,.077)]],rimsteel,80)
    # Each annular sector has a drawn oval ventilation hole and a recessed flange.
    # The outer boundary is a rounded polar sector, contiguous with its neighbours.
    vs=[]; fs=[]
    for j in range(8):
        a0=tau*j/8
        rings=[]
        for loop in ('boundary','lip','bore','inside'):
            ring=[]
            for k in range(40):
                a=k*tau/40
                if loop=='boundary':
                    factor=1/max(abs(cos(a)),abs(sin(a)))
                    r=.145+.043*cos(a)*factor
                    ang=a0+(pi/8)*sin(a)*factor
                    x=.102+.025*(r-.102)/.086
                else:
                    r=.148+(.027 if loop=='lip' else .0225)*cos(a)
                    ang=a0+(.155 if loop=='lip' else .133)*sin(a)
                    x={'lip':.117,'bore':.113,'inside':.103}[loop]
                ring.append((sy*x,r*cos(ang),r*sin(ang)))
            rings.append(ring)
        start=len(vs)
        vs.extend(v for ring in rings for v in ring)
        fs.extend((start+i*40+k,start+i*40+(k+1)%40,start+(i+1)*40+(k+1)%40,start+(i+1)*40+k) for i in range(3) for k in range(40))
    dish=mesh('Eight perforations in stamped wheel dish',vs,fs,rimsteel)
    for f in dish.data.polygons: f.use_smooth=True
    rod('Drum behind rim',(sy*.057,0,0),(sy*.066,0,0),.177,dark,48)
    revolve_x('Wheel centre pressing',0,0,0,[(sy*x,r) for x,r in [(.084,.105),(.103,.106),(.117,.093),(.119,.064),(.138,.053),(.14,.049),(.086,.036)]],rimsteel)
    rod('Grease cap',(sy*.118,0,0),(sy*.151,0,0),.053,bumpsteel,28,.006)
    for j in range(6):
        angle=tau*j/6
        yy=.077*cos(angle); zz=.077*sin(angle)
        rod('Wheel nut seat',(sy*.111,yy,zz),(sy*.124,yy,zz),.017,dark,20)
        rod('Exposed lug nut',(sy*.123,yy,zz),(sy*.145,yy,zz),.013,rimsteel,6)
    rod('Tyre valve',(sy*.128,.127,-.14),(sy*.153,.13,-.143),.006,black)
    for ob in set(coll.objects)-before: ob.parent=pivot

# Build the greenhouse as painted sheet surrounding rubber-seated glass.
# Rounded window corners and a slim quarter-light divider are visible in the reference.
discard('A pillar','Rear cab pillar','Roof drip rail','Laminated windshield','Side glazing',
        'Window run channel','Window belt moulding','Backlight','Cab extractor vent','Door mirror',
        'Mirror glass','Mirror bracket','Wiper crank','Wiper blade','Crowned roof skin')
rf=firewall+(.399 if proportion_pass else .441); rr=cabend-(.103 if proportion_pass else .172)
basew=width-.054; topw=width-.160
def bilinear(c,u,v):
    return Vector(c[0]).lerp(Vector(c[1]),u).lerp(Vector(c[3]).lerp(Vector(c[2]),u),v)
def rounded_rect(u0,v0,u1,v1,rx,ry):
    pts=[]
    for uc,vc,angle in [(u0+rx,v0+ry,pi),(u1-rx,v0+ry,1.5*pi),(u1-rx,v1-ry,0),(u0+rx,v1-ry,.5*pi)]:
        for k in range(7):
            a=angle+.5*pi*k/6
            pts.append((uc+rx*cos(a),vc+ry*sin(a)))
    return pts
def draw_frame(name,c,bounds,radii,offset):
    border=rounded_rect(0,0,1,1,.022,.036)
    opening=rounded_rect(*bounds,*radii)
    rows=[]
    for i in range(len(border)+1):
        idx=i%len(border)
        rows.append([bilinear(c,*border[idx]),bilinear(c,*opening[idx])])
    surface(name+' steel surround',rows,paint,True)
    rim=[bilinear(c,*uv) for uv in opening]
    line(name+' glazing rubber',rim,.013,gasket,True)
    slab(name+' safety glass',[p+Vector(offset) for p in rim],offset,glass,.0007)
    return rim
wind=[(-basew,firewall-.01,1.179),(basew,firewall-.01,1.179),(topw,rf,roof-.037),(-topw,rf,roof-.037)]
draw_frame('Windscreen',wind,(.018,.026,.982,.967),(.027,.053),(0,.0025,0))
back=[(basew,cabend-.025,1.17),(-basew,cabend-.025,1.17),(-topw,rr+.055,roof-.042),(topw,rr+.055,roof-.042)]
draw_frame('Rear window',back,(.125,.13,.875,.889),(.045,.065),(0,-.0025,0))
roofrows=[]
for i in range(23):
    t=i/22; y=rf-.029+(rr-rf+.109)*t
    w=topw+.019-.041*abs(2*t-1)**7
    crown=.024*(1-abs(2*t-1)**2.2)
    roofrows.append([(w*u,y,roof+z+crown) for u,z in [(-1,-.054),(-.997,-.026),(-.973,-.006),(-.932,.003),(-.76,.014),(-.44,.022),(0,.027),(.44,.022),(.76,.014),(.932,.003),(.973,-.006),(.997,-.026),(1,-.054),(0,-.045)]])
ob=loft('Rolled single-cab roof',roofrows,paint,.006)
edge_attr(ob,[.27 if i in (0,1,11,12) else .05 for row in roofrows for i in range(len(row))])
for sy in (-1,1):
    side=[(sy*basew,firewall-.01,1.176),(sy*basew,cabend-.025,1.176),
          (sy*topw,rr+.055,roof-.042),(sy*topw,rf,roof-.037)]
    draw_frame('Door window',side,(.063,.052,.827,.932),(.062,.093),(-sy*.003,0,0))
    points=[bilinear(side,u,v) for u,v in [(.291,.055),(.087,.796)]]
    line('Quarter-light division',points,.010,gasket)
    line('Cab drip channel',[bilinear(side,.015,.987),bilinear(side,.093,1),bilinear(side,.908,1),bilinear(side,.971,.982)],.009,paint)
    upperdoor=[(.024,.008),(.05,.89),(.086,.965),(.143,.984),(.8,.984),(.852,.956),(.866,.907),(.871,.03)]
    line('Door upper shut line',[bilinear(side,u,v)+Vector((sy*.002,0,0)) for u,v in upperdoor],.0038,gasket)
    for k in range(7):
        p=bilinear(side,.934,.164+k*.046)
        box('Pressed cab vent',p,(.018,.084,.011),gasket,.003)
    y=firewall+.265
    box('Mirror foot',(sy*(basew+.008),y,1.208),(.067,.097,.040),gasket,.013)
    line('Foldaway mirror arm',[(sy*(basew+.011),y,1.212),(sy*(width+.065),y,1.237),(sy*(width+.079),y+.006,1.268)],.018,trim)
    box('Rectangular period mirror',(sy*(width+.087),y,1.315),(.168,.092,.145),trim,.023)
    box('Mirror face',(sy*(width+.087),y+.048,1.316),(.145,.007,.121),steel,.014)
for u in (.23,.72):
    p=bilinear(wind,u,.044); p.y-=.022
    q=bilinear(wind,u-.085,.112); q.y-=.022
    line('Windscreen wiper arm',[p,q],.007,trim)
    line('Winter wiper blade',[q+Vector((-.164,-.009,-.014)),q+Vector((.174,.009,.014))],.010,black)
    rod('Wiper pivot',(p.x,p.y+.007,p.z-.013),(p.x,p.y-.001,p.z+.005),.019,trim,16)
box('Interior mirror',(0,rf-.043,1.702),(.208,.042,.066),trim,.016)
line('Mirror stalk',[(0,rf+.003,1.787),(0,rf+.021,1.733),(0,rf-.044,1.706)],.009,trim)
for sy in (-1,1):
    for k in range(6):
        xx=sy*.436+(k-2.5)*.066
        line('Pleated vinyl seat back',[(xx,-.039,.935),(xx,-.016,1.082),(xx,.016,1.254)],.0059,cloth)
# Period headlamps and grille form one closely fitted fascia behind a pressed bumper.
discard('Inset radiator grille','Grille fin','Horizontal grille bar','Sealed beam bezel',
        'Headlight gasket','Headlamp lens','Fluted lamp glass','Turn indicator','Wraparound bumper',
        'Front lower valance','Lower cooling slot','Cab fuel access plate')
fy=nose-.047
box('Single recessed front panel',(0,fy+.012,.973),(1.752,.087,.338),gasket,.029)
def front_outline(cx,cz,w,h,r,y):
    return [(cx+x,y,cz+z) for x,z in rounded_rect(-w/2,-h/2,w/2,h/2,r,r)]
line('Grille reveal',front_outline(0,.973,1.751,.331,.026,fy-.036),.009,bumpsteel,True)
for j in range(14):
    box('Recessed divider',((j-6.5)*.081,fy-.036,.975),(.009,.018,.232),trim,.002)
for i in range(4):
    z=.841+i*.083
    rows=[]
    for x in (-.594,0,.594):
        rows.append([(x,fy-.068,z-.010),(x,fy-.068,z+.009),(x,fy-.049,z+.019),(x,fy-.027,z+.017),(x,fy-.027,z-.009)])
    loft('Louvred grille blade',rows,bumpsteel if i in (0,3) else trim,.004)
for sy in (-1,1):
    x=sy*.723
    box('Lamp bucket',(x,fy-.048,.981),(.274,.045,.294),trim,.016)
    line('Headlamp bezel',front_outline(x,1.003,.259,.220,.020,fy-.072),.010,bumpsteel,True)
    rings=[]
    for w,h,y in [(.207,.174,fy-.077),(.159,.131,fy-.056),(.072,.063,fy-.051)]:
        rings.append(front_outline(x,1.003,w,h,.016,y))
    loft('Sealed beam reflector',rings,reflector,.002)
    rod('Headlamp bulb',(x,fy-.061,1.003),(x,fy-.081,1.003),.021,lamp,16)
    slab('Patterned glass cover',front_outline(x,1.003,.21,.176,.015,fy-.084),(0,.004,0),lensmat,.001)
    for k in range(16):
        xx=x+(k-7.5)*.0118
        line('Lens vertical prism',[(xx,fy-.086,.931),(xx,fy-.088,1.002),(xx,fy-.086,1.075)],.0019,lensmat)
    box('Amber indicator',(x,fy-.064,.846),(.218,.020,.056),amber,.008)
    for k in range(10):
        line('Indicator prism',[(x+(k-4.5)*.02,fy-.076,.824),(x+(k-4.5)*.02,fy-.076,.864)],.0018,amber)
rows=[]
for x in (-.953,-.944,-.928,-.901,-.845,-.76,-.50,0,.50,.76,.845,.901,.928,.944,.953):
    t=abs(x)/.953
    y=nose-.125+.013*t*t+.11*t**16
    z=.699-.015*t**5
    rows.append([(x,y+.136,z-.056),(x,y+.026,z-.064),(x,y+.004,z-.053),(x,y-.008,z+.044),(x,y-.005,z+.068),
                 (x,y+.014,z+.078),(x,y+.145,z+.073),(x,y+.146,z+.045)])
loft('Deep wraparound chrome bumper',rows,bumpsteel,.007)
for xx in (-.78,-.51,.51,.78):
    rod('Bumper coach bolt',(xx,nose-.129,.72),(xx,nose-.14,.72),.013,rimsteel,20,.002)
box('Lower radiator crossmember',(0,nose+.02,.623),(1.56,.109,.098),dark,.02)
# Buff service patch, recessed filler door and tread-plate cab steps.
x=width+.018; y=cabend+.284
box('Fuel filler repair plate',(x,y,.943),(.015,.383,.245),primer,.013)
outline=rounded_rect(-.077,-.083,.077,.083,.027,.030)
line('Filler door seal',[(x+.010,y+.056+u,.944+v) for u,v in outline],.0043,trim,True)
for dy in (-.171,.170):
    for dz in (-.10,.101):
        rod('Repair plate fastener',(x+.007,y+dy,.943+dz),(x+.014,y+dy,.943+dz),.007,rimsteel,12)
discard('Cab entry tread','Step traction ridge')
for sy in (-1,1):
    y0=firewall+.067; y1=cabend-.062
    ob=box('Rolled step pan',(sy*(width-.005),(y0+y1)/2,.478),(.197,y1-y0,.065),bumpsteel,.014)
    rows=[]
    for j in range(37):
        for i in range(3):
            yy=y0+.038+j*(y1-y0-.075)/36
            xx=sy*(width-.056+.050*i)
            a=.011*(1 if j%2 else -1)
            rows.append([(xx-a,yy-.012,.512),(xx+a,yy+.01,.512),(xx+a+.003,yy+.013,.514),(xx-a+.002,yy-.013,.514)])
    mesh('Raised diamond tread on step',[pt for row in rows for pt in row],[(4*j,4*j+1,4*j+2,4*j+3) for j in range(len(rows))],rimsteel)
# Convex glass has a field of optical prisms over its reflector.
# The fine facets catch the broad daylight source from different angles.
discard('Patterned glass cover','Lens vertical prism','Sealed beam reflector','Headlamp bulb')
optic=mat('Silvery prismatic sealed beam',(.64,.65,.61),.35,.25)
tree,bs=nodes_for(optic)
bs.inputs['Coat Weight'].default_value=.62
bs.inputs['Coat Roughness'].default_value=.14
for sy in (-1,1):
    xx=sy*.723
    rows=[]
    for j in range(26):
        v=j/25
        row=[]
        for k in range(33):
            u=k/32
            bulge=.013*(1-(2*u-1)**2)*(1-(2*v-1)**2)
            grooves=.0017*(k%2)+.0009*(j%2)
            row.append((xx+(u-.5)*.207,fy-.078-bulge+grooves,.999+(v-.5)*.163))
        rows.append(row)
    surface('Sealed-beam fluted optical face',rows,optic)
    line('Lens seating edge',front_outline(xx,1.0,.214,.173,.012,fy-.081),.004,steel,True)
    # The outer marker glass wraps slightly onto the front wing.
    x=sy*.857
    box('Wraparound side marker seal',(x,fy-.039,.995),(.040,.078,.192),gasket,.011)
    box('Wraparound clear marker',(x,fy-.082,.995),(.031,.013,.169),lamp,.007)
    for j in range(7):
        xx=sy*.723+(j-3)*.027
        line('Upper lens diffusion flute',[(xx,fy-.081,1.070),(xx,fy-.085,1.042)],.0015,lamp)
# Close the scuttle and add a folded dust seal along the windscreen foot.
box('Cowl trough',(0,firewall-.018,1.204),(1.66,.107,.04),paint,.013)
for k in range(50):
    x=(k-24.5)*.028
    box('Scuttle ventilation slot',(x,firewall-.046,1.226),(.009,.038,.002),gasket,.001)
for sy in (-1,1):
    # Painted shoulder where the wing turns inwards to meet the bonnet seam.
    rows=[]
    for j in range(37):
        t=j/36; y=nose-.023+(firewall-nose-.004)*t
        w=width_at(y)-.055
        zh=1.187+.056*t-.039-.054*exp(-t/.027)
        side_top=side_profile(y,.488)[-1]
        rows.append([(sy*(w+.004),y,zh-.006),(sy*(w+.022),y,zh-.009),(sy*(side_top[0]+.036),y,side_top[1]-.028),(sy*(side_top[0]+.047),y,side_top[1]-.050)])
    ob=surface('Rolled upper wing shoulder',rows,paint,True)
    edge_attr(ob,[v for row in rows for v in (.21,.13,.06,.04)])
# Add narrow chips with irregular lengths on the worn bed cap, plus scratches
# from loads moving across the bed. Group these marks in a single editable mesh.
rng=random.Random(604)
vs=[]; fs=[]
def chip(a,b,c,d):
    k=len(vs); vs.extend((a,b,c,d)); fs.append((k,k+1,k+2,k+3))
for sy in (-1,1):
    for j in range(150):
        y=rng.uniform(bedstart+.025,tail-.062)
        x=sy*(width_at(y)-rng.uniform(.052,.10))
        l=rng.uniform(.004,.043); w=rng.uniform(.0008,.004)
        chip((x,y,1.1956),(x+w,y+.002,1.1956),(x+w*.3,y+l,1.1956),(x-w*.6,y+.7*l,1.1956))
    for j in range(160):
        y=rng.uniform(firewall+.10,cabend-.11)
        z=.521+rng.random()**2*.16
        x=sy*(side_x(z)+.0009)
        l=rng.uniform(.004,.026); h=rng.uniform(.001,.005)
        chip((x,y,z),(x,y+l*.7,z+h),(x,y+l,z+h*.7),(x,y+l*.33,z))
mesh('Bed lip and rocker edge paint chips',vs,fs,bumpsteel)
# Pull the rear bumper into the side returns.
for ob in coll.objects:
    if ob.name.startswith('Rear bumper'):
        ob.location.z+=.037
        ob.location.y-=.041
        ob.data.materials[0]=bumpsteel
# Taller pleated seat backs, instrument binnacle and steering wheel are legible
# through the glass at the approved viewing elevation.
discard('Seat back','Seat head restraint','Pleated vinyl seat back')
vinyl=mat('Faded charcoal vinyl',(.074,.072,.064),.02,.66,
          [(.2,(.050,.050,.046)),(.77,(.085,.081,.071))],63,.24)
for sy in (-1,1):
    xx=sy*.43
    backrest=box('Upholstered seat back',(xx,.073,1.189),(.615,.149,.567),vinyl,.064,(-.14,0,0))
    for k in range(7):
        x=xx+(k-3)*.067
        line('Inset pleat piping',[(x,-.016,1.015),(x,-.005,1.14),(x,.026,1.375),(x,.049,1.422)],.0048,trim)
for ob in list(coll.objects):
    if ob.name.startswith(('Steering wheel','Column')):
        ob.location.z+=.144
        ob.location.y+=.035
    if ob.name.startswith('Recessed handle cup') or ob.name.startswith('Pull handle'):
        ob.location.x+=(1 if ob.location.x>0 else -1)*.008
box('Instrument binnacle',(.424,firewall+.235,1.22),(.479,.195,.151),trim,.037)
for x in (.34,.50):
    rod('Gauge rim',(x,firewall+.334,1.228),(x,firewall+.344,1.228),.051,gasket,32)
# Textured lower corners and fasteners on the worn step pan.
stepmetal=mat('Boot-polished dark step steel',(.124,.107,.083),.68,.58,
              [(.27,(.049,.039,.031)),(.49,(.114,.095,.073)),(.76,(.212,.191,.157))],32,.36)
for ob in coll.objects:
    if ob.name.startswith('Rolled step pan'):
        ob.data.materials[0]=stepmetal
for sy in (-1,1):
    for y in (firewall+.21,cabend-.19):
        box('Step hanger',(sy*.80,y,.495),(.25,.047,.05),dark,.006)
    # Bring the front bumper back around the bluff lower wing, as on the reference.
    rows=[]
    for y,t in [(nose-.060,0),(nose-.012,.38),(nose+.111,.86),(nose+.186,1)]:
        x=.943-.025*t
        rows.append([(sy*(x-.084),y,.652),(sy*(x-.006),y,.634),(sy*x,y,.652),
                     (sy*x,y,.741),(sy*(x-.009),y,.762),(sy*(x-.085),y,.758)])
    loft('Bumper corner return',rows,bumpsteel,.007)
# Slightly desaturated scuffs pick out the horizontal surfaces exposed to weather.
tree,bs=nodes_for(paint)
under=bs.inputs['Base Color'].links[0].from_socket
geo=tree.nodes.new('ShaderNodeNewGeometry')
split=tree.nodes.new('ShaderNodeSeparateXYZ')
tree.links.new(geo.outputs['Normal'],split.inputs[0])
up=calc(tree,'MAXIMUM',0.0,split.outputs['Z'])
mask=calc(tree,'MULTIPLY',up,.55)
darker=mix_color(tree,mask,under,(.077,.095,.127))
flecks=pigment(tree,weather_noise(tree,112,3),[(.48,(0,0,0)),(.62,(0,0,0)),(.71,(.58,.58,.58)),(.82,(1,1,1))])
tree.links.new(mix_color(tree,calc(tree,'MULTIPLY',flecks,up),darker,(.29,.268,.236)),bs.inputs['Base Color'])
# Give the reflector a brighter centre under the fluted face.
for ob in coll.objects:
    if ob.name.startswith('Sealed-beam fluted optical face'):
        values=[]
        for v in ob.data.vertices:
            u=(abs(v.co.x)-.723)/.104; t=(v.co.z-.999)/.082
            values.append(max(0,min(1,1-.49*u*u-.61*t*t+.08*sin(u*34))))
        attr=ob.data.attributes.new('Reflector depth','FLOAT','POINT')
        attr.data.foreach_set('value',values)
tree,bs=nodes_for(optic)
depth=tree.nodes.new('ShaderNodeAttribute'); depth.attribute_name='Reflector depth'
colour=pigment(tree,depth.outputs['Fac'],[(0,(.17,.156,.13)),(.48,(.37,.375,.342)),(.84,(.70,.70,.64)),(1,(.88,.87,.79))])
tree.links.new(colour,bs.inputs['Base Color'])
