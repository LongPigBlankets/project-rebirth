"""Review builds for the two packaged freight loads. Pass crates or containers."""
from pathlib import Path
from math import cos, sin, pi, tau
import random
import sys
import bpy
from mathutils import Vector, Matrix

base=Path(__file__).resolve().parent
mode=sys.argv[sys.argv.index('--')+1]
assert mode in ('crates','containers')
source=(base.parents[1]/'art_source/trailer_trucks/flatbed_regular.blend'
        if mode=='crates' else base/'builds/gas-v5.blend')
bpy.ops.wm.open_mainfile(filepath=str(source))
scene=bpy.context.scene
parts=bpy.data.collections['Articulated truck | '+('regular' if mode=='crates' else 'gas')]
parts.name='Articulated truck | packaged solids '+mode
tractor=bpy.data.objects['Tractor']
trailer=bpy.data.objects['Trailer | kingpin pivot']
root=tractor.parent
root.name='Packaged solids | '+mode
root['cargo']='packaged solids'
if mode == 'crates':
    import sys
    sys.path.insert(0, str(base))
    from forward_deck import extend_front
    extend_front(tractor, trailer, planked=True)
parent=trailer
basis=trailer.matrix_world.inverted()@tractor.matrix_world
def material(name, color, metal, rough, variation=.12):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    tree = m.node_tree
    shader = tree.nodes.get('Principled BSDF')
    shader.inputs['Metallic'].default_value = metal
    shader.inputs['Roughness'].default_value = rough
    coord = tree.nodes.new('ShaderNodeTexCoord')
    noise = tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 5
    noise.inputs['Detail'].default_value = 4
    tree.links.new(coord.outputs['Object'], noise.inputs['Vector'])
    ramp = tree.nodes.new('ShaderNodeValToRGB')
    for elem, factor in zip(ramp.color_ramp.elements, (1-variation,1+variation)):
        elem.color = (*(min(1,c*factor) for c in color),1)
    tree.links.new(noise.outputs['Fac'], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], shader.inputs['Base Color'])
    return m

def attach(name, data, mat):
    ob = bpy.data.objects.new(name,data)
    parts.objects.link(ob)
    ob.parent = parent
    ob.matrix_parent_inverse = basis
    data.materials.append(mat)
    return ob

def mesh(name, vertices, faces, mat, bevel=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    ob = attach(name,data,mat)
    if bevel:
        edge = ob.modifiers.new('Rolled edges','BEVEL')
        edge.width = bevel
        edge.segments = 3
        ob.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return ob

def prism(name, ring, offset, mat, bevel=0):
    n = len(ring)
    vertices = ring + [Vector(p)+Vector(offset) for p in ring]
    faces = [tuple(reversed(range(n))),tuple(range(n,n*2))]
    faces += [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return mesh(name,vertices,faces,mat,bevel)

def box(name, pos, dims, mat, bevel=.006):
    x,y,z = pos
    a,b,c = (v/2 for v in dims)
    return prism(name,[(x-a,y-b,z-c),(x+a,y-b,z-c),(x+a,y+b,z-c),(x-a,y+b,z-c)],(0,0,2*c),mat,bevel)

def tube(name, points, radius, mat):
    data = bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D'
    data.bevel_depth=radius
    data.bevel_resolution=3
    data.use_fill_caps=True
    spline=data.splines.new('POLY')
    spline.points.add(len(points)-1)
    for point,co in zip(spline.points,points):
        point.co=(*co,1)
    return attach(name,data,mat)

def disc(name,x,y,z,r,h,mat,sides=48):
    ring=[(x+r*cos(tau*k/sides),y+r*sin(tau*k/sides),z) for k in range(sides)]
    ob=prism(name,ring,(0,0,h),mat,min(.005,h/5))
    for poly in list(ob.data.polygons)[2:]:
        poly.use_smooth=True
    return ob


rng=random.Random(430)
zinc=material('Road worn galvanised hardware',(.34,.34,.30),.74,.42)
dark=material('Parkerised steel',(.037,.042,.041),.56,.51)
orange=material('Woven load strap | orange',(.83,.201,.027),.02,.72)
green=material('PET bundle band',(.038,.116,.066),.25,.44)
strap_edge=material('Webbing selvedge',(.51,.098,.012),.06,.67)
bright=material('Exposed sheet edge',(.50,.52,.50),.74,.33)
brass=material('Ratchet yellow zinc',(.51,.34,.135),.72,.35)

def beam(name,a,b,w,h,mat):
    a,b=Vector(a),Vector(b)
    axis=(b-a).normalized()
    ref=Vector((1,0,0)) if abs(axis.x)<.7 else Vector((0,1,0))
    left=(ref-axis*axis.dot(ref)).normalized()*w/2
    up=axis.cross(left).normalized()*h/2
    return prism(name,[a-left-up,a+left-up,a+left+up,a-left+up],b-a,mat,.003)

def ribbon(name,path,width,mat):
    delta=Vector((0,width/2,0))
    vs=[p+d for v in path for p in [Vector(v)] for d in (-delta,delta)]
    ob=mesh(name,vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(path)-1)],mat)
    thick=ob.modifiers.new('Woven thickness','SOLIDIFY')
    thick.thickness=.003

