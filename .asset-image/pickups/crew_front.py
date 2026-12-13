"""Enhanced pickup front bodywork. The bonnet, wings and fascia share shoulder stations."""
from bisect import bisect_right

remove('Hexagonal grille','Grille perimeter','Grille blade','Unbadged grille','Swept headlamp','Daytime light',
       'Lower headlamp','Projector lens','Wraparound bumper','Lower air intake','Skid trim','Front bumper corner',
       'Fog lamp','Sculpted nose fascia','Headlight dark','Bright headlamp','Projector reflector','Headlight brow','Side indicator')

def clamp(t):
    return max(0., min(1., t))

def smooth(t):
    t=clamp(t)
    return t*t*(3-2*t)

def interp1(stations, values, x):
    """Monotone cubic interpolation avoids ripples at flat tangencies."""
    if x<=stations[0]: return values[0]
    if x>=stations[-1]: return values[-1]
    i=bisect_right(stations,x)-1
    def slope(k):
        if k==0: return (values[1]-values[0])/(stations[1]-stations[0])
        if k==len(values)-1: return (values[-1]-values[-2])/(stations[-1]-stations[-2])
        a=(values[k]-values[k-1])/(stations[k]-stations[k-1])
        b=(values[k+1]-values[k])/(stations[k+1]-stations[k])
        return 2*a*b/(a+b) if a*b>0 else 0.
    length=stations[i+1]-stations[i]
    t=(x-stations[i])/length
    return (values[i]*(1-smooth(t))+values[i+1]*smooth(t)
            +length*t*(1-t)*((1-t)*slope(i)-t*slope(i+1)))

# s measures distance around the bumper, allowing the lamp tips to turn towards
# the doors while the grille remains almost straight in front elevation.
stations=[0,.46,.63,.78,.99,1.16,1.30,1.42]
plan_x=[0,.46,.628,.77,.907,.959,.983,.993]
plan_y=[-.018,-.013,.001,.040,.120,.221,.350,.455]
wing_z=[.485,.54,.70,.862,.925,1.02,1.065,1.215,1.27]
wing_y=[.276,.278,.292,.310,.359,.570,.617,.741,.758]
def wing_edge_y(z):
    return nose+interp1(wing_z,wing_y,z)
def crown(s):
    return interp1(stations,[1.257,1.253,1.249,1.253,1.269,1.278,1.273,1.265],abs(s))
def front(s,z,depth=0):
    u=abs(s)
    # Open the central mouth while keeping the lamp tips on the existing wing.
    spread=interp1([0,.71,1.42],[0,.148,0],u)
    u+=spread*smooth((z-.84)/.12)
    x=interp1(stations,plan_x,u)
    y=nose+interp1(stations,plan_y,u)
    # Surface normal in plan, directed outwards even at the side return.
    a=max(0,u-.003); b=min(stations[-1],u+.003)
    tangent=Vector((interp1(stations,plan_x,b)-interp1(stations,plan_x,a),
                    interp1(stations,plan_y,b)-interp1(stations,plan_y,a)))
    tangent.normalize()
    rake=interp1([.51,.56,.64,.73,.84,.94,1.04,1.16,1.29],
                 [-.062,.013,.048,.055,.028,-.021,-.021,-.030,-.080],z)
    # The bumper shoulder runs out below the headlight into the wheel opening.
    cheek=smooth((u-.57)/.26)
    fold=interp1([.53,.62,.79,.86,.89,.93,.979,1.04,1.15],[0,.010,.006,.021,.028,.002,-.020,0,0],z)
    offset=(rake+cheek*fold+depth)*(1-.66*smooth((u-1.2)/.22))
    # The shell and the outer wing meet on this swept, dimensioned edge.
    # Below the lamp it turns forward to leave the wheel opening clear.
    y-=tangent.x*offset
    edge_tangent=Vector((plan_x[-1]-plan_x[-2],plan_y[-1]-plan_y[-2])).normalized()
    edge_y=nose+plan_y[-1]-edge_tangent.x*(rake+fold)*.34
    sweep_start=1.24-.394*smooth((z-.89)/.16)
    y+=smooth((u-sweep_start)/(1.42-sweep_start))*(wing_edge_y(z)-edge_y)
    if abs(abs(s)-1.42)<.000001 and not depth:
        y=wing_edge_y(z)
    return Vector(((1 if s>=0 else -1)*(x+tangent.y*offset),y,z))

