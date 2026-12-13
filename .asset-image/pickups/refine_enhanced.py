"""Four-door 2010s pickup and expedition cargo, using build_pickup modelling primitives."""
from math import sin, cos, tau, pi, exp, sqrt

def remove(*prefixes):
    for ob in list(coll.objects):
        if ob.name.startswith(prefixes):
            bpy.data.objects.remove(ob,do_unlink=True)

def sheet(name,rows,material,smooth=False):
    n=len(rows[0])
    ob=mesh(name,[v for row in rows for v in row],
            [(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(rows)-1) for i in range(n-1)],material)
    for f in ob.data.polygons: f.use_smooth=smooth
    return ob

def rounded(x0,y0,x1,y1,rx,ry):
    pts=[]
    for x,y,a in ((x0+rx,y0+ry,pi),(x1-rx,y0+ry,1.5*pi),(x1-rx,y1-ry,0),(x0+rx,y1-ry,.5*pi)):
        pts.extend((x+rx*cos(a+k*pi/16),y+ry*sin(a+k*pi/16)) for k in range(9))
    return pts

gunmetal=mat('Satin graphite alloy',(.096,.088,.078),.73,.37)
insert=mat('Charcoal wheel recess',(.044,.043,.042),.67,.52)
body=mat('Graphite blue automotive enamel',(.108,.142,.187),.46,.37,
         [(.19,(.068,.087,.116)),(.55,(.107,.134,.175)),(.8,(.133,.157,.192))],3,.12)
mud=mat('Dry earth on wheel arch',(.165,.109,.062),.09,.86,
        [(.21,(.065,.049,.034)),(.81,(.231,.164,.100))],53,.41)
seal=mat('Window weatherstrip',(.021,.023,.024),.02,.64)
tint=mat('Smoked automotive glazing',(.78,.82,.83),0,.055)
tint.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=1
alloy=mat('Oxidised aluminium trim',(.26,.254,.23),.76,.41)
case=mat('Pressed aluminium locker',(.271,.238,.192),.65,.51,
         [(.21,(.142,.129,.105)),(.78,(.34,.304,.248))],24,.24)
olive=mat('Olive drab packing case',(.139,.151,.091),.27,.63,grain=.22)
khaki=mat('Tan fibre shipping chest',(.351,.251,.150),.18,.57,grain=.28)
canvas=mat('Olive field canvas',(.117,.130,.079),0,.88,
           [(.19,(.062,.071,.041)),(.78,(.149,.153,.102))],18,.38)
rollcloth=mat('Rolled ochre canvas',(.229,.157,.089),0,.89,grain=.32)
webbing=mat('Ochre woven tie-down',(.421,.284,.148),.04,.80,grain=.33)
# Road spray is largely below the door swage. Its upper boundary is stippled.
tree=body.node_tree; bs=tree.nodes['Principled BSDF']; basecolour=bs.inputs['Base Color'].links[0].from_socket
coord=tree.nodes.new('ShaderNodeTexCoord');coord.object=root
axis=tree.nodes.new('ShaderNodeSeparateXYZ');tree.links.new(coord.outputs['Object'],axis.inputs[0])
def op(kind,a,b):
    n=tree.nodes.new('ShaderNodeMath');n.operation=kind
    for i,v in enumerate((a,b)):
        if isinstance(v,(int,float)):n.inputs[i].default_value=v
        else:tree.links.new(v,n.inputs[i])
    return n.outputs[0]
def noise(scale):
    n=tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=4
    tree.links.new(coord.outputs['Object'],n.inputs[0]);return n.outputs['Fac']
height=op('ADD',.47,op('MULTIPLY',noise(12),.49))
mask=op('MULTIPLY',op('SUBTRACT',height,axis.outputs['Z']),op('MULTIPLY',noise(141),15))
mix=tree.nodes.new('ShaderNodeMixRGB');tree.links.new(mask,mix.inputs[0]);tree.links.new(basecolour,mix.inputs[1])
mix.inputs[2].default_value=(.155,.105,.063,1);tree.links.new(mix.outputs[0],bs.inputs['Base Color'])
bs.inputs['Coat Weight'].default_value=.24

# Flow the pressed shoulder over both axles, with arched flare mouldings.
remove('Cab or wing pressed skin','Pressed bedside','Rolled wheel opening','Local sill chip','Door shut line',
       'Window belt moulding','A pillar','Rear cab pillar','B pillar','Roof drip rail','Window run channel',
       'Side glazing','Backlight','Laminated windshield','Crowned roof skin','Bonnet edge seam','Sculpted bonnet',
       'Cab entry tread','Step traction ridge','Mirror bracket','Door mirror','Mirror glass',
       'Recessed handle cup','Pull handle','Wiper crank','Wiper blade','Inner arch liner','Inboard splash shield')
