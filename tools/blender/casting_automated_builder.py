"""TL5 twin-station casting cell; reuses G2 materials and fabricated extraction hood."""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
source=Path(project,'tools/blender/casting_precision_builder.py').read_text()
exec(compile(source.split('\nexport_candidate(build,')[0],'precision_shared','exec'))
from mathutils import Vector
from fabricated_ducts import sheet

def shell_half(b,name,x,side,m):
    n=lod_pick(b,20,12,8);v=[]
    for y in [.33,.58]:
        for r in [.23,.39]:
            for i in range(n+1):
                t=-math.pi/2+i*math.pi/n+(math.pi if side<0 else 0)
                v.append((x+r*math.cos(t),y,-.20+r*math.sin(t)))
    stride=2*(n+1);at=lambda k,r,j:k*stride+r*(n+1)+j;f=[]
    for i in range(n):
        for r in [0,1]:f.append((at(0,r,i),at(0,r,i+1),at(1,r,i+1),at(1,r,i)))
        for k in [0,1]:f.append((at(k,0,i),at(k,1,i),at(k,1,i+1),at(k,0,i+1)))
    for i in [0,n]:f.append((at(0,0,i),at(1,0,i),at(1,1,i),at(0,1,i)))
    surface(b,name,v,f,m,False)

def cells(b):
    for x,sign,label in [(-.85,-1,'Left'),(.85,1,'Right')]:
        box(b,'Precision_cell_bed',(x,.22,-.2),(1.15,.16,1.18),iron)
        box(b,'Precision_cell_workplate',(x,.305,-.2),(1.08,.035,1.08),stainless)
        shell_half(b,'Precision_cell_fixed_insert',x,-sign,refractory)
        cyl(b,'Precision_cell_ejector_pad',(x,.333,-.2),.225,.035,refractory)
        box(b,'Precision_cell_fixed_back',(x-sign*.39,.48,-.2),(.12,.29,.82),work)
        for z in [-.66,.26]:
            cyl(b,'Precision_cell_guide',(x+sign*.29,.43,z),.032,1.40,polish,'x')
            for px in [x-sign*.36,x+sign*.92]:box(b,'Precision_cell_guide_mount',(px,.41,z),(.12,.25,.12),iron)
        box(b,'Precision_cell_servo_foot',(x+sign*.96,.27,-.2),(.48,.23,.54),blue)
        cyl(b,'Precision_cell_servo',(x+sign*.91,.50,-.2),.13,.52,stainless,'x')
        cyl(b,'Precision_cell_motor',(x+sign*1.22,.50,-.2),.15,.19,blue,'x')
        def jaw(x=x,sign=sign):
            shell_half(b,'Precision_cell_moving_insert',x,sign,refractory)
            box(b,'Precision_cell_jaw_back',(x+sign*.39,.48,-.2),(.12,.29,.82),work)
            cyl(b,'Precision_cell_clamp_rod',(x+sign*.55,.50,-.2),.04,.45,polish,'x')
        moving(b,'Mould'+label+'Jaw',(x,.44,-.2),jaw)
        box(b,'Precision_cell_sensor',(x-sign*.45,.69,.18),(.12,.13,.12),iron)
        box(b,'Precision_cell_status',(x-sign*.45,.70,.248),(.07,.025,.012),led_teal)

def channel_path(b,name,points,width):
    pts=[Vector(p) for p in points];up=Vector((0,1,0));edges=[]
    for i,p in enumerate(pts):
        before=pts[max(0,i-1)];after=pts[min(len(pts)-1,i+1)]
        incoming=Vector((p.x-before.x,0,p.z-before.z));outgoing=Vector((after.x-p.x,0,after.z-p.z))
        if incoming.length<1e-6:incoming=outgoing.copy()
        if outgoing.length<1e-6:outgoing=incoming.copy()
        incoming.normalize();outgoing.normalize();direction=(incoming+outgoing).normalized()
        u=Vector((-direction.z,0,direction.x));offset=u*width/2/max(.1,direction.dot(incoming))
        edges.append((p-offset,p+offset))
    for i in range(len(pts)-1):
        left,right=edges[i];next_left,next_right=edges[i+1]
        # Authored floor is the upper face: thickness extends down, walls outward.
        sheet(b,surface,name+'_bed',[right,next_right,next_left,left],refractory,.05)
        for a,c in [(left,next_left),(next_right,right)]:sheet(b,surface,name+'_wall',[a,c,c+up*.12,a+up*.12],refractory,.05)

