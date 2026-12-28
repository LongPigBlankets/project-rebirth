"""Metre-scale bulk farm. South-west corner is the clear loading apron."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from industry import *
from fields import leaf
from industrial_orders import SIZES,CROPS

def loaders(m):
    B=m.box;C=m.cyl;R=m.rod
    m.group('Loading apron')
    B(-40,-22,0,20,6,.075,'concrete')
    for j in range(5):
        for i in range(2):B(-48+j*4,-23.5+i*3,.074,3.981,2.981,.009,m.vary('paving'))
    for y in (-24.78,-19.22):
        B(-40,y,.083,19.66,.113,.006,'straw')
        for j in range(20):B(-49.5+j,y,.089,.435,.117,.006,'gun')
    for j,X in enumerate([-43,-35]):
        m.group('Crane bases')
        B(X,-18.04,.126,1.55,1.541,.811,'concrete',.08)
        C(X,-18.04,.937,.62,.205,'gun')
        C(X,-18.04,1.14,.354,4.76,'yellow')
        for a in range(12):C(X+.515*cos(a*tau/12),-18.04+.515*sin(a*tau/12),1.111,.047,.119,'silver',8)
        for z in (1.21,4.84,5.73):C(X,-18.04,z,.415,.17,'gun')
        m.group('Loader'+str(j),(X,-18.04,5.97))
        C(X,-18.04,5.921,.49,.422,'yellow')
        B(X,-20.16,6.271,.347,5.02,.511,'yellow')
        for a in (-1,1):
            m.beam((X+.171*a,-18.04,4.92),(X+.171*a,-20.637,6.347),.153,.173,'yellow')
            B(X+.184*a,-20.244,6.66,.087,4.93,.111,'straw')
        B(X,-22,5.982,.693,.698,.317,'gun')
        R((X-.39,-22,6.104),(X+.39,-22,6.104),.247,'steel',20)
        for a in (-1,1):R((X+a*.117,-22,6.056),(X+a*.117,-22,4.598),.026,'iron')
        B(X,-22,4.483,.349,.237,.336,'yellow',.056)
        m.tube([(X+.145*cos(.44*i),-22,4.332+.166*sin(.44*i)) for i in range(4,14)],.051,'iron')
        B(X,-17.69,5.662,.747,.876,.58,'gun')
        for l in range(3):B(X,-17.69,5.705+l*.179,.77,.9,.047,'yellow')

from envelope import open_wall,flat_seams,roof_materials

def control(m):
    B=m.box;C=m.cyl;R=m.rod;g=m.g
    m.group('Dispatch')
    open_wall(m,0,-14.27,-48.66,-31.34,.12,7.655,'cream',
              [(-37.361,2.661,10.18,1.965,9,2)] if g==1 else [(-36.47,1.317,8.40,3.788,8,3)])
    wall(m,-40,-1.81,.12,17.32,7.535,'cream')
    for a in (-1,1):
        X=-40+8.58*a
        open_wall(m,a,X,-14.30,-1.70,.12,7.655,'cream',
                  [(-11.69+j*3.61,2.31,3.295,2.573,4,2) for j in range(3)] if a>0 else [])
        B(X,-8,5.278,.324,12.779,.575,'straw' if g==1 else 'gun')
        m.roundpipe([(X,-14.51,.33),(X,-14.51,7.681),(X,-1.72,7.681)],.11,'steel')
    B(-40,-14.423,5.279,17.48,.196,.58,'straw' if g==1 else 'gun')
    B(-45.208,-14.432,.13,4.811,.201,5.12,'gun')
    for i in range(25):B(-45.208,-14.553,.2+.191*i,4.477,.09,.169,'steel')
    B(-41.66,-14.365,.14,1.475,.24,2.414,'steel')
    panel(m,-39.423,-14.731,1.014,.733,.913)
    B(-39.428,-14.601,.124,.13,.148,1.419,'gun')
    for i in range(3):B(-34.59+i*.59,-14.672,.127,.222,.334,1.23,'yellow')
    if g==1:
        roof(m,-40,-8,7.644,17.994,13.316,1.117,'steel',True)
        for i in range(3):vent(m,-42+i*3.13,-7.421,8.624,1.061)
    else:
        roof_materials(False)
        flat_seams(m,-40,-8,7.854,17.26,12.78)
        B(-40,-8,7.637,17.952,13.341,.216,'gun')
        for a in [-1,1]:
            B(-40+a*8.824,-8,7.794,.267,13.389,.543,'white')
            B(-40,-8+a*6.566,7.794,17.824,.278,.543,'white')
        louvre(m,-39,-7.05,7.849,7.71,4.4,1.79)
        for X in (-40.86,-37.14):
            C(X,-7,9.74,1.585,.121,'gun',40)
            for j in range(7):m.ring(X,-7,9.873,.18+j*.218,.033,'steel')
        for a in (0,1):
            m.roundpipe([(-48.49,-8+a,8.44),(-43.67,-8+a,8.44),(-43.67,-10.257+a,8.44),(-41.91,-10.257+a,8.44)],.146,'silver')
        B(-34.47,-14.551,7.161,4.36,.18,.352,'teal')
    # Desks and raised control floor are entirely inside the dispatch room.
    level=1.92 if g==1 else .93
    B(-36.62,-11.32,.12,9.88,5.24,level-.12,'concrete')
    for X in (-38.49,-35.13):
        bench(m,X,-13.14,level,2.42,.79,.80,'gun')
        B(X,-13.19,level+.8,.073,.065,.416,'steel')
        B(X,-13.21,level+1.14,1.158,.084,.906,'gun')
        B(X,-13.265,level+1.22,.994,.031,.718,'blue')
        for j in range(4):B(X-.36+.218*j,-13.297,level+1.31,.135,.029,.192+j*.095,'teal')
        m.lamp(X,-12.36,5.36,140,'cool')
    m.group('Water and nutrient manifold')
    # Offset [0,10] has its tile centre 4 m north of the building origin.
    R((-50,4,.35),(-46.71,4,.35),.168,'blue',24)
    R((-49.998,4,.35),(-49.824,4,.35),.263,'steel',24)
    for X,r,h,k in [(-46.66,2.506,8.371,'blue'),(-41.88,1.71,6.78,'849956')]:
        tank(m,X,4,.198,r,h,k,.485)
        m.roundpipe([(X,4,h+.646),(X,4,h+1.48),(X,4-r-.493,h+1.48),(X,4-r-.493,1.17),(X,4,1.17)],.134,'silver')
        m.roundpipe([(X,4,1.468),(X,4-r-.944,1.468),(-37.523,4-r-.944,1.468),(-37.523,-2,1.468)],.134,k)
        valve(m,X,4-r-.68,1.72,.432,'yellow')
    for j in (0,1):
        X=-36.96+j*3.28
        motor(m,X,3.32,.129,1.852,'blue')
        m.roundpipe([(X,3.32,.941),(X,1.092,.941),(-30.23,1.092,.941),(-30.23,1.092,.327)],.149,'steel')

def bins(m):
    m.group('Bin elevator')
    B=m.box;R=m.rod;C=m.cyl
    for i in range(3 if m.g==1 else 2):
        X=-46.44+i*6.019;Y=14.28
        tank(m,X,Y,1.991,2.654,8.95,'galv',1.284,1.872)
        C(X,Y,.555,.461,1.459,'steel',36,2.619)
        for j in range(22):C(X,Y,2.237+.387*j,2.672,.059,'steel',40)
        for j in range(8):
            a=tau*j/8
            C(X+2.654*cos(a),Y+2.654*sin(a),1.86,.047,9.2,'iron')
        C(X,Y,12.218,.233,1.603,'steel')
        ladder(m,X,Y-2.886,.152,11.21)
    for X in [-46.43,-32.81]:
        for y in (13.72,14.85):C(X,y,12.872,.126,1.939,'gun')
    B(-39.62,14.276,13.62,14.304,1.378,.286,'gun')
    for Y in (13.684,14.866):
        rail(m,(-46.58,Y,13.897),(-32.68,Y,13.897))
    B(-39.62,14.275,13.952,14.373,.586,.34,'silver')
    X=-32.812;Y=14.28
    if m.g==1:
        X=-31.419;Y=19.91
        m.beam((X,Y,14.03),(-32.81,14.28,14.03),.833,.781,'steel')
    for side in [-1,1]:
        for a in [-1,1]:
            C(X+side,Y+a,.11,.156,14.606,'gun')
            for j in range(5):
                H=.147+2.833*j
                m.beam((X+side,Y+a,H),(X-side,Y+a,H+2.83),.107,.116,'steel')
    B(X,Y,.112,1.198,1.031,15.023,'steel')
    B(X,Y,14.826,2.552,2.641,.314,'yellow')
    B(X,Y,15.142,1.68,1.68,.886,'galv',.148)
    if m.g==2:
        for i in range(3):louvre(m,-45.46+i*5.647,21.09,.137,4.642,3.224,2.18)
    else:
        for i in range(3):louvre(m,-46.33+i*4.843,21.09,.137,3.944,2.766,1.665)

def irrigation(m,w,d):
    B=m.box;C=m.cyl;R=m.rod
    m.group('Perimeter irrigation')
    for a in [-1,1]:
        X=10+a*(w/2+.448)
        R((X,-d/2,.329),(X,d/2,.329),.138,'blue')
        for i in range(13):C(X,-d/2+i*d/12,.129,.189,.278,'steel')
        if m.g==1:
            for i in range(5):
                Y=-18+i*9
                C(X,Y,.312,.081,2.835,'steel')
                C(X,Y,3.14,.169,.179,'blue')
                R((X-.51,Y,3.331),(X+.51,Y,3.331),.054,'brass')
        else:
            B(X,0,.124,.586,48,.123,'gun')
            B(X,0,.244,.291,48,.074,'silver')
            for i in range(20):B(X,-23+i*2.4,.313,.404,.21,.021,'yellow')
    R((-30.23,1.092,.327),(10-w/2-.441,1.092,.327),.138,'blue')
    R((10-w/2-.448,-d/2,.329),(10+w/2+.448,-d/2,.329),.138,'blue')
    if m.g==1:return
    m.group('Boom',(10,0,4.42))
    for X in (-29.42,-10,10,30,49.42):
        for Y in [-1.42,1.42]:
            R((X-.29,Y,.816),(X+.29,Y,.816),.518,'rubber',20)
            m.beam((X,Y,1.137),(X,0,4.327),.143,.195,'yellow')
        B(X,0,1.027,.842,3.465,.272,'gun')
        B(X,0,4.267,.912,1.628,1.683,'cream',.095)
        B(X,-.837,4.67,.739,.092,.747,'gun')
        B(X,-.894,5.087,.429,.057,.142,'teal')
    for Y in [-.473,.473]:
        for z in (4.334,5.431):R((-29.46,Y,z),(49.46,Y,z),.091,'silver')
        for i in range(62):
            X=-29.45+i*1.272
            m.beam((X,Y,4.32+1.107*(i%2)),(X+1.272,Y,5.427-1.107*(i%2)),.077,.091,'gun')
    R((-29.46,0,4.42),(49.46,0,4.42),.117,'blue')
    for i in range(53):
        X=-29+i*1.49
        B(X,0,4.328,.084,1.039,.137,'steel')
        C(X,0,3.707,.045,.69,'steel')
        C(X,0,3.598,.114,.118,'blue')

def build(m):
    w,d=SIZES[m.g-1]
    m.box(0,0,0,99.945,49.945,.06,'grass' if m.g==1 else 'concrete')
    pad(m,19.774,43.678,-40,3,'paving',.124)
    m.group('Growing block')
    m.box(10,0,.06,w,d,.103,'earth')
    if m.g==1:
        m.group('Service tracks')
        for a in [-1,1]:
            m.box(10+a*37.72,0,.063,2.82,43.7,.059,'soil')
            m.box(10,a*21.79,.063,73.06,2.96,.058,'soil')
    loaders(m);control(m);bins(m);irrigation(m,w,d)
    m.views=[('plan',(0,-.001,1),()),('yard',(.47,-1,.739),())]
    m.plantations=(w,d)
    m.group('Spray')
    if m.g==1:
        for a in (-1,1):
            for i in range(5):
                for j in range(6):
                    reach=m.rand.uniform(5.25,9)
                    pts=[]
                    for q in range(11):
                        t=q/10
                        pts.append((10+a*(36.448-reach*t),-18+i*9+(j-2.5)*t*.583,3.33+3.5*t-5.56*t*t))
                    m.tube(pts,.032,'B0CEDA',4)
    else:
        for i in range(53):
            X=-29+i*1.49
            for q in range(16):
                a=q*2.399
                r=m.rand.uniform(.44,.9)
                m.rod((X,0,3.66),(X+cos(a)*r,sin(a)*r,.969),.011,'B5DCE5',4,.036)

def patch(m,crop):
    """One repeatable 6 × 4 m planting unit, shared by the gallery and field renderer."""
    m.group('Plants_'+crop)
    U=m.rand.uniform
    grain=crop in ('grains','rice')
    nx,ny=(13,10) if grain else (3,2) if crop=='fruit' else (8,6)
    if crop=='rice':m.box(0,0,.168,5.998,3.998,.059,'water')
    for i in range(nx):
        X=(i+.5)*6/nx-3
        if crop!='rice':m.box(X,0,.161,5.14/nx,3.998,.12,m.vary('soil'),.057,.63)
        for j in range(ny):
            x=X+U(-.096,.096);y=(j+.5)*4/ny-2+U(-.086,.086)
            if crop=='fruit':
                m.cyl(x,y,.19,.113,1.821,'oak',7,.058)
                for a in range(5):
                    xx=x+.44*cos(2.4*a);yy=y+.44*sin(2.4*a)
                    m.oval(xx,yy,1.62+.151*a,.57,.54,.701,m.vary('leaf' if a<3 else 'crop'),8)
                    m.oval(xx+.32*cos(2.4*a),yy+.32*sin(2.4*a),1.91+.151*a,.11,.11,.114,'red',6)
            elif grain:
                for a in range(3):
                    X0=x+.14*cos(a*2.4);Y0=y+.14*sin(a*2.4)
                    z=U(.86,1.51) if crop=='grains' else U(.68,1.008)
                    m.rod((X0,Y0,.195),(X0+.072,Y0,z),.059,m.vary('C8A242' if crop=='grains' else 'crop'),4,.026)
                    m.rod((X0+.068,Y0,z-.145),(X0+.155,Y0,z+.196),.08,m.vary('E5B949' if crop=='grains' else 'ABC162'),4,.021)
            else:
                tall=crop in ('corn','sugarcane')
                H=U(1.86,2.58) if tall else U(.49,.77)
                if tall:m.cyl(x,y,.193,.068,H-.23,'88963B',6,.042)
                for q in range(6):
                    a=2.39*q+U(-.29,.29)
                    k=m.vary(m.rand.choice(['648431','8C9E3B','446B2B'] if crop!='sugar_beets' else ['674539','735335','647C31']))
                    leaf(m,x,y,.269+(q*.18*H/1.49 if tall else .014*q),a,(.55 if tall else .429)*U(.76,1.17),.093 if tall else .187,.422 if tall else H*.459,k)
                if crop=='cotton':m.oval(x,y,H,.178,.173,.161,'paper',6)
                if crop=='vegetables' and j%2:m.oval(x,y,.584,.098,.109,.114,'red',6)
                if crop=='corn':m.rod((x,y,H*.51),(x+.129,y,H*.78),.101,'grain',6,.018)

def runtime(m):
    # Export vertex colours instead of the heavy procedural review shaders.
    from finish_channels import output_dir,pack_existing
    out=output_dir(ROOT,'industrial_farm')
    out.mkdir(parents=True,exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    copies=[]
    for obj in list(bpy.context.scene.objects):
        if obj.type!='MESH':continue
        ob=obj.copy();ob.data=obj.data.copy();bpy.context.collection.objects.link(ob)
        ob.modifiers.clear()
        mesh=ob.data
        palette=[tuple(mat.diffuse_color) for mat in mesh.materials]
        cols=mesh.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
        cols.data.foreach_set('color',[v for face in mesh.polygons for _ in face.loop_indices for v in palette[face.material_index]])
        if not obj.name.startswith(("Plants_","Distant_","Window glass")):
            pack_existing(mesh,cols)
        mesh.materials.clear()
        ob.select_set(True);copies.append(ob)
        ob.name='Farm'+obj.name.replace(' ','')
    port=pipe_marker('water_in',bpy.data.objects['FarmWaterandnutrientmanifold'],(-50,4,.35),0)
    port.select_set(True)
    copies.append(port)
    bpy.ops.export_scene.gltf(filepath=str(out/(m.name+'.glb')),use_selection=True,export_format='GLB',export_materials='NONE',export_vertex_color='ACTIVE',export_active_vertex_color_when_no_material=True,export_yup=True,export_texcoords=True,export_animations=False)
    for ob in copies:bpy.data.objects.remove(ob,do_unlink=True)

def finish(m,export_only=False):
    for crop in CROPS:
        patch(m,crop)
        m.group('Distant_'+crop)
        shade={'grains':'C4A044','sugar_beets':'695034','corn':'79913D','rice':'9BA955','cotton':'C1B996'}.get(crop,'68883D')
        for j in range(7):
            m.box(-2.56+.854*j,0,.169,.801,3.99,1.631 if crop in ('fruit','corn','sugarcane') else .974 if crop=='grains' else .51,m.vary(shade),.079,.64)
    count=m.finish()
    runtime(m)
    if export_only:return count
    w,d=m.plantations
    templates={key:bpy.data.objects['Plants_'+key] for key in CROPS}
    for ob in list(templates.values())+[bpy.data.objects['Distant_'+key] for key in CROPS]:
        ob.modifiers.clear();ob.hide_render=True;ob.hide_set(True)
    # Repeated linked meshes keep the editable file small.
    rows=d//4
    varieties=['vegetables','corn','grains','legumes'] if m.g==1 else ['legumes','grains','vegetables','corn','grains']
    for j in range(rows):
        original=templates[varieties[j*len(varieties)//rows]]
        for i in range(w//6):
            ob=original.copy();bpy.context.collection.objects.link(ob)
            ob.location=(10-w/2+i*6+3,-d/2+j*4+2,0)
            ob.rotation_euler.z=pi*((i+j)%2)
            ob.scale.z=m.rand.uniform(.934,1.079)
            ob.hide_render=False;ob.hide_set(False)
            count+=len(ob.data.loop_triangles)
    return count


if __name__=='__main__':
    for grade in (1,2):
        farm=Studio('industrial_farm',grade)
        build(farm)
        finish(farm,export_only=True)