def shell_width(y):
    return width-.119*max(0,1-(y-nose)/.36)**2-.046*max(0,1-(tail-y)/.22)**2
def arch_z(y,ax):
    if ax is None:return .548
    u=min(1,abs(y-ax)/.494)
    return max(.548,.45+.456*(max(0,1-u**2.48)**(1/2.48)))
def belt_z(y):
    if y<firewall:return 1.29-.112*((firewall-y)/(firewall-nose))**1.3
    return 1.29+.042*min(1,max(0,(y-firewall)/(cabend-firewall)))
def profile(y,lo):
    top=belt_z(y)
    spec=[(.548,-.085),(.579,-.059),(.661,-.036),(.726,-.014),(.753,-.003),(.774,-.014),
          (top-.226,.005),(top-.136,.017),(top-.101,.021),(top-.081,.014),(top-.046,.004),(top-.016,-.012),(top,-.043)]
    def dx(z):
        for (za,xa),(zb,xb) in zip(spec,spec[1:]):
            if z<=zb:return xa+(xb-xa)*max(0,min(1,(z-za)/(zb-za)))
        return spec[-1][1]
    return [(shell_width(y)+dx(max(z,lo+.0001*k)),max(z,lo+.0001*k)) for k,(z,_) in enumerate(spec)]
# Centre door seam, with the front pane taking 45% of the glass at mid-height.
door_split_y=-.053 if front_pass else -.100
for sy in (-1,1):
    for y0,y1,ax in [(nose+.39,firewall,front_axle),(firewall+.005,cabend,None),(cabend+.031,tail,rear_axle)]:
        ys=[y0+(y1-y0)*j/64 for j in range(65)]
        if ax is not None:ys.extend(ax+.494*cos(j*pi/48) for j in range(49) if y0<ax+.494*cos(j*pi/48)<y1)
        rows=[]
        for y in sorted(set(ys)):
            lo=arch_z(y,ax);p=profile(y,lo)
            rows.append([(sy*x,y,z) for x,z in p]+[(sy*(p[-1][0]-.042),y,p[-1][1]-.004),(sy*(p[0][0]-.045),y,lo)])
        loft('Sculpted fender' if ax is not None else 'Crew cab door pressings',rows,body,.004)
        if ax is not None:
            flare=[];archliner=[]
            for j in range(65):
                a=j*pi/64
                y=ax-.494*cos(a);z=arch_z(y,ax); x=profile(y,z)[0][0]
                row=[]
                for dy,dz,dx in [(0,-.006,-.038),(0,0,.007),(-.030*cos(a),.029*sin(a),.028),(-.052*cos(a),.049*sin(a),.026),(-.069*cos(a),.067*sin(a),.004)]:
                    row.append((sy*(x+dx),y+dy,z+dz))
                flare.append(row)
                archliner.append([(sy*(x-.018),y,z-.005),(sy*.625,y,z-.005)])
            sheet('Graphite moulded wheel arch flare',flare,trim,True)
            sheet('Inner fender liner',archliner,black,True)
            slab('Wheelhouse shield',[row[-1] for row in archliner],(-sy*.014,0,0),black)
    def door_x(y,z):
        p=profile(y,.548)
        for (xa,za),(xb,zb) in zip(p,p[1:]):
            if z<=zb:return xa+(xb-xa)*max(0,min(1,(z-za)/(zb-za)))
        return p[-1][0]
    for start,end in [(firewall+.035,door_split_y),(door_split_y+.004,cabend-.066)]:
        yz=[(start,1.281),(start+.004,1.11),(start+.017,.87),(start+.038,.65),(start+.064,.587),(end-.069,.584),(end-.029,.608),(end-.012,.709),(end-.013,.97),(end-.028,1.23),(end-.045,1.302)]
        if start > firewall+.1:
            yz=yz[4:]
        path=[]
        for (y0,z0),(y1,z1) in zip(yz,yz[1:]):
            for j in range(12):
                t=j/12
                y=y0+(y1-y0)*t
                z=z0+(z1-z0)*t
                path.append((sy*(door_x(y,z)+.003),y,z))
        line('Door shut line',path,.004,seal)
        y=end-.170;z=1.192+(start-firewall)*.023
        box('Handle recess',(sy*(width+.017),y,z),(.024,.165,.061),trim,.024)
        box('Exterior pull handle',(sy*(width+.038),y,z+.004),(.052,.166,.033),gunmetal,.013)
    box('Running board',(sy*.994,(firewall+cabend)/2,.485),(.19,cabend-firewall-.07,.075),trim,.031)
    for y in (firewall+.25,cabend-.25):box('Step bracket',(sy*.853,y,.495),(.23,.064,.051),dark)
    for j in range(43):
        for k in range(3):
            yy=firewall+.075+.047*j
            box('Embossed tread',(sy*(.946+.047*k),yy,.525),(.036,.007,.005),gunmetal,.002,(0,0,(-1)**j*.38))
