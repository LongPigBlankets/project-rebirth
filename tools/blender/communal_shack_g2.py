"""Low-density Housing G2. Blender metres, south-facing porch, ten sleeping berths."""
import argparse
import json
import math
from pathlib import Path
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

parser = argparse.ArgumentParser()
parser.add_argument('--output', required=True, type=Path)
out = parser.parse_args(sys.argv[sys.argv.index('--')+1:]).output.resolve()
out.mkdir(parents=True,exist_ok=True)
root=Path(__file__).resolve().parents[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
pi=math.pi


def material(name,rgb,rough=.73,metal=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*rgb,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    return m


def map_colour(mat,img):
    nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=img
    mat.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])


def textured(name,rgb,rough,metal,seed,variation):
    mat=material(name,rgb,rough,metal)
    rng=np.random.default_rng(seed)
    n=384;noise=rng.normal(size=(n,n))
    freq=np.fft.fftfreq(n)*n
    r=freq[:,None]**2+freq[None,:]**2
    field=np.fft.ifft2(np.fft.fft2(noise)*np.exp(-r/1350)).real
    tone=1+variation*(.52*noise+.48*field/field.std())
    img=bpy.data.images.new(name+'_finish',width=n,height=n,alpha=False)
    rgba=np.ones((n,n,4),np.float32);rgba[:,:,:3]=np.clip(np.array(rgb)*tone[:,:,None],0,1)
    img.pixels.foreach_set(rgba.ravel());img.pack();map_colour(mat,img)
    return mat


zinc=textured('Galvanised_wall',(.51,.525,.50),.56,.49,21,.08)
roofmetal=textured('Galvanised_roof',(.356,.382,.376),.58,.57,27,.073)
trim=material('Folded_zinc_edges',(.26,.29,.29),.46,.71)
steel=material('Forged_iron',(.065,.071,.064),.55,.55)
bolt=material('Zinc_fasteners',(.49,.50,.47),.39,.73)
timber=material('Sawn_porch_timber',(.28,.17,.09))
img=bpy.data.images.load(str(root/'assets/buildings/storage/timber_storage_Storage_Timber_Color.png'));img.pack();map_colour(timber,img)
darkwood=textured('Oiled_joinery',(.186,.115,.058),.78,0,16,.14)
endgrain=material('Log_endgrain',(.36,.232,.115))
bark=material('Split_firewood',(.143,.089,.044))
stone=textured('Pier_stone',(.28,.267,.235),.95,0,7,.22)
earth=textured('Compacted_gravel',(.250,.221,.161),.96,0,1,.24)
pathmat=textured('Fine_gravel',(.315,.272,.203),.95,0,3,.28)
linen=textured('Flax_linen',(.57,.489,.345),.94,0,2,.09)
sage=textured('Sage_wool',(.199,.241,.163),.94,0,11,.14)
rust=textured('Madder_wool',(.322,.164,.103),.94,0,13,.14)
cream=material('Enamel',(.65,.59,.45),.38)
black=material('Iron_stove',(.069,.074,.068),.63,.5)
grass=material('Yard_grass',(.245,.246,.113))
glass=material('Window_glass',(.24,.31,.305),.19,.1)
glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.31
glow=material('Lamp_glass',(.75,.59,.34),.28)

WEST,EAST=-3.56,3.88
FRONT,BACK=-1.52,2.74
PORCH=-2.89
RIDGE_Y=.35
FLOOR=.40


def roof_z(y):
    return 3.74-.380*abs(y-RIDGE_Y)


