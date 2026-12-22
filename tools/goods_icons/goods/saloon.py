# The saloon car (Car, Broken Car). This is Carbon and Capital's saloon: its ICE car (g_056), built from scratch in
# price-of-everything artifacts/goods_icon_diesel/passat_rebuild/can_pump_red/passat.py, with no downloaded model. Rebirth's kit pipeline is the
# same frozen kit, so its construction runs here as written. Changed for Rebirth: no fuel can; the body in a Rebirth paint; every object given a
# part label; and the front end redrawn after Rebirth's Car icon (owner, 6 December: "Match the Car icon").
# What follows down to the front end is that file's own text:
#
"""Fresh B5.5-inspired sedan body. No geometry from the rejected car cage.

D = retained tyre diameter .86. Body curves sampled from the owner's supplied
Passat sedan profile; axle spacing sets the common scale. Actual dimensions are
measured from the mesh and written to metrics.json.
Owner: rebuild from scratch; target 2004 Passat sedan; retain wheel/can construction.
"""
import bmesh
from mathutils import Vector

def rb_saloon(K, col, paint='car_red', lights=None, glass_lights=None, front=None):
    # lights, glass_lights: the reflections the paint and the glass take (all of them when None, as the Broken Car is built)
    # front: changes to the front end (RB_CAR_FRONT_OLD's keys); with none it is the saloon's own, as the Broken Car is built
    F=dict(RB_CAR_FRONT_OLD);F.update(front or {})
    body=rb_toon(paint, lights=lights, tones=3); glassm=rb_toon('car_glass', lights=glass_lights, tones=3); L=RB_CAR_LABELS
    dark=toon_mat('tn_passat_dark',(.17,.24,.29))
    silver=toon_mat('tn_passat_silver',(.52,.58,.62))
    navy=K.mat('ic_navy')
    lens=toon_mat('tn_car_lens',(.86,.77,.58),steps=((.66,.86),(.92,.95),(9,1)))
    white=toon_mat('tn_passat_white',(.94,.96,.96),steps=((.66,1),(.92,1),(9,1)))
    grille=toon_mat('tn_passat_grille',(.04,.065,.095),steps=((.66,.65),(.92,.65),(9,.65)))
    plate=toon_mat('tn_passat_plate',(.52,.58,.62),steps=((.66,.85),(.92,.85),(9,.85)))
    red=toon_mat('tn_passat_tail',(.37,.035,.055))
    amber=toon_mat('tn_passat_amber',(.85,.26,.065))
    def mesh(name,vs,fs,mat,ink=False):
        me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
        ob=K.obj(name,me,mat,True)
        for f in me.polygons:f.use_smooth=True
        if not ink:noink(ob)
        return ob
    def cat(points,steps=8):
        pts=[Vector(p) for p in points];out=[]
        for i in range(len(pts)-1):
            a=pts[max(0,i-1)];b=pts[i];c=pts[i+1];d=pts[min(len(pts)-1,i+2)]
            for j in range(steps):
                t=j/steps;out.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
        return out+[pts[-1]]
    # Distinct bonnet, straight windscreen rake, roof crown, and upright cargo tail.
    # y, half width, belt height, top width, roof-edge height, crown height
    # Owner's supplied profile, manually sampled in image pixels. The two axle
    # centres establish a common scale, so the traced roof curvature is not guessed.
    profile_scale=3.69/(1390-325)
    def trace(px,py):return (-1.40+(px-325)*profile_scale,(710-py)*profile_scale)
    profile_trace=[(60,413),(100,409),(180,392),(300,372),(430,354),(482,341),
                   (545,300),(625,254),(704,225),(800,204),(905,191),(1020,187),
                   (1130,194),(1230,213),(1320,245),(1400,279),(1490,313),
                   (1580,319),(1660,327),(1687,347),(1700,392)]
    # Taper the deck from the rear axle, preserving the wheel openings,
    # front and rear seat space, and the short vertical face of the boot.
    def rear(y):
        return y - .31 * max(0, min(1, (y-2.28)/.88))
    sections=[]
    for px,py in profile_trace:
        y,crown=trace(px,F['trace'].get(px,py))
        belt=1.23 if y<2.70 else 1.20-(y-2.70)*.07
        belt=min(belt,crown-.095)
        width=1.19-.075*(abs(y-.5)/3.3)**3
        cabin=max(0,min(1,(crown-1.28)/.42))
        rw=1.00-.11*cabin
        edge=crown-(.060 if cabin>.5 else (.030 if px<=60 else .043 if px<=100 else .085))
        sections.append((rear(y),width,belt,rw,edge,crown))
    # Nose and rear termination are lower rounded shoulders below the traced decks.
    sections.insert(0,F['nose'])
    sections.append((rear(3.43),1.01,.92,.87,.99,1.06))
    def nose_round(x,z):
        # Rounded plan AND vertical section: bumper centre forward, bonnet lip and
        # lower apron recede. Shared by side rings and front grid for exact joins.
        a=abs(x)
        # Upright fascia below the bonnet lip, turning continuously into the wings.
        # The circular outer section reaches a side-facing tangent at the shoulder.
        plan=.012*(a/.33)**2 if a<=.33 else .012+.86-math.sqrt(max(.00001,.86**2-(min(a,1.189)-.33)**2))
        return plan + .06*((z-.70)/.65)**2 + (F['slope'][1]*max(0,z-F['slope'][0])**2 if F['slope'] else 0)
    def tail_round(x,z):return .15*(abs(x)/1.19)**4+.04*((z-.70)/.48)**2
    dense=cat(sections,7);vs=[];rings=[]
    for y,w,belt,rw,edge,crown in dense:
        rear_t=max(0,min(1,(y-2.51)/.58));rear_t=rear_t*rear_t*(3-2*rear_t)
        front_t=max(0,min(1,(-1.90-y)/.62))
        bottom=.23+.20*rear_t+.035*front_t
        # Pronounced shoulder separates door skin from narrower glasshouse.
        profile=[(0,bottom),(.80*w,bottom),(.94*w,bottom+.045),(.985*w,max(.36,bottom+.10)),
                 (w,.72),(.998*w,belt-.12),(.985*w,belt-.025),(.960*w,belt+.006),
                 (rw+.035,max(belt+.010,edge-.045)),(rw,edge),(.72*rw,crown-.010),(0,crown)]
        # Convex quadratic corner rounds avoid Catmull overshoot/horns where the
        # steep glasshouse meets the shallow roof crown.
        pp=[Vector(p) for p in profile];half=[pp[0]]
        for k in range(1,len(pp)-1):
            a=pp[k].lerp(pp[k-1],.32);b=pp[k].lerp(pp[k+1],.32)
            last=half[-1]
            for j in range(1,6):half.append(last.lerp(a,j/5))
            for j in range(1,7):
                t=j/6;half.append((1-t)**2*a+2*t*(1-t)*pp[k]+t*t*b)
        last=half[-1]
        for j in range(1,7):half.append(last.lerp(pp[-1],j/6))
        full=half+ [Vector((-p.x,p.y)) for p in reversed(half[1:-1])]
        ring=[]
        for x,z in full:
            # Nose wraps around the lamp ends; rear bumper also has rounded corners.
            nose=max(0,min(1,(-1.62-y)/.9));tail=max(0,min(1,(y-rear(2.75))/(rear(3.43)-rear(2.75))))
            yy=y+nose_round(x,z)*nose-tail_round(x,z)*tail
            ring.append(len(vs));vs.append((x,yy,z))
        rings.append(ring)
    fs=[];N=len(rings[0])
    for a,b in zip(rings,rings[1:]):
        for i in range(N):j=(i+1)%N;fs.append((a[i],a[j],b[j],b[i]))
    # Curved end skins need a surface grid. A single non-planar n-gon produces
    # arbitrary diagonal triangulation and tears surface-mounted lamps/plates.
    for endpoint,yy in ((0,-2.52),(-1,rear(3.43))):
        boundary=rings[endpoint];cz=.53 if endpoint==0 else .72;center=Vector((0,yy+(nose_round(0,cz) if endpoint==0 else -tail_round(0,cz)),cz));prev=None;center_id=len(vs);vs.append(tuple(center))
        for j in range(1,29):
            current=[]
            for idx in boundary:
                q=center.lerp(Vector(vs[idx]),j/28)
                if endpoint==0:q.y=yy+nose_round(q.x,q.z)
                else:q.y=yy-tail_round(q.x,q.z)
                if j==28:current.append(idx)
                else:current.append(len(vs));vs.append(tuple(q))
            for i in range(N):
                k=(i+1)%N
                if prev is None:fs.append((center_id,current[k],current[i]))
                else:fs.append((prev[i],prev[k],current[k],current[i]))
            prev=current
    shell=mesh('passat_new_continuous_body',vs,fs,body)
    # Real arch openings, retaining the previous wheel mesh design.
    helpers=bpy.data.collections.new('PASSAT_CONSTRUCTION');bpy.context.scene.collection.children.link(helpers)
    axles=(-1.40,2.29);R=.43
    for i,y in enumerate(axles):
        cutter=noink(K.cyl('arch_tool_'+str(i),0,y,R,.452,3.2,body,axis='X',segments=96,smooth=True))
        col.objects.unlink(cutter);helpers.objects.link(cutter);cutter.hide_render=True
        mod=shell.modifiers.new('wheel_arch_'+str(i),'BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
    bpy.context.view_layer.update();ev=shell.evaluated_get(bpy.context.evaluated_depsgraph_get())
    def project(q,axis,offset=.018):
        if axis=='FRONT':q=(q[0],q[1]*.84)
        if axis=='Z':origin=Vector((q[0],q[1],4));direction=Vector((0,0,-1))
        elif axis=='X':origin=Vector((3,q[0],q[1]));direction=Vector((-1,0,0))
        elif axis=='BACK':origin=Vector((q[0],5,q[1]));direction=Vector((0,-1,0))
        else:origin=Vector((q[0],-5,q[1]));direction=Vector((0,1,0))
        hit,loc,normal,index=ev.ray_cast(origin,direction)
        assert hit,('surface miss',axis,tuple(q))
        return loc-direction*offset
    def outline(points,rounding=.08):
        pts=[Vector(p) for p in points];edge=[]
        for i,p in enumerate(pts):
            a=p+(pts[i-1]-p)*rounding;b=p+(pts[(i+1)%len(pts)]-p)*rounding
            for j in range(8):
                t=j/8;edge.append((1-t)**2*a+2*t*(1-t)*p+t*t*b)
        if rounding==0:edge=pts
        dense=[]
        for a,b in zip(edge,edge[1:]+edge[:1]):
            n=max(1,int((b-a).length/.025)+1)
            for k in range(n):dense.append(a+(b-a)*k/n)
        return dense
    def patch(name,points,axis,mat,rounding=.08,border=0,offset=.018):
        edge=outline(points,rounding);center=sum(edge,Vector((0,0)))/len(edge)
        vs=[project(center,axis,offset)];fs=[];N=len(edge);bands=36
        for j in range(1,bands+1):
            for p in edge:vs.append(project(center.lerp(p,j/bands),axis,offset))
        for i in range(N):fs.append((0,1+i,1+(i+1)%N))
        for j in range(bands-1):
            for i in range(N):
                a=1+j*N+i;b=1+j*N+(i+1)%N;fs.append((a,b,b+N,a+N))
        ob=mesh(name,vs,fs,mat)
        if border:rb_line(tagged_line(K,name+'_border',[tuple(project(q,axis,offset+.004)) for q in edge],L['front'],closed=True))
        return ob
    def line(name,points,axis,mat=navy,r=.008):
        path=[]
        for a,b in zip(points,points[1:]):
            a=Vector(a);b=Vector(b);n=max(2,int((a-b).length/.025))
            for i in range(n):path.append(project(a.lerp(b,i/n),axis,.025))
        path.append(project(points[-1],axis,.025));rb_line(tagged_line(K,name,[tuple(q) for q in path],L['body']))
    # Glazing follows the same photographed profile curves, including its arched
    # upper side-window boundary and nearly level belt line.
    def traced(points):return [trace(x,y) for x,y in points]
    # Owner: rounded OUT toward the hood, as in the original goods icon.
    # Sample the full cowl arc; corner rounding alone leaves a straight bottom.
    windscreen_cowl=[(x,-.82-.28*(1-(x/.965)**2))
                     for x in (-.965+1.93*i/64 for i in range(65))]
    windscreen_points=windscreen_cowl+[(.78,.23),(.72,.285),(0,.315),(-.72,.285),(-.78,.23)]
    patch('windscreen',windscreen_points,'Z',glassm,.035)
    windscreen_cowl_corner=min(outline(windscreen_points,.035),key=lambda p:(p-Vector((.965,-.82))).length)
    patch('front_door_glass',traced([(531,367),(932,351),(941,222),(835,228),(750,248),(660,289)]),'X',glassm,.12)
    patch('rear_door_glass',traced([(966,349),(1255,337),(1230,257),(1120,233),(966,221)]),'X',glassm,.12)
    patch('quarter_glass',traced([(1290,337),(1380,334),(1371,302),(1280,267)]),'X',glassm,.17)
    patch('rear_windscreen',[(-.79,1.86),(.79,1.86),(.85,rear(2.60)),(-.85,rear(2.60))],'Z',glassm,.10)
    line('boot_lid_seam',[(x,rear(y)) for x,y in [(-.85,2.81),(-.83,3.20),(.83,3.20),(.85,2.81)]],'Z',navy,.008)
    line('front_door_seam',traced([(511,376),(507,460),(511,579),(928,579),(943,357)]),'X')
    line('rear_door_seam',traced([(928,579),(1230,579),(1260,461),(1265,350)]),'X')
    line('door_rub_strip',traced([(513,516),(940,509),(1240,507)]),'X',navy,.019)
    for i,(px,py) in enumerate(((878,414),(1205,402))):
        y,z=trace(px,py)
        patch('handle_'+str(i),[(y-.12,z+.03),(y+.12,z+.03),(y+.12,z-.025),(y-.12,z-.025)],'X',lens,.25,.006,.035)
    # Owner: map the goods icon's dipping lamp sill and lifted wheelward ends.
    # These cubic controls are sampled from g_056_ice_car.png at native1972×1661.
    # One canonical near-side projection supplies coordinates to both mirrored lamps.
    def bezier_path(start,segments):
        out=[];a=Vector(start)
        for b,c,d in segments:
            b=Vector(b);c=Vector(c);d=Vector(d)
            for j in range(16):
                t=j/16;out.append((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d)
            a=d
        return out
    lamp_top=[((476,1090),(491,1095),(510,1098)),((542,1102),(579,1107),(608,1109))]
    lamp_outer=[((632,1110),(650,1128),(662,1165)),((635,1175),(601,1184),(575,1185))]
    lamp_bottom=[((530,1188),(470,1173),(434,1162)),((445,1138),(455,1115),(466,1100))]
    white_edge=bezier_path((466,1100),lamp_top+[((596,1130),(584,1161),(575,1185))]+lamp_bottom)
    amber_edge=bezier_path((608,1109),lamp_outer+[((584,1161),(596,1130),(608,1109))])
    full_edge=bezier_path((466,1100),lamp_top+lamp_outer+lamp_bottom)
    right=Vector((1,1,0)).normalized();up=Vector((-1,1,2)).normalized()
    near_U=Vector((.815,.580,0));near_V=Vector((-.255,.359,.898));near_N=Vector((.521,-.732,.440)).normalized()
    reference_scale=.00310
    def screen(p):return Vector((p.dot(right),p.dot(up)))
    reference_center=Vector((536,1140))
    def ref_delta(p):return Vector(((p[0]-536)*reference_scale,(1140-p[1])*reference_scale))
    su,sv,sn=screen(near_U),screen(near_V),screen(near_N)
    det=su.x*sv.y-su.y*sv.x
    def reference_uv(p):
        target=ref_delta(p);u=v=0
        for _ in range(8):
            q=target-sn*(-.34*u*u)
            u=(q.x*sv.y-q.y*sv.x)/det;v=(su.x*q.y-su.y*q.x)/det
        return Vector((u,v))
    hit,near_center,_,_=ev.ray_cast(Vector((F['lamp_at'][0],-5,F['lamp_at'][1])),Vector((0,1,0)));assert hit
    # The radiator opening shares the reference's brow alignment with the lamps.
    grille_edge=bezier_path((187,942),[
        ((256,1004),(354,1060),(436,1093)),
        ((422,1118),(405,1146),(391,1152)),
        ((382,1159),(375,1156),(362,1151)),
        ((301,1124),(232,1085),(192,1053)),
        ((179,1042),(174,1036),(176,1020)),
        ((176,997),(182,963),(187,942))])
    radiator=toon_mat('tn_passat_radiator',(.070,.110,.150),steps=((.66,.65),(.92,.65),(9,.65)))
    # Align the top outer corners to the actual lamp brows. The old high rounded
    # corners made the connector drop diagonally and attach short of the border.
    grille_shape=list(F['grille'])
    patch('grille',grille_shape,'FRONT',radiator,.035,.010)
    for i,(z,w) in enumerate(F['bars']):          # Rebirth's Car icon: three bright bars across the grille
        patch('grille_bar_'+str(i),[(-w,z+.017),(w,z+.017),(w,z-.017),(-w,z-.017)],'FRONT',white,.30,0,.030)
    grille_upper_join=min(outline(grille_shape,.035),key=lambda p:(p-Vector(F['grille'][4])).length)
    headlamp_cutters=[]
    hood_lamp_points={}
    def headlight(side):
        # Fit the canonical near contour to the actual shell; mirror these 3D
        # surface points, not an independent tilted carrier. The far side therefore
        # disappears naturally when its corner normals turn away from the viewer.
        samples={};view=Vector((1,-1,1)).normalized()
        def body_sample(u,v):
            key=(round(u,8),round(v,8))
            if key not in samples:
                probe=near_center+near_U*u+near_V*v+near_N*(-.34*u*u)
                hit,p,n,index=ev.ray_cast(probe+view*4,-view)
                assert hit,('lamp misses body',u,v)
                p.x*=side;n.x*=side
                samples[key]=(p,n)
            return samples[key]
        def surface(u,v,depth=0):
            p,n=body_sample(u,v);return p+n*depth
        lift=.004                                          # on the body's skin: the swept lamp is not recessed (cutting its sharp tip out of the body left no body)
        opening=outline(F['lamp'],.22)
        mid=sum(opening,Vector((0,0)))/len(opening)
        mouth=[mid+(q-mid)*1.03 for q in opening]
        # A shallow closed volume follows LOCAL body normals through the shell.
        # It never clears a camera-facing tunnel through the outer wing.
        count=len(mouth);bands=18;layer_uv=[mid]
        for j in range(1,bands+1):
            layer_uv.extend(mid.lerp(q,j/bands) for q in mouth)
        cap_faces=[]
        for i in range(count):cap_faces.append((0,1+i,1+(i+1)%count))
        for j in range(bands-1):
            for i in range(count):
                a=1+j*count+i;b=1+j*count+(i+1)%count;cap_faces.append((a,b,b+count,a+count))
        layer=len(layer_uv)
        cutvs=[surface(q.x,q.y,d) for d in (-.028,.014) for q in layer_uv]
        cutfaces=[tuple(reversed(f)) for f in cap_faces]+[tuple(i+layer for i in f) for f in cap_faces]
        start=1+(bands-1)*count
        for i in range(count):
            a=start+i;b=start+(i+1)%count;cutfaces.append((a,b,b+layer,a+layer))
        cutter=mesh('lamp_recess_tool_'+str(side),cutvs,cutfaces,body)
        col.objects.unlink(cutter);helpers.objects.link(cutter);cutter.hide_render=True
        headlamp_cutters.append(cutter)
        bezelvs=[];bezelfaces=[];bands=6
        for j in range(bands+1):
            t=j/bands
            for q in opening:
                uv=mid+(q-mid)*(1+.08*t)
                bezelvs.append(surface(uv.x,uv.y,lift*(1-t)+.002*t))
        for j in range(bands):
            for i in range(count):
                k=(i+1)%count;a=j*count+i;b=j*count+k;bezelfaces.append((a,b,b+count,a+count))
        mesh('painted_lamp_bezel_'+str(side),bezelvs,bezelfaces,body)
        def face(name,points,mat,offset=0,border=0):
            edge=outline(points,.12);c=sum(edge,Vector((0,0)))/len(edge)
            vs=[surface(c.x,c.y,lift+offset)];faces=[];count=len(edge);bands=24
            for j in range(1,bands+1):
                for q in edge:
                    q=c.lerp(q,j/bands);vs.append(surface(q.x,q.y,lift+offset))
            for i in range(count):faces.append((0,1+i,1+(i+1)%count))
            for j in range(bands-1):
                for i in range(count):
                    a=1+j*count+i;b=1+j*count+(i+1)%count;faces.append((a,b,b+count,a+count))
            ob=mesh(name+'_'+str(side),vs,faces,mat)
            if border:
                # Ink follows the carrier skin as a ribbon. Raised round strokes
                # occluded the amber lens when viewed across the curved far lamp.
                rimvs=[];rimfaces=[]
                for i,q in enumerate(edge):
                    tangent=(edge[(i+1)%count]-edge[(i-1)%count]).normalized()
                    perp=Vector((-tangent.y,tangent.x))
                    for sign in (-1,1):
                        uv=q+perp*border*sign
                        rimvs.append(surface(uv.x,uv.y,lift+offset+.006))
                for i in range(count):
                    j=(i+1)%count;rimfaces.append((2*i,2*i+1,2*j+1,2*j))
                rb_line(tagged_line(K,name+'_rim_'+str(side),[tuple(surface(q.x,q.y,lift+offset+.006)) for q in edge],L['front'],closed=True))
        hood_lamp_points[side]={}
        for name,uv in [('inner',Vector(F['lamp'][1])),('outer',Vector(F['lamp'][3]))]:
            hood_lamp_points[side][name]=surface(uv.x,uv.y,.005)
        face('headlamp_housing',[Vector(q) for q in F['lamp']],lens,0,.010)
        face('headlamp_facet',[Vector(q) for q in [(-.166,-.078),(-.112,-.068),(.045,.115),(-.019,.106)]],plate,.009)
    for side in (-1,1):
        def signed(p):return [(side*x,z) for x,z in p]
        headlight(side)
        patch('lower_corner_'+str(side),signed(F['corner']),'FRONT',grille,.18,.008)
    # Owner rejected an inset closed lid: the reference bonnet meets the grille
    # brow and lamp tops, with side seams running back into the cowl. Its two
    # inner strokes describe pressed hood creases, not a separate panel perimeter.
    def fitted_seam(name,controls,r=.008):
        controls=[Vector(p) for p in controls];path=[];view=Vector((1,-1,1)).normalized()
        for q in cat(controls,12):
            query=Vector((q.x*side,q.y,q.z))
            hit,p,n,index=ev.ray_cast(query+view*3,-view)
            assert hit,('hood seam misses body',name,tuple(q))
            p.x*=side;n.x*=side
            path.append(p+n*.014)
        rb_line(tagged_line(K,name,[tuple(q) for q in path],L['body']))
    for side in (-1,1):
        # This joins the existing radiator-top stroke instead of drawing a second
        # parallel line across the front of the bonnet.
        canonical_start=project(grille_upper_join,'FRONT',.022)
        canonical_end=hood_lamp_points[1]['inner']
        join=[Vector((side*p.x,p.y,p.z)) for p in (canonical_start,canonical_end)]
        rb_line(tagged_line(K,'bonnet_grille_join_'+str(side),[tuple(q) for q in join],L['body']))
        outer=hood_lamp_points[side]['outer']
        side_points=[outer]+[project((side*x,y),'Z',.006) for x,y in ((1.04,-1.95),(1.045,-1.55),(1.00,-1.08))]
        side_points.append(project((side*windscreen_cowl_corner.x,windscreen_cowl_corner.y),'Z',.018))
        fitted_seam('bonnet_fender_seam_'+str(side),side_points,.008)
        if F['creases']:line('bonnet_pressed_crease_'+str(side),[(side*.48,-2.25),(side*.56,-1.93),(side*.68,-1.42),(side*.83,-1.01)],'Z',navy,.008)
    # A narrow polished stripe follows the top of the front wheel opening.
    for sign in (-1, 1):
        def wing(y,z):
            p=project((y,z),'X',.016)
            return Vector((sign*p.x,p.y,p.z))
        outer=[]; inner=[]
        for i in range(41):
            a=.182*math.pi+.655*math.pi*i/40
            w=.023*math.sin(math.pi*i/40)
            outer.append((-1.4+(.544+w)*math.cos(a),.43+(.539+w)*math.sin(a)))
            inner.append((-1.4+(.544-w)*math.cos(a),.43+(.539-w)*math.sin(a)))
        rb_print(K,'arch_catchlight_'+str(sign),outer+inner[-2:0:-1],wing,rb_rgb(RB_CREAM),L['body'],max_edge=.019)
    patch('lower_intake',F['intake'],'FRONT',grille,.10,.008)
    for i,(z,wt,wb) in enumerate(F['slats']):
        patch('lower_slat_'+str(i),[(-wt,z+.014),(wt,z+.014),(wb,z-.014),(-wb,z-.014)],'FRONT',dark,.30,0,.030)
    # Keep the existing steel-wheel construction; place it at the new axle/track dimensions.
    for axle,y in enumerate(axles):
        x=1.075
        noink(K.cyl('tyre_'+str(axle),x,y,R,R,.24,navy,axis='X',segments=64,smooth=True))
        noink(K.cyl('sidewall_'+str(axle),x+.13,y,R,.405,.055,dark,axis='X',segments=64,smooth=True))
        K.cyl('rim_'+str(axle),x+.165,y,R,.255,.030,silver,axis='X',segments=64,smooth=True)
        face=x+.185;bolt_dot(K,'hub_'+str(axle),(face,y,R),'X',.042,navy)
        for k in range(5):                                 # the windows between five spokes
            a0=2*math.pi*k/5+math.radians(18+13);a1=2*math.pi*(k+1)/5+math.radians(18-13);arc=[a0+(a1-a0)*j/8 for j in range(9)]
            vs=[(face+.003,y+math.cos(a)*.092,R+math.sin(a)*.092) for a in arc]+[(face+.003,y+math.cos(a)*.212,R+math.sin(a)*.212) for a in arc]
            mesh('slot_'+str(axle)+str(k),vs,[(j,j+1,j+10,j+9) for j in range(8)],navy)
    mirror=K.box('new_door_mirror',1.245,-.48,1.26,.27,.25,.14,body)
    bevel=mirror.modifiers.new('rounded_mirror','BEVEL');bevel.width=.055;bevel.segments=5
    noink(mirror)
    patch('tail_lamp',[(rear(y),z) for y,z in [(3.12,1.10),(3.23,1.025),(3.30,.76),(3.17,.79)]],'X',red,.08,.009)
    # Complete both sides of the rebuilt car, including the retained wheel assemblies.
    # The goods view sees the right side, but front/side inspection must show a whole car.
    from mathutils import Matrix
    bpy.context.view_layer.update()
    reflection=Matrix.Diagonal((-1,1,1,1))
    paired=('tyre_','sidewall_','rim_','hub_','slot_','front_door_','rear_door_',
            'quarter_glass','handle_','belt_trim','door_rub_strip','new_door_mirror','tail_lamp')
    for ob in list(col.objects):
        if ob.type=='MESH' and ob.name.startswith(paired):
            copy=ob.copy();copy.data=ob.data.copy();copy.name='far_'+ob.name
            col.objects.link(copy);copy.matrix_world=reflection@ob.matrix_world
    # Keep tyre/rim surfaces free of body stipple; the mask shader recognizes this
    # object index. This does not alter the wheel palette or exterior contour.
    for ob in [o for o in col.objects if o.name.startswith('far_') and 'line_path' in o.keys()]: bpy.data.objects.remove(ob, do_unlink=True)
    for ob in col.objects:
        name=ob.name.removeprefix('far_')
        if name.startswith(('tyre_','sidewall_','rim_','hub_','slot_')):ob.pass_index=73
    shell.data.materials.append(navy)
    bpy.context.view_layer.update()
    coords=[v.co for v in shell.data.vertices]
    dimensions=[max(p[i] for p in coords)-min(p[i] for p in coords) for i in range(3)]
    profile_envelope={}
    for p in coords:
        yy=round(float(p.y),3)
        profile_envelope[yy]=max(profile_envelope.get(yy,-99),float(p.z))
    return {'shell': shell, 'body_dimensions_xyz': dimensions, 'wheelbase': 3.69, 'wheel_diameter': .86}


RB_VIEWS['car'] = {'yaw': 43.5, 'elevation': 10.0}            # a car's front three quarters, low, as Rebirth's Car icon is drawn
RB_PALETTE['car_red'] = {'ramp': ((122, 45, 40), (172, 61, 51), (201, 85, 68)), 'gloss': True}             # Rebirth's Car icon: a brick red
RB_PALETTE['car_glass'] = {'ramp': ((62, 76, 96), (84, 98, 118), (100, 114, 134)), 'gloss': True}        # and its grey-blue glass
# a headlamp, in its own coordinates (along it from the grille outward and back, up it): swept back to a point, as the Car icon draws it
RB_CAR_LAMP = [(-0.30, 0.01), (-0.20, 0.085), (0.05, 0.11), (0.28, 0.13), (0.44, 0.15), (0.36, 0.05), (0.18, -0.03), (-0.06, -0.065), (-0.27, -0.06)]
RB_CAR_LABELS = {'body': 1, 'glass': 2, 'wheels': 3, 'front': 4, 'trim': 5}
# The saloon's own front end, as the Broken Car is built on it. Heights of the grille, the intake and the corner openings are as the
# builder takes them: 0.84 of each is the height above the ground.
RB_CAR_FRONT_OLD = {
    'nose': (-2.52, 1.13, .92, .98, .99, 1.02),            # the foremost section: where, half width, belt, top width, roof-edge and crown heights
    'trace': {},                                            # the bonnet's profile: changed heights (in the traced picture's pixels), by traced point
    'slope': None,                                          # the nose leaning back above a height: (the height, how fast)
    'grille': [(-.54, 1.0714), (-.27, 1.067), (0, 1.065), (.27, 1.067), (.54, 1.0714), (.47, .90), (.40, .868), (.30, .865), (-.30, .865), (-.40, .868), (-.47, .90)],
    'bars': ((1.025, .50), (.965, .47), (.908, .43)),
    'lamp': RB_CAR_LAMP, 'lamp_at': (.82, .80),
    'corner': [(.66, .56), (1.00, .60), (.97, .40), (.66, .38)],
    'intake': [(-.52, .62), (.52, .62), (.48, .36), (-.48, .36)],
    'slats': ((.545, .47, .46), (.455, .47, .46)),
    'creases': True,                                        # the two pressed creases on the bonnet
}
# The working Car's front end, after the Car icon (owner, 6 December: "the bonnet still carries a bit of the old model. The overly tall
# front bumper"): a lower nose that leans back into the bonnet with no upright lip above the grille, a plain bonnet without the pressed
# creases, larger lamps, and a deeper intake that is wider at the bottom, so that less of the bumper is a bare slab.
RB_CAR_FRONT = {
    'nose': (-2.52, 1.13, .84, .98, .90, .93),
    'trace': {60: 426},
    'slope': (.74, 3.5),
    'grille': [(-.61,1.065),(-.33,1.062),(0,1.06),(.33,1.062),(.61,1.065),
               (.56,.967),(.454,.816),(.31,.814),(-.31,.814),(-.454,.816),(-.56,.967)],
    'bars': ((1.036,.564),(.945,.51),(.85,.450)),
    'lamp': [(-.301,.005),(-.204,.105),(.072,.128),(.42,.181),
             (.302,.053),(.114,-.075),(-.146,-.091),(-.327,-.089)],
    'lamp_at': (.82,.755),
    'corner': [(.756,.627),(1.02,.641),(1.012,.475),(.753,.463)],
    'intake': [(-.48,.659),(.48,.659),(.644,.392),(-.644,.392)],
    'slats': ((.466,.55,.566),),
    'creases': False,
}


def rb_car_labels(col):
    """Every object of the car gets a part label, by what it is, so that the exporter can tell the parts apart."""
    L = RB_CAR_LABELS
    for ob in col.objects:
        name = ob.name.removeprefix('far_')
        if name.startswith(('tyre_', 'sidewall_', 'rim_', 'hub_', 'slot_')): ob['part_label'] = L['wheels']
        elif 'glass' in name or 'windscreen' in name: ob['part_label'] = L['glass']
        elif name.startswith(('grille', 'headlamp', 'lower_', 'bumper_', 'number_plate', 'painted_lamp')): ob['part_label'] = L['front']
        elif name.startswith(('passat_new_continuous_body', 'new_door_mirror', 'arch_catchlight_')): ob['part_label'] = L['body']
        else: ob['part_label'] = L['trim']


# The working Car's reflections. Paint: the bars that fall on its rounded shoulders, and not the one meant for the top of a bead,
# which washed the whole roof, bonnet and windscreen pale. Glass: none of the bars; each pane carries printed streaks instead.
RB_CAR_PAINT_LIGHTS = ('wall', 'shoulder', 'belly', 'edge')
# a streak: the pane, the way it is seen ('Z' from above, 'X' from the near side), a point its centre line passes through, the way that
# line runs (degrees), its width, and how far it stops short of the pane's edge
RB_CAR_STREAKS = (
    ('windscreen', 'Z', (-.20, -.42), 76.0, .38, .05),
    ('front_door_glass', 'X', (0.02, 1.22), 52.0, 0.13, 0.035),
    ('front_door_glass', 'X', (0.22, 1.22), 52.0, 0.05, 0.035),
    ('rear_door_glass', 'X', (0.98, 1.22), 52.0, 0.11, 0.035),
)


# a sweep of light on the bonnet, seen from above: where it starts and ends, its greatest width, and how far it bows to one side
RB_CAR_SWEEPS = (
    ((-.52,-2.32),(-.78,-1.09),.20,.01),
    ((.44,-2.32),(.72,-1.04),.19,-.035),
    ((-.68,.55),(.57,.54),.21,-.032),
)


def rb_car_sweep(K, name, shell, a, b, width, bow):
    """One cream sweep of reflected light, printed on the body's top: pointed at both ends, widest in the middle, slightly bowed."""
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([v.co.copy() for v in shell.data.vertices], [tuple(f.vertices) for f in shell.data.polygons])
    ax, ay = a; bx, by = b; length = math.hypot(bx - ax, by - ay); nx, ny = -(by - ay) / length, (bx - ax) / length
    def at(t, side):
        w = width * math.sin(math.pi * t) ** 0.7 * side * 0.5 + bow * math.sin(math.pi * t)
        return (ax + (bx - ax) * t + nx * w, ay + (by - ay) * t + ny * w)
    n = 24; outline = [at(k / n, 1) for k in range(n + 1)] + [at(k / n, -1) for k in range(n - 1, 0, -1)]
    def here(u, v):
        hit = tree.ray_cast(Vector((u, v, 4.0)), Vector((0, 0, -1)))[0]
        assert hit is not None, ('the sweep misses the body', name)
        return hit + Vector((0, 0, 0.006))
    return rb_print(K, name, outline, here, rb_rgb(RB_CREAM), RB_CAR_LABELS['body'], max_edge=0.03)


def rb_car_streak(K, name, pane, axis, through, angle, width, inset):
    """One cream reflection streak, printed on a pane of glass: a straight band from edge to edge of the pane, stopping short of both."""
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([v.co.copy() for v in pane.data.vertices], [tuple(f.vertices) for f in pane.data.polygons])
    if axis == 'Z': cast = lambda u, v: tree.ray_cast(Vector((u, v, 4.0)), Vector((0, 0, -1)))[0]; lift = Vector((0, 0, 0.008))
    else: cast = lambda u, v: tree.ray_cast(Vector((3.0, u, v)), Vector((-1, 0, 0)))[0]; lift = Vector((0.008, 0, 0))
    dx, dy = math.cos(math.radians(angle)), math.sin(math.radians(angle)); ends = []
    for side in (-0.5, 0.5):                                  # each long edge of the band: where it enters and leaves the pane
        ox, oy = through[0] - dy * width * side, through[1] + dx * width * side
        on = [k * 0.005 for k in range(-600, 601) if cast(ox + dx * k * 0.005, oy + dy * k * 0.005) is not None]
        assert on and on[-1] - on[0] > 2.5 * inset, ('the streak misses the pane', name)
        ends.append(((ox + dx * (on[0] + inset), oy + dy * (on[0] + inset)), (ox + dx * (on[-1] - inset), oy + dy * (on[-1] - inset))))
    outline = [ends[0][0], ends[0][1], ends[1][1], ends[1][0]]
    here = lambda u, v: (cast(u, v) or cast(*through)) + lift
    return rb_print(K, name, outline, here, rb_rgb(RB_CREAM), RB_CAR_LABELS['glass'], max_edge=0.03)


def build_car():
    rb_setup('car'); col = open_collection('ICON_car'); K = Kit(col)
    car = rb_saloon(K, col, lights=RB_CAR_PAINT_LIGHTS, glass_lights=(), front=RB_CAR_FRONT); rb_car_labels(col)
    for ob in col.objects:                                    # glass: flat, with no dots
        if ob.get('part_label') == RB_CAR_LABELS['glass']: pw_clean_water(ob)
    for k, (pane, axis, through, angle, width, inset) in enumerate(RB_CAR_STREAKS):
        rb_car_streak(K, 'glass_streak_%d' % k, bpy.data.objects[pane], axis, through, angle, width, inset)
    for k, (a, b, width, bow) in enumerate(RB_CAR_SWEEPS):
        rb_car_sweep(K, 'bonnet_sweep_%d' % k, car['shell'], a, b, width, bow)
    info = rb_contract(K, [car['shell'].name], 'a four-door saloon car', 'car_v5_short_saloon')
    info['dimensions'] = {k: v for k, v in car.items() if k != 'shell'}
    info['stipple'].update(dark_below=36, strength=.18, dot_radius_fraction=.003, spacing_fraction=.014)
    return info