# A swept windscreen and rounded side apertures define the four-door glasshouse.
base_w=.912;top_w=.797
front_y=firewall+.068;roof_front=firewall+.625;roof_rear=cabend-.126
def interp(c,u,v):return Vector(c[0]).lerp(Vector(c[1]),u).lerp(Vector(c[3]).lerp(Vector(c[2]),u),v)
if front_pass:
    import runpy
    cab=runpy.run_path(str(ROOT/'cab_body.py'),init_globals=globals())
    wind_point=cab['windscreen']
else:
    def framed(name,quad,inner,offset,material=body):
        outer=rounded(0,0,1,1,.034,.064)
        opening=rounded(*inner,.063,.105)
        rows=[[interp(quad,*outer[j]),interp(quad,*opening[j])] for j in range(len(outer))];rows.append(rows[0])
        sheet(name+' frame',rows,material,True)
        pts=[interp(quad,*uv) for uv in opening]
        line(name+' rubber seal',pts,.012,seal,True)
        slab(name+' glass',[p+Vector(offset) for p in pts],offset,tint,.001)
    wind=[(-base_w,front_y,1.285),(base_w,front_y,1.285),(top_w,roof_front,1.937),(-top_w,roof_front,1.937)]
    framed('Raked windscreen',wind,(.021,.028,.979,.966),(0,.003,0))
    back=[(base_w,cabend-.002,1.322),(-base_w,cabend-.002,1.322),(-top_w,roof_rear+.054,1.932),(top_w,roof_rear+.054,1.932)]
    framed('Rear cab window',back,(.110,.135,.890,.874),(0,-.003,0))
    rows=[]
    for j in range(31):
        t=j/30;y=roof_front-.031+(roof_rear-roof_front+.113)*t;w=top_w+.03-.057*abs(2*t-1)**5
        rows.append([(u*w,y,1.956+z+.023*(1-(2*t-1)**2)) for u,z in [(-1,-.039),(-.99,-.013),(-.945,.004),(-.74,.018),(-.4,.027),(0,.029),(.4,.027),(.74,.018),(.945,.004),(.99,-.013),(1,-.039),(0,-.045)]])
    loft('Rounded crew-cab roof pressing',rows,body,.008)
    for sy in (-1,1):
        quad=[(sy*base_w,front_y,1.285),(sy*base_w,cabend-.002,1.322),(sy*top_w,roof_rear+.054,1.932),(sy*top_w,roof_front,1.937)]
        # Front and rear doors meet beneath a single black B pillar.
        b0=Vector((sy*base_w,-.093,1.307));b1=Vector((sy*top_w,-.037,1.934))
        front=[quad[0],b0,b1,quad[3]];aft=[b0,quad[1],quad[2],b1]
        framed('Front door window',front,(.053,.051,.958,.93),(-sy*.003,0,0))
        framed('Rear door window',aft,(.046,.060,.861,.932),(-sy*.003,0,0))
        pp=[interp(front,.929,0),interp(front,.929,.97),interp(aft,.055,.97),interp(aft,.055,0)]
        slab('Satin B pillar applique',pp,(sy*.004,0,0),trim,.004)
        line('Cab waist seal',[quad[0],b0,quad[1]],.011,trim)
    def wind_point(u,v):
        return interp(wind,u,v)
for sy in (-1,1):
    y=firewall+.241
    line('Door mirror base',[(sy*.922,y,1.322),(sy*1.012,y+.020,1.358)],.032,trim)
    box('Door mirror casing',(sy*1.051,y,1.395),(.174,.206,.148),gunmetal,.042)
    box('Mirror glass',(sy*1.051,y+.103,1.395),(.143,.009,.111),steel,.018)
    box('Mirror indicator',(sy*1.126,y-.027,1.376),(.013,.140,.016),lamp,.005)
for u in (.24,.74):
    p=wind_point(u,.037);p.y-=.020
    q=wind_point(u-.075,.104);q.y-=.020
    line('Wiper arm',[p,q],.008,trim)
    line('Wiper blade',[q+Vector((-.175,-.012,-.019)),q+Vector((.171,.012,.019))],.009,black)
if front_pass:
    mirror_pad=wind_point(.5,.84)+Vector((0,.009,0))
    mirror_centre=mirror_pad+Vector((0,.081,-.062))
else:
    mirror_pad=Vector((0,roof_front-.029,1.882))
    mirror_centre=Vector((0,roof_front-.066,1.804))
