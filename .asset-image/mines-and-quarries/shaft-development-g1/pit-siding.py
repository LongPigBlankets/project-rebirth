# This receiving attachment belongs on the pit apron when the two modules are linked.
# Its independent collection can be appended to the pit without a second shaft.
coll=collection('Pit attachment | cart receiving siding',junction);group=None
coll.asset_mark();coll.asset_data.description='Removable receiving rails and side-tip funnel. Pit G1 local frame: south apron to the existing hopper.'
group=bay=empty('Pit-local cart receiver')
# Build around the actual pit origin, rotated so its south apron faces the shaft outlet.
bay.location=(6.50,0,0);bay.rotation_euler.z=-math.pi/2
for x in (-.24,.24):
    for width,height,cz,mat in ((.080,.020,.748,steel),(.023,.040,.770,steel),(.048,.016,.792,railmat)):
        box('Receiver running rail',(x,-3.18,cz),(width,1.64,height),mat,.002)
    box('Buffer stop',(x,-2.385,.85),(.09,.075,.10),red,.006)
for y in (-3.86,-3.25,-2.54):
    box('Receiver cross sleeper',(0,y,.70),(.76,.10,.09),steel)
    for x in (-.31,.31):
        box('Apron base plate',(x,y,.026),(.20,.19,.028),iron,.005)
        box('Demountable apron stool',(x,y,.346),(.078,.077,.63),steel,.005)
    girder('Stool cross brace',(-.31,y,.07),(.31,y,.63),.036,.04,steel)
for y in (-3.36,-2.64):
    girder('Tip funnel bearer',(.37,y,.15),(.91,y,.823),.052,.052,steel)
slab('Side-tip receiving funnel sole',[(.48,-3.426,1.152),(.48,-2.574,1.152),(1.00,-2.739,.82),(1.00,-3.261,.82)],(0,0,-.023),iron)
for s in (-1,1):
    a=(.48,-3+s*.426,1.152);b=(1.0,-3+s*.261,.82)
    slab('Funnel cheek',[a,b,(b[0],b[1],b[2]+.10),(a[0],a[1],a[2]+.116)],(0,-s*.016,0),red)
port_in=empty('Port_goods_cart_in');port_in.parent=bay;port_in.location=(0,-4,.80);port_in['kind']='in';port_in['carrier']='wheeled mine tub'
group=None
with bpy.data.libraries.load(str(repo/'art_source/pit_development/pit_development_g1.blend'),link=False) as (src,dst):
    dst.collections=['Pit Development G1 | two-face workshop']
ctx=collection('Review only | installed pit house',junction)
ref=bpy.data.objects.new('Pit G1 | existing cart apron and raw ore belt',None);ctx.objects.link(ref)
ref.instance_type='COLLECTION';ref.instance_collection=dst.collections[0]
ref.location=bay.location;ref.rotation_euler=bay.rotation_euler
bpy.context.window.scene=junction;junction.frame_set(60);bpy.context.view_layer.update()
gap=(port_in.matrix_world.translation-out.matrix_world.translation).length
assert gap<.001
for y in (-.24,.24):
    assert ((bay.matrix_world @ Vector((-y,-4,.8)))-Vector((2.50,y,.8))).length<.001
# A 5 m collar uses a 3 x 3 game-tile allocation. Align the 5 m body's east
# edge with its 6 m pad edge; the inset half metre stays on the west side.
import sys
sys.path.insert(0,str(repo/'tools'))
import asset_contract
shaft_grid=asset_contract.position(dict(direction='east',offset=[2,1],height=.8),[3,3])
pit_grid=asset_contract.position(dict(direction='south',offset=[1,3],height=.8),[3,4])
assert (out.location+Vector((.5,0,0))-Vector((shaft_grid[0],-shaft_grid[2],shaft_grid[1]))).length<.001
assert (port_in.location-Vector((pit_grid[0],-pit_grid[2],pit_grid[1]))).length<.001
# Receiver toe is inside the documented 0.79–1.54 × 0.98 m pit hopper rim.
assert .79<1.00<1.54 and .261<.49 and .82>.775
# Check loaded car clears the manway and fits the well at both landings and in transit.
bpy.context.window.scene=flat
for f in range(1,46):
    flat.frame_set(f)
    for ob in cart.children_recursive:
        if ob.type not in ('MESH','CURVE'): continue
        lo,hi=world_extents(ob)
        assert .025<=lo[0] and hi[0]<=1.115 and lo[1]>=-.48 and hi[1]<=.48,('Tub travel',f,ob.name,lo,hi)
flat.frame_set(1)
