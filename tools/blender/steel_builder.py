"""Editable steelworks, authored in metres in Godot coordinates (Y up).
Run one module at a time; LODs and connector anchors export with each GLB.
"""
import argparse, json, math, os, random, sys
import bpy, bmesh
from mathutils import Vector
p=argparse.ArgumentParser(); p.add_argument('--kind',required=True); p.add_argument('--output',required=True)
p.add_argument('--project',required=True); p.add_argument('--kit',default='/Users/crisu/Price of Everything/blender-assets/sprite_kit.py')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]); os.makedirs(a.output,exist_ok=True)
sys.path.insert(0,os.path.join(a.project,'tools/blender'))
scope={}
with open(a.kit) as f: exec(compile(f.read(),a.kit,'exec'),scope)
Kit=scope['Kit']; bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
def mat(name,c,rough=.9,metal=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*c,1); bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metal
    return m
brick=mat('Kiln_Brick',(.23,.115,.065)); iron=mat('Steelworks_Iron',(.115,.14,.145),.78,.55)
concrete=mat('Steelworks_Concrete',(.19,.185,.165)); dark=mat('Steelworks_Soot',(.028,.023,.018),1)
accent=mat('Steelworks_Oxide',(.29,.125,.047),.85,.2)
ember=mat('Steelworks_Ember',(.36,.058,.009),1)
ember.node_tree.nodes.get('Principled BSDF').inputs['Emission Color'].default_value=(.65,.065,.004,1)
ember.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.65
def xyz(p): return (p[0],-p[2],p[1])
def decorate(ob,lod,tint=None,bevel=0):
    mesh=ob.data; uv=mesh.uv_layers.new(name='Surface'); attr=mesh.color_attributes.new(name='Weathering',type='FLOAT_COLOR',domain='CORNER')
    tint=random.uniform(.78,1.13) if tint is None else tint; offset=(random.random(),random.random())
    for f in mesh.polygons:
        axis=max(range(3),key=lambda i:abs(f.normal[i])); axes=[i for i in range(3) if i!=axis]
        for li in f.loop_indices:
            co=mesh.vertices[mesh.loops[li].vertex_index].co
            uv.data[li].uv=(co[axes[0]]*.24+offset[0],co[axes[1]]*.24+offset[1]); attr.data[li].color=(tint,tint,tint,1)
    if bevel and lod=='near':
        mod=ob.modifiers.new('Worn_edges','BEVEL'); mod.width=bevel; mod.segments=1
        bpy.context.view_layer.objects.active=ob; bpy.ops.object.modifier_apply(modifier=mod.name)
    return ob