box('Cab interior mirror',mirror_centre,(.212,.054,.071),trim,.019)
line('Interior mirror stem',[mirror_centre,mirror_pad],.011,trim)
if not front_pass:
    # Smooth the bonnet into the headlamp corners, with two raised longitudinal shoulders.
    rows=[]
    for j in range(33):
        t=j/32;y=nose-.024+(firewall-nose+.038)*t;w=shell_width(y)-.033
        row=[]
        for k in range(49):
            u=(k-24)/24
            z=1.188+.117*t+.029*(1-u*u)-.069*abs(u)**8-.046*exp(-t/.036)
            z+=.037*exp(-((abs(u)-.63)/.13)**2)*(.38+.62*(1-exp(-t/.14)))
            row.append((w*u,y+.34*abs(u)**5*(1-t)**3,z))
        rows.append(row+[(w,row[-1][1],row[-1][2]-.035),(-w,row[0][1],row[0][2]-.035)])
    loft('Twin shoulder bonnet',rows,body,.005)
    for side in (0,48):
        line('Bonnet reveal',[(row[side][0],row[side][1],row[side][2]-.005) for row in rows],.004,seal)
    # Make the nose a single curved fascia. Trim, grille and lenses follow the same face.
    remove('Hexagonal grille','Grille perimeter','Grille blade','Unbadged grille','Swept headlamp','Daytime light',
           'Lower headlamp','Projector lens','Wraparound bumper','Lower air intake','Skid trim','Front bumper corner',
           'Fog lamp','Sculpted nose fascia','Headlight dark','Bright headlamp','Projector reflector','Headlight brow','Side indicator')
    def face_y(x):
        t=abs(x)/.99
        return nose-.035+.047*t*t+.41*t**5
    rows=[]
    for j in range(61):
        x=(j/30-1)*.977;t=abs(x)/.977
        y=face_y(x)
        tip=1.169+.022*t-.034*t**5
        rows.append([(x,y+.085,.541+.051*t**3),(x,y-.014,.559+.047*t**3),(x,y-.064,.631+.029*t**3),
                     (x,y-.082,.696+.015*t**3),(x,y-.062,.821),(x,y-.024,.908),(x,y-.002,tip-.016),
                     (x,y+.035,tip),(x,y+.248,tip-.020),(x,y+.248,.565)])
    loft('Integral painted bumper and nose fascia',rows,body,.009)
    def fascia_panel(name,outline,front,depth,mat,edge=.004):
        xs=sorted({x for x,z in outline})
        rows=[]
        for left,right in zip(xs,xs[1:]):
            steps=max(1,math.ceil((right-left)/.024))
            for j in range(steps):
                x=left+(right-left)*j/steps
                heights=[z0+(z1-z0)*(x-x0)/(x1-x0) for (x0,z0),(x1,z1) in zip(outline,outline[1:]+outline[:1]) if min(x0,x1)<=x<=max(x0,x1) and x0!=x1]
                lo,hi=min(heights),max(heights)
                y=face_y(x)+front
                rows.append([(x,y,lo),(x,y,max(lo+.0001,hi)),(x,y+depth,max(lo+.0001,hi)),(x,y+depth,lo)])
        x=xs[-1]
        lo=min(z for xx,z in outline if xx==x)
        hi=max(lo+.0001,max(z for xx,z in outline if xx==x))
        y=face_y(x)+front
        rows.append([(x,y,lo),(x,y,hi),(x,y+depth,hi),(x,y+depth,lo)])
        return loft(name,rows,mat,edge)
    def face_line(name,outline,d,r,material,closed=False):
        points=[]
        ends=outline[1:]+(outline[:1] if closed else [])
        for (x0,z0),(x1,z1) in zip(outline,ends):
            steps=max(1,math.ceil(abs(x1-x0)/.023))
            for j in range(steps):
                x=x0+(x1-x0)*j/steps
                points.append((x,face_y(x)+d,z0+(z1-z0)*j/steps))
        if not closed:
            x,z=outline[-1]
            points.append((x,face_y(x)+d,z))
        return line(name,points,r,material,closed)
    grille=[(-.686,1.114),(-.573,1.168),(.573,1.168),(.686,1.114),(.606,.912),(.529,.862),(-.529,.862),(-.606,.912)]
    fascia_panel('Deep hexagonal grille',grille,-.062,.059,black,.012)
    face_line('Satin grille rim',grille,-.072,.016,alloy,True)
    vs=[];fs=[]
    for j in range(6):
        zz=.896+j*.047
        for i in range(-11,12):
            xx=i*.048+(j%2)*.024
            if abs(xx)>.524+.05*sin((zz-.86)*pi/.32):continue
            start=len(vs)
            for r in (.027,.020):
                for k in range(6):
                    x=xx+r*cos(k*pi/3+pi/6);z=zz+r*sin(k*pi/3+pi/6)
                    vs.append((x,face_y(x)-.065,z))
            fs.extend((start+k,start+(k+1)%6,start+6+(k+1)%6,start+6+k) for k in range(6))
    mesh('Honeycomb grille insert',vs,fs,trim)
    for z,span in [(.965,.585),(1.077,.622)]:
        rows=[]
        for j in range(27):
            x=span*(j/13-1); y=face_y(x)-.082
            rows.append([(x,y,z-.012),(x,y-.009,z+.005),(x,y-.002,z+.018),(x,y+.022,z+.017),(x,y+.016,z-.012)])
        loft('Brushed grille crossbar',rows,gunmetal,.004)
    box('Blank grille medallion',(0,face_y(0)-.099,1.023),(.184,.036,.082),trim,.024)
    lower=[(-.63,.795),(-.59,.831),(.59,.831),(.63,.795),(.54,.726),(-.54,.726)]
    fascia_panel('Lower air inlet',lower,-.080,.022,black,.011)
    for j in range(10):
        x=(j-4.5)*.107
        line('Lower inlet divider',[(x,face_y(x)-.085,.739),(x,face_y(x)-.085,.820)],.007,trim)
    lower_guard=[(-.737,.673),(-.626,.710),(.626,.710),(.737,.673),(.625,.588),(-.625,.588)]
    fascia_panel('Brushed lower bumper guard',lower_guard,-.086,.044,alloy,.015)
    for x in (-.37,0,.37):
        fascia_panel('Valance insert',[(x-.123,.659),(x+.11,.659),(x+.141,.606),(x-.082,.606)],-.091,.012,trim,.006)
    optics=mat('Projector reflector',(.61,.615,.59),.79,.23)
    clear=mat('Clear headlamp lens',(.91,.93,.94),.0,.070)
    clear.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=.97
    for sy in (-1,1):
        boundary=[(.592,1.151),(.867,1.184),(.963,1.20),(.973,1.159),(.911,1.050),(.818,1.010),(.650,1.009)]
        outline=[(sy*x,z) for x,z in boundary]
        fascia_panel('Swept headlamp recess',outline,-.058,.047,trim,.007)
        face_line('Polished lamp perimeter',outline,-.066,.007,bright,True)
        for cx,cz,r in [(.789,1.088,.047),(.698,1.078,.032)]:
            rings=[]
            for ratio,delta in [(1.23,-.064),(1.04,-.079),(.88,-.083),(.56,-.065)]:
                ring=[]
                for k in range(36):
                    x=sy*(cx+r*ratio*cos(k*tau/36));z=cz+r*ratio*sin(k*tau/36)
                    ring.append((x,face_y(x)+delta,z))
                rings.append(ring)
            loft('Round reflector and optic',rings,optics,.0015)
        face_line('Upper daytime light blade',outline[:3],-.084,.010,lamp)
        face_line('Amber corner lens',outline[2:5],-.073,.011,amber)
        # Small panes follow the compound sweep without a single flat cover cutting across it.
        rows=[]
        for j in range(25):
            t=j/24;x=sy*(.651+.266*t)
            top=1.147+.042*t;bottom=1.024+.048*t*t
            rows.append([(x,face_y(x)-.091,bottom),(x,face_y(x)-.094,(top+bottom)*.5),(x,face_y(x)-.090,top)])
        sheet('Clear headlight outer lens',rows,clear,True)
        outline=[(sy*x,z) for x,z in [(.715,.878),(.885,.897),(.930,.863),(.914,.725),(.763,.710)]]
        fascia_panel('Inset fog lamp bezel',outline,-.076,.040,trim,.014)
        x=sy*.837;y=face_y(x)
        rod('Fog lamp reflector',(x,y-.08,.798),(x,y-.102,.798),.049,optics,32,.004)
        rod('Fog lamp cover',(x,y-.102,.798),(x,y-.105,.798),.041,clear,32,.002)