class Builder:
    def __init__(self,lod):
        self.lod=lod
        self.near=lod=='near'
        self.far=lod=='far'
        self.col=bpy.data.collections.new('SHACK_'+lod.upper())
        scene.collection.children.link(self.col)

    def mesh(self,name,verts,faces,mat,smooth=False):
        me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
        ob=bpy.data.objects.new(name,me);self.col.objects.link(ob);me.materials.append(mat)
        uv=me.uv_layers.new(name='UVMap')
        lengths=[max(v[i] for v in verts)-min(v[i] for v in verts) for i in range(3)]
        for poly in me.polygons:
            axis=max(range(3),key=lambda i:abs(poly.normal[i]))
            a,b=sorted([i for i in range(3) if i!=axis],key=lambda i:-lengths[i])
            poly.use_smooth=smooth and len(poly.vertices)==4
            for li in poly.loop_indices:
                p=me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv=((p[b]*.92+sum(name.encode())*.017,p[a]*.39) if mat==timber else (p[a]*.72,p[b]*1.05))
        return ob

    def box(self,name,c,d,mat):
        v=[tuple(c[i]+sign[i]*d[i]/2 for i in range(3)) for sign in
           [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
        return self.mesh(name,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)

    def rod(self,name,a,b,r,mat,n=8,r2=None):
        a,b=Vector(a),Vector(b);t=(b-a).normalized()
        i=t.cross(Vector((0,0,1)) if abs(t.z)<.8 else Vector((1,0,0))).normalized()
        j=t.cross(i)
        v=[tuple(center+rad*(i*math.cos(k*2*pi/n)+j*math.sin(k*2*pi/n))) for center,rad in [(a,r),(b,r if r2 is None else r2)] for k in range(n)]
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)]
        return self.mesh(name,v,faces,mat,True)

    def beam(self,name,a,b,width,mat):
        return self.rod(name,a,b,width*.7071,mat,4)

    def screw(self,name,x,y,z,axis):
        d=Vector(axis);c=Vector((x,y,z))
        self.rod(name,c,c+d*.014,.021,bolt,6)

    def corrugation(self,name,lo,hi,point,material):
        # One continuous profile per panel, including true gable slopes and cut-outs.
        steps=max(2,math.ceil((hi-lo)/.093*(6 if self.near else 4 if not self.far else 2)))
        vs=[]
        for i in range(steps+1):
            u=lo+(hi-lo)*i/steps
            wave=.015*math.cos(u*2*pi/.093)
            vs.extend([point(u,0,wave),point(u,1,wave)])
        self.mesh(name,vs,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(steps)],material,True)


def floor_and_roof(b):
    b.box('Yard',(0,0,.035),(11.75,7.82,.07),earth)
    b.box('Entry_gravel',(.18,-3.46,.077),(1.64,.88,.024),pathmat)
    for x in [WEST+.10,-1.15,1.18,EAST-.10]:
        for y in [PORCH+.12,FRONT+.08,BACK-.12]:
            b.box('Pier_pad',(x,y,.144),(.44,.44,.155),stone)
            b.box('Pier_cap',(x,y,.25),(.34,.35,.07),stone)
        b.box('Floor_joist',(x,(PORCH+BACK)/2,.31),(.113,BACK-PORCH,.13),darkwood)
    for j in range(30):
        d=(BACK-PORCH)/30
        b.box('Floor_board',((WEST+EAST)/2,PORCH+(j+.5)*d,.373),(EAST-WEST,d-.007,.054),timber)
    for x in (-.39,.73):
        b.box('Step_stringer',(x,-3.16,.143),(.09,.65,.14),darkwood)
    for y,z in [(-3.43,.174),(-3.15,.285)]:
        b.box('Entry_tread',(.17,y,z),(1.46,.29,.074),timber)
    for x in (WEST+.09,-1.47,1.48,EAST-.09):
        b.box('Porch_post',(x,PORCH+.16,(2.49+FLOOR)/2),(.115,.115,2.49-FLOOR),timber)
        for dx in (-.29,.29):
            if WEST<x+dx<EAST:b.beam('Porch_knee_brace',(x,PORCH+.16,2.15),(x+dx,PORCH+.16,2.46),.078,darkwood)
    b.box('Porch_beam',((WEST+EAST)/2,PORCH+.16,2.49),(EAST-WEST,.13,.12),darkwood)
    for x in np.linspace(WEST,EAST,8):
        for end in (PORCH-.15,BACK+.18):
            b.beam('Roof_Rafter',(x,RIDGE_Y,3.673),(x,end,roof_z(end)-.065),.09,timber)
    for y0,y1 in [(PORCH-.20,RIDGE_Y),(RIDGE_Y,BACK+.22)]:
        x0,x1=WEST-.20,EAST+.20
        for k in range(10):
            lo=x0+(x1-x0)*k/10;hi=x0+(x1-x0)*(k+1)/10
            b.corrugation('Roof_Sheet',lo,hi,lambda x,t,w:(x,y0+t*(y1-y0),roof_z(y0+t*(y1-y0))+w),roofmetal)
            if b.near:
                for yy in np.linspace(y0+.18,y1-.17,3):
                    xx=round((lo+.11)/.093)*.093
                    b.screw('Roof_Screw',xx,yy,roof_z(yy)+.021,(0,0,1))
        for x in (x0,x1):
            b.beam('Roof_Barge',(x,y0,roof_z(y0)-.015),(x,y1,roof_z(y1)-.015),.073,trim)
    for s in (-1,1):
        y=RIDGE_Y+s*.118
        b.mesh('Roof_Folded_ridge',[(WEST-.22,RIDGE_Y,3.795),(EAST+.22,RIDGE_Y,3.795),
                                   (EAST+.22,y,roof_z(y)+.020),(WEST-.22,y,roof_z(y)+.020)],[(0,1,2,3)],trim)