def channel(b,name,start,end,width):channel_path(b,name,[start,end],width)

def feed(b):
    channel(b,'Inlet_launder',(0,.745,-3),(0,.695,-1.90),.62)
    box(b,'Dosing_tundish_base',(0,.63,-1.88),(1.06,.10,.63),refractory)
    box(b,'Dosing_bath',(0,.704,-1.88),(.86,.015,.45),ember)
    for x in [-.53,.53]:box(b,'Dosing_side',(x,.75,-1.88),(.08,.24,.65),refractory)
    for x in [-.45,.45]:box(b,'Dosing_rear_jamb',(x,.75,-2.20),(.20,.24,.08),refractory)
    # Two front openings match the branches; the middle divider is a solid wall.
    for x,w in [(-.455,.19),(0,.20),(.455,.19)]:box(b,'Dosing_front',(x,.75,-1.56),(w,.24,.08),refractory)
    for x in [-.43,.43]:column(b,'Dosing_stool',x,-1.90,.14,.58,.10,iron)
    for sign,label in [(-1,'Left'),(1,'Right')]:
        channel_path(b,'Metered_branch',[(sign*.28,.68,-1.59),(sign*.85,.66,-.62),(sign*.85,.647,-.48)],.26)
        b.beam('Stopper_post',(sign*1.23,.14,-1.24),(sign*1.23,1.35,-1.24),.07,iron)
        b.beam('Stopper_actuator_support',(sign*1.23,1.35,-1.24),(sign*.85,1.35,-.65),.055,iron)
        cyl(b,'Stopper_servo',(sign*.85,1.34,-.65),.075,.25,stainless)
        moving(b,'Stopper'+label,(sign*.85,.71,-.65),lambda sign=sign:cyl(b,'Stopper_ceramic_rod',(sign*.85,.95,-.65),.036,.61,refractory))
    for z in [-2.65,-2.20]:column(b,'Inlet_stand',0,z,.14,.67,.12,iron)
    port_fitting(b,'molten',own_body=True,width=.90)

def portal(b):
    for x in [-1.50,1.50]:
        for z in [-1.05,2.50]:column(b,'Servo_portal_column',x,z,.14,2.15,.16,blue)
        i_beam(b,'Servo_portal_runway',(x,2.10,-1.05),(x,2.10,2.50),.19,.15,blue)
        cyl(b,'Gantry_longitudinal_guide',(x,2.25,.725),.042,3.55,polish,'z')
        box(b,'Gantry_linear_drive',(x,2.29,.725),(.045,.045,3.4),cable_black)
        cyl(b,'Gantry_Z_motor',(x,2.25,2.61),.105,.22,iron,'z')
    def bridge():
        for z in [2.00,2.40]:
            i_beam(b,'Gantry_crossbeam',(-1.56,2.435,z),(1.56,2.435,z),.16,.12,blue)
            cyl(b,'Gantry_X_rail',(0,2.54,z),.034,2.92,polish,'x')
        for x in [-1.50,1.50]:box(b,'Gantry_bridge_bearing',(x,2.28,2.20),(.23,.13,.43),stainless)
        for x in [-1.50,1.50]:box(b,'Gantry_bearing_saddle',(x,2.36,2.20),(.24,.08,.56),stainless)
        box(b,'Gantry_X_drive',(0,2.57,2.40),(2.8,.035,.035),cable_black)
        cyl(b,'Gantry_X_motor',(1.35,2.70,2.20),.085,.22,iron,'z')
    moving(b,'GantryBridge',(0,2.32,2.20),bridge)
    def carriage():
        box(b,'Gantry_carriage',(0,2.60,2.20),(.50,.14,.58),stainless)
        # Long electric linear actuator: rod remains inside its sleeve at full extension.
        cyl(b,'Gantry_lift_sleeve',(0,2.10,2.20),.095,1.0,blue)
        cyl(b,'Gantry_lift_motor',(0,2.70,2.20),.115,.18,iron)
        box(b,'Gantry_carriage_light',(0,2.69,2.50),(.23,.045,.018),led_teal)
    moving(b,'GantryCarriage',(0,2.48,2.20),carriage)
    def lift():
        cyl(b,'Extractor_lift_rod',(0,1.74,2.20),.042,1.30,polish)
        for x in [-.07,.07]:
            box(b,'Extractor_tong',(x,1.22,2.20),(.028,.27,.09),work)
            box(b,'Extractor_finger',(x*.82,1.105,2.20),(.085,.04,.09),work)
    moving(b,'ExtractionLift',(0,1.20,2.20),lift)
    moving(b,'HotCasting',(0,.435,-.20),lambda:annulus(b,'Hot_precision_casting',(0,.435,-.20),'y',.12,.215,.17,ember,n=segments(.22,b.lod,16)))