# Lay continuous quad rings around the four kinds of real openings. Each inner
# edge returns into the shell to seat its grille insert or lamp bowl.
def fillet(poly,amount=.14):
    for _ in range(2):
        poly=[q for i,a in enumerate(poly) for b in [poly[(i+1)%len(poly)]]
              for q in [a.lerp(b,amount),a.lerp(b,1-amount)]]
    return poly

def lamp_station(s,z):
    # The inboard end follows the two sloping sides of the hexagonal grille.
    edge=interp1([.862,.976,1.079,1.211,1.217],[.71,.655,.720,.627,.629],z)
    return math.copysign(abs(s)+(edge-.71)*clamp((1.42-abs(s))/.71),s)

def lamp_point(s,z,depth):
    return front(lamp_station(s,z),z,depth)

def mouth(label, bounds, outline, depth, rim, rim_mat, recess_mat):
    l,r,bot,top=bounds
    rect=[Vector(v) for v in [(l,bot),(r,bot),(r,top),(l,top)]]
    poly=fillet([Vector(v) for v in outline], .06 if label=='Radiator opening' else .14)
    c=sum(poly,Vector((0,0)))/len(poly)
    angles={round(math.atan2(p.y-c.y,p.x-c.x),9) for p in poly+rect}
    angles.update(round(i*tau/120-pi,9) for i in range(120))
    def hit(angle,contour):
        d=Vector((cos(angle),sin(angle)))
        for a,b in zip(contour,contour[1:]+contour[:1]):
            e=b-a; den=d.cross(e)
            if abs(den)<1e-10:continue
            t=(a-c).cross(e)/den; u=(a-c).cross(d)/den
            if t>0 and -.00001<=u<=1.00001:return c+t*d
        raise ValueError(label)
    pairs=[(hit(a,rect),hit(a,poly)) for a in sorted(angles)]
    if label=='Radiator opening':
        for outer,_ in pairs:
            outer.x*=abs(lamp_station(.71,outer.y))/.71
    surface=lamp_point if label=='Swept headlamp' else front
    def ring(name,levels,material):
        rows=[]
        for outer,inner in pairs:
            row=[]
            for t,offset,shrink in levels:
                p=outer.lerp(inner,t).lerp(c,shrink)
                row.append(surface(p.x,p.y,offset))
            rows.append(row)
        sheet(name,rows+[rows[0]],material,True)
    ring(label+' painted shoulder',[(t,0,0) for t in (0,.16,.32,.48,.64,.80,.92,1)],body)
    ring(label+' folded lip',[(1,0,0),(1,.007,.014),(1,.006,rim),(1,-.002,rim+.01)],rim_mat)
    ring(label+' recessed walls',[(1,-.002,rim+.01),(1,-depth*.56,rim+.055),(1,-depth,rim+.09)],recess_mat)
    ring(label+' inset back',[(1,-depth,rim+.09),(1,-depth,.55),(1,-depth,.99),(1,-depth,1)],recess_mat)

smax=1.42
upper_bottom=.862
mid_top=1.217
g=[(-.705,1.079),(-.615,1.211),(.615,1.211),(.705,1.079),(.568,.884),(-.568,.884)]
mouth('Radiator opening',(-.71,.71,upper_bottom,mid_top),g,.069,.074,alloy,black)
silver=mat('Brushed bumper guard',(.29,.267,.225),.69,.44)
def strip(name,coords,matl):
    sheet(name,[[front(s,z,d) for s,z,d in row] for row in coords],matl,True)
