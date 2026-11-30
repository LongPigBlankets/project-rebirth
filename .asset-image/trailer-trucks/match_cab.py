# Replace the cab pressings with continuous faired panels and cut-outs.
for ob in list(tractor.children):
    keep=(' axle','Wheel','Frame crossmember','Ladder frame','Axle housing','Air spring')
    if ob.type=='EMPTY' or any(k.lower() in ob.name.lower() for k in keep):
        if ob.type=='EMPTY' or ob.name.startswith(('Frame crossmember','Ladder frame','Axle housing','Air spring')):continue
    bpy.data.objects.remove(ob,do_unlink=True)
# Concept is used as sampled surface colour on individual 3D panels. Glass,
# panel depth, seams, apertures, reflectors, hinges and rubber are geometry.
reference=bpy.data.images.load(str(BASE/'concepts/flatbed-regular-v1.png'),check_existing=True)
reference.pack()
def sample_finish(name,metal,rough):
    m=bpy.data.materials.new(name);m.use_nodes=True
    tree=m.node_tree;bs=tree.nodes.get('Principled BSDF')
    im=tree.nodes.new('ShaderNodeTexImage');im.image=reference;im.extension='EXTEND'
    tree.links.new(im.outputs['Color'],bs.inputs['Base Color'])
    bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    return m
blue_panel=sample_finish('Petrol enamel | traced cab panels',.24,.54)
impact_skin=sample_finish('Impact moulding | abraded surface',.13,.60)
lens_skin=sample_finish('Optical reflector face',.42,.25)
rim_skin=sample_finish('Pressed steel and rim dirt',.54,.51)
deck_skin=sample_finish('Deck timber | weathered plank faces',.02,.79)
head_skin=sample_finish('Galvanised bulkhead | oxide and rubs',.48,.57)
# The approved picture has its original fittings photographed into the panel
# colour. Sample adjacent bare metal in those small footprints so fittings
# show only once when the wider lamps and movable mirror carrier are modelled.
def clear_photographed_fittings(material,patches):
    nt=material.node_tree
    original=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
    result=original.outputs['Color']
    uv=nt.nodes.new('ShaderNodeTexCoord').outputs['UV']
    for x,y,rx,ry,dx,dy in patches:
        centre=nt.nodes.new('ShaderNodeVectorMath');centre.operation='SUBTRACT'
        nt.links.new(uv,centre.inputs[0]);centre.inputs[1].default_value=(x/2048,1-y/683,0)
        scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY'
        nt.links.new(centre.outputs[0],scale.inputs[0]);scale.inputs[1].default_value=(2048/rx,683/ry,0)
        metric=nt.nodes.new('ShaderNodeVectorMath');metric.operation='LENGTH'
        nt.links.new(scale.outputs[0],metric.inputs[0])
        feather=nt.nodes.new('ShaderNodeMapRange');feather.interpolation_type='SMOOTHERSTEP'
        nt.links.new(metric.outputs['Value'],feather.inputs['Value'])
        for label,value in [('From Min',.87),('From Max',1.18),('To Min',1),('To Max',0)]:
            feather.inputs[label].default_value=value
        offset=nt.nodes.new('ShaderNodeVectorMath');offset.operation='ADD'
        nt.links.new(uv,offset.inputs[0]);offset.inputs[1].default_value=(dx/2048,-dy/683,0)
        clone=nt.nodes.new('ShaderNodeTexImage');clone.image=original.image
        nt.links.new(offset.outputs[0],clone.inputs['Vector'])
        blend=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(feather.outputs[0],blend.inputs[0])
        nt.links.new(result,blend.inputs[1]);nt.links.new(clone.outputs['Color'],blend.inputs[2])
        result=blend.outputs[0]
    nt.links.new(result,nt.nodes.get('Principled BSDF').inputs['Base Color'])
clear_photographed_fittings(blue_panel,[(305,302,26,19,45,17),(313,150,24,12,106,-7)])
clear_photographed_fittings(impact_skin,[(229,499,45,25,0,-38),(51,467,16,24,43,15)])
def textured(name,verts,polys,image_pts,m,thickness=0):
    ob=mesh(name,verts,polys,m)
    uv=ob.data.uv_layers.new(name='Panel colour')
    for loop in ob.data.loops:
        u,v=image_pts[loop.vertex_index];uv.data[loop.index].uv=(u/2048,1-v/683)
    if thickness:
        mod=ob.modifiers.new('Folded sheet return','SOLIDIFY');mod.thickness=thickness
    return ob
