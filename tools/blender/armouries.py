"""Build all four armouries via ./tools/asset-build armouries. Metres, front -Y."""
import math
from pathlib import Path
import random
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from armoury_g3 import modern_depot
from armoury_g4 import flight_depot
from fortification_builder import FortificationMesh, linear
from dedupe_textures import externalise, read_glb, write_glb

STEEL, DARK, ZINC = "535751", "303A39", "A49F90"
TEAL, GREEN, MID = "47767A", "485852", "768285"
RUST, RED, YELLOW = "A3583B", "944E39", "E6A637"
STONE, BASE = "B8AE9C", "868679"
WOOD, IRON, CREAM = "836344", "675647", "F0DFB6"
GLASS, LAMP = "glass", "lamp"
DIMS = {1: (3, 2, 3.4), 2: (6, 4, 5.6), 3: (6, 4, 8.0), 4: (8, 5, 10.6)}


class Shell(FortificationMesh):
    def __init__(self, level):
        super().__init__()
        self.near = level == "near"
        self.far = level == "far"
        self.rng = random.Random(83)

    def box(self, x, y, z, w, d, h, color, cut=0):
        self.block(x, y, z, w, d, h, color, cut if self.near else 0)

    def poly(self, points, color):
        start = len(self.vertices)
        self.vertices.extend(points)
        self.face(tuple(range(start, start + len(points))), color)

    def rod(self, a, b, radius, color):
        self.post(a, b, radius, color, sides=8 if self.near else 5)

    def slab(self, x0, x1, y0, y1, height, depth, color):
        plan = [(x0,y0), (x1,y0), (x1,y1), (x0,y1)]
        self.solid([[(x, y, height(x,y) + shift) for x,y in plan]
                    for shift in (-depth, 0)], color)

    def sign(self, x, y, z, w):
        self.box(x, y, z, w, .066, w * .9, TEAL, .018)
        outline = [(0,.80),(-.18,.71),(-.31,.70),(-.27,.34),(-.17,.22),
                   (0,.09),(.17,.22),(.27,.34),(.31,.70),(.18,.71)]
        self.poly([(x+a*w,y-.036,z+b*w) for a,b in outline], CREAM)
        if self.near:
            for dx in (-.44,.44):
                for dz in (.06,.84):
                    self.box(x+dx*w, y-.042, z+dz*w, .04,.025,.04,IRON)

    def cases(self, x, y, z, width, count):
        for i in range(count):
            w = width - i*.065
            h = w*.44
            self.box(x,y,z,w,w*.61,h,GREEN,.034)
            if self.near:
                self.box(x,y,z+h-.075,w+.018,w*.63,.075,MID,.018)
                for side in (-1,1):
                    self.box(x+side*w*.34,y-w*.322,z+h-.115,.06,.034,.10,ZINC)
            z += h
            x += .03

    def supplies(self, x, y, z):
        self.box(x,y,z+.38,1.48,.42,.06,IRON)
        for support in (-.68,.68):
            self.box(x+support,y+.12,z,.067,.09,.39,WOOD)
        if self.far:
            return
        for i in range(2):
            self.box(x-.1+i*.04,y,z+i*.16,1.04,.37,.15,"8B805B",.06)
            cx = x-.33+i*.65
            self.rod((cx,y,z+.44),(cx,y,z+.47),.225,"82734C")
            rings = [[(cx+r*math.cos(k*math.tau/10), y+r*math.sin(k*math.tau/10), z+h)
                      for k in range(10)] for r,h in ((.186,.47),(.164,.60),(.095,.66),(.047,.67))]
            self.solid(rings,"9A895F")

    def sheet_roof(self, x0, x1, y0, y1, height, palette, across=False, worn=False):
        # Parallel folds run downhill. G1 sheets have irregular ends and more rust.
        start, end = (y0,y1) if across else (x0,x1)
        panels = 1 if self.far else round((end-start)/.84)
        for i in range(panels):
            a = start+(end-start)*i/panels
            b = start+(end-start)*(i+1)/panels
            lip = (-.08,.11,-.03,.07,-.04,.13,-.08)[i] if worn and not self.far else 0
            xa,xb,ya,yb = (x0,x1,a,b) if across else (a,b,y0+lip,y1)
            color = palette[i % len(palette)]
            self.slab(xa,xb,ya,yb,height,.09,color)
            if self.far:
                continue
            divisions = 6 if self.near else 1
            for j in range(divisions):
                q = a+(b-a)*(j+.5)/divisions
                def pt(u, v, up):
                    x,y = (v,u) if across else (u,v)
                    return x,y,height(x,y)+up
                l,r = (xa,xb) if across else (ya,yb)
                for m,n,h1,h2 in [(-.036,-.012,0,.035),(-.012,.012,.035,.035),(.012,.036,.035,0)]:
                    pts = [pt(q+m,l,h1),pt(q+n,l,h2),pt(q+n,r,h2),pt(q+m,r,h1)]
                    self.poly(pts[::-1] if across else pts, color)
            if self.near:
                if worn:
                    # Rust bleeds away from exposed cut edges on the salvage sheets.
                    for j in range(17):
                        x = a+(j+.5)*(b-a)/17
                        y = ya+self.rng.uniform(.001,.013)
                        stain = self.rng.uniform(.04,.34)
                        self.poly([(u,v,height(u,v)+.005) for u,v in
                                   [(x-.023,y),(x+.023,y),(x+.006,y+stain)]],self.rng.choice([IRON,RED,RUST]))
                for _ in range(20 if worn else 5):
                    x = self.rng.uniform(xa+.07,xb-.07)
                    y = self.rng.uniform(ya+.14,yb-.14)
                    s = self.rng.uniform(.012,.053)
                    self.poly([(x+dx*s,y+dy*s,height(x+dx*s,y+dy*s)+.003)
                               for dx,dy in [(-1,0),(.1,-2),(1,.2),(.1,2)]], self.rng.choice([IRON,RUST,RED]))