for z,half in [(1.011,.602),(1.13,.626)]:
    strip('Contoured grille blade', [[(s,z+dz,d) for dz,d in [(-.023,-.018),(-.014,.001),(.006,.007),(.022,-.009)]]
                                 for s in [half*(i/32-1) for i in range(65)]],alloy)
badge=box('Oval grille badge',(0,front(0,1.073,-.006).y,1.073),(.224,.042,.097),gunmetal,.035)
# One inset mesh for the fine grille backing.
verts=[];faces=[]
for j in range(9):
    z=.918+j*.0325
    for i in range(-20,21):
        s=(i+(j%2)*.5)*.030
        if abs(s)>.49+.117*sin((z-.886)*pi/.328):continue
        n=len(verts)
        for radius in (.018,.014):
            for k in range(6):
                a=k*pi/3+pi/6
                verts.append(front(s+radius*cos(a),z+radius*sin(a),-.051))
        faces.extend((n+k,n+(k+1)%6,n+6+(k+1)%6,n+6+k) for k in range(6))
mesh('Dark radiator honeycomb',verts,faces,trim)
chrome=mat('Headlight metal reflector',(.63,.66,.65),.85,.19)
optic=mat('Projector smoked centre',(.105,.124,.132),.58,.19)
def lens_bowl(name,s,z,rx,rz,levels,material):
    rows=[]
    for j in range(65):
        a=tau*j/64
        rows.append([front(s+rx*r*cos(a),z+rz*r*sin(a),d) for r,d in levels])
    sheet(name,rows,material,True)
# A faceted inner reflector, round projector and amber corner share one raked lens.
lamp_poly=[(.716,1.201),(.848,1.211),(1.350,1.213),(1.404,1.201),
           (1.405,1.179),(1.318,1.100),(1.220,1.048),(1.087,1.025),
           (.738,.984),(.717,.987),(.720,1.078)]
cover=mat('Clear headlamp polycarbonate',(.85,.91,.94),.04,.105)
nodes=cover.node_tree.nodes; links=cover.node_tree.links
trans=nodes.new('ShaderNodeBsdfTransparent')
mix_shader=nodes.new('ShaderNodeMixShader')
mix_shader.inputs[0].default_value=.045
links.new(trans.outputs[0],mix_shader.inputs[1])
links.new(nodes['Principled BSDF'].outputs[0],mix_shader.inputs[2])
links.new(mix_shader.outputs[0],nodes['Material Output'].inputs['Surface'])
reflector=mat('Lamp reflector satin chrome',(.54,.57,.60),.83,.245)
corner_amber=mat('Fluted amber indicator lens',(.67,.201,.029),.32,.22)
def lamp_strip(name,outline,material,sign,depth):
    # Sample the perimeter and interior so the strip follows the curved wing.
    pts=[Vector(p) for p in outline]
    centre=sum(pts,Vector((0,0)))/len(pts)
    contour=[]
    for a,b in zip(pts,pts[1:]+pts[:1]):
        steps=max(3,math.ceil((b-a).length/.017))
        contour.extend(a.lerp(b,j/steps) for j in range(steps))
    rows=[[lamp_point(sign*q.x,q.y,depth) for t in (0,.2,.4,.6,.8,1)
           for q in [p.lerp(centre,t)]] for p in contour+[contour[0]]]
    sheet(name,rows,material,True)