def freight_poster(symbol,position,right,normal,width,height):
    # Each sign is one removable mesh. Its packed print material is shared by
    # all copies, so the packaging can carry another cargo pictogram later.
    name='Freight pictogram | '+symbol
    print_mat=bpy.data.materials.get(name)
    if print_mat is None:
        print_mat=material(name,(.80,.76,.65),0,.68,0)
        tex=print_mat.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(str(base/'placards'/(symbol+'-ink.png')),check_existing=True)
        tex.image.pack()
        tex.extension='EXTEND'
        shader=print_mat.node_tree.nodes.get('Principled BSDF')
        print_mat.node_tree.links.new(tex.outputs['Color'],shader.inputs['Base Color'])
    tex=next(node for node in print_mat.node_tree.nodes if node.type=='TEX_IMAGE')
    iw,ih=tex.image.size
    scale=min(.91*width/iw,.88*height/ih)
    du,dv=width/(2*scale*iw),height/(2*scale*ih)
    centre=Vector(position)
    n=Vector(normal)
    u=Vector(right)
    v=n.cross(u)
    def rectangle(w,h):
        return [centre+sx*u*w/2+sy*v*h/2 for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))]
    corners=rectangle(width,height)
    ob=prism('Cargo poster | '+symbol,corners,n*.0018,print_mat)
    uv=ob.data.uv_layers.new(name='Print')
    coords=[(.5-du,.5-dv),(.5+du,.5-dv),(.5+du,.5+dv),(.5-du,.5+dv)]
    for loop in ob.data.loops:
        uv.data[loop.index].uv=coords[loop.vertex_index%4]
    # The border follows the sheet perimeter independently of the artwork.
    edge=min(width,height)*.018
    rings=rectangle(width-2*edge,height-2*edge)+rectangle(width-3*edge,height-3*edge)
    border=mesh('Printed poster keyline',[vtx+n*.0021 for vtx in rings],
                [(j,(j+1)%4,4+(j+1)%4,4+j) for j in range(4)],dark)
    border.parent=ob
    border.matrix_parent_inverse=Matrix.Identity(4)
    ob['cargo_pictogram']=symbol
    ob['poster_dimensions_m']=[width,height]

def box_posters(symbol,y,length,width,height,body_bottom,lid_z,side_x):
    square=min(length,height)
    for side in (-1,1):
        freight_poster(symbol,(side*side_x,y,body_bottom+height/2),(0,side,0),(side,0,0),square,square)
    freight_poster(symbol,(0,y,lid_z),(0,1,0),(0,0,1),length,width)

