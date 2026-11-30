# Steel wheels have a rolled rim, recessed disc and a broad, dirty tyre shoulder.
sidewall_mat=sample_finish('Commercial tyre | scuffed sidewall',.03,.83)
for parent in (tractor,trailer):
    for pivot in list(parent.children):
        if pivot.type!='EMPTY' or not pivot.name.endswith(' wheel'):continue
        group=pivot
        steer=pivot.name.startswith('Steer')
        sign=1 if pivot.location.x>0 else -1
        if steer:pivot.location.y=1.545
        pivot.location.z=.58195
        pivot.scale=(1,1.13,1.13)
        cx,cy,rx,rz=(436,540,63,94) if steer else (796,494,64,88)
        def tire_uv(y,z):
            return (cx+rx*y/.515+9*z/.515,cy-rz*z/.515)
        rings=[(.306,.157),(.336,.157),(.398,.160),(.443,.155),(.48,.143),(.505,.12)]
        vs=[];uv=[];faces=[]
        for rad,xx in rings:
            for k in range(80):
                a=k*math.tau/80; y=rad*math.cos(a);z=rad*math.sin(a)
                vs.append((sign*xx,y,z));uv.append(tire_uv(y,z))
        for i in range(len(rings)-1):
            for j in range(80):
                a=i*80+j;b=i*80+(j+1)%80;faces.append((a,b,b+80,a+80))
        ob=textured('Scuffed outer tyre shoulder',vs,faces,uv,sidewall_mat)
        for p in ob.data.polygons:p.use_smooth=True
        for child in list(pivot.children):
            if child.name.startswith('Flanged wheel hub'):
                bpy.data.objects.remove(child,do_unlink=True)
            elif child.name.startswith('Wheel nut'):
                child.data.materials[0]=rim
        disk('Dished wheel centre',0,0,0,[(sign*x,r) for x,r in [(.087,.143),(.115,.143),(.130,.131),(.131,.095),(.15,.077)]],rim)
        disk('Axle end cap',0,0,0,[(sign*.15,.077),(sign*.158,.069)],iron)
        for j in range(8):
            a=j*math.tau/8
            bolt('Hub cap fixing',(sign*.157,.060*math.cos(a),.060*math.sin(a)),(sign,0,0),.006,steel)
        group=parent
    for ob in list(parent.children):
        if ob.name.startswith(('Rear drive | pressed wheel cover','Trailer splashguard')):
            coords=[v.co.copy() for v in ob.data.vertices]
            yy=(max(v.y for v in coords)+min(v.y for v in coords))/2
            for v in ob.data.vertices:
                v.co.y=yy+(v.co.y-yy)*1.075;v.co.z=.582+(v.co.z-.515)*1.14
        elif ob.name.startswith('Axle housing'):
            ob.location.z+=.067
            if abs(ob.location.y-1.46)<.02:ob.location.y+=.085
        elif ob.name.startswith(('Compressed air reservoir','Air bottle retaining band')):
            ob.location.x+=1.1
        elif ob.name.startswith(('Coiled trailer service lead','Tractor service socket')):
            bpy.data.objects.remove(ob,do_unlink=True)
group=tractor
for j in range(3):
    xx=-.51+j*.19
    rod('Rear of cab air outlet',(xx,2.09,1.61),(xx,2.15,1.61),.035,steel)
    pts=[]
    for k in range(225):
        t=k/224; a=t*math.tau*(11+j);e=min(1,10*t,10*(1-t))
        pts.append((xx+.38*t+.049*math.cos(a)*e,2.15+(front-.041-2.15)*t,1.61-.055*t-.27*math.sin(t*math.pi)+.049*math.sin(a)*e))
    line('Suspended coiled service hose',pts,.014,dark)
    group=trailer
    rod('Trailer air line coupling',(xx+.38,front-.047,1.555),(xx+.38,front+.012,1.555),.035,steel)
    group=tractor