def walls(b):
    openings=[(-2.73,-1.50,1.12,2.24),(-.39,.64,FLOOR,2.46),(1.69,2.92,1.12,2.24)]
    def frontage(a,c,low,high):
        if c-a>.001 and high-low>.001:
            b.corrugation('Front_Sheet',a,c,lambda x,t,w:(x,FRONT-w,low+t*(high-low)),zinc)
    cursor=WEST
    for a,c,lo,hi in openings:
        frontage(cursor,a,FLOOR,roof_z(FRONT)-.03)
        frontage(a,c,FLOOR,lo);frontage(a,c,hi,roof_z(FRONT)-.03)
        cursor=c
    frontage(cursor,EAST,FLOOR,roof_z(FRONT)-.03)
    for k in range(9):
        lo=WEST+(EAST-WEST)*k/9;hi=WEST+(EAST-WEST)*(k+1)/9
        b.corrugation('Rear_Sheet',lo,hi,lambda x,t,w:(x,BACK+w,FLOOR+t*(roof_z(BACK)-.03-FLOOR)),zinc)
    for side,x in [(-1,WEST),(1,EAST)]:
        for lo,hi in [(FRONT,RIDGE_Y),(RIDGE_Y,BACK)]:
            b.corrugation('Gable_Sheet',lo,hi,lambda y,t,w:(x+side*w,y,FLOOR+t*(roof_z(y)-.045-FLOOR)),zinc)
        for y in (FRONT,BACK):
            h=roof_z(y)-.03
            b.box('Corner_fold',(x,y,(FLOOR+h)/2),(.074,.085,h-FLOOR),trim)
    for x in [WEST+.08,-2.01,-.45,.70,2.18,EAST-.08]:
        for y in [FRONT+.055,BACK-.055]:
            b.box('Stud',(x,y,(FLOOR+roof_z(y)-.05)/2),(.093,.091,roof_z(y)-.05-FLOOR),darkwood)
    for a,c,lo,hi in [openings[0],openings[2]]:
        x=(a+c)/2;w=c-a
        for xx in [a,c,x]:
            b.box('Front_Casement',(xx,FRONT-.032,(hi+lo)/2),(.069,.108,hi-lo+.095),timber)
        for zz in (lo,hi,(lo+hi)/2):
            b.box('Front_Sash',(x,FRONT-.045,zz),(w+.09,.087,.060),darkwood)
        b.box('Front_Window',(x,FRONT+.025,(lo+hi)/2),(w-.042,.014,hi-lo-.042),glass)
        b.box('Front_Sill',(x,FRONT-.092,lo-.055),(w+.17,.207,.068),timber)
        for s in (-1,1):
            xx=x+s*(w/2+.244)
            for j in (-1,0,1):b.box('Front_Shutter_board',(xx+j*.12,FRONT-.054,(lo+hi)/2),(.116,.054,hi-lo-.03),timber)
            for zz in [lo+.19,hi-.19]:b.box('Front_Shutter_rail',(xx,FRONT-.102,zz),(.37,.047,.075),darkwood)
            b.beam('Front_Shutter_brace',(xx-.13,FRONT-.095,lo+.25),(xx+.13,FRONT-.095,hi-.24),.056,darkwood)
    for x in (-.39,.64):
        b.box('Front_Doorjamb',(x,FRONT-.032,1.43),(.091,.127,2.08),darkwood)
    b.box('Front_Doorhead',(.125,FRONT-.032,2.47),(1.13,.132,.099),darkwood)
    for i in range(6):b.box('Front_Doorplank',(-.298+i*.169,FRONT-.015,1.428),(.164,.068,2.016),timber)
    b.box('Front_Latch',(.48,FRONT-.071,1.40),(.157,.063,.037),steel)
    for z in (.68,2.16):
        b.box('Front_Strap',(-.254,FRONT-.065,z),(.23,.030,.050),steel)
    if b.near:
        for x in np.arange(WEST+.22,EAST,.74):
            for z in (.50,2.58):
                if -.43<x<.70 and z<2.48:continue
                xx=round(x/.093)*.093
                b.screw('Front_Fixing',xx,FRONT-.023,z,(0,-1,0))