def road_strap(y,half,top):
    xedge=1.28
    path=[(-xedge,y,1.447),(-half-.012,y,top-.023),(-half+.012,y,top+.008),
          (half-.012,y,top+.008),(half+.012,y,top-.023),(xedge,y,1.447)]
    ribbon('Orange cargo tie-down',path,.077,orange)
    for side in (-1,1):
        tube('Webbing woven edge',[(x,yy+side*.036,z+.001) for x,yy,z in path],.0018,strap_edge)
        x=side*xedge
        tube('Rail-mounted tie eye',[(x,y-.053,1.412),(x+side*.024,y-.040,1.465),(x+side*.024,y+.04,1.465),(x,y+.053,1.412)],.012,zinc)
        tube('Strap end hook',[(x,y,1.49),(x+side*.018,y,1.445),(x+side*.034,y,1.437),(x+side*.036,y,1.476)],.010,brass)
    # The near-side ratchet follows the same slope as the webbing.
    low=Vector(path[-1]); high=Vector(path[-2]); axis=(high-low).normalized()
    a=low+axis*.16
    b=a+axis*.18
    for v in (-.050,.050):
        offset=Vector((.026,v,0))
        beam('Ratchet cheek',a+offset,b+offset,.017,.023,brass)
        beam('Folding ratchet arm',a+axis*.07+offset,b+Vector((.077,v,.052)),.019,.020,brass)
    tube('Ratchet spool',[a+Vector((.026,-.065,0)),a+Vector((.026,.065,0))],.032,dark)
    tube('Ratchet hand grip',[b+Vector((.077,-.06,.052)),b+Vector((.077,.06,.052))],.021,dark)

def wood(name,tone,grain_axis):
    mat=material(name,tone,.01,.76,.65)
    tree=mat.node_tree
    coord=next(n for n in tree.nodes if n.type=='TEX_COORD')
    noise=next(n for n in tree.nodes if n.type=='TEX_NOISE')
    scale=tree.nodes.new('ShaderNodeVectorMath')
    scale.operation='MULTIPLY'
    scale.inputs[1].default_value=tuple(.8 if a==grain_axis else 13 for a in range(3))
    tree.links.new(coord.outputs['Object'],scale.inputs[0])
    tree.links.new(scale.outputs['Vector'],noise.inputs['Vector'])
    bump=tree.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.22
    bump.inputs['Distance'].default_value=.002
    tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
    tree.links.new(bump.outputs['Normal'],tree.nodes.get('Principled BSDF').inputs['Normal'])
    return mat

deck=1.488
def pallet(y,w,l):
    for x in (-w*.405,0,w*.405):
        box('Pallet sole runner',(x,y,deck+.018),(.145,l,.036),woods[1][0])
        for dy in (-l*.415,0,l*.415):
            box('Pallet spacing block',(x,y+dy,deck+.075),(.145,.158,.080),woods[2][1])
    count=max(7,round(l/.25))
    for i in range(count):
        yy=y-l/2+.065+i*(l-.13)/(count-1)
        box('Pallet deck board',(0,yy,deck+.133),(w,.132,.036),woods[0][i%3])
    return deck+.151