for sign in (-1,1):
    mouth('Swept headlamp',tuple(sorted((sign*.71,sign*smax)))+(upper_bottom,mid_top),
          [(sign*s,z) for s,z in lamp_poly],.049,.043,seal,insert)
    # Elliptical loops compensate for the distorted longitudinal parameter so
    # the outer projector reads as round through the swept cover.
    def optic_rings(name,levels,material):
        rows=[]
        for j in range(73):
            a=j*tau/72
            rows.append([lamp_point(sign*(1.100+r*.064*cos(a)),1.112+r*.064*sin(a),depth)
                         for r,depth in levels])
        sheet(name,rows,material,True)
    optic_rings('Projector reflector bowl',[(1.18,-.042),(1.13,-.015),(1.01,-.008),(.88,-.015),(.68,-.033)],reflector)
    optic_rings('Main headlamp projector',[(.82,-.020),(.71,-.007),(.42,.003),(.01,.005)],optic)
    # Individual reflecting facets make the inner lamp read as a trapezoid.
    inner=[(.766,1.139),(.972,1.160),(1.000,1.129),(.939,1.066),(.767,1.045)]
    axis=Vector((.874,1.102))
    for j,p in enumerate(inner):
        v=Vector(p); w=Vector(inner[(j+1)%len(inner)])
        for k in range(4):
            a=v.lerp(w,k/4);b=v.lerp(w,(k+1)/4)
            rows=[[lamp_point(sign*q.x,q.y,d) for ratio,d in [(0,-.012),(.31,-.023),(.77,-.043)]
                   for q in [pt.lerp(axis,ratio)]] for pt in (a,b)]
            sheet('Faceted inner beam reflector',rows,chrome if k%2==0 else reflector)
    lamp_strip('Inner beam bulb shield',[(.821,1.081),(.838,1.106),(.883,1.126),(.909,1.127),
               (.897,1.111),(.852,1.085)],chrome,sign,-.017)
    lamp_strip('Continuous upper light guide',[(.741,1.183),(.984,1.199),(1.365,1.198),(1.341,1.175),(.990,1.180),(.757,1.157)],lamp,sign,-.003)
    lamp_strip('Lower headlamp light guide',[(.748,1.029),(.947,1.054),(1.013,1.041),(.902,1.021),(.751,1.005)],lamp,sign,-.007)
    lamp_strip('Chrome outer separator',[(1.191,1.064),(1.233,1.072),(1.309,1.170),(1.279,1.171)],chrome,sign,-.004)
    lamp_strip('Swept amber side marker',[(1.235,1.080),(1.302,1.105),(1.371,1.175),(1.293,1.168)],corner_amber,sign,-.002)
    for j in range(6):
        t=(j+.35)/6
        line('Amber lens flute',[lamp_point(sign*s,z,-.001) for s,z in
             [(1.244+.050*t,1.088+.021*t),(1.296+.066*t,1.164+.005*t)]],.0015,amber)
    lamp_strip('One-piece swept lamp cover',[(v.x,v.y) for v in fillet([Vector(v) for v in lamp_poly])],cover,sign,.007)
# Stations measured along one half of the bumper. The intake, slanted fog-light
# recess and side return share vertices with the painted faces around them.
# Each station is (distance around nose, height, outward offset from fascia).
rows_bumper=[
    [(0,.485,.014),(.42,.485,.014),(.75,.499,.010),(.90,.508,.011),(1.21,.513,.006),(1.32,.528,-.003),(1.42,.553,0)],
    [(0,.527,.055),(.42,.527,.055),(.721,.538,.054),(.917,.549,.061),(1.234,.551,.053),(1.337,.560,.039),(1.42,.579,0)],
    [(0,.609,.087),(.42,.610,.087),(.690,.617,.087),(.914,.623,.085),(1.233,.627,.081),(1.341,.642,.069),(1.42,.657,0)],
    [(0,.781,.032),(.42,.781,.032),(.580,.780,.030),(.793,.809,.055),(1.230,.829,.057),(1.35,.834,.034),(1.42,.833,0)],
    [(0,.806,.065),(.42,.806,.065),(.593,.809,.065),(.768,.841,.077),(1.237,.855,.075),(1.349,.852,.048),(1.42,.847,0)],
    [(0,.862,0),(.42,.862,0),(.601,.862,0),(.771,.862,0),(1.237,.862,0),(1.350,.862,0),(1.42,.862,0)]
]