def loft(b,name,c,levels,mat,n=16):
    verts=[(c[0]+r*math.cos(i*2*pi/n),c[1]+r*math.sin(i*2*pi/n),z) for r,z in levels for i in range(n)]
    faces=[(l*n+i,l*n+(i+1)%n,(l+1)*n+(i+1)%n,(l+1)*n+i) for l in range(len(levels)-1) for i in range(n)]
    return b.mesh(name,verts,faces,mat,True)


def pipe(b,name,pts,r,mat,n=12):
    # Mitred rings give elbows a continuous skin.
    verts=[];pts=list(map(Vector,pts))
    for i,p in enumerate(pts):
        a=(p-pts[i-1]).normalized() if i else (pts[1]-p).normalized()
        c=(pts[i+1]-p).normalized() if i+1<len(pts) else a
        tangent=(a+c).normalized()
        v=Vector((0,1,0)) if abs(tangent.y)<.92 else Vector((1,0,0))
        u=tangent.cross(v).normalized();v=tangent.cross(u)
        verts.extend([tuple(p+r*(u*math.cos(k*2*pi/n)+v*math.sin(k*2*pi/n))) for k in range(n)])
    faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(pts)-1) for j in range(n)]
    b.mesh(name,verts,faces,mat,True)


def furnishings(b):
    # Five timber bunk frames. Each upper bed has its own ladder at the aisle end.
    for side,rows in [(-1,(-.86,.51)),(1,(-.86,.51,1.91))]:
        x=WEST+1.10 if side<0 else EAST-1.10
        for row,y in enumerate(rows):
            for dx in (-1,1):
                for dy in (-.426,.426):
                    b.box('Bunk_upright',(x+dx,y+dy,1.13),(.069,.069,1.46),darkwood)
            for tier,z in enumerate((.60,1.57)):
                for dy in (-.43,.43):
                    b.box('Bed_rail',(x,y+dy,z-.056),(2.05,.071,.14),timber)
                b.box('Bed_deck',(x,y,z-.012),(2.0,.85,.064),darkwood)
                b.box('Mattress',(x,y,z+.073),(1.92,.781,.141),linen)
                b.box('Wool_cover',(x-side*.11,y,z+.154),(1.58,.78,.050),sage if (tier+row)%2 else rust)
                b.box('Folded_cover',(x-side*.61,y,z+.189),(.33,.786,.04),linen)
                b.box('Pillow',(x+side*.73,y,z+.175),(.365,.60,.12),linen)
            inner=x-side*1.035
            for dy in (-.25,.12):
                b.box('Ladder_stile',(inner,y+dy,1.09),(.064,.045,1.375),timber)
            for z in (.65,.92,1.19,1.46):
                b.rod('Ladder_rung',(inner-side*.025,y-.25,z),(inner-side*.025,y+.12,z),.026,darkwood,8)
            # Upper berth guard stops short of the aisle-end ladder.
            for dy in (-.42,.42):
                b.box('Bunk_guard',(x+side*.12,y+dy,1.88),(1.79,.050,.084),darkwood)
    x,y=-2.74,1.96
    b.box('Hearth',(x,y,.448),(1.23,1.04,.092),stone)
    for dx in (-.22,.22):
        for dy in (-.18,.18):b.box('Stove_foot',(x+dx,y+dy,.605),(.076,.076,.22),black)
    b.box('Stove_body',(x,y,.936),(.65,.50,.51),black)
    b.box('Stove_top',(x,y,1.215),(.72,.55,.052),steel)
    b.box('Stove_door',(x,y-.259,.95),(.45,.048,.35),steel)
    b.box('Stove_latch',(x+.14,y-.296,.95),(.13,.04,.037),bolt)
    b.box('Heat_shield',(x,BACK-.13,1.08),(1.27,.03,1.13),zinc)
    roof=roof_z(y)
    b.rod('Stove_flue',(x,y,1.235),(x,y,4.056),.077,black,16)
    for h in (1.72,2.53,3.60):b.rod('Flue_collar',(x,y,h),(x,y,h+.044),.085,trim,16)
    # Flashing conforms to the sheet slope under the storm collar.
    b.mesh('Roof_Flue_flashing',[(x+dx,y+dy,roof_z(y+dy)+.028) for dx,dy in [(-.22,-.20),(.22,-.20),(.22,.20),(-.22,.20)]],[(0,1,2,3)],trim)
    b.rod('Roof_Storm_collar',(x,y,roof+.041),(x,y,roof+.18),.155,trim,16,.083)
    for dx in (-.065,.065):
        b.box('Roof_Cowl_stay',(x+dx,y,4.073),(.025,.033,.118),steel)
    b.rod('Roof_Rain_cap',(x,y,4.115),(x,y,4.195),.132,trim,16,.014)
    b.box('Table_top',(.23,1.75,1.18),(1.43,.71,.066),timber)
    for dx in (-.63,.63):
        for dy in (-.27,.27):b.box('Table_leg',(.23+dx,1.75+dy,.80),(.077,.077,.77),darkwood)
    for yy in (1.11,2.35):
        b.box('Stool_seat',(.23,yy,.839),(1.12,.27,.066),timber)
        for xx in (-.26,.73):b.box('Stool_trestle',(xx,yy,.614),(.09,.227,.426),darkwood)
    loft(b,'Pitcher',(.39,1.76),[(.073,1.215),(.084,1.37),(.056,1.43),(.062,1.45)],cream,12)
    for xx in (-.18,.10):loft(b,'Cup',(xx,1.60),[(.043,1.217),(.049,1.298),(.043,1.30),(.041,1.227)],cream,10)