group=trailer
def material_face(ob,axis,polarity,material,mapper):
    uv=ob.data.uv_layers.active
    if uv is None:uv=ob.data.uv_layers.new(name='Surface finish')
    idx=len(ob.data.materials);ob.data.materials.append(material)
    for poly in ob.data.polygons:
        if polarity*poly.normal[axis]<.98:continue
        poly.material_index=idx
        for i in poly.loop_indices:
            loc=ob.data.vertices[ob.data.loops[i].vertex_index].co+ob.location
            x,y=mapper(loc);uv.data[i].uv=(x/2048,1-y/683)
def wood_uv(p):
    t=.22+.70*(p.y-front)/length;s=(p.x+1.225)/2.45
    return (538+1293*t+190*s,310-89*t+(28+2*t)*s)
def bulk_uv(p):
    s=(p.x+1.22)/2.44;t=(p.z-1.492)/.863
    return (541+182*s,316+24*s-(99+7*s)*t)
for ob in list(trailer.children):
    if ob.name.startswith('Weathered deck plank'):
        material_face(ob,2,1,deck_skin,wood_uv)
    elif ob.name.startswith('Headboard folded steel panel'):
        material_face(ob,1,-1,head_skin,bulk_uv)
    elif ob.name.startswith('Continuous steel rub rail'):
        def rub_uv(p):
            t=.08+.86*(p.y-front)/length
            return (733+1285*t,342-87*t+(1.475-p.z)/.169*(22-5*t))
        material_face(ob,0,1 if ob.location.x>0 else -1,head_skin,rub_uv)
# Only the steer axle carries an outward front wheel disc. Both bogies use reverse-dish rims.
for parent in (tractor,trailer):
    for pivot in list(parent.children):
        if pivot.type!='EMPTY' or not pivot.name.endswith(' wheel'):continue
        sign=1 if pivot.location.x>0 else -1
        steer=pivot.name.startswith('Steer')
        cx,cy,rx,rz=(438,540,63,92) if steer else (799,491,59,88)
        for part in list(pivot.children):
            if part.name.startswith('Pierced ten-vent'):
                for v in part.data.vertices:
                    sector=v.index//16
                    if v.index%16>=8:
                        theta=sector*math.tau/10
                        my=.197*math.cos(theta);mz=.197*math.sin(theta)
                        v.co.y=my+1.42*(v.co.y-my);v.co.z=mz+1.42*(v.co.z-mz)
                    if not steer:v.co.x-=sign*.065
                uv=part.data.uv_layers.new(name='Wheel disc finish')
                for l in part.data.loops:
                    p=part.data.vertices[l.vertex_index].co
                    uv.data[l.index].uv=((cx+(rx*p.y+9*p.z)/.515)/2048,1-(cy-rz*p.z/.515)/683)
                part.data.materials[0]=rim_skin
            elif not steer and part.name.startswith(('Dished wheel centre','Axle end cap','Hub cap fixing','Wheel nut','Inner brake drum')):
                part.location.x-=sign*.068
            elif not steer and part.name.startswith('Recessed steel rim barrel'):
                for v in part.data.vertices:
                    rr=math.hypot(v.co.y,v.co.z)
                    if rr<.28:v.co.x-=sign*(.28-rr)*1.35
                part.data.materials[0]=weather('Dusted bogie rim steel',(.179,.150,.119),.44,.61)
