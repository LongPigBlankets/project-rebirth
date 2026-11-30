"""Cleanroom G3, 24 m square. Author in metres with east/up/south coordinates."""
import math
import sys
from pathlib import Path

project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
import industrial_finishes
PIVOTS.clear()
shell=paint('CleanroomPanel')
steelcase=paint('CleanroomPlantCase')
glass_panel=paint('CleanroomVisionGlass')
seal=paint('CleanroomGraphite')
roof_skin=paint('CleanroomMembrane')
industrial_finishes.bind(stainless,project,'SatinSteel')
industrial_finishes.bind(iron,project,'WorkingSteel')
industrial_finishes.bind(concrete,project,'FineConcrete')
W,E,N,S=-11.4,7.8,-10.2,9.0
DECK=5.60
FLOOR=1.30
SUITE_W,SUITE_E=-6.64,-.82
FRONT,BACK=10.79,8.12

def box(b,n,p,size,m,edge=0):
    if b.lod=='far' and n in {
        'Sawcut_bay','Panel_clip','Lower_post','Window_mullion','Roof_end_bridge_trim',
        'Cross_mullion','Well_light_baffle','Recessed_ceiling_light','Support_shoe','Interior_work_surface',
        'Tool_pedestal','Inspection_unit','Inspection_window','Walkway_seam','Condenser_louvre_clip'
    }:return
    return b.box(n,p,size,m,bevel=edge if b.lod=='near' else 0)

def cyl(b,n,p,r,length,axis,m):
    return b.cyl(n,p,r,length,m,axis=axis,n=lod_pick(b,28,16,8))

def wall_box(b,n,axis,plane,u,y,w,h,t,m):
    if axis=='z':return box(b,n,(u,y,plane),(w,h,t),m)
    return box(b,n,(plane,y,u),(t,h,w),m)

def frame(b,n,axis,plane,u,y,w,h,bar,thick,m):
    for sign in (-1,1):
        wall_box(b,n+'_head',axis,plane,u,y+sign*(h-bar)/2,w,bar,thick,m)
        wall_box(b,n+'_jamb',axis,plane,u+sign*(w-bar)/2,y,bar,h-2*bar,thick,m)