def yard_details(b):
    # Porch bench, lantern, boot scraper and storage under cover.
    for dy in (-.096,.096):b.box('Bench_plank',(-2.18,-1.973+dy,.86),(1.82,.174,.077),timber)
    for xx in (-2.94,-1.42):
        for yy in (-2.105,-1.835):b.box('Bench_foot',(xx,yy,.627),(.095,.087,.45),darkwood)
    b.box('Bench_rail',(-2.18,-1.97,.669),(1.52,.073,.068),darkwood)
    for j in range(5):
        b.box('Door_mat',(.14,-1.82-j*.064,.413),(.81,.048,.025),darkwood)
    b.rod('Lamp_bracket',(-.69,FRONT-.02,2.24),(-.69,FRONT-.241,2.24),.018,steel)
    pipe(b,'Lantern_bail',[(-.76,-1.75,2.04),(-.75,-1.75,2.16),(-.69,-1.75,2.235),(-.63,-1.75,2.16),(-.62,-1.75,2.04)],.012,steel,6)
    loft(b,'Lantern_base',(-.69,-1.75),[(.082,1.83),(.085,1.87),(.064,1.885)],black,12)
    loft(b,'Lantern_lens',(-.69,-1.75),[(.055,1.878),(.070,1.952),(.052,2.04)],glow,12)
    loft(b,'Lantern_hood',(-.69,-1.75),[(.087,2.04),(.045,2.09),(.027,2.09)],steel,12)
    # Open half-round gutter with fall toward the left outlet.
    gy=PORCH-.235
    xs=[WEST-.215,WEST+.07,WEST+.22,EAST+.2]
    def gz(x):return roof_z(gy)-.088+.006*(x-WEST)
    for k in range(3):
        for j in range(8):
            if k==1 and j in (3,4):continue
            def lip(x,t):return (x,gy+.084*math.cos(t*pi/8),gz(x)-.084*math.sin(t*pi/8))
            b.mesh('Roof_Gutter',[lip(xs[k],j),lip(xs[k+1],j),lip(xs[k+1],j+1),lip(xs[k],j+1)],[(0,1,2,3)],trim)
    for xx in np.linspace(WEST-.11,EAST+.10,11):
        b.beam('Roof_Gutter_hook',(xx,gy+.145,gz(xx)+.05),(xx,gy,gz(xx)-.095),.032,steel)
    bx,by=WEST-.53,gy+.10
    sx=WEST+.145
    pipe(b,'Gutter_downspout',[(sx,gy,gz(sx)-.067),(sx,gy,2.12),(sx-.07,gy,2.02),
        (bx+.09,by,1.88),(bx,by,1.78),(bx,by,1.15)],.050,trim,12)
    b.box('Barrel_plinth',(bx,by,.15),(.80,.78,.16),stone)
    loft(b,'Water_butt',(bx,by),[(.265,.23),(.319,.32),(.345,.68),(.325,1.04),(.298,1.134)],timber,20)
    for h,r in ((.36,.328),(.66,.35),(1.0,.334)):
        loft(b,'Barrel_hoop',(bx,by),[(r,h-.028),(r+.004,h+.028)],steel,20)
    b.rod('Barrel_lid',(bx,by,1.13),(bx,by,1.165),.305,darkwood,20)
    b.rod('Fill_socket',(bx,by,1.158),(bx,by,1.19),.071,black,12)
    pipe(b,'Draw_tap',[(bx,by-.29,.49),(bx,by-.37,.49),(bx,by-.405,.44)],.027,steel,8)
    # An open-front shelter keeps the side woodpile dry.
    for x in (WEST-1.12,WEST-.12):
        for y in (-.71,1.64):
            top=1.62+.33*(x-(WEST-1.12))
            b.box('Woodstore_post',(x,y,(.09+top)/2),(.085,.085,top-.09),timber)
    b.corrugation('Woodstore_sheet',-.84,1.77,lambda y,t,w:(WEST-1.24+1.23*t,y,1.58+.429*t+w),roofmetal)
    for y in (-.74,1.66):b.beam('Woodstore_rafter',(WEST-1.22,y,1.54),(WEST-.03,y,1.96),.090,darkwood)
    rng=random.Random(86)
    for row in range(4):
        for j in range(10-row%2):
            y=-.57+j*.214+(row%2)*.09
            r=rng.uniform(.089,.108)
            x0=WEST-1.055+rng.uniform(-.035,.058)
            z=.211+row*.173
            b.rod('Stacked_log',(x0,y,z),(WEST-.14,y+.022,z+.024),r,bark,7)
            b.rod('Cut_end',(x0-.004,y,z),(x0-.007,y,z),r*.92,endgrain,7)
    for x in (-5.39,-2.96):
        b.rod('Clothes_post',(x,3.39,.07),(x,3.39,1.96),.043,timber,8)
    points=[(-5.39+i*.243,3.39,1.91-.063*math.sin(pi*i/10)) for i in range(11)]
    pipe(b,'Clothesline',points,.0095,darkwood,5)
    for k,(cx,width,h,mat) in enumerate([(-4.97,.51,.59,linen),(-4.31,.44,.49,sage),(-3.63,.61,.45,linen)]):
        vv=[]
        for j in range(9):
            x=cx+width*(j/8-.5);z=1.91-.063*math.sin(pi*(x+5.39)/2.43)
            vv.extend([(x,3.388,z),(x,3.35+.044*math.sin(1.72*j+k),z-h+.026*math.cos(j))])
        b.mesh('Drying_linen',vv,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(8)],mat,True)
        for xx in (cx-width*.38,cx+width*.38):b.box('Wood_peg',(xx,3.387,1.86),(.027,.043,.08),timber)
    # Some human-scale, hand-maintained details by the outdoor wash stand.
    b.box('Washstand_top',(-4.36,2.33,.85),(1.13,.62,.08),timber)
    for x in (-4.83,-3.9):
        for y in (2.1,2.56):b.box('Washstand_leg',(x,y,.46),(.068,.068,.78),darkwood)
    loft(b,'Wash_bowl',(-4.42,2.33),[(.125,.898),(.24,1.047),(.235,1.062),(.214,1.04),(.118,.912),(.005,.911)],cream,20)
    if b.near:
        for _ in range(115):
            x=rng.uniform(-5.66,5.65);y=rng.uniform(-3.71,3.70)
            if WEST-.18<x<EAST+.18 and PORCH-.21<y<BACK+.2:continue
            r=rng.uniform(.019,.057)
            b.rod('Gravel',(x,y,.073),(x+.009,y,.080+r*.22),r,stone,5,r*.67)
        vv=[];ff=[]
        for _ in range(83):
            x=rng.uniform(-5.69,5.68);y=rng.uniform(-3.69,3.69)
            if WEST-1.33<x<EAST+.16 and y<BACK+.17:continue
            for i in range(5):
                xx=x+rng.uniform(-.05,.05);yy=y+rng.uniform(-.05,.05);ix=len(vv)
                vv.extend([(xx-.009,yy,.073),(xx+.009,yy+.005,.073),(xx+rng.uniform(-.04,.06),yy+.032,.07+rng.uniform(.05,.19))]);ff.append((ix,ix+1,ix+2))
        b.mesh('Yard_grasses',vv,ff,grass)