# Reduce the specular wash from the broad light on horizontal, worn boards.
wood_nt=deck_skin.node_tree
wood_bs=wood_nt.nodes.get('Principled BSDF')
wood_bs.inputs['Specular IOR Level'].default_value=.18
multiply=wood_nt.nodes.new('ShaderNodeMixRGB');multiply.blend_type='MULTIPLY';multiply.inputs[0].default_value=1
multiply.inputs[2].default_value=(.68,.62,.54,1)
sampler=next(n for n in wood_nt.nodes if n.type=='TEX_IMAGE')
wood_nt.links.new(sampler.outputs[0],multiply.inputs[1]);wood_nt.links.new(multiply.outputs[0],wood_bs.inputs['Base Color'])
# Four embossed battery access panels, buckle details and tank mount shoes.
group=tractor
for s in (-1,1):
    for y in (2.265,2.457):
        for z in (.538,.767):
            box('Battery door embossed panel',(s*1.247,y,z),(.018,.15,.175),bumper,.008)
            line('Battery access panel seal',[(s*1.258,y-.075,z-.086),(s*1.258,y+.075,z-.086),(s*1.258,y+.075,z+.086),(s*1.258,y-.075,z+.086)],.004,dark,True)
    for y in (2.81,3.73):
        box('Fuel tank strap buckle',(s*1.22,y,.848),(.029,.055,.080),iron,.005)
        bolt('Tank strap pinch bolt',(s*1.235,y,.866),(s,0,0),.012)
    side_panel('Front mudflap',s,1.167,[(2.064,.511),(2.171,.522),(2.191,.202),(2.116,.202)],dark,.340,.009)
group=trailer

for s in (-1,1):
    for y in (7.17,11.389):
        box('Underrun rail end closure',(s*1.147,y,.641),(.063,.085,.456),steel,.011)
        for z in (.457,.824):
            bolt('Underrun corner fastener',(s*1.18,y,z),(s,0,0),.013,bright)
# Shortened rounded-section tanks fit between the cabinet and the first drive wheel.
for ob in list(tractor.children):
    if ob.name.startswith(('Fuel tank |','Tank retaining strap','Filler neck','Fuel tank strap buckle','Tank strap pinch bolt')):
        bpy.data.objects.remove(ob,do_unlink=True)
group=tractor
tank_finish=mat('Fuel tank | road-dusted aluminium',(.27,.256,.227),.52,.57,[(.21,(.139,.129,.108)),(.43,(.23,.217,.192)),(.59,(.30,.286,.255)),(.83,(.19,.173,.143))],24,.17)
tank_band=weather('Tank saddle strap | rubbed steel',(.107,.101,.088),.53,.59,12)
def vessel_section(side,y,half_w,half_h,r):
    pts=[]
    for xx,zz,start in [(half_w-r,half_h-r,0),(-half_w+r,half_h-r,90),(-half_w+r,-half_h+r,180),(half_w-r,-half_h+r,270)]:
        for j in range(9):
            a=math.radians(start+90*j/8);pts.append((side*.885+xx+r*math.cos(a),y,.697+zz+r*math.sin(a)))
    return pts
for s in (-1,1):
    rings=[vessel_section(s,3.215+dy,.273-inset,.305-inset,.132-inset) for dy,inset in [(-.58,.034),(-.573,.021),(-.561,.010),(-.542,.003),(-.521,0),(.521,0),(.542,.003),(.561,.010),(.573,.021),(.58,.034)]]
    ob=loft('Fuel tank | spun corner aluminium',rings,tank_finish)
    for f in list(ob.data.polygons)[2:]:f.use_smooth=True
    for y in (2.837,3.590):
        rr=[vessel_section(s,y+offset,.273+extra,.305+extra,.132+extra) for offset,extra in [(-.028,.002),(-.024,.009),(.024,.009),(.028,.002)]]
        ob=loft('Tank retaining strap',rr,tank_band)
        for f in list(ob.data.polygons)[2:]:f.use_smooth=True
        box('Tank strap saddle shoe',(s*.653,y,.494),(.137,.071,.11),iron,.012)
    a=(s*.970,3.100,.995);b=(s*.982,3.100,1.035)
    rod('Filler neck',a,b,.053,steel,32,.002)
    axis=(V(b)-V(a)).normalized();rod('Fuel filler screw cap',b,V(b)+.017*axis,.065,bumper,32,.003)
group=trailer