class Build:
    def __init__(self,lod):
        self.lod=lod; self.col=bpy.data.collections.new(a.kind+'_'+lod+'_editable'); scene.collection.children.link(self.col); self.k=Kit(self.col)
        self.n={'near':20,'medium':12,'far':8}[lod]
    def box(self,name,p,s,m=iron,tint=None,bevel=.01):
        return decorate(self.k.box(name,*xyz(p),s[0],s[2],s[1],m),self.lod,tint,bevel)
    def cyl(self,name,p,r,h,m=iron,axis='y',n=None):
        from curved_shapes import segments,smooth
        faceted=any(word in name.lower() for word in ('bolt','nut','hex','gear_tooth'))
        count=(n or self.n) if faceted else segments(r,self.lod,n or self.n)
        ob=decorate(self.k.cyl(name,*xyz(p),r,h,m,axis={'x':'X','y':'Z','z':'Y'}[axis],segments=count,smooth=False),self.lod)
        return ob if faceted else smooth(ob)
    def beam(self,name,p,q,w=.07,m=iron):
        p=Vector(xyz(p)); q=Vector(xyz(q)); mid=(p+q)/2
        ob=self.k.box(name,0,0,0,w,w,(q-p).length,m); ob.location=mid; ob.rotation_euler=(q-p).to_track_quat('Z','Y').to_euler()
        return decorate(ob,self.lod,bevel=.003)
    def volume(self,name,points,faces,m=iron):
        mesh=bpy.data.meshes.new(name); mesh.from_pydata([xyz(p) for p in points],[],faces); mesh.update()
        bm=bmesh.new(); bm.from_mesh(mesh); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(mesh); bm.free()
        return decorate(self.k.obj(name,mesh,m),self.lod,bevel=.004)
    def hopper(self,name,y0,y1,bottom,top):
        rings=[]
        for y,r in [(y0,bottom),(y1,top),(y0,bottom-.07),(y1,top-.07)]: rings.append([(-r,y,-r),(r,y,-r),(r,y,r),(-r,y,r)])
        for i in range(4):
            j=(i+1)%4; points=[rings[k][v] for k in range(4) for v in [i,j]]
            self.volume(name,points,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    def lump(self,name,p,size,m=dark):
        mesh=bpy.data.meshes.new(name); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1)
        scale=xyz((size[0],size[1],-size[2])); center=Vector(xyz(p))
        for v in bm.verts:
            for i in range(3): v.co[i]*=scale[i]*random.uniform(.65,1.1)
            v.co+=center
        bm.to_mesh(mesh); bm.free(); return decorate(self.k.obj(name,mesh,m),self.lod,random.uniform(.6,1.8))
    def duct(self,name,edge,direction,inner,height=1.05,width=.9,depth=.7,m=iron):
        # Hollow rectangular duct; open external connector face at exact tile boundary.
        ex,ez=edge; dx,dz=direction; length=inner; cx=ex-dx*length/2; cz=ez-dz*length/2
        alongx=abs(dx)>0; size=(length,.065,width) if alongx else (width,.065,length)
        for y in [height-depth/2,height+depth/2]: self.box(name+'_skin',(cx,y,cz),size,m)
        for sign in [-1,1]:
            self.box(name+'_wall',(cx+(0 if alongx else sign*width/2),height,cz+(sign*width/2 if alongx else 0)),(length,depth,.065) if alongx else (.065,depth,length),m)
        # Collar stays INSIDE its footprint, so paired collars meet without overlap.
        for side in [-1,1]:
            self.box(name+'_flange_side',(ex-dx*.055+(0 if alongx else side*(width/2+.05)),height,ez-dz*.055+(side*(width/2+.05) if alongx else 0)),(.11,depth+.22,.10) if alongx else (.10,depth+.22,.11),accent,tint=.8)
        for sign in [-1,1]:
            self.box(name+'_flange_lip',(ex-dx*.055,height+sign*(depth/2+.06),ez-dz*.055),(.11,.10,width+.2) if alongx else (width+.2,.10,.11),accent,tint=.8)
        if self.lod=='near':
            for side in [-1,1]:
                for up in [-1,1]:
                    self.cyl(name+'_bolt',(ex-dx*.015+(0 if alongx else side*(width/2+.05)),height+up*depth*.32,ez-dz*.015+(side*(width/2+.05) if alongx else 0)),.035,.03,iron,axis='x' if alongx else 'z',n=6)
    def wheel(self,name,p,r=.25,axis='z'):
        # Segmented ring rather than a filled disc; grip and spokes remain hand scale.
        x,y,z=p; n=16 if self.lod=='near' else 8
        def pt(t): return (x,y+math.sin(t)*r,z+math.cos(t)*r) if axis=='x' else (x+math.cos(t)*r,y+math.sin(t)*r,z)
        for i in range(n): self.beam(name+'_rim',pt(i*math.tau/n),pt((i+1)*math.tau/n),.04)
        for i in range(3): self.beam(name+'_spoke',p,pt(i*math.tau/3),.035)
        self.cyl(name+'_hub',p,.07,.10,axis=axis)
    def trough(self,name,edge,direction,length,height=.8,width=.9,hot=False):
        x,z=edge; dx,dz=direction; cx=x-dx*length/2; cz=z-dz*length/2; alongx=abs(dx)>0
        self.box(name+'_bed',(cx,height-.21,cz),(length,.14,width) if alongx else (width,.14,length),brick,tint=.59)
        for side in [-1,1]:
            self.box(name+'_cheek',(cx+(0 if alongx else side*width/2),height,cz+(side*width/2 if alongx else 0)),(length,.43,.12) if alongx else (.12,.43,length))
        if hot: self.box(name+'_hot_surface',(cx,height-.10,cz),(length,.025,width-.2) if alongx else (width-.2,.025,length),ember,tint=.5,bevel=0)
    def ring(self,name,y0,y1,inner,outer,m=brick,count=None):
        n=count or self.n
        for i in range(n):
            t0=i*math.tau/n+.002; t1=(i+1)*math.tau/n-.002
            points=[(r*math.cos(t),y,r*math.sin(t)) for y in [y0,y1] for r in [inner,outer] for t in [t0,t1]]
            self.volume(name,points,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)
    def pad(self,size=6):
        self.box('Footing',(0,.12,0),(size-.12,.24,size-.12),concrete,tint=.8)
        if self.lod=='near':
            for x in [-size/4,size/4]: self.box('Expansion_joint',(x,.242,0),(.012,.004,size-.18),dark,tint=.8,bevel=0)