def open_shed(m):
    """Both ends and front open. Only the rear carries a patched windbreak."""
    roof = lambda x,y: 2.88-y*.205
    m.box(0,0,0,5.87,3.77,.10,BASE)
    for x in (-2.70,2.70):
        for y in (-1.55,1.55):
            m.box(x,y,.09,.39,.4,.34,"9C8068")
            m.box(x,y,.42,.18,.18,roof(x,y)-.66,WOOD,.018)
            if not m.far:
                m.box(x,y,.41,.21,.21,.14,IRON)
                m.rod((x,y,roof(x,y)-.93),(x-math.copysign(.68,x),y,roof(x,y)-.31),.081,WOOD)
                end = y-math.copysign(.64,y)
                m.rod((x,y,roof(x,y)-.87),(x,end,roof(x,end)-.25),.069,WOOD)
        m.slab(x-.095,x+.095,-1.79,1.78,lambda x,y: roof(x,y)-.09,.17,WOOD)
    for y in (-1.55,1.55):
        m.box(0,y,roof(0,y)-.30,5.73,.18,.205,WOOD)
    if not m.far:
        for x in (-1.35,0,1.35):
            m.slab(x-.06,x+.06,-1.56,1.56,lambda a,b: roof(a,b)-.09,.13,WOOD)
    for i,color in enumerate((RED,"6E766B",IRON,"7C827C","754934",GREEN)):
        h = (1.78,2.03,1.95,2.08,1.85,1.67)[i]
        x = -2.12+i*.848
        m.box(x,1.60,.10,.84,.068,h,color)
        if m.near:
            for j in range(6):
                m.box(x-.35+j*.14,1.60,.11,.042,.117,h-.02,color)
    for h in (.42,1.51):
        m.box(0,1.52,h,5.32,.11,.12,WOOD)
    m.sheet_roof(-2.95,2.95,-1.88,1.88,roof,
                 ("8F7055","737775",RED,"868983","4E6866","858881","925537"),worn=True)
    if not m.far:
        for x,y,w,d,c in [(-1.54,-.96,1.04,.91,IRON),(.96,.51,.81,1.62,"986247"),(-.45,1.15,.83,1.26,MID)]:
            m.slab(x-w/2,x+w/2,y-d/2,y+d/2,lambda a,b: roof(a,b)+.058,.035,c)
        for y in (-1.47,.45):
            m.slab(-2.96,2.96,y-.047,y+.047,lambda a,b: roof(a,b)+.072,.036,IRON)
    m.box(-1.33,-1.65,2.48,1.02,.09,.57,IRON)
    m.sign(-1.33,-1.71,2.36,.87)
    for x in (-2.19,-.41):
        for y in (-1.35,-.78):
            m.box(x,y,.1,.1,.1,.87,WOOD)
    m.box(-1.3,-1.07,.94,2.19,.90,.10,"A98359")
    m.box(-1.3,-1.38,.32,1.89,.065,.46,WOOD)
    m.supplies(-1.30,-.96,1.04)
    m.cases(1.97,.28,.10,.91,2)
    m.cases(-1.81,.85,.10,1.02,1)
    m.box(.5,-1.55,2.68,.52,.15,.24,IRON)
    m.box(.5,-1.55,2.61,.45,.12,.075,LAMP)


