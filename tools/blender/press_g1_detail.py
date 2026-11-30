"""G1 workshop revision grounded in installed rolling-mill and flat-conveyor finishes.
Loaded by press_builder only for G1. Exposed raw iron stock-transfer tables.
"""
EARLY_IRON=paint('ForgedIron');EARLY_WORK=paint('WorkingSteel');EARLY_STONE=paint('FineConcrete');CANVAS=paint('PressCanvas')
for m,n in [(EARLY_IRON,'ForgedIron'),(EARLY_WORK,'WorkingSteel'),(EARLY_STONE,'FineConcrete')]:industrial_finishes.bind(m,project,n)
tex=CANVAS.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(Path(project,'assets/conveyors/flat/flat_conveyor_g1_single_Conveyor_Canvas.png')),check_existing=True);tex.image.pack();CANVAS.node_tree.links.new(tex.outputs['Color'],CANVAS.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])

def early_base(b):
 box(b,'Foundation',(0,.125,0),(11.84,.25,5.84),STONE,.04)
 # Bonded flagstones, not a pale regular tile grid. Keep upper surface at .27m.
 for row in range(8):
  zz=-2.56+row*.73;start=-5.83
  widths=[.53]+[1.06]*10+[.53] if row%2 else [1.06]*11
  for j,w in enumerate(widths):
   if start+w>5.83:w=5.83-start
   if w<.01:break
   box(b,'Workshop_Flagstone',(start+w/2,.259,zz),(w-.018,.018,.71),STONE,.003);start+=w
 for zz in [-2.7,2.7]:
  box(b,'WorkshopDrain',(0,.272,zz),(10.9,.024,.15),BLACK)
  batch(b,'WorkshopDrainGrate',[((-5.4+i*10.8/lod_pick(b,140,70,35),.289,zz),(.027,.018,.14)) for i in range(lod_pick(b,141,71,36))],BLACK)
 for name in ['stock_in','product_out','scrap_out']:port_fitting(b,name,own_body=True,width=.88,band_u=.015)
 port_fitting(b,'heat_in');port_fitting(b,'mechanical_in')

def early_rollers(b,n,x0,x1,z,y=.8,w=.8):
 # Exposed iron rollers and open metal trestles, as in G1 forming modules.
 radius=.065;cy=y-radius;ax0=x0+radius;ax1=x1-radius
 count=max(3,math.ceil((ax1-ax0)/lod_pick(b,.21,.29,.42))+1)
 for i in range(count):
  xx=ax0+(ax1-ax0)*i/(count-1)
  cyl(b,n+'_RawIronRoller',(xx,cy,z),radius,w-.04,BLACK,'z',12)
  shaft(b,n+'_PlainPin',(xx,cy,z-w/2-.06),(xx,cy,z+w/2+.06),.023,BLACK)
  for zz in [z-w/2-.025,z+w/2+.025]:
   box(b,n+'_PlainBearing',(xx,cy-.018,zz),(.10,.095,.06),BLACK,.005)
   if b.lod=='near':bolt(b,n+'_BearingPin',(xx,cy,zz+(.04 if zz>z else -.04)),'z',.019)
 for zz in [z-w/2-.025,z+w/2+.025]:
  box(b,n+'_IronSideGirder',((x0+x1)/2,.64,zz),(x1-x0,.14,.07),BLACK,.008)
  for xx in [x0+.23,x1-.23]:
   box(b,n+'_IronLeg',(xx,.44,zz),(.07,.35,.07),BLACK)
   box(b,n+'_Soleplate',(xx,.29,zz),(.20,.045,.20),BLACK)
   b.beam(n+'_KneeBrace',(xx,.36,zz),(xx+(.30 if xx<(x0+x1)/2 else -.30),.61,zz),.04,BLACK)
   for dx in [-.06,.06]:bolt(b,n+'_Anchor',(xx+dx,.32,zz),'y',.021)
 for xx in [x0+.23,x1-.23]:b.beam(n+'_CrossTie',(xx,.43,z-w/2),(xx,.43,z+w/2),.045,BLACK)
 # No belt, slider bed, return run, end drum or belt tensioner on these tables.