def heat_source(b):
    b.pad(); b.box('Refractory_core',(0,1.35,0),(3.65,2.22,3.4),brick,tint=.72)
    # Northern firing aperture is recessed into an independently modelled facade.
    for x in [-1.30,1.30]: b.box('Firebox_jamb',(x,1.27,-1.82),(1.0,2.05,.30),brick)
    b.box('Firebox_lintel',(0,2.22,-1.82),(1.60,.30,.30),brick)
    b.box('Recessed_fire_door',(0,1.13,-1.73),(1.48,1.58,.055),dark,tint=.8)
    for x in [-.78,.78]: b.box('Door_frame',(x,1.20,-1.97),(.10,1.78,.13))
    for y in [.36,2.04]: b.box('Door_frame',(0,y,-1.97),(1.65,.10,.13))
    b.box('Sliding_door',(0,1.51,-1.91),(1.42,.96,.08))
    b.box('Hot_coal_bed',(0,.59,-1.80),(1.35,.22,.10),ember,tint=.8)
    for i in range(7 if b.lod=='near' else 4):
        b.box('Ember_fragment',(-.56+i*.17,.57+random.uniform(-.05,.08),-1.91),(.12,.09,.10),ember,tint=random.uniform(.5,1.3))
    b.box('Soot_lintel',(0,2.10,-1.981),(1.7,.09,.008),dark,tint=1.7,bevel=0)
    for i in range(9 if b.lod=='near' else 5):
        n=9 if b.lod=='near' else 5
        b.box('Stoking_grate',(-.62+i*1.24/(n-1),.73,-1.98),(.035,.48,.045))
    b.box('Fuel_loading_apron',(0,.38,-2.50),(1.70,.18,1.0),brick,tint=.62)
    for x in [-.8,.8]: b.box('Apron_cheek',(x,.53,-2.51),(.12,.24,.96))
    # Individual running-bond facing courses, without glazing the fire door.
    if b.lod!='far':
        rows=9 if b.lod=='near' else 5
        for row in range(rows):
            y=.3+(row+.5)*2.12/rows
            for i in range(8):
                lo=max(-1.79,-1.79+i*.51-(.255 if row%2 else 0)); hi=min(1.79,-1.79+(i+1)*.51-(.255 if row%2 else 0))
                if hi-lo<.04: continue
                x=(lo+hi)/2; width=hi-lo-.018
                for z in [-1.726,1.726]:
                    if z<0 and abs(x)<.83: continue
                    b.box('Facing_brick',(x,y,z),(width,2.12/rows-.018,.045),brick,bevel=.003)
                for side in [-1,1]: b.box('Side_brick',(side*1.846,y,x*.92),(.045,2.12/rows-.018,width*.92),brick,bevel=.003)
    for x in [-.975,.975]:
        for z in [-.90,.90]: b.box('Refractory_cap_slab',(x,2.53,z),(1.94,.20,1.79),concrete,tint=.73)
    for x in [-1.66,1.66]: b.box('Tension_band',(x,1.40,.05),(.075,2.4,3.55))
    b.box('Inspection_lid',(0,2.67,0),(1.45,.12,1.3))
    for x in [-.50,.50]: b.box('Lid_handle',(x,2.78,0),(.055,.12,.40))
    for edge,d in [((3,0),(1,0)),((-3,0),(-1,0)),((0,3),(0,1))]: b.duct('Heat_out',edge,d,1.25)
    b.wheel('Fire_damper',(1.29,1.10,-2.07),.22)
    b.box('Damper_spindle',(1.29,1.10,-1.96),(.06,.06,.26))
    if b.lod=='near':
        for x in [-.75,.75]:
            for y in [.6,1.85]: b.cyl('Door_rivet',(x,y,-2.055),.033,.03,axis='z',n=6)
        b.beam('Poker',(2.20,.3,-1.15),(2.20,1.55,-1.15),.04)
        b.box('Poker_foot',(2.11,.3,-1.15),(.22,.055,.055))