def depot(m):
    # An office wing and a taller shed with a raised strip of factory glazing.
    roof = lambda x,y: 4.67-(x+1.90)*.120
    m.box(0,.04,0,11.80,7.70,.075,BASE)
    m.box(-3.88,.14,.075,3.87,6.92,3.10,STONE)
    m.box(-3.88,.14,2.03,3.91,6.96,1.20,TEAL)
    m.box(1.85,.2,.075,7.59,6.80,3.49,STONE)
    def wall(z):
        return [(x,y,z(x,y)) for x,y in [(-1.95,-3.23),(5.66,-3.23),(5.66,3.62),(-1.95,3.62)]]
    m.solid([wall(lambda x,y: 2.51),wall(lambda x,y: roof(x,y)-.07)],TEAL)
    m.box(-1.96,.19,3.19,.13,6.84,2.26,TEAL)
    # Panel replacements on the long elevations, above the precast panels.
    for y,side in [(-3.235,-1),(3.625,1)]:
        if not m.far:
            for j,c in enumerate([MID,RED,TEAL,TEAL,"416467",TEAL,MID,TEAL,RED,TEAL]):
                if c == TEAL:
                    continue
                x = -1.96+j*.76
                low = 3.63 if j<2 else 2.54
                m.solid([[(a,b,low if k==0 else roof(a,b)-.09) for a,b in
                          [(x,y-.014),(x+.756,y-.014),(x+.756,y+.014),(x,y+.014)]]
                         for k in range(2)],c)
        if m.near:
            for j in range(53):
                x = -1.89+j*.143
                c = "426367"
                if 6 <= j < 10 or 42 <= j < 48:
                    c = "7D4535"
                m.box(x,y+side*.025,2.52,.041,.048,roof(x,y)-2.60,c)
            for j in range(26):
                m.box(-5.72+j*.144,-3.36 if side<0 else 3.63,2.04,.04,.054,1.20,"446A6B")
    for x in (-5.72,-1.96,.15,5.56):
        for y in (-3.32 if x<0 else -3.21,3.57):
            h = 3.22 if x<0 else 3.58
            m.box(x,y,0,.30,.32,h,STONE,.025)
            if m.near:
                m.box(x,y,0,.34,.36,.25,BASE,.02)
            if m.near and y < 0:
                for z in (.62,1.77,2.96):
                    m.box(x,y-.161,z,.31,.012,.018,BASE)
                    for dx in (-.077,.077):
                        m.rod((x+dx,y-.17,z-.09),(x+dx,y-.15,z-.09),.018,IRON)
    for x,side in ((5.66,1),(-5.83,-1)):
        for i in range(3):
            y = -2.05+2.245*i
            if m.near:
                for z in (.22,.8,1.37):
                    m.box(x,y,z,.035,2.25,.018,BASE)
            m.box(x,y,1.42,.09,2.12,1.10,DARK)
            m.box(x+side*.05,y,1.49,.024,1.98,.96,GLASS)
            if not m.far:
                for offset in ((-.74,-.50,-.25,0,.25,.50,.74) if m.near else (0,)):
                    m.box(x+side*.074,y+offset,1.47,.055,.041,1,STEEL)
                for z in (1.42,2.07):
                    m.box(x+side*.076,y,z,.085,2.11,.052,STEEL)
            if not m.far:
                m.box(x,y+1.12,.075,.22,.18,3.53 if side>0 else 3.12,STONE)
        if m.near:
            for j in range(46):
                m.box(x,-3.12+j*.147,2.54,.105,.041,1.04 if side>0 else .68,TEAL)
    if not m.far:
        for z in (.23,.84,1.4):
            m.box(0,3.624,z,11.45,.03,.022,BASE)
        for x in (-1.86,5.53):
            m.box(x,3.68,.13,.12,.14,3.26,MID)
    # Corrugated roof with a taller glazed edge and two louvred vents.
    m.sheet_roof(-2.04,5.87,-3.55,3.85,roof,("978E80","ABA99F",ZINC,MID,"A79F91"),across=True)
    m.sheet_roof(-5.96,-1.95,-3.59,3.83,lambda x,y: 3.30-y*.01,(MID,ZINC,"777C78","8F928D"))
    for y in (-3.53,3.84):
        m.slab(-2.04,5.87,y-.035,y+.035,lambda x,y: roof(x,y)+.039,.16,IRON)
        m.box(-3.96,y,3.15-y*.01,4.00,.08,.18,IRON)
    # Sloped panes run the full depth of the raised roof.
    def light_edge(y):
        return [(-2.03,y,4.56),(-1.21,y,4.56),(-1.8,y,5.48),(-2.03,y,5.48)]
    m.solid([light_edge(3.68),light_edge(-3.38)],TEAL)
    m.poly([(-1.205,-3.33,4.58),(-1.205,3.62,4.58),(-1.79,3.62,5.48),(-1.79,-3.33,5.48)],GLASS)
    m.box(-1.9,.15,5.47,.39,7.22,.10,IRON)
    if m.near:
        # Narrow metal edges keep the glazed strip legible against the roof.
        for i in range(1,19,2):
            y = -3.345+i*.389
            m.rod((-1.19,y,4.58),(-1.78,y,5.49),.014,IRON)
    if not m.far:
        for i in range(10):
            y = -3.345+i*.778
            m.rod((-1.18,y,4.58),(-1.775,y,5.49),.045,STEEL)
        m.box(-1.185,.15,4.57,.105,7.05,.08,STEEL)
    for y in (-1.76,1.86):
        m.box(3.08,y,3.92,1.04,1.04,.50,MID)
        m.box(3.08,y,4.41,1.18,1.19,.09,STEEL)
        m.box(3.61,y,4.09,.04,.87,.26,DARK)
        if m.near:
            for j in range(3):
                m.box(3.64,y,4.11+j*.09,.092,.87,.029,STEEL)
    m.box(5.88,.15,3.59,.17,7.43,.20,STEEL)
    if not m.far:
        m.rod((5.82,-3.15,.12),(5.82,-3.15,3.68),.087,MID)
        m.rod((5.82,-3.15,.18),(5.82,-3.52,.14),.087,MID)
    front(m)