def early_bench(b,n,x,z,length,depth=.65):
 for j in range(4):box(b,n+'_TopPlank',(x,.98,z-depth/2+(j+.5)*depth/4),(length,.14,depth/4-.009),wood,.012)
 for xx in [x-length/2+.13,x+length/2-.13]:
  for zz in [z-depth/2+.10,z+depth/2-.10]:
   box(b,n+'_Leg',(xx,.59,zz),(.13,.65,.13),wood,.012)
   b.beam(n+'_Brace',(xx,.45,zz),(xx+(.33 if xx<x else -.33),.87,zz),.065,wood)
 for zz in [z-depth/2+.06,z+depth/2-.06]:box(b,n+'_LowerRail',(x,.42,zz),(length,.09,.08),wood)
 for xx in [x-length/2+.13,x+length/2-.13]:
  for zz in [z-depth/2,z+depth/2]:
   box(b,n+'_ForgedCorner',(xx,.88,zz),(.10,.28,.025),BLACK)
   for yy in [.81,.97]:bolt(b,n+'_Joint',(xx,yy,zz+.025),'z',.022)
 box(b,n+'_Shelf',(x,.43,z),(length-.15,.05,depth-.1),wood)

def early_detail(b):
 # Separate iron hot-work rest bridges the manual forge-to-anvil station.
 for xx in [-3.28,-2.91]:
  for zz in [.40,.94]:
   box(b,'HotWorkRest_Foot',(xx,.29,zz),(.15,.05,.15),BLACK)
   box(b,'HotWorkRest_Leg',(xx,.60,zz),(.06,.62,.06),BLACK)
 for zz in [.40,.94]:box(b,'HotWorkRest_Rail',(-3.095,.91,zz),(.51,.07,.06),BLACK)
 for j in range(6):box(b,'HotWorkRest_Bar',(-3.30+j*.082,.96,.67),(.045,.035,.62),BLACK)
 # Scale and weight: bolted split caps and circular trunnion end plates.
 def helve_details():
  for zz in [-.76,1.03]:
   flange(b,'Helve_TrunnionEnd',(.1,1.8,zz),'z',.22,.065,8,BLACK)
   cyl(b,'Helve_WorkingJournal',(.1,1.8,zz),.12,.075,STEEL,'z')
  for xx in [-1.95,-1.5,-.5,.25,1.05]:
   for yy in [1.60,1.80,2.00]:bolt(b,'HelveBandRivet',(xx,yy,.49),'z',.027)
  box(b,'Helve_HeadWedge',(-2.0,2.23,.15),(.32,.06,.5),BLACK)
 moving(b,'Helve',(.1,1.8,.15),helve_details)
 for x,y,zz in [(.1,1.8,-.42),(.1,1.8,.72),(1.05,2.8,-.45),(1.05,2.8,.68),(3,3.6,-2.55),(3,3.6,-.98)]:
  box(b,'SplitBearing_Gasket',(x,y+.01,zz),(.38,.018,.30),BLACK)
  for dx in [-.16,.16]:
   cyl(b,'BearingCapStud',(x+dx,y+.20,zz),.026,.22,BLACK)
   cyl(b,'BearingHexNut',(x+dx,y+.31,zz),.044,.05,BLACK,seg=6)
  for dx in [-.21,.21]:b.beam('BearingFootWeb',(x+dx,y-.24,zz),(x+dx*.65,y-.08,zz),.06,BLACK)
 # Heavy bases with bonded stone joints and a dark coping plate.
 for x,zz,w,d,y0,y1 in [(.1,-.42,1.05,.58,.25,.99),(.1,.72,1.05,.58,.25,.99),(1.05,-.45,.62,.45,.25,.93),(1.05,.68,.62,.45,.25,.93),(-2.15,.15,1.2,1.2,.25,.71)]:
  for yy in [y0+.22,y0+.44]:
   for zs in [-1,1]:box(b,'MachinePier_MortarJoint',(x,yy,zz+zs*(d/2+.004)),(w-.03,.014,.008),dark,0)
  for zs in [-1,1]:box(b,'MachinePier_Coping',(x,y1+.015,zz+zs*d*.46),(w,.045,.08),BLACK)
 for zz in [-2.55,-.98]:
  for yy in [.46,1.18,3.35]:
   box(b,'DrivePillarCollar',(3,yy,zz),(.38,.09,.38),BLACK)
   for dx in [-.13,.13]:bolt(b,'DrivePillar',(3+dx,yy,zz+.205),'z',.028)
 # Broad curved spring pack and an adjustable compression screw, tied to fixed frame.
 for j in range(6):
  pts=[(-.85+k*.115,2.39-j*.025+.16*math.sin(k*math.pi/16),.75) for k in range(17)]
  for dz in [-.035,.035]:lean_tube(b,'HelveReturnSpring',[(x,y,z+dz) for x,y,z in pts],.017,6,BLACK)
 shaft(b,'SpringAdjuster',(.65,2.25,.75),(.65,2.68,.75),.035,STEEL)
 for yy in [2.34,2.58]:cyl(b,'SpringAdjusterNut',(.65,yy,.75),.075,.06,BLACK,seg=6)
 # Forge mouth arch: actual voussoir wedge mesh, opening remains clear.
 cx=-4.35;cy=1.36;zz=-.575
 for j in range(lod_pick(b,13,9,5)):
  count=lod_pick(b,13,9,5);a0=j*math.pi/count+.012;a1=(j+1)*math.pi/count-.012
  verts=[(cx+r*math.cos(aa),cy+r*math.sin(aa),z) for z in [zz-.10,zz+.035] for r in [.46,.61] for aa in [a0,a1]]
  surface(b,'Forge_ArchStone',verts,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],brick,False)
 # Seamed, riveted hood plates, reachable furnace door with actual latch/pivot.
 for t in [-.65,-.33,0,.33,.65]:
  b.beam('HoodStandingSeam',(-4.35+t,1.97,-.54),(-4.35+t*.32,2.78,-1.14),.018,BLACK)
 for yy in [.86,1.08,1.30]:
  for zz0 in [-1.68,-1.22]:bolt(b,'AshDoorRivet',(-5.33,yy,zz0),'x',.025)
 shaft(b,'AshDoorLatch',(-5.34,1.1,-1.58),(-5.34,1.1,-1.32),.025,BLACK)
 # Reachable cold-tool bench behind helve, 0.95m aisle between bench and machine.
 early_bench(b,'FittingBench',-1.10,-2.10,2.6,.65)
 for xx in [-2.32,.12]:box(b,'ToolboardPost',(xx,1.28,-2.44),(.09,2.0,.09),wood)
 for yy in [1.38,1.78]:box(b,'ToolboardRail',(-1.1,yy,-2.44),(2.6,.10,.06),wood)
 for j in range(lod_pick(b,10,6,3)):
  xx=-2.18+j*.23
  b.beam('HangingToolHandle',(xx,1.28,-2.38),(xx,1.77,-2.38),.035,wood)
  box(b,'HangingSwage',(xx,1.25,-2.38),(.12,.13,.10),BLACK)
  cyl(b,'ToolPeg',(xx,1.78,-2.39),.018,.12,BLACK,'z')
 # Screw vice on bench, not disconnected decoration.
 box(b,'BenchVice_Base',(-1.85,1.09,-2.1),(.38,.09,.30),BLACK)
 for xx in [-1.98,-1.70]:box(b,'BenchVice_Jaw',(xx,1.22,-2.1),(.09,.20,.35),BLACK)
 shaft(b,'BenchVice_Screw',(-2.10,1.16,-2.1),(-1.47,1.16,-2.1),.028,STEEL)
 shaft(b,'BenchVice_Handle',(-1.47,1.00,-2.1),(-1.47,1.34,-2.1),.018,BLACK)
 for j in range(4):box(b,'ToolDieBlank',(-.7+j*.20,1.11,-2.12),(.15,.12,.23),STEEL)
 for j in range(5):box(b,'BenchBarStock',(-1.1,.53+j*.04,-2.1),(1.5,.035,.045),BLACK)
 # Rear-east die fitting bench fills the empty work bay with an actual task.
 early_bench(b,'DieBench',4.70,-1.55,1.65,.75)
 for xx in [4.2,4.7,5.2]:
  box(b,'DieBench_Die',(xx,1.15,-1.55),(.35,.20,.42),BLACK)
  annulus(b,'DieBench_RingBlank',(xx,1.28,-1.55),'y',.055,.12,.06,STEEL,n=lod_pick(b,24,16,8))
 for xx in [4.25,5.15]:
  box(b,'DieBench_Drawer',(xx,.69,-1.55),(.70,.32,.62),wood)
  b.beam('DrawerPull',(xx-.09,.72,-1.20),(xx+.09,.72,-1.20),.025,BLACK)
 # Front-right timber crate and workpieces; keep the south scrap corridor x2.65..3.35 open.
 for yy in [.35,.55,.75]:
  for zz0 in [1.62,2.30]:box(b,'ForgingCrate',(4.8,yy,zz0),(1.35,.17,.06),wood)
  for xx in [4.12,5.48]:box(b,'ForgingCrate',(xx,yy,1.96),(.06,.17,.72),wood)
 for xx in [4.19,5.41]:
  for zz0 in [1.62,2.30]:box(b,'CrateCorner',(xx,.55,zz0),(.08,.65,.035),BLACK)
 for j in range(6):box(b,'FinishedForgingStock',(4.35+(j%3)*.35,.65+(j//3)*.08,1.9),(.23,.07,.36),BLACK)
 # Riveted trough, drain plug, spare tongs and nearby water pail.
 for yy in [.44,.83]:box(b,'QuenchAngle',(0,yy,2.44),(1.39,.06,.045),BLACK)
 for xx in [-.67,.67]:box(b,'QuenchCorner',(xx,.65,2.42),(.055,.58,.05),BLACK)
 cyl(b,'QuenchDrainPlug',(.46,.44,2.46),.045,.06,BLACK,'z')
 for xx in [-.45,0,.45]:
  b.beam('QuenchToolHandle',(xx,.54,2.52),(xx+.08,1.10,2.52),.022,BLACK)
  ring(b,'QuenchToolLoop',(xx+.08,1.14,2.52),'z',.045,.02,BLACK)
 # Water pail is open with rolled hoop and loop handle, not a solid cylinder.
 annulus(b,'WaterPail',(1.28,.49,2.12),'y',.20,.225,.42,BLACK)
 cyl(b,'PailBottom',(1.28,.285,2.12),.20,.025,BLACK)
 ring(b,'PailRim',(1.28,.71,2.12),'y',.22,.035,BLACK)
 pipe(b,'PailBail',[(1.05,.70,2.12),(1.05,.96,2.12),(1.51,.96,2.12),(1.51,.70,2.12)],.014,BLACK)
 # Oliver treadle linkage and its actual load-bearing anvil stand.
 tapered(b,'Oliver_AnvilPedestal',(-3.85,.30,2.1),(.45,.45),(.25,.27),.40,BLACK)
 shaft(b,'OliverTreadleLink',(-3.85,.35,2.15),(-3.85,1.28,2.15),.022,BLACK)
 box(b,'Oliver_Footplate',(-3.85,.34,2.38),(.37,.06,.40),BLACK)
 batch(b,'OliverFootplateRibs',[((-4.0+i*.06,.375,2.38),(.015,.02,.36)) for i in range(6)],BLACK)


def early_finishes(b):
 # Exact installed G1 manufacturing finishes. Only contact surfaces use machined steel.
 working=('Shaft','Axle','Trunnion','Journal','PolishedFace','Anvil_Die','WristPin','Screw','ToolDieBlank','RingBlank','StockBillets')
 for ob in list(b.col.objects):
  if ob.type!='MESH':continue
  for slot in ob.material_slots:
   old=slot.material
   if old in [BLACK,iron,FLOOR]:slot.material=EARLY_IRON
   elif old==STEEL:slot.material=EARLY_WORK if any(k in ob.name for k in working) else EARLY_IRON
   elif old==STONE:slot.material=EARLY_STONE
   elif old==wood and ob.name.startswith('Reduction_Belt'):slot.material=CANVAS
   elif old==wood and ob.name.startswith('ForgingCrate'):slot.material=blue  # Owner-approved orange storage box, matching the forge hood.
  # Planar metric mapping for stone and cast iron, like rolling G1's finish pass.
  if any(m==EARLY_STONE for m in ob.data.materials):industrial_finishes.concrete_uv(ob)
  elif any(m in [EARLY_IRON,EARLY_WORK] for m in ob.data.materials):
   uv=ob.data.uv_layers.active
   if uv:
    for p in uv.data:p.uv*=3