def carbon_feeder(b):
    b.pad()
    for x in [-1.32,1.32]:
        for z in [-1.32,1.32]:
            b.box('Pier',(x,.43,z),(.48,.38,.48),brick,tint=.72)
            b.box('Hopper_leg',(x,1.745,z),(.14,2.19,.14))
            b.box('Baseplate',(x,.64,z),(.30,.07,.30))
            if b.lod!='far':
                for dx in [-.09,.09]: b.cyl('Anchor_bolt',(x+dx,.70,z),.028,.09,n=6)
        b.beam('Diagonal_brace',(x,.67,-1.32),(x,1.92,1.32),.065)
        b.box('Rim_long',(x,2.84,0),(.13,.13,2.78))
    for z in [-1.32,1.32]: b.box('Rim_end',(0,2.84,z),(2.77,.13,.13))
    b.hopper('Tapered_hopper',1.27,2.78,.42,1.34)
    # Coal is kept below the open rim; individual angular pieces sell loose fuel.
    b.box('Coal_bulk',(0,2.48,0),(2.24,.12,2.24),dark,tint=1.2)
    count={'near':7,'medium':4,'far':2}[b.lod]
    for x in range(count):
        for z in range(count):
            px=-.97+(x+.5)*1.94/count+random.uniform(-.08,.08); pz=-.97+(z+.5)*1.94/count+random.uniform(-.08,.08)
            b.lump('Coal_chunk',(px,2.56+random.uniform(-.02,.035),pz),(1.2/count,.12+random.random()*.07,1.2/count))
    if b.lod=='near':
        for side in [-1,1]:
            for i in range(9): b.cyl('Rim_rivet',(-1.15+i*.288,2.84,side*1.392),.027,.022,axis='z',n=6)
    b.box('Metering_gate',(0,1.19,0),(.97,.28,.96))
    b.cyl('Metering_shaft',(0,1.2,1.32),.26,2.05,axis='z')
    for z in [.56,1.65]:
        b.box('Screw_bearing',(0,1.2,z),(.67,.65,.14))
        b.box('Bearing_pedestal',(0,.72,z),(.26,.95,.30),brick,tint=.65)
    b.duct('Carbon_out',(0,3),(0,1),1.08,height=1.20,width=.90,depth=.70)
    b.box('Discharge_neck',(0,1.2,2.10),(.56,.54,.55))
    # Low charge tray plus enclosed inclined auger make the high hopper loadable.
    b.box('Charging_tray',(0,.80,-2.47),(1.32,.12,1.06))
    for x in [-.67,.67]: b.box('Tray_cheek',(x,.95,-2.47),(.09,.34,1.06))
    b.box('Tray_coal',(0,.89,-2.35),(1.1,.08,.61),dark,tint=1.2)
    b.beam('Inclined_auger',(0,.9,-2.25),(0,2.70,-.91),.38)
    b.beam('Hoist_support',(.85,.28,-2.04),(.85,2.30,-1.1),.08)
    b.box('Charge_drive',(1.15,1.10,-1.92),(.57,.48,.45))
    b.beam('Drive_shaft',(.0,1.1,-1.92),(1.55,1.1,-1.92),.06)
    b.wheel('Charge_crank',(1.42,1.10,-2.19),.24)
    b.cyl('Hand_grip',(1.63,1.10,-2.28),.035,.17,accent,axis='z',n=8)