def interp(z,rows):
    if z<=rows[0][0]:return rows[0][1:]
    for a,b in zip(rows,rows[1:]):
        if z<=b[0]:
            t=(z-a[0])/(b[0]-a[0]);return tuple(x+(y-x)*t for x,y in zip(a[1:],b[1:]))
    return rows[-1][1:]
# Each row describes an elevation of the stamped front, from the tucked
# bottom lip up to the laid-back glass. Positive depth is towards the driver.
nose_sections=[
    # z, half-width, centre depth, corner sweep, grille half-width, cheek projection
    (.31,1.126,.071,.173,.51,0),(.345,1.173,.012,.176,.53,.013),
    (.405,1.205,-.039,.181,.55,.025),(.49,1.226,-.052,.186,.564,.028),
    (.54,1.231,-.054,.187,.571,.024),(.58,1.232,-.048,.185,.576,.021),
    (.795,1.236,-.054,.180,.64,.022),(.82,1.236,-.058,.180,.645,.024),
    (1.08,1.239,-.057,.177,.653,.027),(1.13,1.237,-.063,.174,.66,.022),
    (1.182,1.223,-.028,.173,.666,.012),(1.21,1.196,.036,.17,.671,0),
    (1.27,1.195,.040,.17,.680,0),(1.305,1.213,-.018,.178,.69,.052),
    (1.34,1.213,-.014,.18,.70,.061),(1.60,1.211,-.004,.18,.758,.053),
    (1.77,1.209,.019,.183,.791,.043),(1.83,1.201,.025,.184,.792,.025),
    (2.18,1.196,.066,.193,.78,0),(2.255,1.188,.073,.203,.77,0),
    (2.39,1.172,.092,.208,.77,0),(3.36,1.141,.311,.192,.75,0),
    (3.48,1.144,.331,.186,.75,0)]
# In this coordinate system +/- .60 follows the grille rim at every height.
def nose_point(t,z,depth=0):
    half,centre,sweep,grille,cheek=interp(z,nose_sections)
    a=abs(t)
    x=interp(a,[(0,0),(.60,grille),(.736,.732*half),(.955,.956*half),(1,half)])[0]
    knuckle=max(0,min(1,(a-.60)/.105))
    knuckle=knuckle*knuckle*(3-2*knuckle)
    runout=max(0,min(1,(a-.90)/.10))
    relief=cheek*knuckle*(1-.72*runout)
    y=centre+sweep*(.17*a*a+.83*a**5)-relief
    return V((math.copysign(x,t),y+depth,z))
def face(u,z,offset=0):
    return nose_point(2*u-1,z,offset)
# Sample the photographed skin on each pressing separately so the outlines
# of the grilles, lenses and blue cheeks follow their real openings.
colour_rows=[
    # z, outer left, left grille edge, right grille edge, outer right, y left, y right
    (.31,53,79,177,267,555,591),(.345,46,77,180,273,554,590),
    (.405,43,77,179,276,547,582),(.49,42,79,178,276,532,570),
    (.54,42,83,175,276,526,563),(.58,42,86,176,276,522,555),
    (.795,42,76,186,277,486,529),(.82,43,76,187,277,482,526),
    (1.08,44,86,188,277,450,484),(1.13,44,80,194,277,444,475),
    (1.182,45,78,197,276,437,468),(1.21,48,77,197,274,433,461),
    (1.27,50,77,199,273,424,451),(1.305,48,75,199,274,420,445),
    (1.34,48,75,200,274,415,441),(1.60,48,72,202,274,383,410),
    (1.77,48,69,204,274,361,391),(1.83,49,69,204,274,354,383),
    (2.18,54,69,211,271,302,327),(2.255,55,72,216,269,294,316),
    (2.39,60,75,219,267,268,291),(3.36,82,101,233,276,132,144),
    (3.48,85,102,235,280,117,130)]