# Shallow return under the grille, steeper facets beside the fog pockets.
# Leave room below the intake for the metal apron to turn under the truck.
for idx,row in enumerate(rows_bumper):
    for j,(s,z,d) in enumerate(row):
        central=1-smooth((s-.64)/.32)
        if idx==2:
            z+=.029*central
        elif idx==3:
            z-=.018*central
        if idx in (2,3,4):
            d*=.39+.29*smooth((s-.62)/.44)
        row[j]=(s,z,d)

def ruled_patch(name,corners,material):
    # Broad stamped planes have separate normals at each designed fold.
    a,b,c,d=corners
    steps=max(2,math.ceil(abs(b[0]-a[0])/.035))
    grid=[]
    for k in range(steps+1):
        t=k/steps
        bottom=Vector(a).lerp(Vector(b),t)
        top=Vector(d).lerp(Vector(c),t)
        grid.append([front(*bottom.lerp(top,v)) for v in (0,.25,.5,.75,1)])
    sheet(name,grid,material,True)

for sign in (-1,1):
    for row in range(len(rows_bumper)-1):
        for col in range(len(rows_bumper[0])-1):
            if row==2 and col in (0,1,3):
                continue
            corners=[rows_bumper[i][j] for i,j in
                     [(row,col),(row,col+1),(row+1,col+1),(row+1,col)]]
            ruled_patch('Pressed bumper facet',[(sign*s,z,d) for s,z,d in corners],body)

def recessed_opening(name,outline,centre,inner_bevel,depth):
    # Ring faces follow the same boundary as the surrounding bumper skin.
    for a,b in zip(outline,outline[1:]+outline[:1]):
        def inset(p,frac,back):
            s,z,d=p
            return (s+(centre[0]-s)*frac,z+(centre[1]-z)*frac,d-back)
        for f0,f1,d0,d1,m in [(0,.055,0,.003,trim),(.055,inner_bevel,.003,depth,insert)]:
            ruled_patch(name+' bevel',[inset(a,f0,d0),inset(b,f0,d0),inset(b,f1,d1),inset(a,f1,d1)],m)
        ruled_patch(name+' dark insert',[inset(a,inner_bevel,depth),inset(b,inner_bevel,depth),
                                         inset(b,1,depth+.004),inset(a,1,depth+.004)],black)

intake=[(-s,z,d) for s,z,d in reversed(rows_bumper[2][1:3])]+rows_bumper[2][:3]
intake+=list(reversed(rows_bumper[3][:3]))+[(-s,z,d) for s,z,d in rows_bumper[3][1:3]]
recessed_opening('Lower air intake',intake,(0,.693),.12,.065)
for z in (.676,.723):
    strip('Lower intake slat',[[(s,z-.009,.004),(s,z+.003,.018)] for s in [.57*(i/36-1) for i in range(73)]],trim)
for s in (-.47,-.31,-.155,0,.155,.31,.47):
    line('Intake vertical vane',[front(s,z,d) for z,d in [(.649,.022),(.703,.012),(.757,.002)]],.006,trim)

for sign in (-1,1):
    pts=[rows_bumper[r][c] for r,c in [(2,3),(2,4),(3,4),(3,3)]]
    recessed_opening('Fog lamp pocket',[(sign*s,z,d) for s,z,d in pts],(sign*1.039,.725),.22,.084)
    lens_bowl('Fog light reflector',sign*1.089,.729,.075,.064,[(1.03,-.047),(1.03,-.011),(.88,.002),(.75,0),(.55,-.018)],chrome)
    lens_bowl('Fog light glass',sign*1.089,.729,.075,.064,[(.65,-.010),(.49,0),(.001,.009)],optic)