# Rebuild each alloy wheel around a visible brake disc and ten forked spokes.
rim_gain=.24 if front_pass else 0
def sidewall_radius(radius):
    # Expand the bead seat and progressively recover the original tread radius.
    blend=min(1,max(0,(.408-radius)/(.408-.228)))
    return radius+rim_gain*.228*blend

for pivot in list(o for o in coll.objects if o.name.endswith('wheel pivot')):
    for child in list(pivot.children):bpy.data.objects.remove(child,do_unlink=True)
    sy=1 if pivot.location.x>0 else -1
    pivot.location.z=.427
    before=set(coll.objects);r=.427
    casing_profile=[(-.105,.21),(-.131,.234),(-.145,.286),(-.145,.332),(-.134,.376),(-.112,.408),(-.092,.422),(-.065,.425),
             (.065,.425),(.092,.422),(.112,.408),(.134,.376),(.145,.332),(.145,.286),(.131,.234),(.105,.21)]
    revolve_x('All-terrain radial casing',0,0,0,[(x,sidewall_radius(rr)) for x,rr in casing_profile],black,96)
    for rr,xx in [(.242,.135),(.259,.14),(.327,.146),(.374,.136)]:
        rr=sidewall_radius(rr)
        revolve_x('Moulded sidewall ridge',0,0,0,[(sy*(xx+dx),rr+dr) for dx,dr in [(0,-.002),(.0015,0),(0,.002),(-.001,0)]],tread,96)
    vs=[];fs=[]
    for j in range(68):
        for lane,(x,w,rr) in enumerate([(-.101,.047,.420),(-.042,.059,.426),(.025,.059,.426),(.089,.052,.422)]):
            a=tau*(j+.39*(lane%2))/68
            start=len(vs)
            for dr in (-.005,.001):
                for dx,da in [(-w/2,-.038),(w/2,-.026),(w/2,.036),(-w/2,.024)]:
                    rad=rr+dr-.25*max(0,abs(x+dx)-.085)
                    vs.append((x+dx,rad*cos(a+da),rad*sin(a+da)))
            for f in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:fs.append(tuple(start+i for i in f))
    mesh('Interlocking all-terrain tread',vs,fs,tread,.0008)
    revolve_x('Alloy wheel barrel',0,0,0,[(sy*x,rr*(1+rim_gain)) for x,rr in [(-.105,.203),(-.10,.225),(.124,.228),(.146,.221),(.15,.212),(.14,.203),(.112,.196),(-.09,.196)]],gunmetal,80)
    rod('Brake rotor',(sy*.032,0,0),(sy*.045,0,0),.180*(1+rim_gain*.67),alloy,48)
    rod('Rotor hat',(sy*.046,0,0),(sy*.066,0,0),.095,insert,32)
    box('Brake caliper',(sy*.07,.137*(1+rim_gain*.82),.021),(.064,.074,.132),trim,.018)
    for j in range(10):
        a=j*tau/10
        rows=[]
        for rr,da,w,x in [(.059,0,.021,.134),(.092,.031,.020,.139),(.142,.085,.012,.129),(.177,.093,.011,.122),(.209,.084,.014,.135)]:
            rr+=rim_gain*.209*max(0,(rr-.059)/(.209-.059))
            ring=[]
            for xx,ww in [(x,w),(x,-w),(x-.020,-w-.002),(x-.020,w+.002)]:
                ring.append((sy*xx,rr*cos(a+da)-ww*sin(a+da),rr*sin(a+da)+ww*cos(a+da)))
            rows.append(ring)
        loft('Cast alloy spoke',rows,gunmetal,.003)
    rod('Hub cap',(sy*.111,0,0),(sy*.145,0,0),.068,gunmetal,32,.004)
    for j in range(6):
        a=j*tau/6; yy=.077*cos(a);zz=.077*sin(a)
        rod('Wheel nut seat',(sy*.126,yy,zz),(sy*.139,yy,zz),.017,trim,16)
        rod('Hex wheel nut',(sy*.137,yy,zz),(sy*.151,yy,zz),.012,alloy,6)
    for ob in set(coll.objects)-before:ob.parent=pivot