def crate(y,l,h,lashing_offsets,symbol):
    w=2.10
    base_z=pallet(y,w+.08,l+.055)
    top=base_z+h
    for sign in (-1,1):
        for i in range(6):
            z=base_z+(i+.5)*h/6
            box('Sealed case | horizontal side plank',(sign*(w/2-.026),y,z),(.052,l,h/6-.002),woods[1][rng.randrange(3)])
        for i in range(11):
            x=-w/2+(i+.5)*w/11
            box('Sawn end plank',(x,y+sign*(l/2-.029),base_z+h/2),(w/11-.003,.052,h),woods[2][rng.randrange(3)])
        for z in (base_z+.057,top-.057):
            box('Side batten',(sign*(w/2+.022),y,z),(.046,l,.111),woods[1][0])
            box('End batten',(0,y+sign*(l/2+.021),z),(w,.046,.111),woods[0][1])
        for t in (-1,1):
            box('Side upright batten',(sign*(w/2+.023),y+t*(l/2-.056),base_z+h/2),(.048,.11,h-.19),woods[2][1])
            for z in (base_z+.095,top-.095):
                box('Case corner iron',(sign*(w/2+.052),y+t*(l/2-.040),z),(.012,.09,.158),zinc)
                for dz in (-.042,.042):
                    x=sign*(w/2+.06)
                    tube('Corner plate rivet',[(x,y+t*(l/2-.04),z+dz),(x+sign*.006,y+t*(l/2-.04),z+dz)],.012,dark)
        bays=max(1,round(l/1.35))
        for j in range(bays):
            y0=y-l/2+j*l/bays
            y1=y0+l/bays
            beam('Case side diagonal',(sign*(w/2+.024),y0+.07,base_z+.10),(sign*(w/2+.024),y1-.07,top-.10),.043,.102,woods[1][2])
            if j:
                box('Case intermediate upright',(sign*(w/2+.023),y0,base_z+h/2),(.048,.095,h),woods[2][1])
        beam('Case end diagonal',(-w/2+.07,y+sign*(l/2+.019),base_z+.11),(w/2-.07,y+sign*(l/2+.019),top-.11),.101,.041,woods[0][0])
    for i in range(11):
        x=(i-5)*w/11
        box('Crate lid board',(x,y,top+.018),(w/11-.004,l,.036),woods[1][rng.randrange(3)])
    for yy in (y-l*.40,y+l*.40):
        box('Lid batten',(0,yy,top+.053),(w+.05,.090,.035),woods[0][0])
    # A strip of protective timber directly under the strap at the lid.
    for dy in lashing_offsets:
        box('Top lashing batten',(0,y+dy,top+.053),(w+.09,.110,.035),woods[0][1])
        road_strap(y+dy,w/2+.045,top+.071)
    box_posters(symbol,y,l,w,h,base_z,top+.0362,w/2+.047)