# The guard projects below the intake and folds down at both outer corners.
guard_rows=[
    [(0,.638,.045),(.44,.638,.045),(.646,.638,.045),(.704,.604,.050)],
    [(0,.626,.064),(.44,.626,.064),(.657,.626,.064),(.715,.590,.065)],
    [(0,.516,.090),(.445,.516,.090),(.681,.523,.087),(.779,.526,.079)],
    [(0,.490,.046),(.445,.490,.046),(.682,.497,.044),(.768,.506,.035)]
]
for sign in (-1,1):
    for row in range(len(guard_rows)-1):
        for col in range(len(guard_rows[0])-1):
            corners=[guard_rows[i][j] for i,j in [(row,col),(row,col+1),(row+1,col+1),(row+1,col)]]
            ruled_patch('Folded skid plate',[(sign*s,z,d) for s,z,d in corners],silver)
for x in (-.46,0,.46):
    ruled_patch('Skid plate stamped depression',[(x-.114,.576,.084),(x+.112,.576,.084),(x+.128,.533,.095),(x-.089,.533,.095)],gunmetal)
def hood_surface(s,t):
    sign=-1 if s<0 else 1
    u=abs(s)/smax
    start=front(s,crown(s))
    # End the hood at the cowl, ahead of the base of the A-pillars.
    xe=sign*interp1([0,.40,.64,.80,1],[0,.411,.690,.838,.977],u)
    end_z=interp1([0,.40,.64,.80,1],[1.333,1.337,1.352,1.321,1.283],u)
    x=start.x*(1-t)+xe*t
    y=start.y*(1-t)+(firewall+.036-.034*u**4)*t
    # A common fore-aft crown keeps the side of the bonnet from rising over
    # the wheel. The wing has a shallow roll of its own along the outer edge.
    z=start.z*(1-t)+end_z*t
    z+=.016*sin(pi*t)*(1-u*u)
    z+=.017*sin(pi*t)**2*exp(-((u-.52)/.13)**2)
    return Vector((x,y,z))
def seam_station(t):
    return 1.13+.025*smooth(t)
for sign in (-1,1):
    rows=[]
    for j in range(29):
        s=sign*smax*j/28
        rows.append([front(s,mid_top+(crown(s)-mid_top)*k/6) for k in range(7)])
    sheet('Front header below bonnet',rows,body,True)
    for is_wing in (False,True):
        rows=[]
        for j in range(65):
            t=j/64;seam=seam_station(t)
            a,b=(seam+.005,smax) if is_wing else (0,seam-.005)
            rows.append([hood_surface(sign*(a+(b-a)*k/40),t) for k in range(41)])
        sheet('Upper wing pressing' if is_wing else 'Crowned bonnet pressing',rows,body,True)
    channel=[]
    for j in range(65):
        t=j/64; seam=seam_station(t)
        left=hood_surface(sign*(seam-.005),t)
        right=hood_surface(sign*(seam+.005),t)
        channel.append([left,left-Vector((0,0,.005)),right-Vector((0,0,.005)),right])
    sheet('Recessed bonnet shut line',channel,seal)
# The bonnet hem is visible across the grille and turns along the tops of the lamps.
for sign in (-1,1):
    line('Rolled bonnet leading edge', [front(sign*(seam_station(0)*j/40),crown(seam_station(0)*j/40)-.005,.003) for j in range(41)],.0045,seal)
    line('Wing pressing above light', [front(sign*(.675+.721*j/48),1.216+.003*j/48,.003) for j in range(49)],.0038,seal)
# Rebuild the outer front quarters all the way around the arches. The aft
# foot of each arch extends behind the door's leading edge on this wheelbase.
for ob in list(coll.objects):
    if ob.name.startswith(('Sculpted fender','Graphite moulded wheel arch flare','Inner fender liner','Wheelhouse shield')):
        if max((ob.matrix_world@v.co).y for v in ob.data.vertices)<0:bpy.data.objects.remove(ob,do_unlink=True)