# Pack the bed up to the rails. Separate shapes and tie-down colours remain
# legible through the side of the rack at the low approval-view angle.
remove('Rack upright','Rack foot','Cargo rack side rail','End cross rail','Rack gusset','Stacked supply chest','Crate lid lip',
       'Chest band','Canvas-wrapped load','Tiedown webbing','Side locker','Locker lid','Locker clasp')
rack0=cabend+.075;rack1=tail-.079
for sy in (-1,1):
    for j,y in enumerate((rack0,(rack0+rack1)*.5,rack1)):
        box('Forged rack foot',(sy*.923,y,1.357),(.118,.142,.075),gunmetal,.011)
        box('Bolted rack upright',(sy*.919,y,1.767),(.058,.063,.826),gunmetal,.009)
        for z in (1.393,1.718,2.172):
            box('Post cap and gusset',(sy*.922,y,z),(.067,.087,.091),gunmetal,.010)
            rod('Rack stud',(sy*.956,y,z),(sy*.965,y,z),.012,alloy,8)
    for z in (1.387,1.585,1.854,2.155):
        box('Open steel load rail',(sy*.915,(rack0+rack1)/2,z),(.051,rack1-rack0,.047),gunmetal,.010)
    locker_extra=bed_extension*.48
    for y in (rack0+.36+locker_extra/2,rack1-.39-locker_extra/2):
        box('Side storage locker',(sy*1.013,y,1.181),(.191,.699+locker_extra,.233),case,.032)
        box('Locker lid seam',(sy*1.018,y,1.282),(.194,.711+locker_extra,.018),seal,.006)
        box('Rolled metal locker lid',(sy*1.019,y,1.299),(.202,.726+locker_extra,.036),case,.012)
        box('Lid inset on outer face',(sy*1.111,y,1.173),(.007,.61+locker_extra,.153),case,.009)
        for yy in (y-.257-locker_extra/2,y+.257+locker_extra/2):
            box('Locker latch',(sy*1.120,yy,1.258),(.024,.049,.071),gunmetal,.005)
            box('Latch clasp face',(sy*1.135,yy,1.262),(.009,.031,.045),alloy,.004)
        rod('Key lock',(sy*1.114,y,1.169),(sy*1.128,y,1.169),.017,gunmetal,20)
