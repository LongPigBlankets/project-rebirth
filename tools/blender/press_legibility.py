"""Owner-requested family silhouette and terrain-value revision.
Keep machine interfaces, worker stations, ports and footprint fixed. Extend the
G2 upper guide stroke and G4 pressure chamber, not the entire module or people.
"""
G2_GUIDE_EXTENSION=1.60
G4_CHAMBER_EXTENSION=1.50
PAVING=paint('PressConcrete')
PAVING['industrial_finish']=''  # Reset the earlier local binding before applying a fresh map.
industrial_finishes.bind(PAVING,project,'FineConcrete')
finish_colour(PAVING,3.10,'Press_LightAggregate')
PLATE=paint('SheetGrey') if G>=2 else None
if PLATE:
 industrial_finishes.bind(PLATE,project,'SheetGrey')
 finish_colour(PLATE,2.00,'Press_LightAntislipSteel')

G2_CABINET=paint('PressG2Cabinet') if G==2 else None
if G2_CABINET:
 G2_IRON=paint('PressG2Iron')
 industrial_finishes.bind(G2_IRON,project,'ForgedIron')
 finish_colour(G2_IRON,2.20,'Press_G2_ReadableCastIron')
 industrial_finishes.bind(G2_CABINET,project,'CoatedCabinet')
 finish_colour(G2_CABINET,4.20,'Press_G2_LightCabinetCoating')

