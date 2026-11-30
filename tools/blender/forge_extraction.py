"""Three connected extraction pickups and a fabricated collector for Forge G3."""
import math
import bpy
from mathutils import Vector
from curved_shapes import smooth,segments
from fabricated_ducts import ring,rectangle_to_round
from pipe_shapes import rounded_path


def hollow_path(b,name,points,outer,inner,mat):
    """Open-ended pipe with transported cross-sections and separate inner skin."""
    points=[Vector(p) for p in points];n=segments(outer,b.lod,12 if b.lod=='near' else 8)
    frames=[];u=None
    for i,p in enumerate(points):
        t=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
        if u is None:u=t.cross(Vector((1,0,0)) if abs(t.x)<.9 else Vector((0,1,0))).normalized()
        else:u=(u-t*u.dot(t)).normalized()
        frames.append((u.copy(),t.cross(u).normalized()))
    verts=[tuple(p+r*(u*math.cos(k*math.tau/n)+v*math.sin(k*math.tau/n))) for r in [outer,inner] for p,(u,v) in zip(points,frames) for k in range(n)]
    offset=len(points)*n;faces=[]
    for start in [0,offset]:
        for j in range(len(points)-1):
            faces.extend((start+j*n+k,start+j*n+(k+1)%n,start+(j+1)*n+(k+1)%n,start+(j+1)*n+k) for k in range(n))
    for j in [0,len(points)-1]:faces.extend((j*n+k,j*n+(k+1)%n,offset+j*n+(k+1)%n,offset+j*n+k) for k in range(n))
    ob=b.mesh(name,verts,faces,mat);smooth(ob);return ob