arch_half=.531
def front_arch_height(y):
    # The tyre sits inside a rounded cut-out, with straight feet at sill height.
    u=min(1,abs(y-front_axle)/arch_half)
    return max(.53,.467+.495*sqrt(max(0,1-u*u)))

arch_cladding=mat('Graphite wheel arch cladding',(.105,.093,.080),.19,.62,
                  [(.23,(.045,.045,.044)),(.76,(.118,.109,.097))],29,.21)
for sign in (-1,1):
    rows=[];liners=[]
    # Vertical sections: below the lamp the top edge follows its swept return.
    # Behind the lamp it joins the bonnet edge. The arch cut-out is independent.
    start=wing_edge_y(.51)
    top_edge=hood_surface(sign*smax,0)
    end=front_axle+arch_half+.012
    ys=sorted({start+(end-start)*j/160 for j in range(161)} |
              {front_axle+arch_half*cos(j*pi/112) for j in range(113) if start<front_axle+arch_half*cos(j*pi/112)<end} |
              {top_edge.y,firewall,wing_edge_y(front_arch_height(start))})
    for y in ys:
        lo=front_arch_height(y)
        if y<top_edge.y:
            low,high=.51,crown(smax)
            for _ in range(26):
                mid=(low+high)/2
                if wing_edge_y(mid)<y:
                    low=mid
                else:
                    high=mid
            upper=front(sign*smax,high)
            lo=min(lo,high)
        else:
            t=clamp((y-top_edge.y)/(firewall+.002-top_edge.y))
            upper=hood_surface(sign*smax,t)
        top=upper.z
        if y>firewall:
            top=lo+(top-lo)*(1-smooth((y-firewall)/.145))
        puff=exp(-((y-front_axle)/.49)**4)
        x=1.003+.016*puff
        row=[]
        for xx,v in [(x-.015,0),(x,.06),(x+.006,.20),(x+.001,.37),(x-.012,.55),
                     (x-.022,.73),(abs(upper.x)+.001,.94),(abs(upper.x),1)]:
            z=lo+(top-lo)*v
            # Blend the bumper return into the wing on the common boundary.
            boundary=front(sign*smax,z)
            blend=1-smooth(max(0,y-boundary.y)/.11)
            xx=xx*(1-blend)+abs(boundary.x)*blend
            row.append((sign*xx,y,z))
        rows.append(row)
    sheet('Front wheel arch and outer wing',rows,body,True)
    trim_face=[];painted_flare=[];rim_edge=[]
    # Derive each ring from the same arch normal. The painted shoulder, crease,
    # textured cladding and liner follow one uninterrupted outline on both sides.
    for j in range(113):
        a=j*pi/112
        ny,nz=-cos(a),sin(a)
        y=front_axle-arch_half*cos(a)
        z=front_arch_height(y)
        x=1.003+.016*exp(-((y-front_axle)/.49)**4)
        def arch_point(d,dx):
            return Vector((sign*(x+dx),y+d*ny,z+d*nz))
        trim_face.append([arch_point(d,dx) for d,dx in
                         [(-.005,-.017),(0,.018),(.008,.029),(.057,.033),(.084,.028)]])
        painted_flare.append([arch_point(d,dx) for d,dx in
                         [(.084,.028),(.090,.025),(.100,.019),(.110,.008),(.120,-.009)]])
        rim_edge.append(arch_point(.085,.029))
        liners.append([arch_point(0,-.013),Vector((sign*.628,y,z-.006))])
    sheet('Front arch textured lip',trim_face,arch_cladding,True)
    sheet('Pressed shoulder around front wheel',painted_flare,body,True)
    line('Crease above front arch cladding',rim_edge,.0028,seal)
    sheet('Front wheel arch liner',liners,black,True)
    slab('Front inner wheel shield',[r[-1] for r in liners],(-sign*.01,0,0),black)