def legibility_shape(b):
 # A horizontal splice in a straight section: long standards/tubes extend,
 # complete fittings above it translate rigidly. No scale change to tools,
 # humans, bearings, drive wheels, ladders, robot or lower closure.
 if G==2:
  for ob in list(b.col.objects):
   if ob.type!='MESH':continue
   for v in ob.data.vertices:
    if v.co.z>4.45 or (ob.name.startswith('Hero_LiftingBoard') and v.co.z>4.30):v.co.z+=G2_GUIDE_EXTENSION
 if G==3:
  # Existing hydraulic energy-storage bank gains capacity and a broad rear
  # outline. Extend straight shells and their fixed rear rack, retain all
  # bottom pressure branches and the isolated gas caps.
  for ob in list(b.col.objects):
   if ob.type!='MESH' or not ob.name.startswith('Accumulator'):continue
   for v in ob.data.vertices:
    if v.co.z>2.40:v.co.z+=2.40
  for yy in [2.8,4.0]:
   box(b,'ExtendedAccumulatorRackTie',(3.025,yy,-2.84),(1.91,.07,.07),BLACK)
   for xx in [2.2,2.75,3.3,3.85]:
    ring(b,'ExtendedAccumulatorBand',(xx,yy,-2.42),'y',.175,.07,BLACK)
    box(b,'ExtendedAccumulatorBracket',(xx,yy,-2.72),(.22,.09,.30),BLACK)
  # A connected maintenance gallery reaches the high gas charging caps.
  # Its supports stand outside the HPU and roller-table envelope.
  for ob in list(b.col.objects):
   if 'CrownOuter' in ob.name or ob.name.startswith('PlatformToeplate'):bpy.data.objects.remove(ob,do_unlink=True)
  box(b,'CrownOuterShortToe',(1.95,4.37,.50),(.025,.14,1.0),BLACK)
  deck(b,'AccumulatorService',1.95,4.35,-2.07,0.0,4.30)
  rail(b,'CrownOuterShort',(1.95,4.3,0),(1.95,4.3,1))
  rail(b,'AccumulatorServiceFront',(1.95,4.3,0),(4.35,4.3,0))
  rail(b,'AccumulatorServiceRear',(1.95,4.3,-2.07),(4.35,4.3,-2.07))
  rail(b,'AccumulatorServiceEnd',(4.35,4.3,-2.07),(4.35,4.3,0))
  # West rear edge beyond the existing deck also needs a guard; west
  # z[-1,0] stays open, providing a full metre into the original landing.
  rail(b,'AccumulatorServiceWest',(1.95,4.3,-2.07),(1.95,4.3,-1.0))
  for xx in [1.95,4.10]:
   for zz in [-2.90,-.55]:
    box(b,'AccumulatorGalleryFoot',(xx,.30,zz),(.20,.08,.18),BLACK)
    box(b,'AccumulatorGalleryPost',(xx,2.25,zz),(.07,3.84,.07),BLACK)
    b.beam('AccumulatorGalleryKnee',(xx,3.92 if zz<-2 else 3.55,zz),(xx,4.14,zz+(.40 if zz<-2 else -.40)),.06,BLACK)
   box(b,'AccumulatorGalleryBeam',(xx,4.14,-1.42),(.11,.18,2.84),BLACK)
 if G==4:
  for ob in list(b.col.objects):
   if ob.type!='MESH':continue
   if ob.name.startswith('Hero_PrestressWire'):
    bpy.data.objects.remove(ob,do_unlink=True);continue
   for v in ob.data.vertices:
    if v.co.z>3.60:v.co.z+=G4_CHAMBER_EXTENSION
  # Tall thermal recirculation chamber above the existing loading oven:
  # its transfer door remains at human/robot height and its roof vent moves
  # with the upper casing. Adds a left-side thermal tower to the HIP cell.
  for ob in list(b.col.objects):
   if ob.type!='MESH' or not ob.name.startswith('Oven'):continue
   upper_roof=ob.name.startswith('OvenRoofBase') and min(v.co.z for v in ob.data.vertices)>2.0
   for v in ob.data.vertices:
    if upper_roof or v.co.z>2.20 or (ob.name.startswith('OvenBack') and v.co.z>2.0):v.co.z+=3.60
  for yy in [2.85,3.85,4.85]:
   g4_panel(b,'ThermalTowerService',(-4.25,yy,-.955),(1.30,.68,.045),blue)
   for xx in [-4.73,-3.77]:
    pipe(b,'ThermalPanelHandle',[(xx,yy-.12,-.92),(xx,yy-.12,-.85),(xx,yy+.12,-.85),(xx,yy+.12,-.92)],.016,BLACK)
  for zz in [-2.25,-1.05]:
   for xx in [-5.08,-3.42]:box(b,'ThermalTowerCorner',(xx,3.97,zz),(.045,3.65,.045),BLACK)
  # Internal partition and fan-backed recirculation path are fixed to the
  # upper chamber, not an additional loading station.
  box(b,'ThermalPlenumPartition',(-4.25,2.18,-1.65),(1.55,.06,.95),BLACK)
  for yy in [2.8,3.6,4.35,5.2]:
   for zz in [-2.08,-1.10]:box(b,'ThermalBaffle',(-4.25,yy,zz),(1.52,.06,.17),STEEL)
  # Roof service access: ladder faces the west wall, stepping directly
  # onto its roof through an open guard gap, not sideways off the rungs.
  for zz in [-2.04,-1.34]:
   box(b,'ThermalAccessRail',(-5.34,3.51,zz),(.045,6.48,.045),BLACK)
   box(b,'ThermalAccessFoot',(-5.34,.30,zz),(.20,.07,.16),BLACK)
   box(b,'ThermalLandingBridge',(-5.20,5.82,zz),(.28,.045,.045),BLACK)
   for yy in [.7,2.1,3.5,4.9]:b.beam('ThermalLadderBracket',(-5.34,yy,zz),(-5.13,yy,zz),.028,BLACK)
  for i in range(22):shaft(b,'ThermalAccessRung',(-5.34,.40+i*.25,-2.04),(-5.34,.40+i*.25,-1.34),.020,BLACK)
  rail(b,'ThermalRoofNorth',(-5.10,5.875,-2.24),(-3.40,5.875,-2.24))
  rail(b,'ThermalRoofSouth',(-5.10,5.875,-1.06),(-3.40,5.875,-1.06))
  rail(b,'ThermalRoofEast',(-3.40,5.875,-2.24),(-3.40,5.875,-1.06))
  rail(b,'ThermalRoofWestA',(-5.10,5.875,-2.24),(-5.10,5.875,-2.04))
  rail(b,'ThermalRoofWestB',(-5.10,5.875,-1.34),(-5.10,5.875,-1.06))
  # Regenerate winding at the original pitch: do not stretch a coil across
  # the extended chamber or leave an unwound band through its middle.
  height=2.54+G4_CHAMBER_EXTENSION
  turns=lod_pick(b,round(height/.0353),round(height/.0668),round(height/.1588))
  samples=lod_pick(b,40,24,12);pts=[]
  for i in range(turns*samples+1):
   aa=i*math.tau/samples;yy=2.51+i/(turns*samples)*height
   pts.append((-.65+.808*math.cos(aa),yy,-.35+.808*math.sin(aa)))
  lean_tube(b,'Hero_PrestressWire',pts,lod_pick(b,.012,.017,.024),lod_pick(b,6,5,4),STEEL)
  # Intermediate guide plates tie the newly longer yoke cheeks into their
  # deep section; winding remains exposed, gas return stays at the lower end.
  for xx in [-1.93,.63]:
   for yy in [4.05,4.85]:
    for zz in [-1.155,.45]:g4_panel(b,'ExtendedYokeInterface',(xx,yy,zz),(.39,.36,.055),blue)
  for yy in [4.1]:
   box(b,'ExtendedDeliveryPipeSeat',(.63,yy,-1.15),(.20,.12,.07),BLACK)
   b.beam('ExtendedDeliveryPipeBracket',(.63,yy,-1.15),(1.15,yy,-1.4),.035,BLACK)
   ring(b,'ExtendedDeliveryPipeClamp',(1.15,yy,-1.4),'y',.05,.04,BLACK)

def legibility_finishes(b):
 for ob in list(b.col.objects):
  if ob.type!='MESH':continue
  paving=ob.name.startswith(('Foundation','Workshop_Flagstone','StonePaving')) or (G<3 and any(m.get('token')=='Local_FineConcrete' for m in ob.data.materials if m))
  plate=G>=3 and ob.name.startswith('Floor_AntislipPlate')
  panel=G==2 and ob.name.startswith('Column_RecessWeb')
  cabinet=G==2 and any(m==cabinet_grey for m in ob.data.materials)
  if cabinet:
   for slot in ob.material_slots:slot.material=G2_CABINET
  if paving or plate or panel:
   for slot in ob.material_slots:slot.material=PAVING if paving else PLATE
   industrial_finishes.concrete_uv(ob)
