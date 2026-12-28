"""Chassis WPA icon and the paired bare shells as a unit of cargo.
blender -b --factory-startup --python tools/blender/production_pass/chassis_good.py
Pass -- freight to rebuild only the lightweight vehicle cargo.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from kit import *
import bmesh

out=ROOT/'art_source/goods_icons/kit/chassis'
out.mkdir(exist_ok=True,parents=True)
m=Studio('garage',1)
B=m.box;R=m.rod
red='B2392B';cherry='802A27';salmon='F99776';cream='FFE8BD'
teal='497A7F';mint='78A5A4';deep='24525D'
ink='091A28';iron='35404B';zinc='817A72';tin='ABA396'
def strut(a,b,w,k):
    m.beam(a,b,w,w,k)
def path(points,r,k):
    m.tube(points,r,k,8)
def panel(points,depth,k):
    delta=Vector(depth)
    m.m.solid([points,[tuple(Vector(v)+delta) for v in points]],k)
def flank(x,points,k,depth=.038):
    panel([(x,y,z) for y,z in points],(-math.copysign(depth,x),0,0),k)
def face(y,points,k):
    panel([(x,y,z) for x,z in points],(0,.028,0),k)
def flange(x,y,z,k=ink):
    R((x,y,z),(x+math.copysign(.022,x),y,z),.029,k,10)
def arch(s,x,y,r,top,low,k,edge):
    # Draw a continuous folded lip and a thin dark inner return on each wheel opening.
    arc=[(y-r*cos(t),low+r*sin(t)) for t in [pi*j/28 for j in range(29)]]
    m.m.solid([[(s*x,u,z),(s*(x-.122),u,z),(s*(x-.122),u,top(u)),(s*x,u,top(u))] for u,z in arc],k)
    path([(s*(x+.006),u,z) for u,z in arc],.041,k)
    path([(s*(x+.029),u,z+.03) for u,z in arc[2:-6]],.018,edge)
    path([(s*(x-.013),u,z-.027) for u,z in arc],.027,ink)
    # Stamped wheel well returns inside the arch, behind the painted lip.
    m.m.solid([[(s*(x-.055),u,low-.025),(s*(x-.106),u,low-.025),
                (s*(x-.106),u,z+.026),(s*(x-.055),u,z+.026)] for u,z in arc],ink)
    path([(s*(x+.017),u,z-.016) for u,z in arc],.029,ink)
    for v in (-r,r):B(s*(x-.029),y+v,0,.077,.094,low,k)

def freight_car():
    # Wheel centres and abbreviated boot from the game's short saloon outline.
    m.group('Saloon')
    front=-2.498;rear=3.021
    B(0,.411,.036,2.032,2.43,.083,iron,.05)
    for y in (-.581,.093,.967,1.511):
        B(0,y,.119,2.087,.113,.077,zinc,.023)
    B(0,.413,.089,.291,2.324,.129,zinc,.028)
    for x in (-.58,-.39,.39,.58):B(x,.412,.201,.056,2.24,.026,iron)
    B(0,-.768,.093,2.09,.149,.938,iron,.031)
    B(0,1.772,.251,2.016,.146,.732,iron)
    B(0,2.52,.904,1.994,.974,.115,red,.037)
    B(0,rear-.073,.06,2.127,.159,.923,cherry,.078)
    B(0,-2.398,.027,2.128,.206,.666,red,.071)
    B(0,-2.361,.669,2.106,.151,.076,salmon,.032)
    face(front-.043,[(-.509,.373),(.509,.373),(.613,.605),(-.613,.605)],ink)
    for z in (.438,.536):B(0,front-.073,z,.956,.039,.033,zinc)
    face(front-.012,[(-.718,.102),(.718,.102),(.594,.267),(-.594,.267)],ink)
    B(0,front-.024,.042,1.886,.065,.051,cherry)
    for i in range(-4,5):m.cyl(i*.218,-2.369,.745,.024,.008,ink,10)
    # Crown, rain rails and front header follow the gently rounded roofline.
    roof=[(-.075,.872,1.543),(.158,.917,1.637),(.68,.923,1.693),(1.254,.924,1.668),(1.61,.893,1.601),(1.841,.878,1.523)]
    m.m.solid([[(-w,u,h),(0,u,h+.049),(w,u,h),(w,u,h-.059),(0,u,h-.01),(-w,u,h-.059)] for u,w,h in roof],red)
    for s in (-1,1):
        # Outer rockers, both guards, door pillars and entirely empty window openings.
        X=s*1.098
        B(s*1.069,.457,.018,.151,2.586,.157,red,.029)
        B(s*1.144,.457,.043,.017,2.516,.034,salmon)
        arch(s,1.144,-1.4,.584,lambda y:.832+.19*(y+1.4),.111,red,cream)
        arch(s,1.144,2.29,.586,lambda y:1.061-.064*(y-2.29),.111,red,cream)
        flank(1.141*s,[(front+.122,0),(-1.982,0),(-1.982,.729),(front+.122,.659)],red,.172)
        flank(1.145*s,[(2.866,0),(3.025,.104),(3.022,.979),(2.866,1.027)],red,.147)
        face(front-.01,[(s*.61,.373),(s*.997,.338),(s*1.058,.637),(s*.674,.594)],ink)
        path([(s*.695,front-.036,.655),(s*1.017,front-.014,.695),(s*1.078,-2.077,.748),(s*1.034,-.876,.97)],.027,cream)
        strut((s*1.051,-2.334,.672),(s*1.061,-.778,.951),.15,red)
        for u,k in [(-1.78,iron),(-1.41,zinc)]:
            m.cyl(s*.78,u,.214,.195,.268,k,20,.14)
            m.cyl(s*.78,u,.471,.097,.043,ink,18)
        B(s*.827,-1.499,.149,.189,1.733,.14,zinc)
        B(s*.878,-1.409,.151,.191,1.62,.262,iron)
        for v,h in [(-.774,.984),(.47,1.006),(1.697,1.031)]:
            strut((X,v,.082),(X,v,h),.126,red)
            for z in (.246,.781):flange(s*1.163,v,z)
        B(X,.478,.935,.139,2.559,.113,red)
        B(s*1.175,.478,1.02,.014,2.551,.022,salmon)
        for v in (-.643,.591):
            B(s*.963,v,.384,.054,.131,.55,zinc)
        strut((s*1.076,-.812,.979),(s*.854,-.056,1.553),.108,red)
        strut((s*1.083,.477,.977),(s*.924,.421,1.634),.102,cherry)
        strut((s*1.097,1.692,1.025),(s*.891,1.497,1.596),.087,red)
        strut((s*1.101,2.598,1.011),(s*.869,1.789,1.536),.148,red)
        path([(s*w,u,h) for u,w,h in roof],.052,red)
        path([(s*.943,-.09,1.587),(s*.944,.21,1.666),(s*.942,.736,1.723),(s*.944,1.211,1.698)],.019,cream)
        path([(s*1.149,1.572,1.042),(s*1.137,2.459,1.066),(s*1.028,2.966,.999)],.023,cream)
        for v in (-.23,.928):
            B(s*.862,v,.119,.114,.896,.071,tin)
        # Hollow pressed edges around the door openings.
        for v,h in [(-.774,.934),(.47,.94),(1.697,.94)]:
            B(s*1.093,v,.093,.113,.156,h,red,.012)
            B(s*1.175,v-.051,.116,.012,.017,h-.063,salmon)
        path([(s*1.176,-.67,1.044),(s*1.16,.414,1.064),(s*1.154,1.513,1.071)],.016,cream)
        for v in (-.538,-.15,.192,.721,1.143,1.408):m.cyl(s*.902,v,.169,.033,.04,ink,10)
        path([(s*1.088,-2.236,.792),(s*1.084,-1.84,.855),(s*1.089,-1.249,.943)],.027,cream)
        path([(s*1.138,-.819,1.028),(s*.877,-.051,1.626)],.017,salmon)
        B(s*1.055,-1.381,.338,.098,1.074,.154,zinc)
    for q in range(11):R((-.863+.172*q,-.863,.832),(-.863+.172*q,-.876,.832),.031,ink,10)
    path([(-.862,-.066,1.589),(-.28,-.035,1.634),(.267,-.034,1.636),(.862,-.062,1.594)],.026,cream)
    # Dark rubber returns inside each opening. Preserve the open chassis.
    for s in (-1,1):
        for left,right in ((-.701,.398),(.557,1.607)):
            path([(s*1.141,y,z) for y,z in [(left,.856),(left,.281),(left+.05,.214),(right-.05,.214),(right,.281),(right,.842),(left,.856)]],.032,ink)
        for v in (-.231,.973):
            B(s*.821,v,.117,.284,1.028,.058,zinc)
        path([(s*1.122,-.693,.961),(s*.898,-.033,1.504),(s*.917,.39,1.558),(s*1.079,.419,1.026)],.034,ink)
        path([(s*1.087,.546,1.034),(s*.938,.508,1.588),(s*.93,1.409,1.54),(s*1.084,1.623,1.035)],.037,ink)
        path([(s*.818,-.076,1.495),(s*1.003,-.786,1.001),(0,-.809,1.001)],.043,ink)
        path([(s*1.147,-.694,1.012),(s*.911,-.041,1.606),(s*.921,.365,1.691)],.023,cream)
        flank(s*1.156,[(-2.376,.334),(-2.032,.451),(-1.968,.602),(-2.376,.573)],ink,.026)
        path([(s*1.15,-2.38,.579),(s*1.15,-1.986,.622)],.018,cream)
        B(s*.98,2.103,1.051,.17,.814,.063,cherry)
        path([(s*1.056,1.767,1.048),(s*.897,1.588,1.488),(s*1.049,2.359,1.047),(s*1.056,1.767,1.048)],.035,ink)
        path([(s*.999,-2.47,.685),(s*1.126,-2.162,.769),(s*1.138,-1.482,.891),(s*1.131,-.804,.994)],.039,cream)
        B(s*.877,-2.51,.128,.274,.04,.14,ink,.022)
        B(s*.954,-1.537,.38,.079,1.57,.13,iron)
    B(0,-.791,.941,2.151,.148,.078,red)
    B(0,-.07,1.502,1.778,.113,.103,red,.019)
    B(0,1.784,1.443,1.74,.093,.094,cherry)

def freight_cab():
    m.group('Cab')
    B(0,.938,.295,2.633,.149,2.906,deep,.066)
    B(0,.841,.625,2.461,.065,2.382,ink)
    B(0,.764,1.681,2.48,.135,.174,zinc)
    for i in range(-4,5):R((.24*i,.677,1.757),(.24*i,.69,1.757),.035,ink,10)
    B(0,-.759,.146,2.697,.438,1.287,teal,.159,1.032)
    B(0,-.734,1.412,2.727,.495,.167,teal,.125)
    B(0,-.811,.056,2.652,.31,.347,deep,.068)
    face(-.988,[(-1.164,1.26),(1.164,1.26),(.815,.481),(-.815,.481)],ink)
    for j in range(3):
        h=.581+j*.223
        B(0,-1.007,h,1.689+j*.201,.061,.067,zinc,.019)
    face(-.982,[(-.841,.128),(.841,.128),(.79,.361),(-.79,.361)],ink)
    B(0,-.878,2.87,2.732,.297,.167,teal,.057)
    # Rounded stamped cap and continuous header over the windscreen.
    def rim(w,d,r,z):
        return [(sx*(w-r)+r*cos(t),sy*(d-r)+r*sin(t),z)
                for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                for t in [pi*(j+i/7)/2 for i in range(8)]]
    m.m.solid([rim(1.433,1.053,.18,2.949),rim(1.431,1.044,.18,3.033),
               rim(1.376,.998,.239,3.25),rim(1.272,.902,.298,3.422),rim(1.209,.835,.32,3.493)],teal,mint)
    for a in (-1,1):
        path([(a*1.423,-.825,3.019),(a*1.365,-.764,3.245),(a*1.254,-.64,3.431),(a*1.143,-.521,3.496),(a*1.154,.436,3.496)],.043,cream)
    B(0,-1.067,2.961,2.616,.052,.036,cream)
    for i in [-1,1]:
        B(0,.029+i*.342,3.492,1.871,.181,.048,ink,.067)
        B(0,.12+i*.342,3.514,1.83,.036,.051,cream)
    for a in [-1,1]:
        x=a*1.302
        arch(a,1.332,.325,.538,lambda y:.924,.203,teal,mint)
        B(x,-.453,.19,.171,.531,.714,teal)
        B(x,.914,.169,.161,.184,2.951,teal)
        B(x,.774,.934,.163,.183,2.192,teal)
        B(x,-.023,.871,.178,1.632,.146,teal)
        strut((x,-.818,1.248),(a*1.26,-.82,3.067),.209,teal)
        strut((x,-.694,.99),(a*1.266,-.705,1.501),.221,teal)
        strut((x,-.81,1.423),(a*1.286,-.881,2.898),.099,mint)
        strut((x,.981,1.04),(x,.981,3.193),.136,deep)
        B(a*1.358,.006,2.914,.175,1.767,.19,teal)
        B(a*1.418,.003,2.969,.035,1.521,.044,cream)
        B(a*1.43,.041,1.011,.031,1.451,.037,mint)
        B(a*1.343,-.673,.334,.073,.481,.787,teal)

        for y in (-.467,.651):flange(a*1.401,y,.931)
        for z in (1.73,2.169):flange(a*1.405,.897,z)
        R((a*1.217,-.894,1.61),(a*1.221,-.881,2.79),.038,deep)
    B(0,-.983,1.523,2.484,.039,.061,mint)
    B(0,-.908,1.6,2.377,.071,.029,deep)
    B(0,-1.004,3.252,1.473,.038,.032,cream)
    B(0,-.993,2.909,2.484,.058,.029,deep)
    B(0,-.51,1.277,2.381,.327,.092,ink)
    B(0,-.21,1.209,2.411,.441,.104,iron)
    B(0,-.067,1.195,2.362,.091,.145,tin)
    B(0,.301,1.034,2.44,.641,.097,iron)
    B(0,.622,1.29,2.132,.083,.188,deep)
    for side in (-1,1):
        face(-1.064,[(side*.733,3.019),(side*1.188,3.019),(side*1.139,3.226),(side*.785,3.226)],ink)
        face(-1.075,[(side*.775,3.046),(side*1.148,3.046),(side*1.097,3.202),(side*.815,3.202)],cream)
        path([(side*1.31,-1.036,1.59),(side*1.24,-1.047,1.542),(side*.53,-1.048,1.542),(0,-1.048,1.542)],.029,cream)
        path([(side*1.44,-.679,2.936),(side*1.443,.627,2.936),(side*1.443,.712,2.86),(side*1.443,.712,1.096),(side*1.443,.63,.981),(side*1.445,-.622,.981),(side*1.44,-.679,2.936)],.037,ink)
        path([(side*1.241,-1.026,2.88),(side*1.241,-1.028,1.701),(side*1.189,-1.028,1.621),(side*.025,-1.028,1.621)],.038,ink)
        B(side*1.357,.803,1.32,.129,.383,1.55,teal,.055)
        B(side*1.424,.801,1.263,.046,.366,.052,cream)
        path([(side*1.324,-.948,1.594),(side*1.296,-.949,2.83)],.023,cream)
        strut((side*1.32,-.726,.909),(side*1.322,-.736,2.964),.168,teal)
        R((side*1.18,-.982,.631),(side*1.266,-.969,1.201),.027,mint)
        B(side*1.137,-.138,3.444,.026,1.158,.026,cream)
        path([(side*1.287,-.955,1.457),(side*1.217,-.985,1.334),(side*.692,-.992,1.279)],.019,cream)
        B(side*1.389,-.26,2.839,.073,.979,.067,deep)

# A separate low-poly freight model keeps the pickup and lorry budgets fixed.
freight='--' in sys.argv and 'freight' in sys.argv[sys.argv.index('--')+1:]
preview='--' in sys.argv and 'preview' in sys.argv[sys.argv.index('--')+1:]
if freight:
    freight_car()
    freight_cab()
else:
    from chassis_saloon import shell
    from chassis_lorry import stripped_cab
    shell(m,out.parent/'car/car.blend',red,ink,iron,zinc,tin,cream,salmon)
    stripped_cab(m,out.parent/'truck/flatbed_regular.blend')
m.finish()
scene=bpy.context.scene
shells=[bpy.data.objects[n] for n in ('Saloon','Cab')]
for obj in shells:
    bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(obj.data);bm.free()
    for mod in obj.modifiers:mod.width=.008
def icon():
    # Limit the palette to hard ink, paper highlights and three tones per paint.
    for mat in matcache.values():
        tree=mat.node_tree;nodes=tree.nodes;nodes.clear()
        geo=nodes.new('ShaderNodeNewGeometry')
        dot=nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
        dot.inputs[1].default_value=(.39,-.48,.78)
        ramp=nodes.new('ShaderNodeValToRGB');c=ramp.color_ramp
        c.interpolation='CONSTANT'
        c.elements[0].position=0;c.elements[1].position=.55
        c.elements.new(.23)
        for e,mult in zip(c.elements,(.608,.989,1.274)):
            e.color=(*[min(1.,v*mult) for v in mat.diffuse_color[:3]],1.)
        em=nodes.new('ShaderNodeEmission')
        sink=nodes.new('ShaderNodeOutputMaterial')
        for start,end in [(geo.outputs['Normal'],dot.inputs[0]),(dot.outputs['Value'],ramp.inputs[0]),(ramp.outputs[0],em.inputs[0]),(em.outputs[0],sink.inputs['Surface'])]:tree.links.new(start,end)
        for i,n in enumerate([geo,dot,ramp,em,sink]):n.location=(i*293,0)
    cam=bpy.data.cameras.new('WPA paired shells')
    view=bpy.data.objects.new('Catalogue',cam);scene.collection.objects.link(view);scene.camera=view
    cam.type='ORTHO';cam.ortho_scale=6.8
    eye=Vector((.849,-.504,.224)).normalized()
    rot=(-eye).to_track_quat('-Z','Y')
    view.location=eye*21;view.rotation_euler=rot.to_euler()
    for obj,angle,x,y,width,depth in [(shells[0],.061,-.026,-.283,.884,4.6),(shells[1],1.693,.229,.10,.471,-4.6)]:
        obj.rotation_euler.z=angle
        pts=[rot.inverted()@(obj.rotation_euler.to_matrix()@v.co) for v in obj.data.vertices]
        lo=Vector([min(p[i] for p in pts) for i in range(3)])
        hi=Vector([max(p[i] for p in pts) for i in range(3)])
        obj.scale*=cam.ortho_scale*width/(hi.x-lo.x)
        obj.scale.z*=1.083
        obj.location=rot@(Vector((x*cam.ortho_scale,y*cam.ortho_scale,depth))-(hi+lo)*.5*obj.scale.x)
    # Project an ink trap immediately behind each cutout with linked mesh instances.
    # It remains editable with the bodywork and is excluded from the transport mesh.
    outlines=bpy.data.collections.new('WPA ink contours')
    scene.collection.children.link(outlines)
    for source in shells:
        for j in range(12):
            t=tau*j/12
            clone=bpy.data.objects.new('Contour '+source.name,source.data)
            outlines.objects.link(clone)
            clone.rotation_euler=source.rotation_euler
            clone.scale=source.scale
            clone.location=source.location+rot@Vector((.047*cos(t),.047*sin(t),-5.1))
            for slot in clone.material_slots:
                slot.link='OBJECT'
                slot.material=matcache[ink]
    scene.render.engine='CYCLES';scene.cycles.samples=16
    scene.render.film_transparent=True
    scene.render.image_settings.color_mode='RGBA'
    scene.render.resolution_percentage=100
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    scene.render.resolution_x=scene.render.resolution_y=512
    if preview:
        scene.render.filepath=str(Path(sys.argv[-1]).resolve())
        bpy.ops.render.render(write_still=True)
        return
    bpy.context.preferences.filepaths.save_version=0
    shells[1]['source']='flatbed_regular.blend / Tractor'
    scene.render.filepath='//chassis_512.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'chassis.blend'),compress=True)
    bpy.ops.render.render(write_still=True)

    import shutil
    shutil.copyfile(out/'chassis_512.png',ROOT/'assets/goods/chassis.png')
    scene.render.resolution_x=scene.render.resolution_y=2048
    scene.render.filepath=str(out/'chassis_2048.png')
    scene.cycles.samples=8
    bpy.ops.render.render(write_still=True)

def cargo():
    from finish_channels import pack_existing
    # Freight uses the icon palette but not its flat emission or outlines.
    # Keep the bare rails, zinc ribs and tin trim distinct from body enamel.
    for key,mat in matcache.items():
        name=key.split(':')[0]
        metal,roughness={iron:(.66,.49),zinc:(.72,.40),tin:(.78,.31),
                         ink:(.02,.84)}.get(name,(.24,.37))
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Metallic'].default_value=metal
        bs.inputs['Roughness'].default_value=roughness
    for ob,y in zip(shells,(-.339,.625)):
        ob.rotation_euler=(0,0,0)
        ob.scale=(.224,)*3
        ob.location=(0,y,0)
        mesh=ob.data
        ob.modifiers.clear()
        colors=mesh.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
        colors.data.foreach_set('color',[v for f in mesh.polygons for _ in f.loop_indices for v in mesh.materials[f.material_index].diffuse_color])
        pack_existing(mesh,colors)
        mesh.materials.clear()
        assert all(abs(v.co.y*.224+y)<.94 and abs(v.co.x*.224)<.562 for v in mesh.vertices)
    bpy.ops.export_scene.gltf(filepath=str(ROOT/'assets/goods/props/loose_chassis.glb'),export_format='GLB',export_materials='NONE',export_texcoords=True,export_vertex_color='ACTIVE',export_active_vertex_color_when_no_material=True,export_animations=False)

if freight:cargo()
else:icon()