def front(m):
    # Shutter with horizontal slats, painted lintel and protective bollards.
    m.box(2.86,-3.28,.065,5.18,.16,3.18,DARK)
    m.box(2.86,-3.37,.08,4.93,.07,2.96,"77736C")
    m.box(2.86,-3.42,3.02,5.26,.29,.29,YELLOW,.027)
    if not m.far:
        for j in range(24 if m.near else 12):
            m.box(2.86,-3.41,.115+j*(.121 if m.near else .242),4.91,.055,.037,STEEL)
        for x in (.32,5.40):
            m.box(x,-3.44,.06,.12,.16,2.97,STEEL)
    for x in (.46,5.31):
        m.rod((x,-3.73,.075),(x,-3.73,.94),.099,YELLOW)
        if not m.far:
            m.box(x,-3.73,.073,.29,.28,.05,IRON)
            m.rod((x,-3.73,.77),(x,-3.73,.84),.102,IRON)
    # The walk-in door is centred on the visit tile, one metre left of centre.
    m.box(-1,-3.255,.06,1.31,.18,2.23,DARK)
    m.box(-1,-3.365,.09,1.17,.068,2.12,GREEN)
    m.box(-1,-3.31,2.43,1.43,.22,.18,STEEL)
    m.box(-1,-3.43,2.46,1.23,.076,.105,LAMP)
    if not m.far:
        m.box(-.58,-3.43,.99,.21,.08,.046,ZINC)
        m.box(-.21,-3.33,1.76,.19,.16,.30,MID)
        m.rod((-.21,-3.32,1.93),(-.21,-3.32,3.42),.031,IRON)
        m.rod((-1.94,-3.34,3.4),(5.48,-3.34,3.4),.037,IRON)
        for x in (-1.68,-.28,.78,2.7,4.6,5.38):
            m.box(x,-3.292,3.40,.06,.21,.13,STEEL)
    # Issue hatch with a recessed-looking display and a short supported awning.
    m.box(-3.68,-3.37,.96,2.52,.12,1.13,DARK)
    for x in (-4.95,-2.41):
        m.box(x,-3.55,.91,.099,.48,1.21,IRON)
    m.box(-3.68,-3.61,.89,2.75,.66,.11,ZINC)
    m.slab(-5.16,-2.20,-3.97,-3.32,lambda x,y: 2.25+.19*(y+3.32),.075,MID)
    m.sign(-3.68,-3.39,2.28,1.01)
    m.cases(-5.40,-3.65,.075,.83,2)
    if not m.far:
        m.box(-3.62,-3.57,2.03,1.94,.12,.12,LAMP)
        m.supplies(-3.99,-3.65,1.0)
        m.cases(-2.83,-3.63,1.0,.64,2)
        for x in (-4.85,-2.51):
            m.rod((x,-3.38,.50),(x,-3.84,.91),.045,STEEL)
            m.rod((x,-3.51,1.80),(x,-3.89,2.08),.036,STEEL)
    if m.near:
        for j in range(21):
            m.rod((-5.09+j*.14,-3.96,2.13),(-5.09+j*.14,-3.32,2.25),.022,ZINC)
        for _ in range(54):
            x = m.rng.uniform(.31,5.37)
            z = m.rng.choice([3.021,3.305])
            s = m.rng.uniform(.012,.05)
            m.poly([(x-s,-3.568,z),(x+s,-3.568,z),(x,-3.568,z+s*(1 if z<3.2 else -1))],RUST)