def build(b,satin,sheet,steel,polished,dark,blue):
    B=b.box;col=b.col
    def surface(builder,name,verts,faces,mat,curved):
        ob=builder.mesh(name,verts,faces,mat)
        if curved:smooth(ob)
        return ob
    def bore(ob,cutter):
        mod=ob.modifiers.new('Connected_opening','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter;bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
    def remove(ob):bpy.data.objects.remove(ob,do_unlink=True)
    for ob in list(col.objects):
        if ob.name.startswith(('Furnace_hollow_exhaust','Metal_stack_flue')):remove(ob)
        elif ob.name.startswith('Lower_flue_band') and min(v.co.z for v in ob.data.vertices)>3.3:remove(ob)
    # The original flue base now carries a wider chamber above the roof.
    b.group='ForgeStack'
    ring(b,surface,'Extraction_stack_lower',(-1.35,2.32,3.25),(0,1,0),.282,.30,2.76,satin) # .94..3.70
    def reducer(name,y0,y1,r0,r1):
        n=segments(max(r0,r1),b.lod,16)
        verts=[(-1.35+r*math.cos(i*math.tau/n),y,3.25+r*math.sin(i*math.tau/n)) for y,r in [(y0,r0),(y1,r1),(y1,r1-.022),(y0,r0-.022)] for i in range(n)]
        faces=[(j*n+i,j*n+(i+1)%n,((j+1)%4)*n+(i+1)%n,((j+1)%4)*n+i) for j in range(4) for i in range(n)]
        return surface(b,name,verts,faces,satin,True)
    reducer('Collector_lower_transition',3.70,3.94,.30,.43)
    collector=ring(b,surface,'Collector_chamber',(-1.35,4.53,3.25),(0,1,0),.408,.43,1.18,sheet)
    reducer('Collector_upper_transition',5.12,5.45,.43,.30)
    ring(b,surface,'Extraction_stack_upper',(-1.35,6.745,3.25),(0,1,0),.282,.30,2.59,satin) # 5.45..8.04
    for y in [3.97,5.08]:
        ring(b,surface,'Collector_flange',(-1.35,y,3.25),(0,1,0),.43,.472,.065,steel)
        if b.lod!='far':
            for i in range(8):
                t=i*math.tau/8;b.cyl('Collector_flange_bolt',(-1.35+.451*math.cos(t),y+.04,3.25+.451*math.sin(t)),.016,.04,polished)
    # Removable exterior access cover and welded bosses sit on the casing.
    B('Collector_access_cover',(-1.35,4.77,3.691),(.40,.34,.035),satin)
    for x in [-1.52,-1.18]:
        B('Collector_cover_boss',(x,4.77,3.654),(.05,.30,.075),steel)
        if b.lod!='far':
            for y in [4.65,4.89]:b.cyl('Collector_cover_bolt',(x,y,3.725),.015,.025,steel,axis='z')
    b.group='Static'
    B('Extraction_damper_actuator',(-.73,4.88,3.25),(.28,.21,.24),blue)
    b.cyl('Extraction_damper_shaft',(-.925,4.88,3.25),.035,.24,steel,axis='x')
    B('Actuator_mount',(-.84,4.77,3.25),(.26,.055,.25),steel)
    # Hollow header enters a real socket in the collector, with a closed distal end.
    header=hollow_path(b,'Extraction_header',[(-1.20,4.40,3.25),(1.74,4.40,3.25)],.19,.172,satin)
    cutter=b.cyl('Temporary_collector_inlet',(-.99,4.40,3.25),.192,.70,steel,axis='x');bore(collector,cutter);remove(cutter)
    b.cyl('Header_end_cap',(1.752,4.40,3.25),.205,.025,steel,axis='x')
    for x in [-.82,.02,1.06,1.70]:ring(b,surface,'Header_coupling',(x,4.40,3.25),(1,0,0),.19,.214,.045,steel)
    # Actual furnace throat plus open local hoods, each at its own working station.
    rectangle_to_round(b,surface,'Extraction_furnace_adapter',(-.92,2.33),1.85,2.25,.28,.18,.115,sheet,.012)
    rectangle_to_round(b,surface,'Extraction_press_hood',(1.60,2.50),1.91,2.20,.50,.22,.10,sheet,.012)
    rectangle_to_round(b,surface,'Extraction_quench_hood',(1.55,3.40),1.43,1.75,.49,.42,.10,sheet,.012)
    for y in [1.96,2.04]:b.beam('Press_hood_bracket',(1.60,y,2.30),(1.60,y,2.42),.035,steel)
    for z in [3.23,3.55]:b.beam('Quench_hood_bracket',(1.84,1.025,z),(1.78,1.45,z),.035,steel)
    routes=[
        ('furnace',.115,-.55,[(-.92,2.25,2.33),(-.92,3.65,2.33),(-.55,3.90,3.25),(-.55,4.40,3.25)]),
        ('press',.10,.40,[(1.60,2.20,2.50),(1.60,3.66,2.50),(.40,3.92,2.50),(.40,3.92,3.25),(.40,4.40,3.25)]),
        ('quench',.10,1.55,[(1.55,1.75,3.40),(1.55,3.78,3.40),(1.55,4.10,3.25),(1.55,4.40,3.25)])]
    evidence=[]
    roof=[o for o in col.objects if o.name.startswith(('Roof_sheet','Standing_seam'))]
    for label,r,port,route in routes:
        pts=rounded_path(route,.16,7 if b.lod=='near' else 4 if b.lod=='medium' else 2)
        ob=hollow_path(b,'Extraction_branch_'+label,pts,r,r-.014,satin)
        cutter=b.cyl('Temporary_header_socket',(port,4.21,3.25),r+.002,.40,steel);bore(header,cutter);remove(cutter)
        x,_,z=route[0];y=3.40-z*.13
        # All affected sheet panels and seams are cut; structural purlins stay untouched.
        cutter=b.cyl('Temporary_branch_roof_hole',(x,y,z),r+.022,.7,steel)
        for target in roof:bore(target,cutter)
        remove(cutter)
        b.group='Roof'
        verts=[(xx,3.40-zz*.13+.03+dy,zz) for dy in [-.012,.012] for xx,zz in [(x-.23,z-.23),(x+.23,z-.23),(x+.23,z+.23),(x-.23,z+.23)]]
        apron=b.mesh('Roof_branch_flashing_'+label,verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],sheet)
        cutter=b.cyl('Temporary_flashing_bore',(x,y,z),r+.022,.7,steel);bore(apron,cutter);remove(cutter)
        ring(b,surface,'Roof_branch_boot_'+label,(x,y+.035,z),(0,1,0),r+.004,r+.036,.18,steel)
        b.group='Static'
        ring(b,surface,'Extraction_branch_flange_'+label,(port,4.18,3.25),(0,1,0),r,r+.029,.045,steel)
        ring(b,surface,'Extraction_branch_roof_joint_'+label,(x,y+.30,z),(0,1,0),r,r+.024,.04,steel)
        evidence.append({'source':label,'roof_center':[x,y,z],'radius':r,'header_port':[port,4.4,3.25],'centerline':[list(v) for v in pts]})
    # Header load goes to a portal fixed into the room frame, not unsupported sheet roofing.
    for x in [-1.84,1.84]:
        cutter=B('Temporary_portal_roof_hole',(x,2.95,3.72),(.145,.50,.145),steel)
        for target in roof:bore(target,cutter)
        remove(cutter)
        B('Extraction_portal_post',(x,3.52,3.72),(.12,1.19,.12),satin)
        B('Extraction_portal_foot',(x,2.95,3.72),(.19,.05,.19),steel)
    B('Extraction_portal_header',(0,4.16,3.72),(3.80,.10,.14),satin)
    for x in [-.10,1.02]:
        B('Header_support_arm',(x,4.17,3.48),(.10,.08,.56),steel)
        b.beam('Header_support_knee',(x,4.11,3.72),(x,4.17,3.22),.045,steel)
    for ob in [header,collector]:smooth(ob)
    return evidence
