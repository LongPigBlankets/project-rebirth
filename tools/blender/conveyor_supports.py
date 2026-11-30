"""Reusable ground-anchored conveyor trestles. Coordinates are Godot metres."""
import math

def add_supports(b,grade,height,outer,M):
    timber=grade==1;frame=M['wood'] if timber else M['steel'] if grade==2 else M['alloy']
    brace=M['iron'] if timber else M['alloy'];width=.22 if timber or grade==4 else .18
    bottom=.06;top=height-.31;zs=[-1.38,1.38]
    # Deep longitudinal bearers connect the bed frame to all four posts,
    # outside the return-belt envelope.
    for sign in [-1,1]:
        x=sign*outer
        b.box('Elevated_longitudinal_girder',(x,height-.375,0),(.13,.27,3.82),frame)
        for z in zs:
            b.box('Elevated_base_plate',(x,.03,z),(.40,.06,.42),M['iron'] if timber else M['alloy'])
            if grade==2:
                # Fabricated I-section, with visible web and flanges.
                b.box('Elevated_column_web',(x,(bottom+top)/2,z),(.06,top-bottom,.19),frame)
                for dz in [-.10,.10]:b.box('Elevated_column_flange',(x,(bottom+top)/2,z+dz),(.20,top-bottom,.035),frame)
            else:
                b.box('Elevated_column',(x,(bottom+top)/2,z),(width,top-bottom,width),frame)
            b.box('Elevated_bearing_plate',(x,top-.01,z),(.26,.045,.30),brace)
            if timber:
                for y in [.15,top-.15]:b.box('Timber_column_iron_collar',(x,y,z),(.235,.10,.235),M['iron'])
            if grade>=3:
                b.box('Column_orange_identity_band',(x,top-.32,z),(width+.008,.09,width+.008),M['orange'])
            if grade==4:
                b.box('Column_satin_face',(x+sign*(width/2+.005),(bottom+top)/2,z),(.012,top-bottom-.20,.135),M['sheet'])
            if b.lod!='far':
                for dx in [-.14,.14]:
                    for dz in [-.15,.15]:b.cyl('Foundation_anchor_bolt',(x+dx,.08,z+dz),.017,.04,M['steel'])
    # Braced bays no taller than 2m. These are support structures, not a
    # promised road/rail clearance envelope beneath the carrying plane.
    count=max(1,math.ceil((top-.22)/2));levels=[.19+(top-.19)*i/count for i in range(count+1)]
    for y in levels[1:-1]:
        for sign in [-1,1]:b.box('Side_bay_tie',(sign*outer,y,0),(.10,.09,2.76),frame)
    for z in zs:
        # Keep transverse girders below the return belt and bearing hangers.
        b.box('Elevated_transverse_head',(0,height-.44,z),(2*outer+.20,.12,.18),frame)
        for lo,hi in zip(levels,levels[1:]):
            for sign in [-1,1]:
                # Crossing straps use separate parallel planes, with a joining
                # pack at the middle; no coincident interpenetrating diagonals.
                plane=z+sign*.028
                b.beam('End_bay_cross_brace',(-sign*outer,lo,plane),(sign*outer,hi,plane),.045 if timber else .035,brace,depth=.023)
            if b.lod=='near':b.box('Cross_brace_spacer',(0,(lo+hi)/2,z),(.08,.08,.075),brace)
    for sign in [-1,1]:
        for lo,hi in zip(levels,levels[1:]):
            for direction in [-1,1]:
                x=sign*(outer+.12)+direction*.016
                b.beam('Longitudinal_bay_cross_brace',(x,lo,-direction*1.38),(x,hi,direction*1.38),.06 if timber else .045,brace,depth=.025)
            if b.lod=='near':b.box('Side_brace_spacer',(sign*(outer+.12),(lo+hi)/2,0),(.065,.10,.10),brace)
            for z in zs:
                for y in [lo,hi]:b.box('Side_brace_column_lug',(sign*(outer+.075),y,z),(.14,.09,.10),brace)
    if grade>=3:
        for sign in [-1,1]:
            for z in zs:
                # Substantial diagonal knees under the deck, following G4's
                # stronger bracket language without entering the belt return.
                b.beam('Upper_triangle_knee',(sign*outer,top-.42,z),(sign*outer,top-.12,z-math.copysign(.48,z)),.09 if grade==4 else .065,frame)