def materials(project, grade):
    # Share the neutral, tileable weathering already shipped with the wall set.
    tile = bpy.data.images.load(str(project / "assets/buildings/fortification/fortification_g3_weathering.png"))
    tile.pack()
    result = {}
    for key in ("finish", GLASS, LAMP):
        mat = bpy.data.materials.new("Armoury_" + key)
        mat.use_nodes = True
        tree = mat.node_tree
        inputs = tree.nodes.get("Principled BSDF").inputs
        inputs["Roughness"].default_value = .83
        if key == "finish":
            texture = tree.nodes.new("ShaderNodeTexImage")
            texture.image = tile
            texture.location = (-780, 280)
            tree.links.new(texture.outputs["Color"],inputs["Base Color"])
        else:
            lamp = key == LAMP
            inputs["Base Color"].default_value = (1,.81,.44,1) if lamp else (.23,.21,.15,1)
            inputs["Emission Color"].default_value = (1,.66,.29,1)
            inputs["Emission Strength"].default_value = 2.5 if lamp else .16
            inputs["Roughness"].default_value = .31
            if grade == 3 and not lamp:
                inputs["Base Color"].default_value = (.051,.106,.152,1)
                inputs["Emission Color"].default_value = (.45,.69,.82,1)
                inputs["Emission Strength"].default_value = .055
            if grade == 4:
                if lamp:
                    inputs["Base Color"].default_value = (.48,.91,.89,1)
                    inputs["Emission Color"].default_value = (.21,.93,.88,1)
                    inputs["Emission Strength"].default_value = 1.55
                else:
                    mat.surface_render_method = "BLENDED"
                    inputs["Base Color"].default_value = (.045,.121,.16,1)
                    inputs["Alpha"].default_value = .41
                    inputs["Roughness"].default_value = .21
                    inputs["Emission Color"].default_value = (.04,.13,.16,1)
                    inputs["Emission Strength"].default_value = .22
        result[key] = mat
    return result