def palletised_cartons(y,w,l,height,rows,columns):
    b=pallet(y,w+.12,l+.045)
    # The outer dimensions stay constant through alternate brick-bond courses.
    # All faces are closed and carry only neutral packing tape.
    for tier in range(rows):
        cuts=[-w/2]+[-w/2+(j+(.5 if tier%2 else 1))*w/columns for j in range(columns) if j+(.5 if tier%2 else 1)<columns]+[w/2]
        for xa,xb in zip(cuts,cuts[1:]):
            for lane in range(2):
                cy=y+(lane-.5)*l/2
                cx=(xa+xb)/2
                cz=b+(tier+.5)*height
                box('Closed shipping carton',(cx,cy,cz),(xb-xa-.005,l/2-.005,height-.003),rng.choice(kraft),.008)
                box('Carton top seam tape',(cx,cy,cz+height/2-.001),(.047,l/2-.016,.003),tape,.001)
                for side in (-1,1):
                    box('Packing tape return',(cx,cy+side*(l/4-.002),cz+height*.36),(.047,.002,height*.26),tape,.001)
    top=b+rows*height
    for sx in (-1,1):
        for sy in (-1,1):
            x=sx*(w/2-.029)
            yy=y+sy*(l/2-.001)
            box('Fibre corner protector',(x,yy,(b+top)/2),(.060,.008,top-b),edge,.002)
            box('Fibre corner protector return',(sx*(w/2+.001),yy-sy*.030,(b+top)/2),(.008,.066,top-b),edge,.002)
    # Thin shrink film winds up the sides in overlapping, irregular courses.
    vs=[]; fs=[]
    corners=[(-w/2-.011,-l/2+.008),(-w/2+.010,-l/2-.018),(w/2-.010,-l/2-.018),(w/2+.011,-l/2+.008),(w/2+.011,l/2-.008),(w/2-.010,l/2+.018),(-w/2+.010,l/2+.018),(-w/2-.011,l/2-.008)]
    for layer in range(9):
        start=len(vs)
        for k,(x,dy) in enumerate(corners):
            z=b+layer*(top-b)/9+.015*sin(1.6*k+layer)
            vs.extend([(x,y+dy,z),(x,y+dy,min(top+.003,z+(top-b)*.13))])
        for k in range(8):
            a=start+2*k;c=start+2*((k+1)%8)
            fs.append((a,c,c+1,a+1))
    for layer in range(8):
        for side in (-1,1):
            trail=[]
            for k in range(29):
                t=k/28
                dy=-l*.49+l*.98*t
                z=b+(top-b)*(.055+layer*.114)+.045*t+.026*sin(6*t+layer)+.012*sin(17*t+2*layer)
                trail.append((side*(w/2+.014),y+dy,z))
            tube('Stretched film lap | side',trail,.0033,fold)
            front_edge=[(w*(t/25-.5),y+side*(l/2+.019),b+(top-b)*(.051+layer*.115)+.045*sin(pi*t/25+layer*.55)+.007*sin(t)) for t in range(26)]
            tube('Fold in film at pallet ends',front_edge,.0032,fold)
    mesh('Clear stretch wrap | overlapping courses',vs,fs,film)
    box('Film over bundle crown',(0,y,top+.001),(w,l,.003),film,.001)
    for yy in (y-l*.35,y+l*.35):
        ribbon('Bottle-green packing band',[(-w/2-.018,yy,b),(-w/2-.018,yy,top-.002),(-w/2+.012,yy,top+.007),(w/2-.012,yy,top+.007),(w/2+.018,yy,top-.002),(w/2+.018,yy,b)],.031,green)
    # Spread the tie-down across the top course with a closed fibreboard cap.
    box('Fibreboard load cap',(0,y,top+.015),(w+.024,l+.030,.024),edge,.005)
    road_strap(y,w/2+.023,top+.028)
    # The cap extends slightly past the wrapped carton faces.
    box_posters('glass-bottles',y,l+.030,w+.024,top-b,b,top+.0272,w/2+.016)

if mode=='crates':
    woods=[[wood('Sawn timber %s %s'%(a,k),tuple(c*t for c in (.41,.251,.136)),a) for k,t in enumerate((.82,.99,1.17))] for a in range(3)]
    kraft=[material('Neutral kraft carton '+str(i),col,.015,.81,.12) for i,col in enumerate(((.47,.335,.213),(.55,.411,.282),(.50,.368,.245),(.52,.397,.274)))]
    tape=material('Gummed paper sealing tape',(.38,.261,.163),.02,.56)
    edge=material('Pressed fibreboard',(.34,.238,.157),.01,.80)
    film=material('Clear industrial stretch film',(.78,.81,.83),.07,.24)
    fold=material('Film lap highlights',(.69,.71,.72),.28,.32)
    fold.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.51
    nt=film.node_tree
    shader=nt.nodes.get('Principled BSDF')
    shader.inputs['Alpha'].default_value=.135
    shader.inputs['Coat Weight'].default_value=.37
    tex=nt.nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value=58
    bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.002
    nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],shader.inputs['Normal'])
    for station in (3.84,4.40):
        box('Forward deck joist',(0,station,1.333),(2.46,.079,.15),dark)
    crate(5.99,3.88,.83,(-1.26,1.26),'timber-planks')
    crate(8.89,1.37,1.02,(0,),'glass-bottles')
    palletised_cartons(12.27,2.06,1.88,.34,3,3)
    palletised_cartons(14.25,2.06,1.88,.275,4,2)
    for side in (-1,1):
        for y in (4.05,8.05,11.24,15.16):
            box('Removable steel stake',(side*1.23,y,deck+.37),(.054,.080,.79),zinc,.008)
            box('Stake pocket foot',(side*1.23,y,deck+.051),(.079,.109,.17),dark,.007)
            box('Stake cap',(side*1.23,y,deck+.765),(.060,.088,.025),bright)