def process_chamber(b):
    b.pad(10)
    b.cyl('Refractory_plinth',(0,.43,0),2.13,.38,brick)
    b.cyl('Refractory_core',(0,1.66,0),1.93,2.28,brick)
    rows={'near':8,'medium':4,'far':2}[b.lod]
    for row in range(rows):
        b.ring('Shell_course',.54+row*2.25/rows,.54+(row+1)*2.25/rows-.012,1.89,1.98,brick,count=16 if b.lod=='near' else b.n)
    for y in [.76,2.56]: b.ring('Tension_hoop',y,y+.095,1.99,2.05,iron)
    for i in range(8 if b.lod!='far' else 4):
        t=(i+.5)*math.tau/(8 if b.lod!='far' else 4)
        b.box('Vertical_stay',(2.015*math.cos(t),1.71,2.015*math.sin(t)),(.08,2.16,.08))
    # Low domed steel lid and genuine inspection throat, not a glowing solid disc.
    b.ring('Crown_refractory',2.80,3.00,.55,1.90,brick)
    b.ring('Lid_plate',3.00,3.09,.55,1.92,iron)
    b.ring('Inspection_throat',3.08,3.32,.41,.59,iron,count=12)
    b.cyl('Inspection_dark',(0,2.96,0),.40,.035,dark)
    for x in [-.40,.40]: b.box('Lifting_lug',(x,3.16,.72),(.08,.23,.28))
    # Same cross section and height as the source modules' mating collars.
    b.duct('Heat_in',(-5,0),(-1,0),3.08,height=1.05)
    b.duct('Air_in',(5,0),(1,0),3.08,height=1.05)
    b.duct('Carbon_in',(0,-5),(0,-1),3.08,height=1.20)
    for x in [-3.6,3.6]: b.box('Duct_support',(x,.49,0),(.45,.52,.67),brick,tint=.65)
    b.box('Carbon_support',(0,.60,-3.6),(.67,.70,.45),brick,tint=.65)
    b.trough('Tapping_channel',(0,5),(0,1),3.16,hot=True)
    b.box('Tapping_gate',(0,.99,1.97),(1.0,.89,.13))
    b.box('Tap_aperture',(0,.78,2.05),(.58,.26,.03),ember,tint=.45)
    for z in [2.85,4.25]: b.box('Launder_support',(0,.40,z),(.72,.32,.36),brick,tint=.65)
    b.wheel('Tap_control',(.79,1.18,2.10),.24)
    b.box('Tap_spindle',(.79,1.18,1.94),(.055,.055,.35))
    # Offset catalogue iron in-port: charging tray at NW edge, inclined skip to vessel.
    b.box('Iron_loading_tray',(-4,.81,-4.47),(1.30,.14,1.06))
    for x in [-4.64,-3.36]: b.box('Iron_tray_side',(x,.94,-4.47),(.10,.30,1.06))
    for i in range(4 if b.lod!='far' else 2): b.box('Iron_charge',(-4.35+i*.23,.96,-4.48),(.18,.12,.60),iron,tint=1.45)
    start=Vector((-4,.94,-4.04)); end=Vector((-1.25,2.55,-1.25))
    b.beam('Enclosed_charge_skip',start,end,.55)
    for offset in [-.38,.38]:
        b.beam('Skip_rail',start+Vector((offset,-.18,-offset)),end+Vector((offset,-.18,-offset)),.10)
    for t in [.25,.65]:
        p=start.lerp(end,t)
        for side in [-1,1]: b.beam('Skip_trestle',(p.x+side*.48,.24,p.z),(p.x+side*.28,p.y-.25,p.z),.10)
    b.box('Winch_pedestal',(-3.14,.82,-4.06),(.40,1.16,.43),brick,tint=.65)
    b.cyl('Winch_drum',(-3.14,1.43,-4.06),.18,.42,axis='x')
    b.wheel('Charging_crank',(-2.86,1.20,-4.13),.23,axis='x')
    if b.lod!='far':
        for x in [-2.36,2.36]:
            b.box('Access_step',(x,.36,1.75),(.61,.24,1.2),concrete,tint=.85)
        for z in [-.8,.8]:
            b.box('Service_cover',(2.03,1.64,z),(.06,.39,.50))
        for i in range(8):
            t=(i+.5)*math.tau/8
            b.cyl('Lid_fastener',(1.68*math.cos(t),3.14,1.68*math.sin(t)),.05,.10,n=6)

def rudimentary_ventilation(b):
    b.pad()
    for x in [-.8,.8]:
        for z in [-.72,.72]: b.box('Blower_pier',(x,.55,z),(.48,.62,.48),brick,tint=.72)
        b.box('Bearing_rail',(x,.88,0),(.22,.18,1.85))
    b.cyl('Blower_housing',(0,1.65,0),1.05,1.95,axis='x')
    for x in [-1.01,1.01]: b.cyl('Casing_flange',(x,1.65,0),1.11,.095,axis='x')
    b.cyl('Intake_dark',(1.07,1.65,0),.76,.025,dark,axis='x')
    for i in range(7 if b.lod=='near' else 4):
        n=7 if b.lod=='near' else 4; z=-.60+i*1.2/(n-1)
        length=2*math.sqrt(max(0,.76*.76-z*z))
        b.box('Intake_guard',(1.10,1.65,z),(.035,length,.032))
    if b.lod=='near':
        for i in range(16):
            t=i*math.tau/16
            b.cyl('Casing_bolt',(1.075,1.65+.96*math.cos(t),.96*math.sin(t)),.035,.04,axis='x',n=6)
    b.duct('Air_out',(-3,0),(-1,0),2.03,height=1.05)
    b.box('Air_duct_pier',(-2.11,.48,0),(.45,.47,.70),brick,tint=.70)
    b.box('Exhaust_bend',(0,1.6,-1.43),(.58,.58,1.18))
    b.cyl('Exhaust_riser',(0,2.12,-2.16),.31,2.55)
    for y in [1.4,2.3,3.25]: b.cyl('Stack_band',(0,y,-2.16),.34,.085)
    b.duct('Exhaust_out',(0,-3),(0,-1),.87,height=3.2,width=.54,depth=.52)
    b.box('Stack_foot',(0,.55,-2.16),(.69,.62,.69),brick,tint=.68)
    for side in [-1,1]: b.beam('Stack_brace',(side*.88,.25,-2.05),(0,2.60,-2.16),.065)
    # Stepped gearing allows a waist-height crank to drive the higher blower axle.
    b.box('Gear_case',(1.40,1.48,0),(.55,.72,.58))
    b.cyl('Drive_axle',(1.98,1.22,0),.075,1.6,axis='x')
    b.box('Outer_bearing',(2.20,1.22,0),(.17,.33,.33))
    b.box('Bearing_stand',(2.20,.68,0),(.15,.88,.16))
    # Export this assembly with a local pivot: WorldView already rotates this node.
    before=set(b.col.objects)
    b.wheel('Crank_wheel',(2.52,1.22,0),.40,axis='x')
    b.cyl('Crank_grip',(2.73,1.22,.37),.035,.26,accent,axis='x',n=8)
    for ob in set(b.col.objects)-before: ob['assembly']='VentilationCrank'
    b.box('Engine_bed',(1.67,.40,1.79),(1.62,.30,1.12),concrete,tint=.7)
    for z in [1.40,2.17]: b.box('Engine_mount_rail',(1.67,.59,z),(1.56,.08,.09))
    before=set(b.col.objects)
    b.box('Engine_block',(1.62,.94,1.79),(1.22,.58,.76))
    for z in [1.57,2.01]: b.box('Rocker_cover',(1.62,1.28,z),(1.14,.16,.26),iron,tint=1.35)
    b.cyl('Air_filter',(1.55,1.43,1.79),.23,.16)
    b.cyl('Engine_pulley',(.93,.91,1.79),.25,.13,axis='x')
    b.box('Drive_belt_guard',(.91,1.12,1.11),(.19,.60,1.14),accent,tint=.58)
    if b.lod!='far':
        for i in range(4): b.cyl('Manifold_stub',(1.2+i*.25,.99,2.25),.055,.24,axis='z',n=8)
    for ob in set(b.col.objects)-before: ob['assembly']='MountedEngine'