def finish_details(b):
    # Close the eaves with folded fascia and frame the visible edge of the deck.
    xx=(WEST+EAST)*.5
    for y in [PORCH-.15,BACK+.18]:
        b.box('Roof_Fascia',(xx,y,roof_z(y)-.067),(EAST-WEST+.40,.042,.126),trim)
    b.box('Porch_rim',(xx,PORCH+.045,.308),(EAST-WEST,.086,.13),timber)
    for x in (WEST+.035,EAST-.035):
        b.box('Floor_rim',(x,(BACK+PORCH)/2,.308),(.07,BACK-PORCH,.14),darkwood)
    # Banded wooden water butt with distinct stave joints and lid boards.
    bx,by=WEST-.53,PORCH-.135
    for j in range(20 if b.near else 12):
        t=2*pi*j/(20 if b.near else 12)
        pts=[(bx+(r+.002)*math.cos(t),by+(r+.002)*math.sin(t),h)
             for h,r in ((.24,.275),(.34,.320),(.68,.345),(1.03,.326),(1.132,.299))]
        pipe(b,'Barrel_stave_joint',pts,.0045,darkwood,4)
    for off in (-.19,-.095,.095,.19):
        chord=math.sqrt(.284**2-off**2)
        b.rod('Lid_board_seam',(bx+off,by-chord,1.167),(bx+off,by+chord,1.167),.004,steel,5)
    b.box('Tap_lever',(bx,by-.35,.532),(.127,.024,.026),steel)
    # Visible ship-lap joints and hinge pins keep the plain timber door legible at a distance.
    for z in (.68,2.16):
        b.rod('Front_Hinge_pin',(-.368,FRONT-.086,z-.045),(-.368,FRONT-.086,z+.05),.016,steel)
        for x in [-.312,-.180]:
            b.screw('Front_Hinge_rivet',x,FRONT-.082,z,(0,-1,0))
    for side in (-1,1):
        x=.125+side*.605
        b.box('Front_Door_architrave',(x,FRONT-.045,1.463),(.085,.084,2.15),timber)
    b.box('Front_Door_capping',(.125,FRONT-.087,2.55),(1.40,.195,.060),timber)
    for x in (WEST+.09,-1.47,1.48,EAST-.09):
        b.box('Post_shoe',(x,PORCH+.16,.440),(.139,.139,.079),trim)
        if b.near:b.screw('Post_shoe_pin',x,PORCH+.083,.449,(0,-1,0))
    # A folded wool throw and a tin cup make the shared seating area read as inhabited.
    vx=[];ff=[]
    for j,(y,z) in enumerate([(-1.80,.912),(-1.92,.913),(-2.056,.913),(-2.15,.905),(-2.165,.792),(-2.163,.685)]):
        for i in range(12):vx.append((-2.75+i*.043,y+.014*math.cos(i*1.2),z+.012*math.sin(i*1.25)))
        if j:
            for i in range(11):
                k=(j-1)*12+i;ff.append((k,k+1,k+13,k+12))
    b.mesh('Bench_throw',vx,ff,sage,True)
    for i in (2,3,9):
        line=[tuple(Vector(vx[j*12+i])+Vector((0,-.005,.005))) for j in range(6)]
        pipe(b,'Throw_selvedge',line,.008,linen,5)
    loft(b,'Porch_mug',(-1.64,-1.94),[(.046,.900),(.056,1.015),(.048,1.016),(.043,.915)],cream,12)
    # Small window box sits on feet. Hand-shaped leaves stay below the sill and away from the stair.
    px,py=2.84,-1.96
    for x in (px-.49,px+.49):b.box('Box_foot',(x,py,.445),(.121,.45,.09),darkwood)
    for k in range(3):
        for sy in (-1,1):b.box('Window_box_slat',(px,py+sy*.205,.532+k*.085),(1.23,.043,.080),timber)
        for sx in (-1,1):b.box('Window_box_end',(px+sx*.59,py,.532+k*.085),(.046,.38,.080),timber)
    b.box('Box_compost',(px,py,.72),(1.14,.373,.06),earth)
    rng=random.Random(31)
    leaf=material('Porch_leaf_'+b.lod,(.096,.169,.064))
    for j in range(10 if b.near else 6):
        x=px+rng.uniform(-.49,.49);y=py+rng.uniform(-.12,.12);h=rng.uniform(.18,.37)
        b.rod('Foliage_stem',(x,y,.747),(x+.006,y,.747+h),.006,grass,5)
        for k in range(6):
            a=k*2.40+j;dx=math.cos(a);dy=math.sin(a);z=.80+k*h*.133
            tip=(x+.112*dx,y+.112*dy,z+.046)
            b.mesh('Herb_leaf',[(x,y,z),(x+.053*dx-.031*dy,y+.053*dy+.031*dx,z+.045),
                                tip,(x+.053*dx+.031*dy,y+.053*dy-.031*dx,z+.045),
                                (x+.060*dx,y+.060*dy,z+.062)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],leaf,True)