def weathered_enamel(name,color):
    mat=material(name,color,.42,.48,.25)
    nt=mat.node_tree
    bs=nt.nodes.get('Principled BSDF')
    base_col=bs.inputs['Base Color'].links[0].from_socket
    mask=nt.nodes.new('ShaderNodeTexNoise')
    mask.inputs['Scale'].default_value=32
    mask.inputs['Detail'].default_value=4
    cutoff=nt.nodes.new('ShaderNodeValToRGB')
    cutoff.color_ramp.elements[0].position=.655
    cutoff.color_ramp.elements[1].position=.715
    nt.links.new(mask.outputs['Fac'],cutoff.inputs[0])
    mix=nt.nodes.new('ShaderNodeMixRGB')
    nt.links.new(cutoff.outputs[0],mix.inputs[0]);nt.links.new(base_col,mix.inputs[1])
    mix.inputs[2].default_value=(.272,.152,.090,1)
    nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
    return mat

def flutes(name,start,finish,count,section,mat):
    # A continuous folded sheet gives the corrugations a trapezoidal section.
    vs=[]
    pitch=(finish-start)/count
    for i in range(count):
        for f,d in ((0,0),(.22,0),(.36,.038),(.68,.038),(.82,0)):
            vs.extend(section(start+(i+f)*pitch,d))
    vs.extend(section(finish,0))
    fs=[(j,j+1,j+3,j+2) for j in range(0,len(vs)-2,2)]
    ob=mesh(name,vs,fs,mat)
    solid=ob.modifiers.new('Sheet thickness','SOLIDIFY');solid.thickness=.003

def lettering(text,size,loc,horizontal,normal,mat):
    data=bpy.data.curves.new('Freight stencil','FONT')
    data.body=text;data.size=size;data.align_x='CENTER';data.align_y='CENTER'
    ob=attach('Stencil | '+text,data,mat)
    u=Vector(horizontal);n=Vector(normal);up=n.cross(u)
    ob.location=loc
    ob.rotation_euler=Matrix((u,up,n)).transposed().to_euler()
    bpy.context.view_layer.update()
    data=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    out=bpy.data.objects.new(ob.name+' mesh',data)
    parts.objects.link(out);out.parent=parent;out.matrix_basis=ob.matrix_basis.copy()
    bpy.data.objects.remove(ob,do_unlink=True)

