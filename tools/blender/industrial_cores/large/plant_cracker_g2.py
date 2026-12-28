"""TL6 Petrochemical Plant, 40 × 120 metres. Run build.py -- cracker_g2."""
from firing import *
from polymer_finish import station_finish, union, finish as brushed
from cracker_g2_heat import heaters
from cracker_g2_dispatch import dispatch, dock_markers
from cracker_g2_inlet import inlet
from cracker_g2_rear import tower, cold_box, control, AXES, ROWS, HEADS

palette.update(heaterAlloy='A4C1D3',temper='957453',ventSteel='8197A4',bluecoat='2D6080',relay='164255',anodised='9BA9B4',icebox='81ABCC',
               coldseam='A4C6DC',chinaivory='DFD8C3')
metals.update(('heaterAlloy','temper','ventSteel','bluecoat','relay','anodised','icebox','coldseam'))


def separator_banks(m):
    for y,heads in zip(ROWS,HEADS):
        for x,h in zip(AXES,heads):tower(m,x,y,h)
        m.group('Crossing bridges %g'%y)
        for z in (13.11,26.91):
            deck(m,-3.511,-2.263,y-.721,y+.721,z,'fb')
            for s in SIDES:
                v=y+s*.646
                m.box(-2.885,v,z-.291,4.082,.169,.16,'gun')
                for t in SIDES:m.beam((-2.885+t*1.981,v,z-1.19),(-2.885+t*.383,v,z-.171),.162,.131,'gun')
        m.group('Separation header %g'%y)
        v=y-7.987
        rack(m,v-.955,-14.27,8.70,7.48,6,True)
        for j in range(3):
            u=5.731+j*.846
            h=7.48-.112+(.108,.158,.16)[j]
            w=v-.382*j
            m.roundpipe([(u,w,h),(u,w,10.06+j*.631),(u,y+.982,10.06+j*.631)],.157,'inox',.484)
            union(m,(u,w,8.633),(0,0,1),.157,8)
    for y,h in [(15.363,16.101),(26.482,19.802)]:
        cold_box(m,y,h)
        m.group('Cold box headers %g'%y)
        for j in range(3):
            v=y-.919+j*1.331
            z=5.836+j*2.041
            m.roundpipe([(10.371,v,z),(9.832,v,z),(9.832,v,.135)],.141,'steel',.376)
            m.box(9.832,v,.107,.411,.435,.229,'gun')
            collar(m,9.832,v,2.013,.227,'bluecoat',.104,8)
    control(m)
    dispatch(m)


def backbone(m):
    # Header axes at the steam cracker's four takeoff heights on each long edge.
    m.group('Compression cross headers')
    for v in (-30.92,-28.77):rack(m,v,-14.84,14.84,7.03,4,True)
    for x in (-6.415,6.415):
        m.roundpipe([(x,-31.493,8.68),(x,-28.197,8.68),(x,-28.197,7.076)],.212,'inox',.571)
        union(m,(x,-29.89,8.68),(0,1,0),.212)
    for s in SIDES:
        m.group('Side distribution %g'%s)
        u=s*16.162
        for j in range(4):
            h=7.06+j*.579
            v=-28.197-j*.382
            w=9.43+j*.614
            a=s*(11.039+j*.779)
            m.roundpipe([(a,v,7.03+(.048,.025,-.004,.046)[j]),(a,v,h),(u,v,h),
                         (u,w,h),(u,w,.144)] if j else [(a,v,h),(u,v,h),(u,w,h),(u,w,.144)],
                        .164,('steel','stainless','bluecoat','silver')[j],.437)
            for y in (-17,0):
                q=y-4.61+j*.78
                m.rod((s*14.88,q,h),(u,q,h),.139,'inox',20)
                union(m,(s*15.457,q,h),(1,0,0),.139)
            for y in (-24.8,-18.27,-6.97,3.77):
                union(m,(u,y+.136*j,h),(0,1,0),.163,8)
        for y in (-26.564,-21.63,-14.44,-8.27,-3.47,3.78,8.26):
            m.box(s*16.543,y,.106,.494,.53,.381,'concrete')
            m.box(s*16.543,y,.464,.191,.184,8.657,'graphite')
            for i in range(4):m.box(s*16.266,y,6.801+.579*i,.831,.157,.114,'gun')
    m.group('Cracked gas spine')
    rack(m,0,-21.91,7.24,10.03,6)
    for i in range(4):
        x=(i-1.5)*.382
        v=-28.197-.382*i
        high=10.03-.112+(.108,.137,.16,.158)[i]
        m.roundpipe([((i-1.5)*1.172,v,7.03+(.048,.025,-.004,.046)[i]),
                     ((i-1.5)*1.172,v,high),(x,v,high),(x,-21.91,high)],.136,'inox',.231)
        m.roundpipe([(x,6.39,high),(x,6.39,11.66+i*.53),(1.51+i*.813,6.39,11.66+i*.53),
                     (1.51+i*.813,7.858+.382*(i-1.5),11.66+i*.53),
                     (1.51+i*.813,7.858+.382*(i-1.5),7.48)],.137,'steel',.335)


