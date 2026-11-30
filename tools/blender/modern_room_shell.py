"""Shared modern 4x4m workshop room shell from approved Mechanical G2 v4."""
from vaulted_rooflight import build as rooflight
def build(b,steel,polish,dark,sheet,paint,enamel,glass):
 B=b.box
 # Modern independent steel shell. Entire test-rig side stays open.
 b.group='RoomShell'
 for x in [-1.86,1.86]:
  for z in [.18,3.78]:
   B('Portal_foot',(x,.34,z),(.24,.08,.24),steel)
   B('Portal_column',(x,1.72,z),(.14,2.76,.14),dark)
   b.beam('Portal_knee',(x,2.62,z),(x,3.08,z+(.40 if z<2 else -.40)),.07,steel)
  B('Portal_eave',(x,3.10,1.98),(.16,.18,3.80),dark)
 for z in [.18,3.78]:B('Portal_crossbeam',(0,3.10,z),(3.74,.18,.16),dark)
 # Right side insulated panels and ribbon windows, framed individually.
 for z in [.80,1.98,3.16]:
  B('Wall_lower_panel',(1.87,1.12,z),(.08,1.52,1.12),enamel)
  B('Wall_window',(1.87,2.29,z),(.025,.72,1.12),glass)
  B('Wall_upper_panel',(1.87,2.84,z),(.08,.30,1.12),sheet)
  for y in [1.90,2.68]:B('Wall_window_rail',(1.85,y,z),(.10,.045,1.12),steel)
  B('Wall_mullion',(1.85,1.68,z+.58),(.10,2.62,.04),steel)
 # Real rear doorway and open front service entry, fixed to G1 dimensions.
 for x in [-1.42,1.42]:
  B('Rear_panel',(x,1.70,.12),(.94,2.78,.08),sheet)
  B('Front_door_leaf',(x,1.57,3.83),(.80,2.44,.065),sheet)
  B('Front_door_inset',(x,1.52,3.87),(.66,1.86,.018),enamel)
  B('Front_door_window',(x,2.30,3.885),(.50,.45,.012),glass)
  B('Door_handle',(x+(.27 if x<0 else -.27),1.42,3.92),(.026,.22,.03),polish)
 for x in [-.87,.87]:B('Rear_door_jamb',(x,1.49,.10),(.14,2.38,.16),dark)
 B('Rear_header',(0,2.81,.12),(1.60,.52,.10),sheet)
 B('Front_slider_track',(0,2.85,3.88),(3.72,.07,.06),steel)
 B('Category_header',(0,3.04,3.90),(3.72,.21,.07),paint)
 # Split roof deck leaves an actual central rooflight opening.
 b.group='Roof'
 for z in [.53,3.41]:B('Roof_deck_end',(0,3.22,z),(3.94,.09,.98),sheet)
 for x in [-1.66,1.66]:B('Roof_deck_side',(x,3.22,1.97),(.62,.09,1.90),sheet)
 # Curved light spans x; aperture z1.02..2.92, x-1.35..1.35.
 rooflight(b,-1.35,1.35,1.97,.95,.14,3.265,0,steel,glass)
 for x in [-1.95,1.95]:B('Roof_edge',(x,3.27,1.97),(.05,.13,3.94),dark)
 for z in [.03,3.91]:B('Roof_edge',(0,3.27,z),(3.86,.13,.05),dark)
 for x in [-1.56,1.56]:
  for z in [.55,3.39]:B('Roof_seam',(x,3.28,z),(.024,.04,.95),steel)