def discharge(b):
    for x in [-.44,.44]:
        box(b,'Output_stringer',(x,.67,2.05),(.11,.18,1.88),blue)
        for z in [1.26,2.72]:column(b,'Output_leg',x,z,.14,.65,.09,iron)
    for z in [1.21,1.43,1.65,1.87,2.09,2.31,2.53,2.75,2.91]:cyl(b,'Output_roller',(0,.73,z),.07,.79,work,'x')
    for x in [-.62,.62]:column(b,'Inspection_arch_post',x,2.67,.14,1.46,.075,stainless)
    box(b,'Inspection_header',(0,1.47,2.67),(1.34,.14,.26),cabinet_grey)
    for x in [-.32,.32]:
        cyl(b,'Inspection_lens',(x,1.37,2.67),.045,.06,iron)
        box(b,'Inspection_illumination',(x,1.37,2.81),(.20,.025,.025),led_teal)
    port_fitting(b,'casting',own_body=True,width=.90)

def services(b):
    for x in [-2.38,2.38]:
        box(b,'Servo_service_cabinet',(x,1.15,-1.40),(.50,1.98,1.12),cabinet_grey)
        box(b,'Servo_service_lower_panel',(x,.65,-.82),(.42,.78,.025),blue)
        for z in [-1.72,-1.07]:box(b,'Service_cabinet_handle',(x+math.copysign(.26,x),1.4,z),(.03,.22,.035),work)
        for z in [-1.76,-1.50,-1.24]:box(b,'Service_louvre',(x,2.155,z),(.36,.015,.045),iron)
    column(b,'HMI_stand',-2.24,1.72,.14,1.35,.10,iron)
    box(b,'HMI_console',(-2.24,1.57,1.72),(.66,.48,.25),cabinet_grey)
    box(b,'HMI_screen',(-2.24,1.60,1.855),(.46,.27,.018),iron)
    for x in [-2.38,-2.24,-2.10]:box(b,'HMI_display_bar',(x,1.60,1.867),(.025,.16,.007),led_teal)
    cyl(b,'HMI_stop',(-2.48,1.39,1.86),.035,.025,safety_yellow,'z')
    # Short splash guards retain an open view of both cells and the gantry.
    for x in [-2.02,2.02]:
        box(b,'Cell_splash_guard',(x,.77,.52),(.035,.78,.95),safety_yellow)
        for z in [.08,.96]:column(b,'Cell_guard_post',x,z,.14,1.25,.04,iron,base=False)
    pipe(b,'Cell_control_conduit',[(-2.24,.20,1.72),(-2.24,.20,-.82)],.036,cable_black)

base_hood=hood
def automated_hood(b):
    before=set(b.col.objects);base_hood(b);bpy.context.view_layer.update()
    # Move the two front posts/knees clear of the new outward clamp guides.
    for ob in set(b.col.objects)-before:
        if ob.type=='MESH' and ob.name.startswith(('Hood_column','Hood_knee')):
            ys=[(ob.matrix_world@v.co).y for v in ob.data.vertices]
            if abs((min(ys)+max(ys))/2-.65)<.02:ob.location.y+=.45

def build(b):
    box(b,'Shared_concrete_base',(0,.07,0),(5.65,.14,5.65),concrete)
    cells(b);feed(b);portal(b);discharge(b);services(b);automated_hood(b)
    for port in SPEC['ports']:port_fitting(b,port)
    _guarded_apply(b,project,a.output,SPEC['id'],5,lambda ob,old:ROLES.get(old.name),family='casting_precision')

export_candidate(build,port_markers(),parents={'GantryCarriage':'GantryBridge','ExtractionLift':'GantryCarriage'})