def build(m):
    inlet(m)
    heaters(m)
    separator_banks(m)
    backbone(m)
    station_finish(m)
    m.front=(1.365,-1,.679)


def finish():
    from oil_surface import grain_finish
    from coker_g2 import firebox_finishes
    brushed()
    firebox_finishes()
    # Rolled cladding, powder coat, hot enamel and galvanized structural steel.
    surfaces={
        'heaterAlloy':(6,.86,.204,(5.,5.,.51),.107),
        'temper':(6,.73,.32,(1.,1.,4.),.13),
        'ventSteel':(6,.58,.377,(3.,.45,6.),.235),
        'shell':(5,.63,.31,(2.,2.,.33),.14),
        'stainless':(6,.74,.274,(1.,1.,5.),.12),
        'bluecoat':(7,.27,.34,(1.8,1.8,.42),.14),
        'icebox':(7,.21,.41,(2.,2.,.38),.13),
        'cutRed':(7,.2,.39,(1.26,1.26,.32),.18),
        'galv':(5,.54,.46,(1.7,1.7,.67),.25),
        'railred':(7,.19,.39,(1.45,1.45,.35),.18),
        'frost':(7,.18,.42,(1.45,1.45,.35),.15)}
    grain_finish({key:surfaces[key.split(':')[0]] for key in matcache if key.split(':')[0] in surfaces})
    for node in material('clear').node_tree.nodes:
        if node.type=='MIX_SHADER':node.inputs[0].default_value=.188
        if node.type=='BSDF_TRANSPARENT':node.inputs[0].default_value=(.742,.86,1,1)


def cameras(scene,draft):
    scene.render.resolution_x,scene.render.resolution_y=(1180,820) if draft else (2048,1424)
    scene.cycles.samples=3 if draft else 7
    stage=bpy.data.collections['Review studio']
    for name,direction,focus,width in [
            ('front',(1.365,-1,.679),(0,0,25),141),
            ('dispatch',(-.425,1,.576),(-8.04,52.4,3.4),26.8),
            ('pipes',(-.203,1,.219),(-7.84,58,2.68),21),
            ('rear',(-1.4,1,.876),(0,0,25),158),
            ('inlet',(.43,-1,.354),(0,-49,6),45),
            ('hood',(.77,-1,.552),(8.5,-17,23.61),22),
            ('heat',(.455,-1,.369),(0,-14,16.2),51),
            ('columns',(1,-.295,.57),(-2.85,26,39),76),
            ('office',(1,1,.59),(8.09,51.28,7.34),36),
            ('purification',(1,-.428,.277),(11,-37,5.43),23),
            ('plan',(0,0,1),(0,0,12),132)]:
        ob=scene.objects.get(name)
        if not ob:
            ob=bpy.data.objects.new(name,bpy.data.cameras.new(name))
            stage.objects.link(ob)
        ob.data.type='ORTHO'
        ob.data.ortho_scale=width
        ob.data.clip_end=600
        ob.location=Vector(focus)+Vector(direction).normalized()*240
        ob.rotation_euler=(-Vector(direction)).to_track_quat('-Z','Y').to_euler()
        if name=='plan':ob.rotation_euler=(0,0,pi/2)
    scene['review']='docs/asset-workflow/reviews/industrial-cores/large/grade-two/petrochemical-v2.md'
    return ['dispatch','pipes'] if draft else ['front','dispatch','pipes','rear','plan','office','columns','heat','hood','inlet','purification']