def combined(collection,lod):
    bpy.ops.object.select_all(action='DESELECT')
    for original in collection.objects:
        ob=original.copy();ob.data=original.data.copy();scene.collection.objects.link(ob);ob.select_set(True)
    bpy.context.view_layer.objects.active=ob;bpy.ops.object.join()
    ob.name='HousingG2_'+lod;ob.data.calc_loop_triangles()
    return ob,len(ob.data.loop_triangles)


scene.world=bpy.data.worlds.new('Daylight');scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.68,.65,.60,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.46
collections=[];export=[];report={}
for lod in ('near','medium','far'):
    b=Builder(lod);floor_and_roof(b);walls(b);furnishings(b);yard_details(b);finish_details(b)
    beds=[o for o in b.col.objects if o.name.startswith('Mattress')]
    assert len(beds)==10
    ob,n=combined(b.col,lod)
    vs=[v.co for v in ob.data.vertices]
    bounds=[[round(f(v[i] for v in vs),4) for i in range(3)] for f in (min,max)]
    assert all(bounds[0][i]>=v for i,v in enumerate((-6,-4,0))) and all(bounds[1][i]<=v for i,v in enumerate((6,4,4.20)))
    collections.append(b.col);export.append(ob)
    report[lod]=dict(triangles=n,bounds=bounds,beds=len(beds),editable_parts=len(b.col.objects))