def casting_mould(b):
    b.pad()
    for x in [-1.52,1.52]:
        for z in [-1.85,1.85]:
            b.box('Casting_pier',(x,.34,z),(.39,.20,.43),brick,tint=.72)
            b.box('Bench_leg',(x,.49,z),(.14,.28,.14))
        b.box('Bench_stringer',(x,.62,0),(.13,.16,4.1))
        b.beam('Bench_brace',(x,.39,-1.85),(x,.62,0),.07)
    b.box('Refractory_bench',(0,.50,0),(3.02,.16,4.15),brick,tint=.69)
    b.trough('Molten_in',(0,-3),(0,-1),1.05,hot=True)
    b.box('Runner_bed',(0,.59,0),(.25,.14,3.98),brick,tint=.59)
    b.box('Runner_metal',(0,.70,0),(.16,.025,3.98),ember,tint=.5,bevel=0)
    for x in [-.125,.125]:
        for lo,hi in [(-1.99,-1.42),(-1.26,-.08),(.08,1.26),(1.42,1.99)]:
            b.box('Runner_slotted_cheek',(x,.80,(lo+hi)/2),(.08,.43,hi-lo))
    # Six true recessed mould cavities. Warm interior is below their rim.
    for x in [-.92,.92]:
        for z in [-1.34,0,1.34]:
            b.box('Mould_base',(x,.62,z),(1.16,.10,1.06))
            b.box('Mould_lining',(x,.68,z),(.92,.045,.85),dark,tint=1.4)
            b.box('Cast_surface',(x,.707,z),(.77,.025,.68),ember,tint=.26,bevel=0)
            for side in [-1,1]:
                if side*x<0:
                    for dz in [-.30,.30]: b.box('Mould_feed_notch',(x+side*.53,.765,z+dz),(.10,.23,.46))
                else: b.box('Mould_side',(x+side*.53,.765,z),(.10,.23,1.06))
                b.box('Mould_end',(x,.765,z+side*.49),(.96,.23,.09))
            b.box('Feed_branch',(x*.48,.71,z),(.58,.06,.10),accent,tint=1.0)
            if b.lod!='far':
                for side in [-1,1]:
                    b.cyl('Trunnion',(x+side*.64,.71,z),.058,.14,axis='x',n=8)
                    for dz in [-.18,.18]: b.box('Handling_lug',(x+side*.57,.83,z+dz),(.16,.09,.05))
                    b.box('Mould_grip',(x+side*.64,.83,z),(.05,.05,.38))
            if b.lod=='near':
                for dx in [-.47,.47]:
                    for dz in [-.44,.44]: b.cyl('Mould_clamp',(x+dx,.90,z+dz),.035,.055,n=6)
    # Cast-product exit: roller support, not a second molten bath.
    for x in [-.45,.45]: b.box('Transfer_rail',(x,.80,2.49),(.12,.43,1.02))
    for z in [2.09,2.39,2.69,2.90]: b.cyl('Transfer_roller',(0,.71,z),.085,.83,axis='x')
    b.box('Hot_cast_billet',(0,.85,2.52),(.56,.12,.64),accent,tint=1.15)
    b.box('Transfer_foot',(0,.42,2.50),(.58,.36,.37),brick,tint=.68)
    b.wheel('Transfer_control',(1.15,1.06,2.18),.22)
    b.beam('Transfer_drive',(.40,.76,2.18),(1.15,1.06,2.18),.065)
    if b.lod!='far':
        # Hand tools and a small skimming pan, kept inboard of worker access tiles.
        b.box('Tool_rack',(2.10,.63,-.85),(.12,.77,.76))
        for z in [-1.07,-.67]:
            b.beam('Skimmer_handle',(2.10,.29,z),(2.10,1.48,z),.035)
            b.cyl('Skimmer_pan',(2.10,.34,z),.15,.055,axis='y',n=8)