# Trim the aft inside corner of the cab pressing where the wheelhouse continues
# behind the leading door seam.
for ob in coll.objects:
    if ob.type=='MESH' and ob.name.startswith('Crew cab door pressings'):
        for v in ob.data.vertices:
            if firewall<v.co.y<front_axle+arch_half and v.co.z<front_arch_height(v.co.y):
                v.co.z=front_arch_height(v.co.y)
# Lift the front beltline into the base of the glasshouse and rake the screen.
# The deformation is continuous through adjacent panels, trim and glazing.
def reshape(p):
    x,y,z=p
    belt=interp1([.48,.72,1.,1.30,1.53,1.94],[0,.025,.092,.137,.098,0],z)
    influence=1-smooth((y-firewall-.02)/1.42)
    # Carry the cowl height along the shoulder across both doors. The front-only
    # lift previously faded out at the B pillar and hollowed the window sill.
    if firewall<y<=cabend+.001 and z>.75:
        influence+=(1-influence)*smooth((z-.75)/.49)
    # At the bonnet's rear the cowl and bottom of the windshield move together.
    cowl=exp(-((y-firewall-.035)/.45)**4)*(1-smooth((z-1.70)/.24))
    return Vector((x,y-.101*cowl*smooth((z-1.08)/.25),z+belt*influence-.067*smooth((1.6-z)/.24)*smooth((z-.88)/.33)*smooth((firewall-y)/1.04)))
bpy.context.view_layer.update()
for ob in coll.objects:
    if ob.type not in {'MESH','CURVE'} or ob.parent!=root:continue
    world=ob.matrix_world.copy(); inv=world.inverted_safe()
    if ob.type=='MESH':
        for v in ob.data.vertices:
            p=world@v.co
            if p.y<=cabend+.001 and .48<p.z<1.94:v.co=inv@reshape(p)
    else:
        for spline in ob.data.splines:
            for knot in spline.points:
                p=world@knot.co.xyz
                if p.y<=cabend+.001 and .48<p.z<1.94:knot.co=(*(inv@reshape(p)),knot.co.w)

# Draw the diagonal panel joint on the finished pressing. Cast onto the surface
# so the seam follows the compound curve from the lamp down to the arch.
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update()
depsgraph=bpy.context.evaluated_depsgraph_get()
for sign in (-1,1):
    panels=[o for o in coll.objects if o.type=='MESH'
            and o.name.startswith(('Front wheel arch and outer wing','Pressed shoulder around front wheel',
                                   'Swept headlamp painted shoulder','Front arch textured lip'))
            and o.data.vertices[0].co.x*sign>0]
    surfaces=[BVHTree.FromObject(o,depsgraph) for o in panels]
    lamp_edge=reshape(lamp_point(sign*1.214,1.045,0))
    angle=.864
    arch_edge=reshape(Vector((sign*1.05,front_axle-(arch_half+.082)*cos(angle),.467+(.495+.082)*sin(angle))))
    joint=[]
    for j in range(49):
        p=lamp_edge.lerp(arch_edge,j/48)
        hits=[tree.ray_cast(Vector((sign*2,p.y,p.z)),Vector((-sign,0,0)),1.4)[0] for tree in surfaces]
        visible=[hit for hit in hits if hit is not None]
        if visible:
            q=max(visible,key=lambda hit:sign*hit.x).copy()
            q.x+=sign*.0018
            joint.append(q)
    if len(joint)>1:
        line('Front bumper panel joint',joint,.0028,seal)

finish_node=body.node_tree.nodes['Principled BSDF']
finish_node.inputs['Coat Weight'].default_value=.15
finish_node.inputs['Roughness'].default_value=.43
for node in body.node_tree.nodes:
    if node.type=='BUMP':
        node.inputs['Distance'].default_value=.003
for pivot in coll.objects:
    if pivot.name.endswith('wheel pivot'):
        pivot.scale*=1.047
        pivot.location.z*=1.047
        pivot.location.x+=.035 if pivot.location.x>0 else -.035