class AssemblyMesh:
    """An individually editable cassette or grille made from several material sections."""
    def __init__(self):
        self.points=[];self.faces=[];self.roles=[]
    def add(self,verts,faces,material):
        first=len(self.points);self.points.extend(verts)
        self.faces.extend(tuple(first+i for i in f) for f in faces)
        self.roles.extend([material]*len(faces))
    def rect(self,x,y,z,w,h,d,m):
        self.add([(x+i*w/2,y+j*h/2,z+k*d/2) for i in (-1,1) for j in (-1,1) for k in (-1,1)],
                 [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
    def turned(self,x,z,profile,n,m):
        verts=[(x+r*math.cos(math.tau*i/n),y,z+r*math.sin(math.tau*i/n)) for y,r in profile for i in range(n)]
        faces=[tuple(range(n)),tuple(reversed(range(len(verts)-n,len(verts))))]
        faces.extend((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n))
        self.add(verts,faces,m)
    def emit(self,b,name):
        ob=surface(b,name,self.points,self.faces,self.roles[0],False)
        slots={self.roles[0]:0}
        for m in self.roles:
            if m not in slots:
                slots[m]=len(ob.data.materials);ob.data.materials.append(m)
        for f,m in zip(ob.data.polygons,self.roles):f.material_index=slots[m]
        return ob

def base(b):
    # Continuous poured slab. Cut back the unused southeast corner beyond the stair approach.
    outline=[(-11.8,-11.8),(11.8,-11.8),(11.8,-4.1),(10.1,7.31),
             (7.8,9.70),(-.6,11.8),(-8.52,11.8),(-11.8,9.70)]
    def clip(poly,axis,limit,keep_above):
        clipped=[]
        for a,c in zip(poly,poly[1:]+poly[:1]):
            a_in=(a[axis]>=limit) if keep_above else (a[axis]<=limit)
            c_in=(c[axis]>=limit) if keep_above else (c[axis]<=limit)
            if a_in:clipped.append(a)
            if a_in!=c_in:
                f=(limit-a[axis])/(c[axis]-a[axis])
                clipped.append(tuple(a[i]+f*(c[i]-a[i]) for i in (0,1)))
        return clipped
    def pour(name,poly,low,high):
        n=len(poly)
        if n<3:return
        verts=[(x,y,z) for y in (low,high) for x,z in poly]
        faces=[tuple(range(n)),tuple(range(n,2*n))]
        faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        surface(b,name,verts,faces,concrete,False)
    pour('Raft',outline,0,.32)
    if b.lod!='far':
        pitch=23.6/8
        for i in range(8):
            for j in range(8):
                lo=-11.8+i*pitch;z0=-11.8+j*pitch;poly=outline
                for axis,limit,above in [(0,lo+.007,True),(0,lo+pitch-.007,False),(1,z0+.007,True),(1,z0+pitch-.007,False)]:
                    poly=clip(poly,axis,limit,above)
                pour('Sawcut_bay',poly,.319,.333)
    for x,z in [(-10.13,10.04),(6.73,9.49),(10.83,-1.80),(-10.7,-11.15)]:
        grate=AssemblyMesh();grate.rect(x,.34,z,.45,.016,.60,seal)
        for j in range(9 if b.lod!='far' else 0):grate.rect(x,.355,z-.257+j*.064,.40,.017,.025,iron)
        grate.emit(b,'Drain_grating')
    box(b,'Raised_floor',(-1.8,1.235,-.6),(19.2,.13,19.2),steelcase)
    for x in (W+.14,E-.14,-1.8):
        for z in (N+.16,-5.2,.1,4.5,S-.16):
            box(b,'Support_shoe',(x,.39,z),(.32,.11,.32),stainless)
            box(b,'Plenum_bearer',(x,.80,z),(.14,.75,.14),iron)

def screen(b,axis,plane,u,width,height,y):
    mesh=AssemblyMesh()
    def rect(offset,along,yy,w,h,depth,mat):
        if axis=='z':mesh.rect(along,yy,plane+offset,w,h,depth,mat)
        else:mesh.rect(plane+offset,yy,along,depth,h,w,mat)
    rect(0,u,y,width,height,.072,seal)
    for i in range(lod_pick(b,8,5,3)):
        yy=y-height*.43+i*(.86*height)/(lod_pick(b,8,5,3)-1)
        rect(.052,u,yy,width-.06,.024,.039,iron)
    for i in range(3 if b.lod!='far' else 0):rect(.067,u+(i-1)*width*.33,y,.022,height-.02,.030,steelcase)
    mesh.emit(b,'Return_air_screen')

def facade(b,axis,plane,start,end,sign,opening):
    """Panel joints and the high window band run past the material doors; each door has a real opening."""
    pitch=(end-start)/12
    cuts={round(start+i*pitch,6) for i in range(13)}
    if opening:cuts.update(opening[:2])
    for lo,hi in zip(sorted(cuts),sorted(cuts)[1:]):
        if hi-lo<.012:continue
        u=(lo+hi)/2;w=hi-lo
        cut=opening and opening[0]<u<opening[1]
        # Full-height opening at the front lets the annex extend into the production room.
        if cut and axis=='z' and sign==1:
            wall_box(b,'South_vision_glass',axis,plane,u,3.98,w-.055,.78,.034,glass_panel)
            wall_box(b,'Window_mullion',axis,plane,lo+.025,3.98,.048,.85,.10,stainless)
            for y,h,m in [(4.47,.15,blue),(4.66,.21,shell),(4.86,.15,seal),(5.18,.47,blue),(5.48,.13,stainless)]:
                wall_box(b,'Plenum_fascia',axis,plane+.022,u,y,w-.004,h,.12,m)
            continue
        if not cut:
            if sign>0:screen(b,axis,plane,u,w-.045,.65,.83)
            else:wall_box(b,'Plenum_louvre',axis,plane,u,.84,w-.043,.66,.091,seal)
            wall_box(b,'Plinth_strip',axis,plane,u,1.22,w,.14,.13,stainless)
        for bottom,top in ([(max(1.30,opening[3]),3.55)] if cut else [(1.30,3.55)]):
            wall_box(b,'Welded_wall',axis,plane,u,(bottom+top)/2,w-.008,top-bottom,.094,shell)
        if axis=='z' and sign==1:
            wall_box(b,'South_vision_glass',axis,plane,u,3.98,w-.055,.78,.034,glass_panel)
            wall_box(b,'Window_mullion',axis,plane,u-w/2,3.98,.048,.85,.10,stainless)
        else:wall_box(b,'Upper_panel',axis,plane,u,3.98,w-.008,.86,.094,shell)
        for y,h,m in [(4.47,.15,blue),(4.66,.21,shell),(4.86,.15,seal),(5.18,.47,blue),(5.48,.13,stainless)]:
            wall_box(b,'Plenum_fascia',axis,plane+sign*.022,u,y,w-.004,h,.12,m)
        if w>.25:
            for yy in (1.46,3.37,4.65):wall_box(b,'Panel_clip',axis,plane+sign*.057,lo+.065,yy,.045,.059,.018,iron)
        if not cut or opening[2]>.6:
            wall_box(b,'Lower_post',axis,plane,lo+.035,.82,.071,.87,.145,stainless)
    for y,m in [(3.54,stainless),(4.415,blue),(5.56,stainless)]:
        wall_box(b,'Horizontal_flashing',axis,plane+sign*.068,(start+end)/2,y,end-start,.054,.075,m)

def envelope(b):
    facade(b,'z',S,W,E,1,(SUITE_W,SUITE_E,.38,3.95))
    facade(b,'z',N,W,E,-1,None)
    facade(b,'x',W,N,S,-1,(-7.53,-6.47,.78,1.70))
    facade(b,'x',E,N,S,1,(-5.53,-4.47,.78,1.70))
    # The shutter occupies the gap below the raised floor. Continue the plenum up to each jamb.
    for x in (W,E):
        for z in (N,S):box(b,'Corner_seal',(x,3.03,z),(.134,5.16,.134),stainless)
    for axis,p,u in [('z',N,-9.5),('z',N,-6.05),('x',W,-3.26),('z',S,-9.34)]:
        frame(b,'Attachment_bay_flange',axis,p+(-.068 if p<0 else .068),u,2.56,2.94,2.23,.037,.040,stainless)
    for xx in (-9.35,-6.2,-2.6,1.30,4.85,6.40):
        for z in (-7.80,-1.0,6.52):
            box(b,'Plenum_column',(xx,3.15,z),(.15,3.69,.15),stainless)
        box(b,'Interior_work_surface',(xx,2.25,6.02),(1.54,.085,.80),stainless)
        for dx in (-.53,.53):box(b,'Tool_pedestal',(xx+dx,1.77,6.02),(.35,.89,.72),steelcase)
        box(b,'Inspection_unit',(xx,2.75,6.02),(.91,.90,.59),shell,.030)
        box(b,'Inspection_window',(xx,2.90,6.33),(.66,.32,.025),gasket_mat)
    wall_box(b,'Accent_Process_monitor','z',S+.067,5.63,3.98,2.58,.76,.057,gasket_mat)
    for j in range(3):
        wall_box(b,'Monitor_lens','z',S+.104,4.87+j*.72,4.00,.61,.47,.018,led_teal)
        for i in range(3):wall_box(b,'Monitor_trace','z',S+.118,4.87+j*.72,3.87+i*.10,.38-.07*i,.016,.009,steelcase)

gasket_mat=seal

def cassette(b,x,z):
    m=AssemblyMesh()
    m.rect(x,5.64,z,1.20,.091,.60,seal)
    if b.lod=='far':
        m.turned(x,z,[(5.686,.18),(5.967,.14)],8,stainless)
        m.emit(b,'Hero_FFU_cassette')
        return
    if b.lod=='medium':
        m.turned(x,z,[(5.686,.186),(5.76,.16),(5.967,.14)],8,steelcase)
        for sign in (-1,1):m.rect(x+sign*.38,5.698,z,.31,.025,.42,seal)
        m.emit(b,'Hero_FFU_cassette')
        return
    m.rect(x,5.696,z,1.15,.027,.551,stainless)
    sides=lod_pick(b,12,8,6)
    m.turned(x,z,[(5.716,.185),(5.76,.181),(5.78,.155),(5.922,.155),(5.951,.133)],sides,steelcase)
    m.turned(x,z,[(5.95,.102),(5.968,.102)],sides,stainless)
    for sign in (-1,1):
        xx=x+sign*.382
        m.rect(xx,5.718,z,.315,.017,.418,seal)
        for j in range(lod_pick(b,4,1,1)):
            m.rect(xx,5.734,z+(j-(lod_pick(b,4,1,1)-1)/2)*(.338/lod_pick(b,4,1,1)),.292,.017,.026,stainless)
    m.emit(b,'Hero_FFU_cassette')

def deck(b):
    # The four glass lanes are real openings in the roof mesh, with distinct gasketed ends.
    sky=[N+4.14+4.54*j for j in range(4)]
    edges=[N]+[v for z in sky for v in (z-.42,z+.42)]+[S]
    for a,c in zip(edges[::2],edges[1::2]):
        box(b,'Walk_on_deck',(-1.8,5.546,(a+c)/2),(19.2,.108,c-a),seal)
    for j,z in enumerate(sky):
        for x in (W+.36,E-.36):box(b,'Roof_end_bridge',(x,5.546,z),(.72,.108,.84),steelcase)
        # Transparent panes over continuous opaque-free wells. Light baffles are below, clear of the glass.
        length=17.76;count=12
        for i in range(count):
            x=W+.72+(i+.5)*length/count
            box(b,'Walk_on_glass_'+str(j+1),(x,5.612,z),(length/count-.021,.032,.799),glass_panel)
            box(b,'Cross_mullion',(x-length/count/2,5.627,z),(.035,.065,.85),stainless)
            box(b,'Well_light_baffle',(x,5.01,z),(length/count-.04,.03,.75),stainless)
            box(b,'Recessed_ceiling_light',(x,5.037,z),(.55,.022,.12),led_teal)
        for sign in (-1,1):
            box(b,'Skylight_service_apron',(-1.8,5.610,z+sign*.505),(17.81,.022,.18),blue)
            box(b,'Flush_glazing_bar',(-1.8,5.637,z+sign*.42),(17.84,.034,.052),stainless)
    # Twelve rows of twelve modules. The wider breaks after every four columns are service aisles.
    xs=[W+1.10+.60+block_i*5.79+i*1.31 for block_i in range(3) for i in range(4)]
    centres=[(x,N+1.04+band*4.54+row*.95) for band in range(4) for row in range(3) for x in xs]
    for x,z in centres:cassette(b,x,z)
    def witness_marks():
        m=AssemblyMesh()
        for x,z in centres:
            x+=.050
            if b.lod=='near':m.turned(x,z,[(5.968,.019),(5.978,.019)],6,seal)
            else:
                m.add([(x-.015,5.972,z-.012),(x+.018,5.972,z),(x-.015,5.972,z+.012)],[(0,2,1)],seal)
        m.emit(b,'Shaft_rotation_marks')
    moving(b,'FanDeck',(0,0,0),witness_marks)
    # Deck panel joints and anti-slip walkways are distinct from the gasketed fan cassettes.
    for xx in [W+.60,W+6.58,W+12.37,E-.53]:
        for lo,hi in zip(edges[::2],edges[1::2]):
            box(b,'Enamel_service_lane',(xx,5.609,(lo+hi)/2),(.49,.016,hi-lo),blue)
            box(b,'Walkway_seam',(xx,5.621,(lo+hi)/2),(.035,.010,hi-lo),gasket_mat)
    for xx in (W+.29,E-.29):
        for lo,hi in zip(edges[::2],edges[1::2]):
            box(b,'Toe_line',(xx,5.609,(lo+hi)/2),(.34,.017,hi-lo),blue)
    # East opening is exactly opposite the stair's final landing.
    for ax,az,bx,bz in [(W,N,E,N),(W,N,W,S),(W,S,E,S),(E,N,E,-7.04),(E,-5.90,E,-3.91),(E,-2.53,E,S)]:
        handrail(b,'Deck_guard',[(ax,az),(bx,bz)],5.63,height=.98,m=safety_yellow,post_spacing=1.58)

def door(b,group,axis,plane,start,end,opening,face_sign):
    """The sliding panel parks alongside the partition, on its own track."""
    span=1.02
    for a,c in [(start,opening-span/2),(opening+span/2,end)]:
        if c>a:wall_box(b,'Suite_partition',axis,plane,(a+c)/2,2.48,c-a,2.36,.09,shell)
    wall_box(b,'Suite_lintel',axis,plane,opening,3.53,span,.26,.09,shell)
    for u in (opening-span/2,opening+span/2):
        wall_box(b,'Suite_door_seal',axis,plane,u,2.35,.025,2.10,.13,seal)
    track=plane+face_sign*.089
    wall_box(b,'Suite_door_operator',axis,track,opening+(.47 if axis=='z' else -.47),3.48,2.11,.15,.16,steelcase)
    def leaf():
        for y,h in ((1.71,.82),(3.23,.34)):
            wall_box(b,'Suite_leaf_skin',axis,track,opening,y,1.01,h,.055,steelcase)
        frame(b,'Suite_leaf_frame',axis,track,opening,2.59,1.01,.95,.055,.063,stainless)
        wall_box(b,'Suite_door_glass',axis,track,opening,2.59,.91,.85,.028,glass_panel)
    moving(b,group,(0,0,0),leaf)

def rail_post(b,name,p,q,width,material):
    # One socket and one post at a shared corner or landing, including sloped-to-level transitions.
    for other in b.guard_post_bases:
        if abs(p[0]-other[0])<.045 and abs(p[2]-other[2])<.045 and abs(p[1]-other[1])<.085:return
    b.guard_post_bases.append(p)
    b.beam(name,p,q,width,material)

def handrail(b,name,points,y,height,m,post_spacing=1.6):
    for (ax,az),(cx,cz) in zip(points,points[1:]):
        count=max(1,math.ceil(math.hypot(cx-ax,cz-az)/post_spacing))
        for i in range(count+1):
            x=ax+(cx-ax)*i/count;z=az+(cz-az)*i/count
            rail_post(b,name+'_post',(x,y,z),(x,y+height,z),.045,m)
        for h in ((height,height/2) if b.lod!='far' else (height,)):
            b.beam(name+'_rail',(ax,y+h,az),(cx,y+h,cz),.04,m)

def stair(b,name,start,end,bottom,top,width,steps):
    x,z=start;dx=end[0]-x;dz=end[1]-z;run=math.hypot(dx,dz)
    nx=-dz/run;nz=dx/run
    def pt(f,h,offset):return (x+dx*f+nx*offset,h,z+dz*f+nz*offset)
    for i in range(steps):
        y=bottom+(i+1)*(top-bottom)/steps
        dim=(width,.07,run/steps) if abs(dz)>abs(dx) else (run/steps,.07,width)
        box(b,name+'_tread',pt((i+.5)/steps,y-.035,0),dim,iron)
        dim=(width,.022,.044) if abs(dz)>abs(dx) else (.044,.022,width)
        box(b,name+'_nosing',pt((i+.09)/steps,y+.006,0),dim,safety_yellow)
    for side in (-1,1):
        k=side*(width/2-.035)
        b.beam(name+'_stringer',pt(0,bottom-.02,k),pt(1,top-.085,k),.115,steelcase)
        for f in (0,.5,1):
            yy=bottom+f*(top-bottom)
            rail_post(b,name+'_post',pt(f,yy+.03,k),pt(f,yy+.96,k),.045,safety_yellow)
        for h in (.51,.96):
            b.beam(name+'_rail',pt(0,bottom+h,k),pt(1,top+h,k),.049,safety_yellow)

def gowning(b):
    centre=(SUITE_W+SUITE_E)/2
    box(b,'Suite_floor',(centre,1.226,(FRONT+BACK)/2),(SUITE_E-SUITE_W,.148,FRONT-BACK),steelcase)
    for x in (SUITE_W+.15,SUITE_E-.15):
        for z in (FRONT-.17,BACK+.15):box(b,'Suite_foundation',(x,.74,z),(.26,.82,.26),concrete)
    for x in (SUITE_W,SUITE_E):wall_box(b,'Suite_side','x',x,(FRONT+BACK)/2,2.48,FRONT-BACK,2.36,.095,shell)
    # Exterior has a single door. The other two bays are fixed, glazed above a continuous knee wall.
    door(b,'EntryDoor','z',FRONT,SUITE_W,-4.7,-5.78,1)
    for a,c in [(-4.70,-2.79),(-2.79,SUITE_E)]:
        u=(a+c)/2;w=c-a
        wall_box(b,'Suite_window_apron','z',FRONT,u,1.65,w,.70,.107,steelcase)
        for side in (-1,1):wall_box(b,'Suite_corner_enamel','z',FRONT+.063,u+side*(w/2-.060),1.65,.12,.70,.026,blue)
        wall_box(b,'Suite_window_header','z',FRONT,u,3.40,w,.51,.107,shell)
        frame(b,'Suite_fixed_frame','z',FRONT,u,2.57,w,1.16,.071,.121,stainless)
        wall_box(b,'Suite_fixed_glass','z',FRONT,u,2.57,w-.14,1.02,.03,glass_panel)
        wall_box(b,'Suite_sill','z',FRONT+.08,u,1.99,w,.072,.15,steelcase)
    for x,group in [(-4.70,'GownDoor'),(-2.79,'ShowerDoor')]:
        door(b,group,'x',x,BACK,FRONT,9.62,1)
    door(b,'RoomDoor','z',BACK,SUITE_W,SUITE_E,-1.90,-1)
    for x in (-5.76,-3.73,-1.82):
        box(b,'Suite_ambient_light',(x,3.58,9.72),(.72,.03,.15),shell)
    roof_y=3.735
    for i in range(6):
        box(b,'Suite_roof_panel',(SUITE_W+(i+.5)*(SUITE_E-SUITE_W)/6,roof_y,9.46),((SUITE_E-SUITE_W)/6-.013,.15,2.93),roof_skin)
    box(b,'Suite_roof_fascia',(centre,roof_y,FRONT+.116),(6.02,.20,.12),stainless)
    box(b,'Suite_roof_entry_hood',(-5.68,3.65,FRONT+.31),(2.05,.11,.56),blue,.025)
    for x in (-6.46,-4.92):
        b.beam('Suite_roof_hood_bracket',(x,3.36,FRONT+.06),(x,3.62,FRONT+.49),.057,iron)
    for i,x in enumerate((-5.72,-3.74,-1.78)):
        box(b,'Suite_status_bezel',(x,3.36,FRONT+.075),(.36,.12,.05),seal)
        for j in range(3):cyl(b,'Accent_Gown_indicator',(x-.105+j*.105,3.36,FRONT+.107),.030,.025,'z',beacon_green if j==i else iron)
    box(b,'Suite_entry_reader',(-5.14,2.46,FRONT+.07),(.14,.25,.07),seal)
    box(b,'Suite_reader_light',(-5.14,2.49,FRONT+.114),(.09,.08,.01),led_teal)
    box(b,'Suite_boot_bench',(-5.75,1.77,8.50),(1.30,.095,.39),steelcase)
    for x in (-6.24,-5.26):box(b,'Suite_bench_leg',(x,1.52,8.50),(.10,.44,.30),iron)
    box(b,'Suite_locker_back',(-3.75,2.35,8.37),(1.52,1.88,.16),steelcase)
    for x in (-4.27,-3.76,-3.25):
        for y in (1.54,2.98):box(b,'Suite_locker_shelf',(x,y,8.56),(.50,.06,.39),stainless)
        box(b,'Suite_gown_body',(x,2.27,8.62),(.28,.75,.12),shell,.035)
        for s in (-1,1):
            b.beam('Suite_gown_sleeve',(x+s*.13,2.62,8.62),(x+s*.205,2.28,8.66),.084,shell)
        box(b,'Suite_gown_collar',(x,2.64,8.62),(.102,.062,.071),seal)
    for z in (8.72,9.43,10.22):
        box(b,'Suite_nozzle_column',(SUITE_E-.09,2.40,z),(.115,1.75,.37),steelcase)
    def nozzles():
        for z in (8.72,9.43,10.22):
            for y in (1.85,2.32,2.79):
                cyl(b,'Suite_shower_ball',(SUITE_E-.163,y,z),.073,.068,'x',stainless)
                cyl(b,'Suite_nozzle_throat',(SUITE_E-.204,y,z),.036,.014,'x',seal)
    moving(b,'AirShowerNozzles',(0,0,0),nozzles)
    for x in (-6.2,-5.04):
        box(b,'Suite_porch_support',(x,.79,11.38),(.11,.93,.12),steelcase)
    box(b,'Suite_entry_landing',(-5.75,1.25,11.31),(1.72,.10,.99),iron)
    handrail(b,'Suite_porch_guard',[(-6.61,11.78),(-4.89,11.78),(-4.89,10.86)],FLOOR,height=.97,m=safety_yellow)
    stair(b,'Suite_entry_steps',(-8.40,11.31),(-6.61,11.31),.337,FLOOR,.93,6)

def access_stair(b):
    x=9.07;width=1.48
    stair(b,'East_lower',(x,6.58),(x,2.95),.337,2.97,width,14)
    box(b,'Rest_landing',(x,2.913,2.36),(width,.114,1.18),iron)
    for xx in (x-width/2+.035,x+width/2-.035):
        handrail(b,'Rest_guard',[(xx,2.95),(xx,1.77)],2.97,height=.96,m=safety_yellow)
    stair(b,'East_upper',(x,1.77),(x,-1.86),2.97,DECK,width,14)
    box(b,'Upper_landing',((E+x+width/2)/2,DECK-.055,-2.885),(x+width/2-E,.11,2.05),iron)
    handrail(b,'Upper_guard',[(E,-3.89),(x+width/2-.035,-3.89),(x+width/2-.035,-1.86)],DECK,height=.96,m=safety_yellow)
    handrail(b,'Upper_return',[(E,-2.53),(x-width/2+.035,-2.53),(x-width/2+.035,-1.86)],DECK,height=.96,m=safety_yellow)
    for z,top in [(2.84,2.85),(1.85,2.85),(-1.98,5.48),(-3.81,5.48)]:
        for xx in (x-.66,x+.66):
            box(b,'Stair_stanchion',(xx,(top+.34)/2,z),(.10,top-.34,.10),steelcase)
            box(b,'Stair_foot',(xx,.368,z),(.24,.065,.24),stainless)
        b.beam('Stair_crossbrace',(x-.66,.48,z),(x+.66,top-.15,z),.056,iron)

def utilities(b):
    x,z=9.64,-8.10
    for dx in (-.91,.91):
        for dz in (-.91,.91):
            box(b,'Tower_column',(x+dx,3.00,z+dz),(.16,5.32,.16),steelcase)
            box(b,'Tower_foot',(x+dx,.39,z+dz),(.38,.12,.38),stainless)
    for dz in (-.91,.91):
        for a,c in ((.50,2.92),(2.92,5.56)):
            for sign in (-1,1):
                b.beam('Tower_crossbrace',(x+sign*.87,a,z+dz),(x-sign*.87,c,z+dz),.08,iron)
    box(b,'Plant_tray',(x,5.58,z),(2.35,.18,2.38),blue)
    box(b,'Condenser_body',(x,7.10,z),(2.18,2.90,2.18),steelcase,.033)
    for axis,plane in [('z',z+1.11),('z',z-1.11),('x',x+1.11),('x',x-1.11)]:
        u=x if axis=='z' else z
        wall_box(b,'Condenser_intake',axis,plane,u,7.12,1.91,2.47,.055,seal)
        for i in range(lod_pick(b,20,12,6)):
            y=5.96+i*2.31/(lod_pick(b,20,12,6)-1)
            wall_box(b,'Condenser_louvre',axis,plane,u,y,1.85,.046,.104,stainless)
        for side in (-1,1):
            wall_box(b,'Plant_edge_trim',axis,plane,u+side*1.01,7.10,.076,2.84,.136,steelcase)
    cyl(b,'Head_plenum',(x,8.60,z),1.01,.18,'y',seal)
    def fan():
        cyl(b,'Condenser_hub',(x,8.73,z),.14,.14,'y',stainless)
        for i in range(8):
            angle=i*math.tau/8
            p=(x+.11*math.cos(angle),8.725,z+.11*math.sin(angle))
            q=(x+.78*math.cos(angle+.25),8.716,z+.78*math.sin(angle+.25))
            b.beam('Condenser_vane',p,q,.118,steelcase)
    moving(b,'CondenserFan',(x,8.73,z),fan)
    for radius in (.35,.62,.94):
        count=lod_pick(b,32,20,12)
        path=[(x+radius*math.cos(i*math.tau/count),8.908,z+radius*math.sin(i*math.tau/count)) for i in range(count+1)]
        lean_tube(b,'Condenser_guard',path,.018,lod_pick(b,8,6,4),stainless)
    for i in range(4):
        a=i*math.pi/2
        b.beam('Guard_stay',(x+.045*math.cos(a),8.967,z+.045*math.sin(a)),(x+.99*math.cos(a),8.849,z+.99*math.sin(a)),.037,iron)
    # Flush bridge to the chiller's service face; the handrails stop at the deck gate.
    box(b,'Chiller_access_bridge',(9.35,5.545,-6.47),(3.10,.11,1.16),iron)
    handrail(b,'Chiller_south_guard',[(E,-5.91),(10.88,-5.91),(10.88,-7.04)],DECK,height=.98,m=safety_yellow)
    handrail(b,'Chiller_north_guard',[(E,-7.03),(8.54,-7.03)],DECK,height=.98,m=safety_yellow)
    for xx in (8.60,10.61):
        b.beam('Chiller_deck_knee',(xx,4.52,-7.19),(xx,5.49,-6.06),.094,steelcase)
    # Two insulated headers rise outside the north wall and enter normally at the back of the chiller.
    for i in range(2):
        ax=4.79+i*.64;bx=9.20+i*.66;bend_z=-10.71-i*.43;yy=7.14+i*.42
        pipe(b,'Plant_header',[(ax,4.72,N+.04),(ax,4.72,bend_z),(ax,yy,bend_z),(bx,yy,bend_z),(bx,yy,z-1.04)],.14,stainless,bend=.22,sides=lod_pick(b,12,8,6))
        for zz,xx,y in [(N-.09,ax,4.72),(z-1.19,bx,yy)]:
            cyl(b,'Header_flange',(xx,y,zz),.204,.09,'z',steelcase)
        for xx in (6.44,8.37):
            cyl(b,'Header_band',(xx,yy,bend_z),.155,.083,'x',blue)
            if i==0:
                box(b,'Header_support',(xx,(.34+yy-.15)/2,bend_z),(.10,yy-.49,.10),steelcase)
                box(b,'Header_foot',(xx,.393,bend_z),(.32,.106,.32),stainless)
            else:
                b.beam('Header_support_arm',(xx,yy-.69,-10.71),(xx,yy-.15,bend_z),.077,steelcase)
    for i in (-1,1):
        zz=z+i*.44
        pipe(b,'Chilled_water_loop',[(E-.02,4.20,zz),(8.19,4.20,zz),(8.19,5.08,zz),(9.32+i*.20,5.08,zz),(9.32+i*.20,5.69,zz)],.112,stainless,bend=.16)
        for xx in (E+.083,8.02):cyl(b,'Wall_union',(xx,4.20,zz),.157,.062,'x',blue)
    xx,yy,zz=port_back('air_in')
    pipe(b,'Makeup_air',[(xx,yy,zz),(11.18,yy,zz),(11.18,2.15,zz),(11.18,2.15,-9.68),(E-.01,2.15,-9.68)],.136,stainless,bend=.20)
    zz=-9.68
    for xx in (10.31,8.32):
        cyl(b,'Supply_clamp',(xx,2.15,zz),.16,.077,'x',blue)
        box(b,'Pipe_support',(xx,1.23,zz),(.068,1.80,.07),iron)
    for j in range(2):
        xx=4.72+j*.34;yy=.66+j*.25
        pipe(b,'Front_service_return',[(xx,.34,9.34),(xx,yy,9.34),(6.85,yy,9.34),(6.85,yy,S-.03)],.071,stainless,bend=.108)
        for xxx in (5.56,6.34):cyl(b,'Service_coupling',(xxx,yy,9.34),.098,.095,'x',blue)
    box(b,'Plant_drive_enclosure',(x,1.22,z+.25),(1.09,1.70,.80),steelcase,.035)
    box(b,'Accent_Plant_indicator',(x,1.63,z+.66),(.70,.17,.032),seal)
    box(b,'Plant_status',(x,1.63,z+.685),(.22,.071,.018),led_teal)

def transfer(b,sign):
    x,z=(E,-5.) if sign>0 else (W,-7.)
    pos=x+sign*.135
    frame(b,'Pallet_aperture','x',x,z,1.235,1.07,.93,.041,.25,stainless)
    wall_box(b,'Transfer_inner_seal','x',x-sign*.19,z,1.247,.97,.88,.045,steelcase)
    for side in (-1,1):wall_box(b,'Hatch_guide','x',pos,z+side*.51,1.60,.049,1.71,.086,iron)
    wall_box(b,'Hatch_operator','x',pos,z,2.50,1.09,.19,.15,blue)
    def shutter():
        wall_box(b,'Sliding_hatch','x',pos,z,1.247,.97,.88,.041,stainless)
        wall_box(b,'Hatch_lens','x',pos+sign*.04,z,1.34,.58,.32,.04,glass_panel)
    moving(b,'HatchDoors',(0,0,0),shutter)
    moving(b,'GoodsLifts',(0,0,0),lambda:box(b,'Material_lift',(x-sign*.76,.775,z),(.94,.062,.79),iron))
    lo,hi=sorted((x+sign*.17,port_back('parts_out' if sign>0 else 'parts_in')[0]))
    if hi-lo>.09:
        for dz in (-.36,.36):
            box(b,'Roller_stringer',((lo+hi)/2,.69,z+dz),(hi-lo,.115,.056),steelcase)
            for xx in (lo+.07,hi-.07):box(b,'Transfer_leg',(xx,.52,z+dz),(.068,.37,.07),iron)
        count=max(1,round((hi-lo)/.19))
        for i in range(count):cyl(b,'Transfer_roller',(lo+(i+.5)*(hi-lo)/count,.757,z),.043,.666,'z',stainless)

def shuttle(b):
    box(b,'Overhead_track',(.15,4.69,-3.09),(5.42,.16,.18),iron)
    for x in (-2.36,2.65):box(b,'Track_suspension',(x,5.1,-3.09),(.078,.81,.085),stainless)
    def carrier():
        box(b,'Shuttle_trolley',(-1.75,4.53,-3.09),(.75,.15,.33),blue)
        box(b,'Suspended_tote',(-1.75,4.20,-3.09),(.71,.48,.54),steelcase)
    moving(b,'ToteShuttle',(0,0,0),carrier)

def build(b):
    b.guard_post_bases=[]
    base(b)
    envelope(b)
    deck(b)
    gowning(b)
    access_stair(b)
    utilities(b)
    transfer(b,-1)
    transfer(b,1)
    shuttle(b)

export_candidate(build,port_markers())