def dry_box(unit,paint,serial):
    global parent,basis
    extra=(12.192-6.058)/2
    for ob in list(unit.children):
        if ob.name.startswith(('Lift and lock corner casting','Load-bearing corner post','Container end sill','Continuous blue side rail')):
            if ob.data.users>1:ob.data=ob.data.copy()
            ob.data.materials[0]=paint
            if ob.name.startswith('Continuous blue side rail'):
                ob.name='Dry container side rail'
                for v in ob.data.vertices:v.co.y*=1+extra/2.940
            else:
                sign=1 if sum(v.co.y for v in ob.data.vertices)>0 else -1
                ob.location.y+=sign*extra
        elif ob.name.startswith('Dark interior of corner socket'):
            sign=1 if ob.data.vertices[0].co.y>0 else -1
            ob.location.y+=sign*extra
        else:
            bpy.data.objects.remove(ob,do_unlink=True)
    parent,basis=unit,Matrix.Identity(4)
    w,l,h=2.438,12.192,2.591
    for side in (-1,1):
        flutes('Corrugated sidewall',-2.895-extra,2.895+extra,47,lambda t,d:[(side*(1.205-d),t,.117),(side*(1.205-d),t,h-.117)],paint)
        # Two flat painted placards fixed to the corrugation crowns.
        for yy,zz,ww,hh,lines in [(side*(-3.6),1.87,1.79,.415,[('REBIRTH',.220,.063),('FREIGHT',.087,-.101)]),
                                  (side*5.38,2.035,.76,.27,[(serial,.077,.052),('42G1',.080,-.062)])]:
            box('Operator and ID plate',(side*1.209,yy,zz),(.009,ww,hh),paint,.007)
            for t,sz,dz in lines:
                lettering(t,sz,(side*1.215,yy,zz+dz),(0,side,0),(side,0,0),letter)
        for yy in (-5.53,5.63):
            box('Upper vent housing',(side*1.208,yy,2.28),(.014,.20,.094),paint,.004)
            for dz in (-.020,.002,.024):
                box('Vent slot',(side*1.217,yy,2.28+dz),(.004,.139,.006),dark,.001)
    flutes('Formed roof sheet',-2.902-extra,2.902+extra,51,lambda t,d:[(-1.132,t,2.515+d),(1.132,t,2.515+d)],paint)
    flutes('Corrugated fixed end',-1.13,1.13,10,lambda t,d:[(t,-2.967-extra+d,.12),(t,-2.967-extra+d,2.47)],paint)
    box('Dry freight floor',(0,0,.105),(2.29,5.81+2*extra,.065),dark)
    existing=set(unit.children)
    for s in (-1,1):
        x=s*.556
        box('Door rubber seal',(x,2.925,1.293),(1.111,.067,2.365),dark,.017)
        box('Door leaf',(x,2.960,1.293),(1.084,.032,2.327),paint,.009)
        for z in (.39,.70,1.02,1.34,1.65,1.96,2.22):
            box('Pressed door rib',(x,2.978,z),(.94,.038,.115),paint,.026)
        for z in (.36,1.24,2.22):
            box('Forged hinge strap',(s*1.057,2.992,z),(.208,.027,.057),zinc,.008)
            tube('Door hinge pin',[(s*1.122,3.003,z-.054),(s*1.122,3.003,z+.054)],.021,zinc)
        for xrod in (s*.20,s*.87):
            tube('Vertical cam locking rod',[(xrod,3.003,.149),(xrod,3.003,2.44)],.018,zinc)
            for z in (.153,.56,1.43,2.04,2.445):
                box('Rod guide or cam keeper',(xrod,3.009,z),(.076,.030,.050),zinc,.005)
            xx=xrod-s*.162
            tube('Door locking handle',[(xrod,3.006,.900),(xrod,3.028,.855),(xx,3.028,.829)],.013,zinc)
            box('Handle retainer',(xx,3.015,.829),(.053,.038,.045),dark,.004)
    box('Door number placard',(-.51,2.998,1.81),(.48,.014,.185),paint,.003)
    lettering(serial,.062,(-.51,3.007,1.81),(-1,0,0),(0,1,0),letter)

    # Shift the assembled doors together to retain their real hardware dimensions.
    for fitting in set(unit.children)-existing:fitting.location.y+=extra