bpy.ops.object.select_all(action='DESELECT')
for ob in export:ob.select_set(True)
bpy.context.view_layer.objects.active=export[0]
bpy.ops.export_scene.gltf(filepath=str(out/'housing_g2.glb'),export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
for ob in export:bpy.data.objects.remove(ob,do_unlink=True)
for col in collections[1:]:col.hide_render=True;col.hide_viewport=True
(out/'housing_g2_metrics.json').write_text(json.dumps(dict(sleep_capacity=10,plot_m=[12,8],lods=report),indent=2)+'\n')


def aim(ob,target):ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
def light(loc,energy,size):
    bpy.ops.object.light_add(type='AREA',location=loc);ob=bpy.context.object;ob.data.energy=energy;ob.data.size=size;aim(ob,(0,0,1.3))
light((-5,-8,10),1600,6)
light((6,4,8),1000,5)
light((1,-7,4),350,5)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.004));bpy.context.object.data.materials.append(material('Studio_ground',(.27,.25,.23)))
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1440;scene.render.resolution_y=1024;scene.render.resolution_percentage=100
def pose(loc,target,scale):cam.location=loc;aim(cam,target);cam.data.ortho_scale=scale
def shot(name,loc,target,scale):
    pose(loc,target,scale);scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
pose((-7.25,-17.4,6.44),(-.15,0,1.76),13.55)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'housing_g2.blend'))
shot('overview',(-7.25,-17.4,6.44),(-.15,0,1.76),13.55)
shot('porch',(-3.42,-12.4,3.38),(-.27,-1.56,1.48),10.30)
shot('reverse',(-9.2,12,7.0),(-.27,.12,1.61),14.70)
for ob in collections[0].objects:
    if ob.name.startswith(('Roof_','Front_','Gable_Sheet','Stove_flue','Flue_collar','Gutter_','Corner_fold','Porch_beam','Porch_knee','Porch_post','Stud','Lantern','Lamp_bracket','Gutter_downspout')):
        ob.hide_render=True
shot('sleeping-layout',(-2.65,-11.2,9.5),(.05,.44,1.11),11.65)
print('SHACK_BUILD_COMPLETE',report,flush=True)