for y in (rack0,rack1):
    for z in (1.39,1.85,2.155):box('End rack rail',(0,y,z),(1.847,.049,.047),gunmetal,.009)
# Flat raised decking bridges the bed wheel housings and supports each case.
box('Cargo deck',(0,(rack0+rack1)/2,1.052),(1.69,rack1-rack0-.016,.057),trim,.016)
for xx in (-.48,.48):box('Cargo deck runner',(xx,(rack0+rack1)/2,.968),(.084,rack1-rack0-.035,.13),dark,.011)
def shipping_case(name,x,y,bottom,w,l,h,matl):
    box(name,(x,y,bottom+h*.5),(w,l,h),matl,.032)
    box(name+' lid seal',(x,y,bottom+h-.075),(w+.012,l+.012,.020),seal,.004)
    box(name+' recessed lid',(x,y,bottom+h-.037),(w+.020,l+.02,.064),matl,.014)
    for sy in (-1,1):
        for end in (-1,1):
            yy=y+end*(l/2-.075)
            box('Case edge guard',(x+sy*(w/2-.009),yy,bottom+h/2),(.029,.046,h-.022),gunmetal,.005)
            box('Case latch',(x+sy*(w/2+.018),yy+.042,bottom+h-.086),(.025,.047,.084),trim,.005)
        box('Recessed carry handle',(x+sy*(w/2+.005),y,bottom+h*.52),(.018,.162,.049),trim,.012)
shipping_case('Olive lower transit case',0,1.434,1.083,1.62,.765,.616,olive)
shipping_case('Tan upper equipment trunk',-.012,1.433,1.70,1.57,.738,.456,khaki)
shipping_case('Rear transit chest',0,2.190+bed_extension/2,1.083,1.62,.686+bed_extension,.483,olive)
# A rolled canvas pack is lashed lengthwise, with visible wound ends.
def roll(x,y,z,length,r):
    n=42
    rings=[[(x+r*factor*cos(j*tau/n),y+dy,z+r*factor*sin(j*tau/n)) for j in range(n)]
           for dy,factor in [(-length/2,.94),(-length/2+.028,1),(0,1.025),(length/2-.03,1),(length/2,.94)]]
    loft('Rolled canvas kit',rings,rollcloth,.008)
    for sign in (-1,1):
        pts=[]
        for i in range(88):
            t=i/87; ang=t*tau*2.2;rad=r*(.10+.78*t)
            pts.append((x+rad*cos(ang),y+sign*(length/2+.002),z+rad*sin(ang)))
        line('Canvas roll end winding',pts,.004,canvas)
roll(.64,2.190+bed_extension/2,1.686,.718+bed_extension,.123)
# Soft-sided cover drapes over the taller rear bundle, with pressed strap channels.
tarp_rows=[]
for j in range(40):
    t=j/39; y=1.821+(.733+bed_extension)*t
    w=.77-.054*abs(2*t-1)**4
    fold=.016*cos(11*pi*t)+.010*cos(23*pi*t+.4)
    top=2.306-.046*abs(2*t-1)**3+.009*cos(t*3*pi)
    tarp_rows.append([(u*w+fold*abs(u)**3,y,z+(fold*.60 if abs(u)>.66 else .006*sin(t*20+u*5))) for u,z in
        [(-.96,1.774),(-1,1.849),(-.98,1.926),(-.944,2.038),(-.87,top-.107),(-.75,top-.034),(-.59,top-.010),
         (-.31,top+.006),(0,top+.013),(.33,top+.009),(.59,top-.014),(.75,top-.039),(.87,top-.083),
         (.94,2.059),(.985,1.952),(1,1.868),(.96,1.774)]])
loft('Folded olive canvas over rear load',tarp_rows,canvas,.017)
def strap(name,pts):
    loft(name,[[(x,y-.018,z),(x,y+.018,z),(x,y+.018,z+.006),(x,y-.018,z+.006)] for x,y,z in pts],webbing,.002)
    for sy in (-1,1):
        y=pts[0][1]
        box('Ratchet buckle',(sy*.884,y,1.59),(.039,.060,.069),gunmetal,.007)
        box('Buckle cross pin',(sy*.906,y,1.601),(.012,.063,.012),alloy,.003)
        rod('Bed lashing eye',(sy*.844,y,1.372),(sy*.902,y,1.372),.021,gunmetal,12)