if mode=='containers':
    letter=material('Warm white identification stencil',(.82,.82,.73),.05,.55)
    front=bpy.data.objects['Front ISO tank container']
    unit=bpy.data.objects['Rear ISO tank container']
    mid=(front.location.y+unit.location.y)/2
    for ob in list(front.children)+[front]:
        bpy.data.objects.remove(ob,do_unlink=True)
    # Only the outer mounting rows support this box. Clear the centre locks.
    bpy.context.view_layer.update()
    for ob in list(trailer.children):
        if ob.name.startswith(('Twistlock seat','Twistlock handle','Skeletal chassis bolster','Bolster road reflector')):
            pts=[tractor.matrix_world.inverted()@ob.matrix_world@Vector(v) for v in ob.bound_box]
            if abs(sum(v.y for v in pts)/8-mid)<.5:
                bpy.data.objects.remove(ob,do_unlink=True)
    unit.location.y=mid
    unit.name='40 ft dry freight container'
    unit['nominal_length_ft']=40
    dry_box(unit,weathered_enamel('Oxide red freight enamel',(.29,.079,.043)),'RBTU 063180')
    for side in (-1,1):
        freight_poster('circuit-board',(side*1.207,0,2.591/2),(0,side,0),(side,0,0),2.357,2.357)
    freight_poster('circuit-board',(0,0,2.554),(0,1,0),(0,0,1),3.10,2.264)
    assert len([ob for ob in parts.objects if ob.name.startswith('Lift and lock corner casting')])==8
    seats=[ob for ob in parts.objects if ob.name.startswith('Twistlock seat')]
    assert len(seats)==4
    bpy.context.view_layer.update()
    def centre_at(ob,upper):
        pts=[ob.matrix_world@Vector(p) for p in ob.bound_box]
        z=(max if upper else min)(v.z for v in pts)
        return sum((v for v in pts if abs(v.z-z)<.0001),Vector())/4
    for ob in unit.children:
        if ob.name.startswith('Lift and lock corner casting'):
            foot=centre_at(ob,False)
            if foot.z<1.51:
                seat=min(seats,key=lambda q:(centre_at(q,True)-foot).length)
                assert (centre_at(seat,True)-foot).length<.001
                seats.remove(seat)
    assert not seats

bpy.context.view_layer.update()
assert len([ob for ob in parts.objects if ob.type=='EMPTY' and ob.name.endswith(' wheel')])==12
if mode=='crates':
    assert len([ob for ob in parts.objects if ob.name.startswith('Orange cargo tie-down')])==5
    assert len([ob for ob in parts.objects if ob.name.startswith('Fibreboard load cap')])==2
def fit(target,offset,obs):
    cam=scene.camera
    cam.location=target+Vector(offset)
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'
    cam.data.shift_x=cam.data.shift_y=0
    bpy.context.view_layer.update()
    inv=cam.matrix_world.inverted()
    pts=[inv@ob.matrix_world@Vector(p) for ob in obs if ob.type in ('MESH','CURVE') for p in ob.bound_box]
    xmin,xmax=min(p.x for p in pts),max(p.x for p in pts)
    ymin,ymax=min(p.y for p in pts),max(p.y for p in pts)
    aspect=scene.render.resolution_x/scene.render.resolution_y
    cam.data.ortho_scale=max((xmax-xmin)/.94,(ymax-ymin)*aspect/.90)
    cam.location+=cam.rotation_euler.to_matrix()@Vector(((xmin+xmax)/2,(ymin+ymax)/2,0))
scene.render.resolution_x=2172
scene.render.resolution_y=790
fit(tractor.matrix_world@Vector((0,8.1,1.8)),(38,-22,5.6),parts.objects)
if mode=='crates':
    from forward_deck import follow_service_sockets
    follow_service_sockets(tractor,trailer)
bpy.context.preferences.filepaths.save_version=0
name='packaged-solids-'+('containers-v5' if mode=='containers' else 'crates-v5')
scene.render.filepath='//../renders/'+name+'.png'
bpy.ops.wm.save_as_mainfile(filepath=str(base/'builds'/(name+'.blend')),compress=True)
bpy.ops.render.render(write_still=True)

if mode=='crates':
    scene.render.resolution_x=1900
    scene.render.resolution_y=850
    loads=[ob for ob in parts.objects if ob.get('cargo_pictogram')]
    fit(tractor.matrix_world@Vector((0,10.4,2.1)),(21,-6,18),loads)
    scene.camera.data.ortho_scale*=1.20
    scene.render.filepath=str(base/'renders'/(name+'-labels.png'))
    bpy.ops.render.render(write_still=True)