def cooling(b):
    b.pad()
    for x in [-1.60,1.60]:
        for z in [-1.75,0,1.75]:
            b.box('Cooling_pier',(x,.38,z),(.44,.28,.46),brick,tint=.72)
            b.box('Pier_plate',(x,.55,z),(.44,.06,.41))
            b.box('Cooling_leg',(x,.66,z),(.13,.23,.14))
        b.box('Roller_stringer',(x,.73,0),(.14,.25,4.1))
        b.box('Side_guard',(x,1.06,0),(.065,.12,4.0))
        for z in [-1.85,1.85]: b.box('Guard_stanchion',(x,.95,z),(.065,.38,.065))
    for z in [-1.9,0,1.9]: b.box('Cross_bearer',(0,.60,z),(3.33,.12,.15))
    for side in [-1,1]: b.beam('Underbed_crossbrace',(side*1.5,.55,-1.8),(-side*1.5,.55,1.8),.065)
    n={'near':15,'medium':11,'far':7}[b.lod]
    for i in range(n):
        z=-1.9+i*3.8/(n-1)
        b.cyl('Cooling_roller',(0,.77,z),.075,3.12,axis='x',n=12 if b.lod=='near' else 8)
        if b.lod!='far':
            for x in [-1.61,1.61]: b.box('Roller_bearing',(x,.78,z),(.19,.20,.15),iron,tint=.8)
    # Narrow matching transfer tongues at both boundaries, no obstruction on outlet tile.
    for zside in [-1,1]:
        for x in [-.45,.45]: b.box('Transfer_cheek',(x,.80,zside*2.50),(.12,.43,1.0))
        for z in [2.14,2.46,2.90]: b.cyl('Transfer_roller',(0,.71,zside*z),.085,.83,axis='x')
        b.box('Transfer_pier',(0,.41,zside*2.52),(.58,.34,.40),brick,tint=.7)
    # Spacing is deliberate: air can circulate around each piece. Oxide at the
    # inlet, dull steel in the bed, brighter finished billet at the south outlet.
    b.box('Incoming_hot_billet',(0,.855,-2.50),(.56,.12,.64),accent,tint=1.15)
    for x in [-1.04,0,1.04]:
        b.box('Cooling_billet',(x,.97,-.18),(.52,.25,2.32),iron,tint=.88+(x+1.04)*.24)
        if b.lod=='near':
            for z in [-1.0,.55]: b.box('Oxide_scale_patch',(x,.109+ .97,z),(.40,.025,.15),iron,tint=.57,bevel=0)
    b.box('Finished_steel',(0,.855,2.47),(.56,.12,.68),iron,tint=1.65)
    # Low-geared manual transfer mechanism; all touch controls adult hand scale.
    b.box('Transfer_gearcase',(1.91,.80,1.48),(.48,.48,.40))
    b.cyl('Crank_spindle',(2.20,1.05,1.48),.065,.58,axis='x')
    b.wheel('Cooling_handwheel',(2.43,1.05,1.48),.25,axis='x')
    b.cyl('Cooling_grip',(2.62,1.05,1.70),.035,.20,accent,axis='x',n=8)
    b.box('Gearcase_pedestal',(1.91,.49,1.48),(.25,.50,.27),brick,tint=.67)
    if b.lod!='far':
        for z in [-1.50,1.25]:
            b.cyl('Pusher_cross_shaft',(0,.56,z),.04,3.50,axis='x',n=8)
        b.box('Walking_beam',(0,.52,0),(.13,.10,3.75))
        for z in [-1.50,1.25]: b.box('Pusher_finger',(0,.71,z),(.10,.38,.06))
    if b.lod=='near':
        for x in [-1.73,1.73]:
            for z in [-1.75,0,1.75]: b.cyl('Frame_bolt',(x,.74,z),.027,.04,axis='x',n=6)