strap('Webbing over stacked chests',[(-.873,1.441,1.375),(-.882,1.441,1.60),(-.804,1.441,2.143),(-.768,1.441,2.168),(.755,1.441,2.168),(.794,1.441,2.144),(.882,1.441,1.60),(.873,1.441,1.375)])
for j in (9,29):
    row=tarp_rows[j]; yy=row[0][1]
    pts=[(-.873,yy,1.375),(-.884,yy,1.60)]+[(x*1.009,y,z+.012) for x,y,z in row]+[(.884,yy,1.60),(.873,yy,1.375)]
    strap('Webbing round canvas bundle',pts)
# The high rack and the cab accessory should have distinct silhouettes in the same view.
# Keep the existing display prop rigid and move it as one piece on the cab.
pivot=Vector((0,-.119,1.973))
for ob in list(coll.objects):
    if ob.name.startswith(('Roof pod plinth','Pod base','Roof weapon exterior','Short barrel silhouette','Optic window','Roof accessory runner')):
        bpy.context.view_layer.update()
        transform=(Matrix.Translation((0,-.103,.141 if front_pass else .061)) @ Matrix.Translation(pivot) @
                   Matrix.Diagonal((1.17,1.15,1.24,1)) @ Matrix.Translation(-pivot))
        ob.matrix_world=transform@ob.matrix_world
for sy in (-1,1):
    for yy in (-.54,.09):
        box('Cab rack mounting foot',(sy*.49,yy,2.098 if front_pass else 2.018),(.115,.144,.129),trim,.022)
# Exterior face treatments are part of the static sculpt.
coating=mat('Weathered graphite enclosure',(.056,.061,.060),.52,.53,grain=.26)
covermat=mat('Inset graphite panel',(.079,.080,.074),.46,.54,grain=.22)
for ob in coll.objects:
    if ob.name.startswith(('Roof weapon exterior','Roof pod plinth')):ob.data.materials[0]=coating
for sy in (-1,1):
    x=sy*.279
    silhouette=[(x,-.440,2.355),(x,-.376,2.546),(x,-.307,2.595),(x,-.005,2.595),(x,.016,2.512),(x,-.043,2.391)]
    slab('Bevelled outer cover panel',[(x,y,z+.080) for x,y,z in silhouette] if front_pass else silhouette,(-sy*.016,0,0),covermat,.009)
lens=mat('Dark teal smoked lens',(.055,.136,.144),.56,.23)
for ob in coll.objects:
    if ob.name.startswith('Optic window'):ob.data.materials[0]=lens
# Cosmetic scuffs are concentrated on the utility hardware and lower casings.
rng=random.Random(182)
muds=[]; mudfaces=[]
for sy in (-1,1):
    for j in range(1250):
        y=rng.uniform(nose+.21,tail-.11)
        z=.556+rng.random()**2*.28
        if abs(y-front_axle)<.52 and z<arch_z(y,front_axle)+.08:continue
        if abs(y-rear_axle)<.52 and z<arch_z(y,rear_axle)+.08:continue
        if firewall-.002<y<firewall+.015 or cabend-.012<y<cabend+.042:continue
        x=sy*(door_x(y,z)+.0012)
        le=rng.uniform(.002,.020);h=rng.uniform(.001,.005)
        start=len(muds)
        muds.extend([(x,y,z),(x,y+.37*le,z+h),(x,y+le,z+h*1.35),(x,y+le*.67,z+.05*h)])
        mudfaces.append(tuple(range(start,start+4)))
mesh('Road spray along sills and lower wings',muds,mudfaces,mud)
# Stamped bed floor rises locally over the rear tyres.
remove('Load bed floor','Longitudinal press rib','Inner wheelhouse')
rows=[]
for j in range(99):
    x=(j/49-1)*(width-.107);row=[]
    for k in range(65):
        y=bedstart+(tail-bedstart-.045)*k/64
        shoulder=min(1,max(0,(abs(x)-.49)/.105))
        tub=max(0,arch_z(y,rear_axle)+.030-.833)*shoulder**2*(3-2*shoulder)
        row.append((x,y,.833+tub+.012*((1+cos(x*59))*.5)**3))
    rows.append(row)
sheet('Pressed load floor and wheel tubs',rows,trim,True)
for sy in (-1,1):
    for y in (rack0+.095,rack1-.095):
        box('Deck bearer foot',(sy*.48,y,.891),(.096,.135,.10),dark,.008)
# Blend body colours between the repaired front and retained rear components.
for ob in coll.objects:
    if ob.type in ('CURVE','MESH'):
        for i,material in enumerate(ob.data.materials):
            if material==paint:ob.data.materials[i]=body
for sy in (-1,1):
    y=cabend+.236
    pts=[(sy*(width+.012),y+u,1.092+v) for u,v in rounded(-.079,-.086,.079,.086,.020,.022)]
    line('Recessed fuel flap outline',pts,.0033,seal,True)

if front_pass:
    import runpy
    runpy.run_path(str(ROOT / 'crew_front.py'), init_globals=globals())