def nose_uv(u,z):
    t=2*u-1
    l,lg,rg,r,y0,y1=interp(z,colour_rows)
    mid=(lg+rg)*.5
    px=interp(t,[(-1,l),(-.955,l+1.4),(-.736,l+(lg-l)*.63),(-.60,lg),(0,mid),(.60,rg),(.736,rg+.12*(r-rg)),(.955,r-.19*(r-rg)),(1,r)])[0]
    return (px,y0+(y1-y0)*(px-l)/(r-l))
def patch(name,coords,material,dep=0):
    return textured(name,[nose_point(t,z,dep) for t,z in coords],[tuple(range(len(coords)))],[nose_uv((t+1)/2,z) for t,z in coords],material,.006)
ts=[-1,-.98,-.955,-.92,-.835,-.736,-.68,-.64,-.60,-.56,-.42,-.2,0,.2,.42,.56,.60,.64,.68,.736,.835,.92,.955,.98,1]
lamp_inner,lamp_outer=.650,.981
lamp_bottom,lamp_top=.854,1.054
ts=sorted(set(ts+[-lamp_outer,-lamp_inner,lamp_inner,lamp_outer]))
zs=sorted([r[0] for r in nose_sections if r[0]<=2.255]+[lamp_bottom,lamp_top])
verts=[nose_point(t,z) for z in zs for t in ts]
uv=[nose_uv((t+1)/2,z) for z in zs for t in ts]
fs=[];indices=[]
for iz,(low,high) in enumerate(zip(zs,zs[1:])):
    z=(low+high)/2
    for j,(left,right) in enumerate(zip(ts,ts[1:])):
        t=abs((left+right)/2)
        if t<.60 and (.58<z<.795 or 1.08<z<1.77):continue
        if lamp_inner<t<lamp_outer and lamp_bottom<z<lamp_top:continue
        if right<=-.92 and left>=-.98 and 1.34<z<1.83:continue
        k=iz*len(ts)+j
        fs.append((k,k+1,k+1+len(ts),k+len(ts)))
        indices.append(int(z>1.305))
ob=textured('Pressed cab face and contoured lower bumper',verts,fs,uv,impact_skin,.018)
ob.data.materials.append(blue_panel)
for poly,i in zip(ob.data.polygons,indices):poly.material_index=i;poly.use_smooth=True
# Radiators sit behind a tapered opening and a folded lip. A continuous
# perforated screen catches light between the horizontal shutter blades.
def intake(name,a,b,low,high,material,depth,slats=(),screen=True):
    dz=min(.032,(high-low)*.11);dt=min(.014,(b-a)*.12)
    outline=[(a,low+dz),(a+dt,low),(b-dt,low),(b,low+dz),(b,high-dz),(b-dt,high),(a+dt,high),(a,high-dz)]
    ringv=[];frames=[]
    for inset,offset in [(0,-.003),(.025,.018),(.056,depth)]:
        for t,z in outline:
            tt=t+((a+b)*.5-t)*inset;zz=z+((low+high)*.5-z)*inset
            ringv.append(nose_point(tt,zz,offset))
    for layer in range(2):
        for j in range(8):
            k=layer*8+j;n=layer*8+(j+1)%8
            frames.append((k,n,n+8,k+8))
    mesh(name+' | folded opening',ringv,frames,material,.005)
    mesh(name+' | inset core',ringv[-8:],[tuple(range(8))],dark)
    if screen:
        # Repeated pressed apertures on a shallow backing behind the bars.
        vv=[];ff=[]
        z=low+.025;row=0
        while z<high-.018:
            t=a+.017+(row%2)*.014
            while t<b-.013:
                k=len(vv)
                for radius in (1,.70):
                    for i in range(6):
                        angle=i*math.tau/6
                        vv.append(nose_point(t+.0147*radius*math.cos(angle),z+.0160*radius*math.sin(angle),depth-.009))
                for i in range(6):ff.append((k+i,k+(i+1)%6,k+6+(i+1)%6,k+6+i))
                t+=.030
            row+=1;z+=.0245
        mesh(name+' | expanded radiator screen',vv,ff,core_steel)
    for mid in slats:
        profile=[(-.047,.016),(-.026,-.004),(.026,-.009),(.043,.005)]
        verts=[nose_point(a+(b-a)*j/20,mid+h,d) for h,d in profile for j in range(21)]
        faces=[(k,k+1,k+22,k+21) for k in range(3*21) if k%21<20]
        ob=mesh(name+' | shaped crossbar',verts,faces,lip_metal,.003)
        for p in ob.data.polygons:p.use_smooth=True