def detail(grade, level, mats):
    m = Shell(level)
    {1: open_shed, 2: depot, 3: modern_depot, 4: flight_depot}[grade](m)
    w,d,h = DIMS[grade]
    for x,y,z in m.vertices:
        assert abs(x) <= w and abs(y) <= d and 0 <= z <= h, (x,y,z)
    mesh = bpy.data.meshes.new(f"ArmouryG{grade}_{level}")
    mesh.from_pydata(m.vertices, [], m.faces)
    mesh.update()
    assert not mesh.validate(), mesh.name
    mesh.materials.append(mats["finish"])
    indices = {}
    for key in (GLASS,LAMP):
        if key in m.finishes:
            indices[key] = len(mesh.materials)
            mesh.materials.append(mats[key])
    uv = mesh.uv_layers.new()
    tint = mesh.color_attributes.new(name="Tint",type='FLOAT_COLOR',domain='CORNER')
    mesh.color_attributes.active_color = tint
    for poly, finish in zip(mesh.polygons,m.finishes):
        poly.material_index = indices.get(finish,0)
        axis = max(range(3),key=lambda a: abs(poly.normal[a]))
        if not poly.material_index:
            rgb = [linear(finish[i:i+2]) for i in (0,2,4)]
        for loop in poly.loop_indices:
            x,y,z = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv = ((y if axis == 0 else x)/2.2,(y if axis == 2 else z)/3.1)
            shade = .64 + .36*min(1,z/.56)
            tint.data[loop].color = (1,1,1,1) if poly.material_index else (
                rgb[0]*shade,rgb[1]*shade,rgb[2]*shade,1)
    obj = bpy.data.objects.new(mesh.name,mesh)
    bpy.context.collection.objects.link(obj)
    for name, vertices in getattr(m, "sections", {}).items():
        obj.vertex_groups.new(name=name).add(vertices, 1, "REPLACE")
    obj.select_set(True)
    return obj


def export(project, output, grade):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    name = f"armoury_g{grade}"
    mats = materials(project, grade)
    models = [detail(grade,level,mats) for level in ("near","medium","far")]
    bpy.context.view_layer.objects.active = models[0]
    glb = output / (name+".glb")
    bpy.ops.export_scene.gltf(filepath=str(glb),use_selection=True,export_vertex_color='ACTIVE',
                              export_animations=False)
    doc, binary = read_glb(glb)
    assert len(doc["images"]) == 1
    write_glb(glb,*externalise(doc,binary,{0:"../fortification/fortification_g3_weathering.png"}))
    for mesh in doc["meshes"]:
        tris = sum(doc["accessors"][p["indices"]]["count"]//3 for p in mesh["primitives"])
        print(mesh["name"],tris,"triangles,",len(mesh["primitives"]),"surfaces")
        assert tris <= {"near":10000, "medium":2500, "far":750}[mesh["name"].split("_")[-1]]
        assert "COLOR_0" in mesh["primitives"][0]["attributes"]
    # Reproduce glTF vertex tint in the editable source, with only the close mesh visible.
    tree = mats["finish"].node_tree
    base = tree.nodes.get("Principled BSDF").inputs["Base Color"]
    image = base.links[0].from_socket
    color = tree.nodes.new("ShaderNodeVertexColor")
    color.layer_name = "Tint"
    color.location = (-780,-80)
    mix = tree.nodes.new("ShaderNodeMixRGB")
    mix.location = (-460,240)
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 1
    tree.links.new(image,mix.inputs[1])
    tree.links.new(color.outputs["Color"],mix.inputs[2])
    tree.links.new(mix.outputs[0],base)
    for obj in models[1:]:
        obj.hide_set(True)
        obj.hide_render = True
    bpy.ops.wm.save_as_mainfile(filepath=str(output / (name+".blend")),compress=True)


if __name__ == "__main__":
    for grade in (1,2,3,4):
        export(Path(sys.argv[sys.argv.index("--project")+1]),Path(sys.argv[sys.argv.index("--output")+1]),grade)