BUILDERS={'heat_source':heat_source,'carbon_feeder':carbon_feeder,'process_chamber':process_chamber,'rudimentary_ventilation':rudimentary_ventilation,'casting_mould':casting_mould,'cooling':cooling}
report={}; cols=[]; runtime=[]
with open(os.path.join(a.project,'data/catalog/buildings.json')) as f: definition=next(d for d in json.load(f) if d['id']==a.kind)
for lod in ['near','medium','far']:
    random.seed(824); b=Build(lod); BUILDERS[a.kind](b); col=b.col; cols.append(col)
    report[lod]={'triangles':0,'surfaces':0,'parts':len(col.objects),'assemblies':{}}
    for group in sorted(set(source.get('assembly','Steel') for source in col.objects)):
        bpy.ops.object.select_all(action='DESELECT'); copies=[]
        for source in col.objects:
            if source.get('assembly','Steel')!=group: continue
            ob=source.copy(); ob.data=source.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
        bpy.context.view_layer.objects.active=copies[0]
        if len(copies)>1: bpy.ops.object.join()
        ob=bpy.context.object; ob.name=group+'_'+lod; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); ob.data.calc_loop_triangles()
        report[lod]['triangles']+=len(ob.data.loop_triangles); report[lod]['surfaces']+=len(ob.data.materials)
        report[lod]['assemblies'][group]={'triangles':len(ob.data.loop_triangles),'surfaces':len(ob.data.materials)}
        limit=definition['footprint'][0]
        bounds=[(min(v.co[i] for v in ob.data.vertices),max(v.co[i] for v in ob.data.vertices)) for i in range(3)]
        assert all(-limit-.001<=v.co.x<=limit+.001 and -limit-.001<=v.co.y<=limit+.001 and -.001<=v.co.z<4 for v in ob.data.vertices),(a.kind,lod,bounds)
        if group!='Steel':
            parent=next((r for r in runtime if r.name==group),None)
            if parent is None:
                parent=bpy.data.objects.new(group,None); scene.collection.objects.link(parent); runtime.append(parent)
                if group=='VentilationCrank': parent.location=xyz((2.52,1.22,0))
            for v in ob.data.vertices: v.co-=parent.location
            ob.parent=parent
        runtime.append(ob)
    assert report[lod]['triangles']<{'near':16000,'medium':8000,'far':4000}[lod],report[lod]
for port in definition['ports']:
    dx,dz={'north':(0,-1),'east':(1,0),'south':(0,1),'west':(-1,0)}[port['direction']]
    heights={'heat':1.05,'carbon':1.20,'air':1.05,'molten_steel':.80,'hot_cast_steel':.80,'palletized':.80,'bulk':.8,'exhaust':3.2}
    x=(port['offset'][0]+.5)*2-definition['footprint'][0]+dx
    z=(port['offset'][1]+.5)*2-definition['footprint'][1]+dz
    ob=bpy.data.objects.new('Port_'+port['id'],None); scene.collection.objects.link(ob); ob.location=xyz((x,heights[port['transport_class']],z)); runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime: ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(a.output,a.kind+'.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
# Source is editable, while shipping geometry is merged by shared material.
for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
for col in cols[1:]: col.hide_render=True; col.hide_viewport=True
nodes=brick.node_tree.nodes; links=brick.node_tree.links; bs=nodes.get('Principled BSDF')
for suffix in ['Color','Roughness','Normal']:
    img=bpy.data.images.load(os.path.join(a.project,'assets/buildings/oven/brick_oven_Oven_Clay_'+suffix+'.png')); img.colorspace_settings.name='sRGB' if suffix=='Color' else 'Non-Color'; img.pack()
    tex=nodes.new('ShaderNodeTexImage'); tex.image=img
    if suffix=='Normal':
        nm=nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.30; links.new(tex.outputs['Color'],nm.inputs['Color']); links.new(nm.outputs['Normal'],bs.inputs['Normal'])
    else: links.new(tex.outputs['Color'],bs.inputs['Base Color' if suffix=='Color' else 'Roughness'])
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.view_settings.view_transform='AgX'
scene.world.use_nodes=True; scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.40,.48,1); scene.world.node_tree.nodes['Background'].inputs[1].default_value=.45
bpy.ops.object.light_add(type='AREA',location=(-4,6,8)); key=bpy.context.object; key.data.energy=1400; key.data.size=5
key.rotation_euler=(Vector((0,0,1.4))-key.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(8,11,7)); scene.camera=bpy.context.object; scene.camera.rotation_euler=(Vector((0,0,1.4))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
with open(os.path.join(a.output,a.kind+'_metrics.json'),'w') as f: json.dump(report,f,indent=2)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.output,a.kind+'.blend'))
print('STEEL_BUILD_COMPLETE',a.kind,json.dumps(report))