core_steel=weather('Oxidised radiator screen',(.16,.151,.136),.42,.58,10)
lip_metal=weather('Graphite impact mouldings',(.123,.116,.107),.24,.54,17,(.115,.094,.073))
intake('Tapered upper grille',-.60,.60,1.08,1.77,lip_metal,.063,(1.245,1.435,1.61))
intake('Lower bumper intake',-.60,.60,.58,.795,lip_metal,.058)
headlamp_glass=sample_finish('Clear fluted headlamp cover',.28,.19)
nt=headlamp_glass.node_tree
clear=nt.nodes.new('ShaderNodeBsdfTransparent')
mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.34
nt.links.new(nt.nodes.get('Principled BSDF').outputs[0],mix.inputs[1])
nt.links.new(clear.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
# Light penetrating the clear cover also returns off the pale reflector cups.
optic_surface=nt.nodes.get('Principled BSDF')
nt.links.new(next(n for n in nt.nodes if n.type=='TEX_IMAGE').outputs['Color'],optic_surface.inputs['Emission Color'])
optic_surface.inputs['Emission Strength'].default_value=.28
for s in [-1,1]:
    a,b=sorted((s*.92,s*.98))
    if s<0:intake('Cab ventilation slot',a,b,1.34,1.83,darkpaint,.044,(),False)
    a,b=sorted((s*lamp_inner,s*lamp_outer))
    intake('Inlaid headlamp pocket',a,b,lamp_bottom,lamp_top,lip_metal,.068,screen=False)
    def lamp_pt(u,v,d):
        t=lamp_inner+.007+u*(lamp_outer-lamp_inner-.014)
        t+=.012*(1-v)*(1-u)
        return nose_point(s*t,lamp_bottom+.007+(lamp_top-lamp_bottom-.014)*v,d)
    # Horizontal sealed headlamp with separate dipped, main and indicator optics.
    for u,w,h in [(.28,.245,.435),(.66,.15,.344),(.866,.079,.262)]:
        bowl=[];faces=[]
        for radius,depth in [(1,.018),(.86,.025),(.45,.048),(.13,.055)]:
            for j in range(24):
                az=j*math.tau/24
                bowl.append(lamp_pt(u+w*radius*math.cos(az),.49+h*radius*math.sin(az),depth))
        for k in range(3):
            for j in range(24):
                a0=k*24+j;b0=k*24+(j+1)%24;faces.append((a0,b0,b0+24,a0+24))
        faces.append(tuple(range(72,96)))
        mesh('Faceted headlamp reflector',bowl,faces,amber if u>.8 else bright)
    us=[i/18 for i in range(19)]
    vs=[j/6 for j in range(7)]
    verts=[lamp_pt(u,v,.005) for v in vs for u in us]
    image_pts=[(204+52*u+3*v*(1-u),515-32*v-u) for v in vs for u in us]
    strips=[(j,j+1,j+20,j+19) for j in range(len(verts)-19) if j%19<18]
    textured('Wide pressed headlamp lens',verts,strips,image_pts,headlamp_glass,.002)
    # Continuous compressed gasket around the real, swept lens perimeter.
    outline=[lamp_pt(u,0,-.003) for u in us]+[lamp_pt(1,v,-.003) for v in vs[1:]]+[
        lamp_pt(u,1,-.003) for u in reversed(us[:-1])]+[lamp_pt(0,v,-.003) for v in reversed(vs[1:-1])]
    line('Headlamp glazing seal',outline,.0055,dark,True)
    for z in [.415,.751,1.19,1.30]:
        line('Split bumper cover seam',[nose_point(s*(.64+.36*i/20),z,-.002) for i in range(21)],.0038,dark)
    # Join the bumper corners to the entry steps with a full return, rather than floating strips.
    rows=[r[0] for r in nose_sections if .31<=r[0]<=1.305]
    vv=[];uv=[]
    for z in rows:
        v=nose_point(s,z); back=max(.248,v.y+.043)
        for j in range(6):
            q=j/5;vv.append((v.x+s*.008*math.sin(q*math.pi),v.y+(back-v.y)*q,z))
            uv.append((274+q*6,nose_uv(1,z)[1]-q*2))
    textured('Bumper outside corner return',vv,[(k,k+1,k+7,k+6) for k in range(len(vv)-6) if k%6<5],uv,impact_skin,.012)
# Tow-cover splits climb over the round lower lip at the same angle as each grille cheek.
for s in [-1,1]:
    line('Tow cover parting line',[nose_point(s*t,z,-.004) for t,z in [(.61,.318),(.64,.376),(.65,.474),(.61,.54),(.60,.58)]],.004,bumper)
# Side elevations use the door and sleeper landmarks rather than a generic rectangle.
# Pixels are rectified independently per sheet. The side window itself uses clear glazing.
side_rows=[(.2,286,498,589,569),(1.25,278,504,441,375),(2.2,276,500,310,254),(3.36,300,490,141,117),(3.50,311,485,122,103),(3.77,330,474,84,61)]
def suv(y,z):
    l,r,t,b=interp(z,side_rows);a=(y-.15)/1.94
    return (l+(r-l)*a,t+(b-t)*a)
def wall(s,y,z,x=1.205):
    pillar_rake=(.035+.18*max(0,min(1,(z-2.15)/1.2)))*max(0,min(1,(1.05-y)/.82))
    return V((s*(x-.050*max(0,z-2.15)),y+pillar_rake,z))
def sheet_side(label,s,coords,material,x=1.205):
    return textured(label,[wall(s,y,z,x) for y,z in coords],[tuple(range(len(coords)))],[suv(y,z) for y,z in coords],material,.018)
mirror_glass=mat('Rear-view mirror silver',(.57,.62,.64),.92,.095)
for s in (-1,1):
    # Bottom edge follows the tyre clearance and rises into the rear fender.
    profile=[(.135,1.25),(.69,1.26),(.815,1.34),(.94,1.43),(1.13,1.49),(1.47,1.51),(1.78,1.49),(2.10,1.47),(2.11,3.37),(1.93,3.43),(1.39,3.42),(.24,3.38),(.145,2.23)]
    window=[(.25,2.20),(.34,3.27),(.40,3.33),(1.359,3.33),(1.40,3.28),(1.415,2.44),(.94,2.32)]
    door=[(.18,1.277),(.694,1.291),(.884,1.425),(1.14,1.496),(1.445,1.515),(1.445,2.405),(.93,2.289),(.218,2.148)]
    sheet_side('Stamped cab door skin',s,door,blue_panel)
    line('Rolled lower door seam',[wall(s,y,z,1.209) for y,z in door],.0045,dark,True)
    sheet_side('High sleeper wall',s,[(1.438,1.49),(2.105,1.469),(2.105,3.37),(2.00,3.437),(1.435,3.417)],blue_panel)
    sheet_side('Front side roof rail',s,[(.225,3.344),(1.448,3.333),(1.451,3.422),(.256,3.432)],blue_panel)
    sheet_side('Pressed side window sill',s,[(.178,2.115),(.937,2.275),(1.451,2.405),(1.44,2.475),(.94,2.332),(.219,2.208)],blue_panel)
    sheet_side('Side A pillar skin',s,[(.143,2.16),(.26,2.19),(.37,3.34),(.246,3.424)],blue_panel)
    sheet_side('Side B pillar skin',s,[(1.386,2.395),(1.45,2.408),(1.455,3.39),(1.368,3.34)],blue_panel)
    ob=mesh('Clear drop glass',[wall(s,y,z,1.188) for y,z in window],[tuple(range(len(window)))],glass)
    line('Flush glass seal',[wall(s,y,z,1.198) for y,z in window],.014,dark,True)
    p=wall(s,1.245,1.663,1.22)
    box('Recess for horizontal handle',p,(.014,.204,.094),dark,.016)
    box('Door latch pull',p+V((s*.012,0,.012)),(.022,.144,.024),bumper,.009)
    # Corner unfolds from nose into side, across four curved segments.
    verts=[]; tex=[]
    for z in [1.25,1.40,1.70,1.94,2.20,2.31,2.76,3.34,3.425]:
        a=face(1 if s>0 else 0,z)
        b=wall(s,.165+max(0,z-2.2)*.105,z)
        for j in range(5):
            t=j/4;verts.append(a.lerp(b,t)+V((s*.013*math.sin(t*math.pi),0,0)))
            uv1=nose_uv(1,z);uv2=suv(.165+max(0,z-2.2)*.105,z);tex.append(tuple((1-t)*v+t*q for v,q in zip(uv1,uv2)))
    textured('Cab corner wrap',verts,[(j,j+1,j+6,j+5) for j in range(len(verts)-5) if j%5<4],tex,blue_panel,.012)
    # Broad moulded arch with angled step pockets immediately ahead of the tyre.
    arc_fender(s,1.234,1.545,.584,.727,.267,4,178,bumper,'Full wheelarch return')
    side_panel('Mudguard upper flare',s,1.228,[(.77,.72),(.77,1.10),(.918,1.29),(1.14,1.406),(1.44,1.469),(2.13,1.444),(2.18,1.255),(1.68,1.247),(1.43,1.292),(1.14,1.226),(.959,1.077)],bumper,.18,.032)
    for j in range(3):
        z=.295+j*.30
        side_panel('Inset boarding step pocket',s,1.184,[(.153,z),(.662,z),(.742,z+.183),(.18,z+.183)],dark,.12,.016)
        box('Tread with steel nosing',(s*1.205,.414,z+.015),(.145,.485,.035),steel,.008)
        for k in range(10):box('Step serration',(s*1.22,.213+k*.045,z+.035),(.085,.012,.009),iron,.003)
    side_panel('Entry stair rear cheek',s,1.201,[(.665,.239),(.799,.250),(.900,1.112),(.760,1.267),(.659,1.16)],bumper,.13,.024)
    side_panel('Entry stair forward rail',s,1.211,[(.09,.326),(.161,.312),(.218,1.254),(.143,1.262)],bumper,.14,.016)
    # The upper foot sits on the steel A pillar, the lower one on the door
    # below the glass. Both folding hinge pins carry one continuous mirror arm.
    spindle_x=s*1.525
    spindle_y=.505
    bends=[]
    for label,yy,zz,direction in [('Lower',.432,2.162,1),('Upper',.312,3.292,-1)]:
        foot=wall(s,yy,zz)
        yz=[(-.056,-.049),(-.042,-.065),(.043,-.065),(.057,-.046),(.057,.047),(.042,.063),(-.041,.063),(-.056,.047)]
        # Conform the backside to the inclination and rake of the sheet metal.
        pad=[wall(s,yy+dy,zz+dz,1.203) for dy,dz in yz]
        panel(label+' mirror foot seal',pad,(s*.009,0,0),rubber,.003)
        pad=[wall(s,yy+dy*.91,zz+dz*.92,1.211) for dy,dz in yz]
        panel(label+' bolted mirror foot',pad,(s*.029,0,0),bumper,.007)
        for dz in (-.041,.041):
            bolt('Mirror foot screw',wall(s,yy+.026,zz+dz,1.240),(s,0,0),.008,iron)
        hinge=foot+V((s*.049,-.007,0))
        rod(label+' folding pivot',hinge+V((0,0,-.041)),hinge+V((0,0,.041)),.032,bumper,24,.002)
        # A straight leg and quarter-circle elbow turn into the vertical stay.
        radius=.073
        start=V((spindle_x-s*radius,spindle_y,zz))
        path=[hinge,start]
        for i in range(1,13):
            angle=i*math.pi/24
            path.append(start+V((s*radius*math.sin(angle),0,direction*radius*(1-math.cos(angle)))))
        bends.append(path)
    line('Folding tubular mirror carrier',bends[0]+list(reversed(bends[1])),.022,bumper)
    angle=s*math.radians(19)
    normal=V((-math.sin(angle),math.cos(angle),0))
    for zz,height in ((2.988,.367),(2.559,.454)):
        centre=V((spindle_x,spindle_y,zz))
        box('Twin mirror shell',centre,(.310,.151,height),bumper,.052,(0,0,angle))
        box('Mirror backing gasket',centre+normal*.075,(.282,.012,height-.036),dark,.019,(0,0,angle))
        box('Rear-facing mirror glass',centre+normal*.082,(.269,.008,height-.050),mirror_glass,.014,(0,0,angle))
# Crowned windshield and flexible surround follow the same transverse curve as the apron.
def glazing_band(name,low,high,material,lo=.018,hi=.982,dep=0):
    coords=[(lo+(hi-lo)*j/24,z) for z in (low,high) for j in range(25)]
    return textured(name,[face(u,z,dep) for u,z in coords],[(j,j+1,j+26,j+25) for j in range(24)],[nose_uv(u,z) for u,z in coords],material,.006)
glazing_band('Wiper cowl',2.255,2.390,impact_skin,0,1)
windmat=sample_finish('Curved windscreen | daylight reflections',.12,.22)
nt=windmat.node_tree
trans=nt.nodes.new('ShaderNodeBsdfTransparent');mix=nt.nodes.new('ShaderNodeMixShader')
mix.inputs[0].default_value=.40
nt.links.new(nt.nodes.get('Principled BSDF').outputs[0],mix.inputs[1]);nt.links.new(trans.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
glazing_band('Laminated curved windscreen',2.390,3.397,windmat)
glazing_band('Bonded windscreen header seal',3.391,3.437,dark,0,1,-.003)
for u in (.014,.986):
    line('Windscreen pillar seal',[face(u,z,-.004) for z in (2.39,2.66,3.06,3.39)],.021,dark)
for z in (2.39,3.39):
    line('Windscreen horizontal seal',[face(j/24,z,-.010) for j in range(25)],.012,dark)
for u in (.22,.65):
    line('Sprung wiper arm',[face(u,2.303,-.027),face(u+.04,2.383,-.039),face(u+.12,2.412,-.047)],.010,iron)
    line('Wiper blade',[face(u+.015,2.404,-.049),face(u+.12,2.412,-.049),face(u+.23,2.423,-.048)],.011,dark)
box('Cab rear bulkhead',(0,2.062,2.409),(2.30,.078,1.97),paint,.044)
box('Cab floor pan',(0,1.111,1.473),(2.32,1.89,.105),darkpaint,.03)
box('Dark padded dashboard',(0,.408,2.182),(2.27,.43,.172),bumper,.059)
for xx in [-.58,.58]:
    box('Suspended truck seat',(xx,1.044,1.794),(.568,.61,.158),seat,.056)
    box('Seat back',(xx,1.309,2.076),(.582,.149,.65),seat,.063)
    box('Head restraint',(xx,1.307,2.491),(.311,.125,.214),seat,.039)
wheel_c=V((.59,.692,2.323))
steer_ring=[wheel_c+V((.216*math.cos(i*math.tau/48),.168*math.sin(i*math.tau/48),.118*math.sin(i*math.tau/48))) for i in range(48)]
line('Steering wheel',steer_ring,.017,dark,True)
for j in [5,20,36]:rod('Steering spoke',wheel_c,steer_ring[j],.014,bumper)
rod('Steering column',(.59,.72,1.76),wheel_c,.032,iron)
# The bottom of the roof follows the crowned glass across its full width.
# Use the same curved surface for the folded roof edge and marker lamp seats.
roof_sections=[(3.423,1.142,.329,2.123,.143),(3.452,1.148,.337,2.124,.152),
               (3.518,1.151,.365,2.113,.172),(3.658,1.121,.462,2.086,.205),
               (3.763,1.046,.593,2.028,.24),(3.798,.955,.775,1.933,.25)]
def forehead_sweep(x,w,z):
    amount=interp(z,[(3.423,.180),(3.518,.166),(3.658,.128),(3.798,.043)])[0]
    return amount*(.18*(x/w)**2+.82*(x/w)**6)
def roof_ring(z,w,y0,y1,r):
    pts=[]
    for xx,yy,ang in [(w-r,y0+r,-90),(w-r,y1-r,0),(-w+r,y1-r,90),(-w+r,y0+r,180)]:
        for j in range(9):
            a=math.radians(ang+90*j/8);pts.append((xx+r*math.cos(a),yy+r*math.sin(a)))
    for k in range(1,36):
        pts.append(((-1+2*k/36)*(w-r),y0))
    return [(x,y+forehead_sweep(x,w,z)*max(0,1-(y-y0)/.55),z) for x,y in pts]
crown=[roof_ring(*section) for section in roof_sections]
ob=loft('Cab roof | formed high crown',crown,paint,.016)
for p in ob.data.polygons:p.use_smooth=True
line('Folded roof edge',crown[0],.0045,darkpaint,True)
for s in (-1,1):
    # Physical backing below the stair treads; open fronts in the bumper wing give each foot clearance.
    side_panel('Step well inner splash shield',s,1.104,[(.09,.339),(.72,.291),(.84,1.20),(.105,1.251)],bumper,.14,.025)
    side_panel('Step box upper cheek',s,1.215,[(.129,1.027),(.72,1.029),(.813,1.245),(.142,1.26)],bumper,.10,.018)
# Form the running lights into the leading roof slope, proud of the enamel.
for s in (-1,1):
    def brow_pt(x,z,offset=0):
        w,y,_,r=interp(z,roof_sections)
        over=max(0,x-(w-r))
        setback=r-math.sqrt(max(.00001,r*r-over*over))
        return V((s*x,y+setback+forehead_sweep(x,w,z)*(1-setback/.55)+offset,z))
    verts=[];tex=[]
    for j in range(7):
        v=j/6
        for i in range(15):
            u=i/14;x=.827+.256*u+v*(.044-.061*u)
            z=3.519+.110*v-.011*v*abs(2*u-1)**4
            verts.append(brow_pt(x,z,-.008))
            tex.append((239+35*u+v*(9-13*u),119-20*v))
    textured('Flush roof clearance lens',verts,[(k,k+1,k+16,k+15) for k in range(len(verts)-15) if k%15<14],tex,lens_skin,.004)
    edge=verts[:15]+[verts[j*15+14] for j in range(1,7)]+list(reversed(verts[-15:-1]))+[verts[j*15] for j in range(5,0,-1)]
    line('Clearance lens gasket',edge,.006,bumper,True)
    pts=[(s*.996,.680,3.771),(s*1.035,.83,3.766),(s*1.055,1.23,3.754),(s*1.057,1.80,3.751),(s*1.027,1.987,3.735),(s*1.004,2.043,3.695)]
    line('Roof outer formed rib',pts,.013,darkpaint)
    line('Pressed crown seam',[(s*1.155,1.811,3.501),(s*1.117,1.824,3.627),(s*1.067,1.829,3.715),(s*.985,1.823,3.768)],.009,bumper)
box('Roof ventilation hatch gasket',(0,1.195,3.798),(1.38,.789,.018),darkpaint,.009)
box('Roof ventilation hatch pressing',(0,1.195,3.805),(1.342,.749,.024),paint,.012)
for x in [-.465,-.276,.276,.465]:
    box('Roof longitudinal strengthening flute',(x,1.217,3.821),(.04,.57,.012),darkpaint,.006)
rod('Flexible antenna base',(.34,.772,3.797),(.34,.772,3.839),.029,bumper,16,.002)
rod('Short radio whip',(.34,.772,3.839),(.34,.845,4.072),.0055,iron,10)
# Gasket separates the door and sleeper panels. Side glazing reflects daylight.
for s in (-1,1):
    line('Vertical sleeper panel seam',[wall(s,1.447,z,1.21) for z in (1.52,2.18,2.43,3.34)],.0055,darkpaint)

# Close the underside of the apron with a rolled flange and turn the wings
# back into the step box. The lower lip is visible from low approach angles.
for j,(ta,tb) in enumerate(zip(ts,ts[1:])):
    a=nose_point(ta,.31);b=nose_point(tb,.31)
    mesh('Lower bumper rolled-under flange',[a,b,b+V((0,.23,.048)),a+V((0,.23,.048))],[(0,1,2,3)],lip_metal)
for s in (-1,1):
    outer=nose_point(s,.31)
    panel('Lower bumper end cap',[outer, (s*1.205,.255,.339),(s*1.20,.294,.423),nose_point(s,.415)],(-s*.038,.005,0),bumper,.007)
