"""Fresh machine-tool ladder builder for the Dream comparison trial.

Geometry is authored in Godot metres (X east, Y up, Z south). The authoritative
candidate contract, material tokens, port fittings, LOD/export checks and source
recording come from candidate_kit.py. This file contains no legacy machine-tool
builder geometry.
"""
from pathlib import Path
import math
import sys

project = sys.argv[sys.argv.index('--project') + 1]
exec(compile(Path(project, 'tools/blender/candidate_kit.py').read_text(),
             'candidate_kit', 'exec'))

MACHINE = paint('MachinePaint')
LEATHER = paint('Leather')
WATER = paint('Water')
CASING = paint('CasingGrey')
AIR = paint('AirBand')


def box(b, name, p, size, material=iron, bevel=.018):
    return b.box(name, p, size, material, bevel=bevel)


def open_tray(b, name, center, size, material=iron, wall=.045):
    """Grounded open-top rectangular tray with a real interior."""
    x, y, z = center
    sx, sy, sz = size
    box(b, name + '_bed', (x, y - sy / 2 + wall / 2, z),
        (sx, wall, sz), material, .008)
    box(b, name + '_north', (x, y, z - sz / 2 + wall / 2),
        (sx, sy, wall), material, .008)
    box(b, name + '_south', (x, y, z + sz / 2 - wall / 2),
        (sx, sy, wall), material, .008)
    box(b, name + '_west', (x - sx / 2 + wall / 2, y, z),
        (wall, sy, sz), material, .008)
    box(b, name + '_east', (x + sx / 2 - wall / 2, y, z),
        (wall, sy, sz), material, .008)


def frustum(b, name, center, lower, upper, height, material=iron, open_top=True):
    """Four-sided hopper/frustum; dimensions are X/Z pairs."""
    x, y, z = center
    lx, lz = lower
    ux, uz = upper
    y0, y1 = y - height / 2, y + height / 2
    points = [
        (x-lx/2, y0, z-lz/2), (x+lx/2, y0, z-lz/2),
        (x+lx/2, y0, z+lz/2), (x-lx/2, y0, z+lz/2),
        (x-ux/2, y1, z-uz/2), (x+ux/2, y1, z-uz/2),
        (x+ux/2, y1, z+uz/2), (x-ux/2, y1, z+uz/2),
    ]
    faces = [(0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7), (3,2,1,0)]
    if not open_top:
        faces.append((4,5,6,7))
    return surface(b, name, points, faces, material)


def arc_shell(b, name, center, axis, inner, outer, width, start, end,
              material=blue):
    """Rectangular-section cylindrical segment used for honest curved guards."""
    count = lod_pick(b, 14, 9, 5)
    c = Vector(center)
    along = AXES[axis]
    u, v = circle_frame(axis)
    points = []
    for side in (-width/2, width/2):
        for radius in (inner, outer):
            for i in range(count + 1):
                angle = start + (end - start) * i / count
                points.append(tuple(c + along*side +
                                    (u*math.cos(angle)+v*math.sin(angle))*radius))
    n = count + 1
    faces = []
    for i in range(count):
        j = i + 1
        faces += [
            (i, j, n+j, n+i),
            (2*n+i, 3*n+i, 3*n+j, 2*n+j),
            (i, 2*n+i, 2*n+j, j),
            (n+i, n+j, 3*n+j, 3*n+i),
        ]
    faces += [(0,n,3*n,2*n), (count,2*n+count,3*n+count,n+count)]
    return surface(b, name, points, faces, material)


def roller_table(b, name, x0, x1, z=0.0, width=.78):
    """Gravity roller bed with trestles; the kit supplies the edge fitting."""
    lo, hi = sorted((x0, x1))
    box(b, name + '_rail_n', ((lo+hi)/2, .76, z-width/2),
        (hi-lo, .14, .10), iron, .01)
    box(b, name + '_rail_s', ((lo+hi)/2, .76, z+width/2),
        (hi-lo, .14, .10), iron, .01)
    count = {'near': 13, 'medium': 8, 'far': 4}[b.lod]
    for i in range(count):
        x = lo + (i+.5)*(hi-lo)/count
        b.cyl(name + '_roller', (x, .81, z), .052, width-.09, iron,
              axis='z', n=lod_pick(b, 12, 8, 6))
    legs = [lo+.18, hi-.18] if hi-lo > 1.1 else [(lo+hi)/2]
    for x in legs:
        for zz in (-width*.38, width*.38):
            column(b, name + '_trestle', x, z+zz, .15, .70, .085, iron)


def cast_machine_foot(b, name, x, z, top=.70, width=.46, depth=.54):
    """Tapered cast leg: broad at floor, narrow below a machine bed."""
    frustum(b, name, (x, (.30+top)/2, z),
            (width, depth), (width*.70, depth*.72), top-.30, iron, False)
    box(b, name + '_sole', (x, .32, z), (width+.16, .10, depth+.16), iron, .018)


def pulley(b, name, center, axis, radius, width, material=iron):
    annulus(b, name + '_rim', center, axis, radius*.78, radius, width, material)
    b.cyl(name + '_hub', center, radius*.22, width*1.12, material,
          axis=axis, n=lod_pick(b, 16, 10, 8))
    for p in circle_points(center, axis, radius*.67, 6):
        b.beam(name + '_spoke', center, p, max(.035, radius*.075), material)


def g1_pad_and_handling(b):
    box(b, 'Pad_concrete', (0, .15, 0), (9.60, .30, 5.60), concrete, .025)
    roller_table(b, 'StockIn', port_back('stock_in')[0], -2.55, 0)
    roller_table(b, 'ProductOut', 2.55, port_back('product_out')[0], 0)
    box(b, 'Stillage_frame', (3.42, .38, .82), (1.10, .12, .70), wood, .012)
    for x in (3.05, 3.42, 3.79):
        box(b, 'Stillage_part', (x, .52, .82), (.23, .16, .48), iron, .012)


def g1_lathe(b):
    for x in (-1.35, .95):
        box(b, 'Lathe_brick_plinth', (x, .38, .66), (.88, .46, .92), brick, .018)
        cast_machine_foot(b, 'Lathe_cast_foot', x, .66, .73, .48, .58)
    box(b, 'Hero_Lathe_bed_spine', (-.25, .76, .66), (3.40, .20, .58), iron, .045)
    for z in (.47, .85):
        box(b, 'Hero_Lathe_way', (-.25, .885, z), (3.40, .075, .10), MACHINE, .014)
    box(b, 'Hero_Lathe_gap_recess', (-1.02, .845, .66), (.45, .08, .38), dark, .008)
    box(b, 'Hero_Headstock_base', (-1.52, .98, .66), (.72, .54, .70), MACHINE, .075)
    box(b, 'Hero_Headstock_cap', (-1.52, 1.25, .66), (.58, .26, .58), MACHINE, .075)
    b.cyl('Hero_Headstock_bearing', (-1.12, 1.125, .66), .25, .18, iron,
          axis='x', n=lod_pick(b, 24, 16, 10))
    arc_shell(b, 'Hero_ChangeGear_cover', (-1.82, .92, .90), 'x', .30, .35,
              .12, 0, math.pi, MACHINE)

    def spindle():
        shaft(b, 'Hero_Lathe_spindle', (-2.25,1.125,.66), (-.82,1.125,.66), .07, iron)
        for i, radius in enumerate((.32, .27, .22, .17)):
            b.cyl('Hero_Cone_step_%d'%i, (-2.06+i*.11,1.125,.66), radius,
                  .11, iron, axis='x', n=lod_pick(b, 24, 16, 10))
        b.cyl('Hero_Chuck_body', (-.91,1.125,.66), .23, .18, iron,
              axis='x', n=lod_pick(b, 24, 16, 10))
        if b.lod != 'far':
            for i in range(3):
                t = i*math.tau/3
                box(b, 'Hero_Chuck_jaw', (-.79,1.125+.12*math.cos(t),.66+.12*math.sin(t)),
                    (.16,.07,.07), iron, .008)
    moving(b, 'LatheSpindle', (-1.30, 1.125, .66), spindle)

    def saddle():
        box(b, 'Hero_Saddle', (.10,.96,.66), (.42,.16,.64), MACHINE, .035)
        box(b, 'Hero_Apron', (.10,.79,.99), (.38,.34,.12), MACHINE, .025)
        box(b, 'Hero_CrossSlide', (.10,1.08,.66), (.36,.12,.42), iron, .025)
        box(b, 'Hero_Compound', (.10,1.18,.62), (.26,.11,.24), MACHINE, .025)
        box(b, 'Hero_Toolpost', (.10,1.31,.62), (.16,.18,.16), iron, .018)
        handwheel(b, 'Hero_Apron_handwheel', (.31,.86,1.08), 'x', .13, iron)
        # The cutting nozzle and its terminal fitting travel with the saddle;
        # the fixed supply ends in the rear energy-chain trough below.
        pipe(b, 'Hero_Moving_lathe_swan', [(.10,1.08,.96),(.10,1.52,1.05),
                                            (.10,1.43,.75)], .025, brass)
        b.cyl('Hero_Moving_coolant_coupler',(.10,1.07,.99),.045,.08,iron,
              axis='z',n=lod_pick(b,12,8,6))
        if b.lod == 'near':
            handwheel(b, 'Hero_Cross_handwheel', (.10,1.08,1.00), 'z', .10, iron)
    moving(b, 'LatheSaddle', (.10, .85, .66), saddle)

    box(b, 'Hero_Tailstock_foot', (1.18,.98,.66), (.48,.22,.56), MACHINE, .04)
    b.cyl('Hero_Tailstock_barrel', (1.18,1.125,.66), .17, .50, MACHINE,
          axis='x', n=lod_pick(b, 20, 14, 8))
    b.cyl('Hero_Tailstock_quill', (.96,1.125,.66), .07, .20, iron,
          axis='x', n=lod_pick(b, 14, 10, 8))
    handwheel(b, 'Hero_Tailstock_wheel', (1.48,1.125,.66), 'x', .16, iron)
    shaft(b, 'Hero_Leadscrew', (-1.88,.72,1.02), (1.42,.72,1.02), .035, iron)
    for x in (-1.88, 1.42):
        box(b, 'Hero_Leadscrew_bearing', (x,.72,1.02), (.13,.20,.15), iron, .012)
    b.cyl('Accent_01_Index_plate', (-1.51,1.27,1.02), .11, .025, brass,
          axis='z', n=lod_pick(b, 16, 10, 8))
    for x in (-1.70, -1.34):
        b.cyl('Accent_01_Oil_cup', (x,1.48,.66), .045, .11, brass,
              axis='y', n=lod_pick(b, 12, 8, 6))
    if b.lod == 'near':
        for x in (-.65, .55):
            box(b, 'Envelope_LatheSaddle_limit', (x,1.05,.66),
                (.035,.70,.84), iron, .002)


def g1_drill_and_marking(b):
    x, column_z, quill_z = 1.48, -.76, -.12
    box(b, 'Drill_brick_plinth', (x,.38,column_z), (.88,.46,.88), brick, .018)
    box(b, 'Drill_base', (x,.67,column_z), (.78,.18,.82), iron, .04)
    b.cyl('Drill_column', (x,1.58,column_z), .13, 1.82, iron,
          axis='y', n=lod_pick(b, 20, 14, 8))
    box(b, 'Drill_head', (x,2.22,-.54), (.68,.46,.72), MACHINE, .075)
    b.cyl('Drill_table', (x,1.02,quill_z), .43, .10, iron,
          axis='y', n=lod_pick(b, 24, 16, 10))
    box(b, 'Drill_vice_base', (x,1.13,quill_z), (.42,.10,.34), iron, .018)
    for zz in (quill_z-.14,quill_z+.14):
        box(b, 'Drill_vice_jaw', (x,1.22,zz), (.34,.18,.06), iron, .010)
    b.cyl('Drill_sacrificial_workpiece',(x,1.245,quill_z),.075,.15,iron,
          axis='y',n=lod_pick(b,16,10,8))
    def spindle():
        b.cyl('Drill_quill', (x,1.98,quill_z), .075, .42, iron,
              axis='y', n=lod_pick(b, 16, 12, 8))
        b.cyl('Drill_chuck', (x,1.72,quill_z), .105, .14, iron,
              axis='y', n=lod_pick(b, 16, 10, 8))
        b.cyl('Drill_bit', (x,1.55,quill_z), .026, .20, iron,
              axis='y', n=8)
    moving(b, 'DrillSpindle', (x,1.60,quill_z), spindle)
    b.cyl('Drill_feed_hub', (1.84,2.18,-.50), .09, .12, iron,
          axis='x', n=12)
    for t in (-.75, .05, .85):
        b.beam('Drill_feed_lever', (1.88,2.18,-.50),
               (1.88,2.18+.36*math.sin(t),-.50+.36*math.cos(t)), .025, iron)
    box(b, 'Marking_table_top', (3.25,.92,-1.10), (1.55,.12,.86), iron, .018)
    for xx in (2.62,3.88):
        for zz in (-1.42,-.78):
            column(b, 'Marking_table_leg', xx, zz, .15, .86, .075, iron)
    box(b, 'Marking_angle_plate', (3.58,1.18,-1.14), (.34,.44,.12), iron, .012)
    box(b, 'Marking_vee_block', (2.92,1.04,-1.08), (.32,.14,.20), iron, .012)


def g1_line_drive(b):
    z = -1.50
    for x in (-3.40, 2.60):
        box(b, 'LineShaft_post_foot', (x,.36,z), (.58,.22,.58), iron, .025)
        b.cyl('LineShaft_post', (x,1.82,z), .10, 2.92, iron,
              axis='y', n=lod_pick(b, 16, 12, 8))
        box(b, 'LineShaft_bearing', (x,3.20,z), (.44,.40,.40), iron, .045)
        b.cyl('Accent_02_Line_oil_cup', (x,3.49,z), .045, .11, brass,
              axis='y', n=lod_pick(b, 12, 8, 6))
    mech = port_back('mechanical_in')
    shaft(b, 'Mechanical_input_shaft', mech, (0,1.05,-2.48), .085, iron)
    box(b, 'Mechanical_bevel_box_low', (0,1.05,-2.38), (.48,.46,.48), iron, .045)
    shaft(b, 'Mechanical_vertical_shaft', (0,1.20,-2.38), (0,3.02,-2.38), .065, iron)
    box(b, 'Mechanical_bevel_box_high', (0,3.20,-2.38), (.44,.44,.44), iron, .045)
    shaft(b, 'Mechanical_top_link', (0,3.20,-2.20), (0,3.20,z), .075, iron)
    def line_shaft():
        shaft(b, 'LineShaft_main', (-3.40,3.20,z), (2.60,3.20,z), .072, iron)
        pulley(b, 'LineShaft_lathe_pulley', (-1.98,3.20,z), 'x', .34, .22, iron)
        pulley(b, 'LineShaft_drill_pulley', (1.48,3.20,z), 'x', .29, .20, iron)
        pulley(b, 'LineShaft_swarf_pulley', (2.02,3.20,z), 'x', .22, .16, iron)
    moving(b, 'LineShaft', (-.40,3.20,z), line_shaft)
    belt(b, 'Lathe_drive_belt', (-1.98,3.20,z), .34,
         (-1.98,1.125,.66), .32, 'x', .14, .014, LEATHER)
    belt(b, 'Drill_drive_belt', (1.48,3.20,z), .29,
         (1.48,2.22,-.54), .22, 'x', .13, .014, LEATHER)
    arc_shell(b, 'Guard_Line_lathe_hood', (-1.98,3.20,z), 'x', .39,.46,.34,
              0, math.pi, blue)
    arc_shell(b, 'Guard_Line_drill_hood', (1.48,3.20,z), 'x', .34,.41,.31,
              0, math.pi, blue)
    arc_shell(b, 'Guard_Line_swarf_hood', (2.02,3.20,z), 'x', .27,.33,.25,
              0, math.pi, blue)
    for name, x, z0, y0 in (
        ('Lathe',-1.98,.66,1.55), ('Drill',1.48,-.54,2.35)):
        b.beam('Guard_%s_belt_back'%name, (x-.12,y0,z0), (x-.12,3.20,z), .08, blue)
        b.beam('Guard_%s_belt_front'%name, (x+.12,y0,z0), (x+.12,3.20,z), .08, blue)


def g1_coolant_and_swarf(b):
    coolant = port_back('coolant_in')
    pipe(b, 'Coolant_feed', [coolant, (-2,.65,2.45), (-1.15,.65,2.05),
                             (-.88,.62,1.45)], .055, iron)
    open_tray(b, 'Coolant_tank', (-.35,.45,1.35), (1.20,.58,.62), iron)
    box(b, 'Coolant_water', (-.35,.66,1.35), (1.02,.025,.44), WATER, .004)
    box(b, 'Coolant_strainer', (-.83,.70,1.35), (.18,.12,.30), iron, .008)
    b.cyl('Coolant_hand_pump', (-.10,.88,1.53), .075, .43, iron,
          axis='y', n=lod_pick(b, 14, 10, 8))
    handwheel(b, 'Accent_02_Pump_cock', (-.10,1.10,1.63), 'z', .09, brass)
    open_tray(b, 'Coolant_energy_chain_trough',(-.15,.84,1.26),(1.75,.14,.16),iron,.025)
    pipe(b, 'Coolant_lathe_fixed_supply', [(-.10,1.05,1.52),(-.15,1.02,1.34),
                                            (-.15,.90,1.26)], .025, brass)
    pipe(b, 'Coolant_drill_swan', [(-.10,1.05,1.52), (.65,1.25,.10),
                                   (1.48,1.50,-.12)], .022, brass)
    open_tray(b, 'Lathe_swarf_tray', (-.25,.54,.76), (2.95,.18,.86), iron)
    open_tray(b, 'Drill_swarf_tray', (1.48,.64,-.12), (.84,.16,.74), iron)
    frustum(b, 'Swarf_low_hopper', (1.45,.49,.95), (.34,.34), (.90,.76),
            .56, iron, True)
    lift_lo = (1.58,.52,1.12)
    lift_hi = (1.92,1.38,1.92)
    b.beam('Swarf_lift_housing', lift_lo, lift_hi, .34, iron)
    shaft(b, 'Secondary_Swarf_auger', lift_lo, lift_hi, .055, iron)
    for p in (lift_lo, lift_hi):
        box(b, 'Swarf_lift_support', (p[0],p[1]/2,p[2]), (.16,p[1],.20), iron, .008)
    frustum(b, 'Swarf_elevated_hopper', (1.96,1.26,2.05),
            (.34,.30), (.72,.66), .48, iron, True)
    zline = -1.50
    pulley(b, 'Secondary_Swarf_counter_pulley', (2.02,1.48,zline), 'x', .22,.16, iron)
    belt(b, 'Swarf_drive_belt', (2.02,3.20,zline), .22,
         (2.02,1.48,zline), .22, 'x', .11, .012, LEATHER)
    b.beam('Swarf_countershaft_support', (2.02,.30,zline), (2.02,1.48,zline), .12, iron)
    shaft(b, 'Secondary_Swarf_countershaft', (2.02,1.48,zline),
          (2.02,1.48,1.80), .055, iron)
    box(b, 'Swarf_drive_bevel_box', (2.02,1.48,1.84), (.34,.34,.34), iron, .035)
    b.beam('Guard_Swarf_drive_back', (1.91,1.36,zline), (1.91,3.20,zline), .075, blue)
    b.beam('Guard_Swarf_drive_front', (2.13,1.36,zline), (2.13,3.20,zline), .075, blue)
    swarf = port_back('swarf_out')
    b.beam('Swarf_final_chute', (1.96,1.22,2.10), swarf, .42, iron)
    box(b, 'Swarf_slide_gate', (swarf[0],swarf[1]+.16,swarf[2]-.10),
        (.54,.10,.18), iron, .012)


def g1_tools_and_access(b):
    box(b, 'ToolRack_frame', (-3.85,.92,2.35), (1.80,.10,.40), wood, .012)
    for x in (-4.62,-3.08):
        column(b, 'ToolRack_post', x, 2.35, .15, 1.62, .065, iron)
    for y in (.58,1.05,1.50):
        box(b, 'ToolRack_shelf', (-3.85,y,2.35), (1.80,.075,.40), wood, .008)
    if b.lod != 'far':
        for i in range(7 if b.lod=='near' else 4):
            b.cyl('ToolRack_tool', (-4.48+i*.21,1.22,2.34), .025, .36, iron,
                  axis='y', n=6)
    b.cyl('Grindstone_wheel', (-2.72,.72,2.10), .25, .12, refractory,
          axis='z', n=lod_pick(b, 24, 16, 10))
    for x in (-2.90,-2.54):
        b.beam('Grindstone_leg', (x,.20,2.10), (x,.70,2.10), .055, iron)


def build_g1(b):
    g1_pad_and_handling(b)
    g1_lathe(b)
    g1_drill_and_marking(b)
    g1_line_drive(b)
    g1_coolant_and_swarf(b)
    g1_tools_and_access(b)


def g2_pad_and_handling(b):
    box(b, 'Pad_concrete', (0,.15,0), (9.60,.30,5.60), concrete, .025)
    roller_table(b, 'StockIn', port_back('stock_in')[0], -2.55, 0)
    roller_table(b, 'ProductOut', 2.55, port_back('product_out')[0], 0)
    for x,z,sx,sz in ((-.40,.02,1.25,1.25),(1.70,.55,1.70,1.05)):
        box(b, 'Machine_grouted_plinth', (x,.38,z), (sx,.46,sz), concrete, .025)
    box(b, 'Steel_stillage', (3.30,.42,.85), (1.05,.14,.68), iron, .012)
    for x in (2.98,3.30,3.62):
        box(b, 'Steel_stillage_part', (x,.57,.85), (.22,.16,.44), iron, .012)


def g2_mill(b):
    x,z = -.40,.02
    # Wide, visibly cast column and a narrower neck avoid a generic cabinet read.
    frustum(b, 'Hero_Mill_column_cast', (x,1.38,z-.46),
            (1.02,.90), (.82,.68), 2.05, MACHINE, False)
    box(b, 'Hero_Mill_column_sole', (x,.62,z-.46), (1.20,.16,1.02), iron, .04)
    box(b, 'Hero_Mill_knee', (x,.87,z+.05), (.80,.52,.62), MACHINE, .06)
    box(b, 'Hero_Mill_saddle', (x,1.02,z+.17), (.98,.16,.52), iron, .035)

    def table():
        box(b, 'Hero_Mill_table', (x,1.10,z+.18), (1.30,.14,.32), MACHINE, .025)
        for zz in (z+.10,z+.18,z+.26):
            box(b, 'Hero_Mill_T_slot', (x,1.18,zz), (1.18,.025,.025), dark, .003)
        # A true dividing-head and tailstock set establishes the job-holding story.
        box(b, 'Hero_Dividing_head', (x-.55,1.28,z+.42), (.18,.30,.24), iron, .04)
        b.cyl('Hero_Dividing_spindle', (x-.65,1.34,z+.34), .075,.12,iron,
              axis='x', n=lod_pick(b,20,14,8))
        b.cyl('Hero_Dividing_plate', (x-.54,1.31,z+.55), .10,.025,brass,
              axis='z', n=lod_pick(b,18,12,8))
        frustum(b, 'Hero_Dividing_tailstock', (x+.50,1.27,z+.42),
                (.20,.24),(.12,.14),.28,iron,False)
        shaft(b,'Hero_Mill_workpiece',(x-.26,1.34,z+.34),(x+.38,1.34,z+.34),.055,iron)
    moving(b, 'MillTable', (x,1.05,z+.18), table)

    box(b, 'Hero_Mill_overarm', (x,2.18,z+.10), (1.12,.18,.24), iron, .045)
    for xx in (x-.34,x+.34):
        annulus(b,'Hero_Arbor_support_bearing',(xx,1.45,z+.10),'x',.075,.14,.12,iron)
        box(b,'Hero_Arbor_support_stem',(xx,1.82,z-.02),(.12,.62,.12),iron,.018)

    def arbor():
        shaft(b, 'Hero_Mill_arbor', (x-.58,1.45,z+.10),(x+.58,1.45,z+.10),.050,iron)
        b.cyl('Hero_Slab_cutter', (x,1.45,z+.10), .20,.10,iron,
              axis='x',n=lod_pick(b,28,18,10))
        for xx in (x-.18,x+.18):
            b.cyl('Hero_Arbor_collar', (xx,1.45,z+.10), .085,.08,brass,
                  axis='x',n=lod_pick(b,16,10,8))
    moving(b, 'MillArbor', (x,1.45,z+.10), arbor)
    arc_shell(b, 'Guard_Mill_cutter', (x,1.45,z+.10), 'x', .24,.29,.48,
              0,math.pi,blue)
    if b.lod!='far':
        handwheel(b, 'Hero_Mill_table_wheel', (x+.73,1.10,z+.18),'x',.16,iron)
        handwheel(b, 'Hero_Mill_knee_wheel', (x-.46,.92,z+.43),'z',.15,iron)
    pulley(b, 'Hero_Mill_cone', (x,1.82,z-.82),'x',.25,.24,iron)
    box(b, 'Accent_01_Mill_junction', (x-.54,1.35,z-.89), (.24,.34,.10),
        cabinet_grey,.015)


def g2_shaper_and_bench(b):
    x,z = 1.72,.52
    frustum(b, 'Shaper_cast_body', (x,.93,z), (1.50,.84),(1.22,.70),1.18,
            MACHINE,False)
    box(b, 'Shaper_column_cap', (x,1.48,z), (1.20,.18,.68), iron, .045)
    b.cyl('Shaper_rocker_boss', (x-.52,.88,z-.38), .19,.12,iron,
          axis='z',n=lod_pick(b,20,14,8))
    def ram():
        box(b, 'Shaper_ram', (x-.57,1.58,z), (1.30,.26,.30), iron, .055)
        box(b, 'Shaper_clapper', (x+.10,1.52,z), (.18,.28,.22), MACHINE, .025)
        b.cyl('Shaper_tool', (x+.13,1.35,z), .026,.18,iron,axis='y',n=8)
    moving(b, 'ShaperRam', (x-.52,.85,z), ram)
    box(b, 'Shaper_cross_slide', (x+.65,1.01,z), (.56,.18,.62), iron, .025)
    box(b, 'Shaper_table', (x+.65,1.12,z), (.52,.12,.58), MACHINE, .018)
    box(b, 'Shaper_vice_base', (x+.65,1.17,z), (.42,.10,.42), iron, .018)
    for zz in (z-.18,z+.18):
        box(b,'Shaper_vice_jaw',(x+.65,1.31,zz),(.38,.18,.06),iron,.010)
    box(b,'Shaper_workpiece',(x+.58,1.34,z),(.12,.18,.18),iron,.008)
    if b.lod!='far':
        handwheel(b, 'Shaper_feed_wheel', (x+.86,1.00,z+.34),'z',.14,iron)
    pulley(b, 'Shaper_drive_pulley', (x-.35,1.55,z-.46),'x',.24,.22,iron)

    box(b, 'Vice_bench_top', (.52,.92,1.83), (1.78,.14,.62), iron, .018)
    for xx in (-.22,1.26):
        for zz in (1.58,2.08):
            column(b, 'Vice_bench_leg', xx,zz,.15,.84,.07,iron)
    for xx in (.12,.92):
        box(b, 'Vice_bench_vice', (xx,1.08,1.83), (.34,.20,.30), iron, .018)


def g2_line_drive(b):
    z=-1.95
    for x in (-3.40,2.60):
        box(b,'LineShaft_post_foot',(x,.36,z),(.58,.22,.58),iron,.025)
        b.cyl('LineShaft_post',(x,1.82,z),.10,2.92,iron,axis='y',
              n=lod_pick(b,16,12,8))
        box(b,'LineShaft_bearing',(x,3.20,z),(.44,.40,.40),iron,.045)
    mech=port_back('mechanical_in')
    shaft(b,'Mechanical_input_shaft',mech,(0,1.05,-2.48),.085,iron)
    box(b,'Mechanical_bevel_box_low',(0,1.05,-2.38),(.48,.46,.48),iron,.045)
    shaft(b,'Mechanical_vertical_shaft',(0,1.20,-2.38),(0,3.02,-2.38),.065,iron)
    box(b,'Mechanical_bevel_box_high',(0,3.20,-2.38),(.44,.44,.44),iron,.045)
    shaft(b,'Mechanical_top_link',(0,3.20,-2.20),(0,3.20,z),.075,iron)
    def line():
        shaft(b,'LineShaft_main',(-3.40,3.20,z),(2.60,3.20,z),.072,iron)
        pulley(b,'LineShaft_mill_pulley',(-.40,3.20,z),'x',.30,.22,iron)
        pulley(b,'LineShaft_shaper_pulley',(1.72,3.20,z),'x',.28,.22,iron)
        pulley(b,'LineShaft_lift_pulley',(2.25,3.20,z),'x',.20,.16,iron)
    moving(b,'LineShaft',(-.40,3.20,z),line)
    # Countershafts lower the belt angle and retain visible fast-and-loose drive logic.
    for label,x,target_z in (('Mill',-.40,-.82),('Shaper',1.72,.06)):
        pulley(b,label+'_counter_pulley',(x,2.60,z),'x',.25,.24,iron)
        shaft(b,label+'_countershaft',(x-.34,2.60,z),(x+.34,2.60,z),.055,iron)
        belt(b,label+'_upper_belt',(x,3.20,z),.29,(x,2.60,z),.25,'x',.14,.014,LEATHER)
        belt(b,label+'_machine_belt',(x,2.60,z),.25,(x,1.60,target_z),.24,
             'x',.14,.014,LEATHER)
        arc_shell(b,'Guard_'+label+'_shaft_hood',(x,3.20,z),'x',.35,.44,.46,
                  0,math.pi,blue)
        arc_shell(b,'Guard_'+label+'_counter_hood',(x,2.60,z),'x',.30,.38,.42,
                  0,math.pi,blue)
        b.beam('Guard_'+label+'_belt_west',(x-.12,1.60,target_z),(x-.12,2.60,z),.075,blue)
        b.beam('Guard_'+label+'_belt_east',(x+.12,1.60,target_z),(x+.12,2.60,z),.075,blue)


def g2_coolant_swarf_and_tools(b):
    coolant=port_back('coolant_in')
    pipe(b,'Coolant_feed',[coolant,(-2,.65,2.43),(-1.70,.65,1.48),(-1.10,.65,-1.35)],.055,iron)
    open_tray(b,'Coolant_tank',(-1.10,.45,-1.35),(1.40,.58,.70),iron)
    box(b,'Coolant_baffle',(-1.10,.63,-1.35),(.035,.28,.60),iron,.005)
    b.cyl('Accent_01_Coolant_pump',(-.68,.87,-1.35),.17,.38,iron,axis='y',
          n=lod_pick(b,18,12,8))
    box(b,'Guard_Pump_coupling',(-.68,.88,-1.05),(.34,.30,.32),blue,.04)
    pipe(b,'Coolant_mill_nozzle',[(-.68,1.03,-1.35),(-.55,1.72,-.45),(-.35,1.58,.10)],.025,iron)
    pipe(b,'Coolant_shaper_nozzle',[(-.68,1.03,-1.35),(.85,1.48,-.50),(1.70,1.40,.32)],.025,iron)
    pipe(b,'Coolant_mill_return',[(-.35,.54,.64),(-.82,.47,.72),(-1.10,.48,-.98)],.035,iron)
    pipe(b,'Coolant_shaper_return',[(1.72,.54,1.16),(2.52,.42,.92),(2.52,.42,-1.60),
                                     (-1.10,.48,-1.60)],.035,iron)
    b.beam('Accent_01_Pump_cable',(-.68,.84,-1.05),(-.52,1.30,-.92),.035,cable_black)

    open_tray(b,'Mill_swarf_tray',(-.35,.59,.22),(1.35,.16,.90),iron)
    open_tray(b,'Shaper_swarf_tray',(1.72,.59,.72),(1.42,.16,.86),iron)
    frustum(b,'Swarf_low_hopper',(1.55,.47,1.30),(.32,.30),(.92,.76),.52,iron,True)
    b.beam('Mill_swarf_closed_transfer',(.30,.54,.55),(1.30,.52,1.18),.24,iron)
    lift_lo=(1.68,.52,1.47); lift_hi=(2.02,1.42,2.18)
    b.beam('Swarf_positive_lift_housing',lift_lo,lift_hi,.38,iron)
    shaft(b,'Secondary_Swarf_dragshaft',lift_lo,lift_hi,.055,iron)
    for p in (lift_lo,lift_hi):
        box(b,'Swarf_lift_support',(p[0],p[1]/2,p[2]),(.18,p[1],.22),iron,.008)
    frustum(b,'Swarf_elevated_hopper',(2.03,1.33,2.28),(.34,.30),(.72,.62),.48,iron,True)
    pulley(b,'Secondary_Swarf_drive',(2.25,1.52,-1.95),'x',.20,.16,iron)
    belt(b,'Swarf_lift_line_belt',(2.25,3.20,-1.95),.20,(2.25,1.52,-1.95),.20,
         'x',.11,.012,LEATHER)
    shaft(b,'Secondary_Swarf_countershaft',(2.25,1.52,-1.95),(2.25,1.52,2.05),.05,iron)
    box(b,'Swarf_lift_bevel_box',(2.25,1.52,2.07),(.32,.32,.32),iron,.035)
    swarf=port_back('swarf_out')
    b.beam('Swarf_downhill_final_chute',(2.03,1.22,2.30),swarf,.44,iron)
    box(b,'Swarf_rack_gate',(swarf[0],swarf[1]+.16,swarf[2]-.10),(.55,.11,.18),iron,.012)
    if b.lod!='far':
        handwheel(b,'Swarf_gate_wheel',(2.33,1.08,2.78),'x',.10,iron)

    # North-west tools remain outside the port corridors.
    box(b,'Arbor_rack_frame',(-2.72,1.00,-1.92),(1.35,.10,.42),iron,.012)
    for y in (.56,1.05,1.50):
        box(b,'Arbor_rack_shelf',(-2.72,y,-1.92),(1.35,.07,.42),iron,.008)
    if b.lod!='far':
        for i in range(6 if b.lod=='near' else 4):
            b.cyl('Arbor_rack_arbor',(-3.20+i*.19,1.18,-1.92),.035,.34,iron,axis='z',n=8)
    frustum(b,'Cutter_grinder_body',(-3.72,.83,-1.15),(.72,.58),(.54,.46),1.05,MACHINE,False)
    b.cyl('Cutter_grinder_wheel',(-3.72,1.42,-.85),.15,.08,refractory,axis='z',
          n=lod_pick(b,24,16,10))
    b.beam('Accent_03_Grinder_cable',(-3.72,.62,-1.45),(-3.00,.35,-2.15),.035,cable_black)
    for label,p0,p1 in (
        ('Mill',(-.65,2.18,-.15),(-.35,1.62,.12)),
        ('Shaper',(1.35,2.18,.18),(1.72,1.58,.46))):
        pipe(b,'Accent_02_'+label+'_lamp_neck',[p0,(p0[0],2.35,p0[2]),p1],.025,iron)
        b.cyl('Accent_02_'+label+'_drop_light',p1,.12,.20,brass,axis='y',n=12)


def g2_jib(b):
    x,z=0.0,-1.62
    box(b,'Jib_grouted_base',(x,.38,z),(.78,.46,.78),concrete,.025)
    b.cyl('Jib_post',(x,2.25,z),.12,3.80,iron,axis='y',n=lod_pick(b,20,14,8))
    for y in (1.00,4.20):
        annulus(b,'Jib_collar',(x,y,z),'y',.13,.22,.22,iron)
    def arm():
        # Approved limited south-facing sector: rest pose reaches the infeed,
        # mill and shaper pick radii without entering the north shaft hoods.
        b.beam('Jib_slewing_arm',(x,4.18,z),(x,4.18,z+3.30),.16,iron)
        b.beam('Jib_backstay',(x,4.35,z),(x,4.18,z+2.15),.085,iron)
        box(b,'Jib_end_stop',(x,4.18,z+3.18),(.32,.30,.12),iron,.02)
        box(b,'Jib_trolley',(x,4.02,z+2.55),(.42,.26,.34),iron,.03)
        b.cyl('Jib_chain_block',(x,3.70,z+2.55),.18,.22,iron,axis='y',n=16)
        for dx in (-.07,.07):
            shaft(b,'Jib_hand_chain',(x+dx,3.62,z+2.55),(x+dx,2.28,z+2.55),.012,iron)
        b.beam('Jib_hook',(x,2.28,z+2.55),(x,2.14,z+2.62),.025,iron)
    moving(b,'JibArm',(x,4.20,z),arm)
    if b.lod=='near':
        # Review-only pick markers prove: infeed 3.01 m, mill 1.84 m,
        # shaper 2.76 m from this post; all remain under the 3.30 m arm.
        for label,p in (('Infeed',(-2.55,.82,0)),('Mill',(-.40,1.10,.18)),
                        ('Shaper',(1.72,1.25,.52))):
            box(b,'Envelope_Jib_pick_'+label,p,(.08,.08,.08),safety_yellow,.004)


def build_g2(b):
    g2_pad_and_handling(b)
    g2_mill(b)
    g2_shaper_and_bench(b)
    g2_line_drive(b)
    g2_coolant_swarf_and_tools(b)
    g2_jib(b)


def g3_pad_and_handling(b):
    box(b,'Pad_concrete',(0,.175,0),(9.60,.35,5.60),concrete,.025)
    roller_table(b,'StockIn',port_back('stock_in')[0],-2.55,0)
    roller_table(b,'ProductOut',3.38,port_back('product_out')[0],0)
    box(b,'Cyl_grinder_grouted_base',(-.55,.43,.62),(3.05,.50,1.16),concrete,.025)
    box(b,'Surface_grinder_grouted_base',(1.42,.43,-.88),(1.85,.50,1.40),concrete,.025)
    box(b,'Coolant_channel',(1.25,.38,-1.72),(4.35,.20,.25),stainless,.008)


def g3_cyl_grinder(b):
    x,z=-.55,.62
    box(b,'Hero_Cyl_base',(x,.67,z),(2.86,.52,.90),iron,.055)
    for xx in (x-1.05,x+1.05):
        box(b,'Hero_Cyl_isolation_pad',(xx,.39,z),(.48,.10,.72),dark,.012)
    box(b,'Hero_Cyl_bed',(x,.92,z),(2.80,.20,.80),iron,.045)
    for zz in (z-.24,z+.24):
        box(b,'Hero_Cyl_way',(x,1.035,zz),(2.62,.07,.10),iron,.012)
    def table():
        box(b,'Hero_Grinder_table',(x,1.08,z),(1.80,.14,.38),MACHINE,.025)
        box(b,'Hero_Headstock',(x-.72,1.31,z),(.42,.46,.48),iron,.055)
        b.cyl('Hero_Driving_plate',(x-.47,1.31,z),.19,.12,iron,axis='x',n=lod_pick(b,24,16,10))
        frustum(b,'Hero_Tailstock',(x+.70,1.28,z),(.40,.46),(.26,.30),.42,MACHINE,False)
        shaft(b,'Hero_Work_between_centres',(x-.42,1.31,z),(x+.50,1.31,z),.075,iron)
        b.cyl('Hero_Table_dog',(x-.27,1.31,z),.12,.08,iron,axis='x',n=12)
    moving(b,'GrinderTable',(x,1.00,z),table)

    box(b,'Hero_Wheelhead_slide',(x-.05,1.10,z-.44),(.94,.18,.42),iron,.035)
    box(b,'Hero_Wheelhead_casing',(x-.05,1.48,z-.53),(.88,.68,.54),blue,.07)
    def wheel():
        b.cyl('Hero_Grinding_wheel',(x-.05,1.31,z-.62),.25,.06,refractory,
              axis='x',n=lod_pick(b,32,20,12))
        b.cyl('Hero_Wheel_spindle',(x-.05,1.31,z-.85),.055,.52,iron,axis='x',n=12)
    moving(b,'GrinderWheel',(x-.05,1.31,z-.62),wheel)
    arc_shell(b,'Hero_Wheel_guard',(x-.05,1.31,z-.62),'x',.27,.35,.18,
              0,math.pi,blue)
    arc_shell(b,'Accent_01_Wheel_hazard_band',(x-.05,1.31,z-.62),'x',.35,.38,.185,
              .10*math.pi,.40*math.pi,safety_yellow)
    box(b,'Hero_Inspection_flap',(x-.05,1.54,z-.32),(.34,.20,.055),iron,.018)
    box(b,'Hero_Cyl_upper_splash',(x,1.60,z-.58),(2.46,.70,.10),blue,.025)
    box(b,'Hero_Motor_belt_housing',(x-.05,1.55,z-.92),(.84,.52,.36),blue,.07)
    box(b,'Hero_Hydraulic_power_case',(x+.92,.67,z-.55),(.90,.64,.60),cabinet_grey,.035)
    box(b,'Hero_Hydraulic_sight',(x+1.39,.77,z-.55),(.02,.28,.12),glass,.004)
    handwheel(b,'Hero_Grinder_feed_dial',(x+.08,1.02,z+.47),'z',.15,iron)
    b.cyl('Hero_Diamond_dresser',(x+.62,1.50,z-.02),.035,.28,iron,axis='y',n=10)


def g3_surface_grinder(b):
    x,z=1.42,-.88
    frustum(b,'Surface_column',(x,1.22,z-.88),(1.12,.52),(.82,.42),1.65,iron,False)
    box(b,'Surface_knee',(x,.86,z+.02),(1.20,.40,.74),iron,.055)
    box(b,'Surface_bellows',(x,.99,z+.05),(1.18,.16,.62),dark,.018)
    def table():
        box(b,'Surface_table',(x,1.08,z+.10),(1.22,.14,.50),MACHINE,.025)
        box(b,'Surface_magnetic_chuck',(x,1.19,z+.10),(.60,.10,.25),iron,.012)
        box(b,'Surface_workpiece',(x,1.315,z+.10),(.30,.22,.16),iron,.008)
    moving(b,'SurfaceTable',(x,.95,z+.10),table)
    box(b,'Surface_upper_casing',(x,1.70,z-.12),(1.06,.70,.72),blue,.065)
    b.cyl('Surface_wheel',(x,1.58,z+.14),.15,.06,refractory,axis='x',
          n=lod_pick(b,28,18,10))
    arc_shell(b,'Surface_wheel_guard',(x,1.58,z+.14),'x',.17,.23,.18,
              0,math.pi,blue)
    arc_shell(b,'Accent_02_Surface_hazard_band',(x,1.58,z+.14),'x',.23,.26,.185,
              .05*math.pi,.45*math.pi,safety_yellow)
    handwheel(b,'Surface_feed_wheel',(x+.66,1.03,z+.37),'z',.14,iron)


def g3_filter_and_stack(b):
    x,z=3.12,-1.58
    box(b,'Filter_cabinet_lower',(x,1.05,z),(1.48,1.72,.92),stainless,.045)
    box(b,'Filter_cabinet_upper',(x,2.13,z),(1.48,.44,.92),blue,.035)
    box(b,'Filter_sight_window',(x-.76,1.40,z+.15),(.025,.54,.42),glass,.006)
    box(b,'Paper_band_filter',(x-.22,.58,z+.55),(.82,.54,.48),iron,.025)
    def drum():
        b.cyl('Separator_drum',(x,2.48,z),.225,.72,iron,axis='x',n=lod_pick(b,28,18,10))
        for t in range(0,360,60):
            a=math.radians(t)
            box(b,'Separator_magnet_bar',(x,2.48+.17*math.sin(a),z+.17*math.cos(a)),
                (.74,.035,.035),dark,.004)
    moving(b,'SeparatorDrum',(x,2.45,z),drum)
    box(b,'Separator_scraper',(x,2.57,z+.28),(.78,.08,.24),stainless,.012)
    frustum(b,'Separator_sludge_hopper',(x,1.86,z+.47),(.34,.28),(.74,.62),.58,stainless,True)
    box(b,'Dewatering_screw_box',(x,1.40,z+.64),(.76,.36,.46),stainless,.025)
    shaft(b,'Dewatering_screw',(x-.28,1.40,z+.64),(x+.28,1.40,z+.64),.055,iron)
    box(b,'Chiller',(x-.55,.73,z-.58),(.52,.92,.46),cabinet_grey,.035)
    b.cyl('Pump_set',(x+.45,.72,z-.56),.16,.46,iron,axis='y',n=lod_pick(b,18,12,8))

    # Dewatered solids cross above the outfeed in a supported closed transfer,
    # then fall continuously to the fixed mouth without mixing into coolant.
    transfer=(2.28,1.55,1.82)
    b.beam('Sludge_closed_transfer',(x,1.50,z+.62),transfer,.34,stainless)
    for px,pz,py in ((2.72,.10,1.52),(2.28,1.82,1.55)):
        box(b,'Sludge_transfer_support',(px,py/2,pz),(.16,py,.18),iron,.008)
    swarf=port_back('swarf_out')
    b.beam('Sludge_downhill_chute',transfer,swarf,.46,stainless)
    box(b,'Sludge_slide_gate',(swarf[0],swarf[1]+.16,swarf[2]-.10),(.56,.11,.18),iron,.012)

    # Twin local hoods join a supported stainless stack at the north-east.
    pipe(b,'Mist_duct_cyl',[(-.20,1.88,.05),(-.20,2.55,-1.75),(3.15,2.75,-1.75)],.16,stainless)
    pipe(b,'Mist_duct_surface',[(1.42,1.98,-.80),(1.42,2.55,-1.75),(3.15,2.75,-1.75)],.14,stainless)
    b.cyl('Mist_stack',(3.15,3.70,-1.75),.20,1.90,stainless,axis='y',n=lod_pick(b,24,16,10))
    b.cyl('Mist_stack_painted_shroud',(3.15,2.80,-1.75),.31,.42,blue,axis='y',n=lod_pick(b,20,14,8))
    b.cyl('Mist_cowl',(3.15,4.62,-1.75),.32,.18,stainless,axis='y',n=lod_pick(b,24,16,10))
    stack_light(b,'Accent_04_Stack_light',(3.15,4.2975,-1.75))


def g3_services_and_furniture(b):
    coolant=port_back('coolant_in')
    pipe(b,'Coolant_supply',[coolant,(-2,.65,2.45),(-1.65,.55,1.85),
                             (2.85,.55,1.85),(3.12,.62,-1.10)],.055,stainless)
    pipe(b,'Coolant_return_cyl',[(-.55,.52,.95),(-.55,.44,-1.72),(3.12,.44,-1.72)],.050,stainless)
    pipe(b,'Coolant_return_surface',[(1.42,.52,-.55),(1.42,.44,-1.72),(3.12,.44,-1.72)],.050,stainless)

    # Washer feeds the east out table but stays north of the south service mouths.
    box(b,'Part_washer',(2.62,.88,.70),(.90,1.36,.76),stainless,.035)
    box(b,'Part_washer_door',(2.62,1.02,1.09),(.66,.62,.035),glass,.008)
    pipe(b,'Washer_drain',[(2.62,.42,.70),(2.62,.38,-1.72)],.035,stainless)
    box(b,'Out_stillage',(3.74,.44,.78),(.92,.16,.62),stainless,.012)

    # Inspection remains south-west of the solids mouth with a clear front aisle.
    box(b,'Inspection_bench_top',(.22,.94,2.05),(1.02,.14,.62),iron,.018)
    for xx in (-.20,.64):
        for zz in (1.82,2.28):
            column(b,'Inspection_bench_leg',xx,zz,.15,.86,.06,iron)
    box(b,'Inspection_granite_plate',(.22,1.04,2.05),(.90,.08,.52),refractory,.006)
    b.beam('Inspection_comparator_post',(.20,1.08,2.05),(.20,1.58,2.05),.035,iron)
    handwheel(b,'Accent_03_Comparator_dial',(.20,1.50,2.22),'z',.10,cabinet_grey)
    box(b,'Gauge_cabinet',(-.72,1.08,2.08),(.74,1.62,.46),cabinet_grey,.035)
    box(b,'Gauge_cabinet_door',(-.72,1.10,2.32),(.58,1.36,.035),iron,.008)

    # Wheel store and ring-test station sit on the north-west service bay.
    box(b,'Wheel_store',(-2.55,1.08,-1.92),(1.28,1.76,.46),cabinet_grey,.035)
    if b.lod!='far':
        for row in range(3):
            for col in range(3 if b.lod=='near' else 2):
                annulus(b,'Wheel_store_wheel',(-2.92+col*.36,.62+row*.46,-1.66),'z',.08,.17,.055,refractory)
    box(b,'Balance_bench',(-1.35,.82,-1.95),(.92,.12,.48),iron,.015)
    for xx in (-1.65,-1.05):
        b.beam('Balance_stand', (xx,.88,-1.95),(xx,1.26,-1.95),.035,iron)
    shaft(b,'Balance_arbor',(-1.65,1.22,-1.95),(-1.05,1.22,-1.95),.025,iron)
    b.beam('Ring_test_post',(-.75,.32,-2.08),(-.75,1.45,-2.08),.04,iron)

    # Restrained guarding: plain steel rails, yellow only at gate/ends.
    for xx in (-3.65,-1.65,.35,2.35):
        column(b,'Guardrail_north_post',xx,-2.38,.15,1.10,.045,iron)
    for y in (.62,1.08):
        shaft(b,'Guardrail_north_rail',(-3.65,y,-2.38),(2.35,y,-2.38),.025,iron)
    for zz in (-2.38,-1.50,-.65):
        column(b,'Guardrail_west_post',-3.65,zz,.15,1.10,.045,iron)
    for y in (.62,1.08):
        shaft(b,'Guardrail_west_rail',(-3.65,y,-2.38),(-3.65,y,-.65),.025,iron)
    box(b,'Accent_03_Gate_post',(-3.65,.78,-.62),(.12,1.18,.12),safety_yellow,.008)
    b.beam('Accent_03_Pull_wire',(-3.65,1.02,-2.30),(-3.65,1.02,-.72),.012,cable_black)


def build_g3(b):
    g3_pad_and_handling(b)
    g3_cyl_grinder(b)
    g3_surface_grinder(b)
    g3_filter_and_stack(b)
    g3_services_and_furniture(b)


def g4_pad_and_transfers(b):
    box(b,'Pad_concrete',(0,.175,0),(9.60,.35,5.60),concrete,.025)
    roller_table(b,'StockIn',port_back('stock_in')[0],-3.38,0)
    roller_table(b,'ProductOut',3.38,port_back('product_out')[0],0)
    for x,z,sx,sz in ((-1.0,-.78,3.15,2.55),(1.62,1.08,1.95,1.75)):
        box(b,'Machine_grouted_base',(x,.43,z),(sx,.50,sz),concrete,.025)
    # Supported handoff circuit: remote rack/infeed and metrology never require
    # the 1.8 m robot to reach through a wall or across the whole pad.
    box(b,'West_shuttle_rail',(-2.54,.72,.38),(1.78,.16,.26),stainless,.015)
    box(b,'West_handoff_pallet',(-1.65,.86,.38),(.44,.12,.44),stainless,.012)
    box(b,'East_shuttle_rail',(1.78,.72,.48),(1.58,.16,.26),stainless,.015)
    box(b,'East_handoff_pallet',(1.00,.86,.48),(.44,.12,.44),stainless,.012)
    for x,z in ((-2.95,.38),(-2.10,.38),(1.18,.48),(2.35,.48)):
        column(b,'Shuttle_support',x,z,.18,.66,.055,iron)
    box(b,'Metrology_plate',(2.62,.86,.18),(.80,.14,.62),stainless,.015)
    box(b,'Metrology_out_bridge',(3.20,.80,.18),(.40,.12,.62),stainless,.012)
    for z0 in (-.04,.40):
        column(b,'Metrology_bridge_support',3.20,z0,.18,.76,.045,iron)
    box(b,'Metrology_column',(2.82,1.46,.04),(.22,1.12,.22),stainless,.025)
    b.beam('Metrology_arm',(2.82,1.90,.04),(2.48,1.90,.18),.055,stainless)
    b.cyl('Metrology_probe',(2.48,1.64,.18),.022,.45,iron,axis='y',n=8)


def g4_cnc(b):
    x,z=-1.0,-.78
    # Rear, side and roof panels leave a true south opening with two glazed doors.
    box(b,'Hero_CNC_rear_lower',(x,1.35,z-1.14),(3.00,2.00,.12),stainless,.025)
    box(b,'Hero_CNC_rear_upper',(x,2.62,z-1.14),(3.00,.54,.12),blue,.025)
    for xx in (x-1.44,x+1.44):
        box(b,'Hero_CNC_side_lower',(xx,1.35,z),(.12,2.00,2.28),stainless,.025)
        box(b,'Hero_CNC_side_upper',(xx,2.62,z),(.12,.54,2.28),blue,.025)
    box(b,'Hero_CNC_roof',(x,2.86,z),(3.00,.16,2.40),blue,.025)
    box(b,'Hero_CNC_base',(x,.64,z),(2.78,.58,2.18),CASING,.05)
    box(b,'Hero_CNC_upper_band',(x,2.61,z+1.08),(2.96,.28,.16),blue,.025)
    for xx in (x-1.35,x,x+1.35):
        box(b,'Hero_CNC_front_post',(xx,1.62,z+1.14),(.12,2.52,.12),stainless,.018)
    # Doors are parked open against the jambs; center opening is 1.2 m.
    for xx in (x-.96,x+.96):
        box(b,'Hero_CNC_door_frame',(xx,1.66,z+1.09),(.62,2.18,.08),stainless,.018)
        box(b,'Hero_CNC_door_glass',(xx,1.66,z+1.045),(.48,1.90,.025),glass,.006)
    box(b,'Internal_CNC_bed',(x,.92,z),(1.90,.34,1.42),iron,.045)
    box(b,'Internal_CNC_column',(x,1.72,z-.66),(.72,1.44,.68),iron,.055)
    box(b,'Internal_CNC_spindle_head',(x,2.08,z-.18),(.58,.62,.62),CASING,.05)
    b.cyl('Internal_CNC_spindle',(x,1.68,z-.18),.07,.42,iron,axis='y',n=14)
    def trunnion():
        for xx in (x-.38,x+.38):
            box(b,'Hero_Trunnion_cheek',(xx,1.22,z+.16),(.18,.48,.46),iron,.035)
        b.cyl('Hero_Trunnion_cradle',(x,1.25,z+.16),.25,.72,iron,axis='x',n=lod_pick(b,24,16,10))
        b.cyl('Hero_Trunnion_table',(x,1.42,z+.16),.25,.10,stainless,axis='y',n=lod_pick(b,24,16,10))
    moving(b,'Trunnion',(x,1.25,z+.16),trunnion)
    # Magazine is outside the west wall and the changer stays in its own bay.
    b.cyl('Hero_Tool_magazine_drum',(x-1.62,1.90,z-.32),.60,.72,CASING,axis='x',n=lod_pick(b,28,18,10))
    annulus(b,'Hero_Magazine_window',(x-1.99,1.90,z-.32),'x',.36,.48,.035,glass)
    def changer():
        b.beam('Hero_Changer_arm',(x-1.18,1.90,z-.02),(x-.58,1.90,z-.02),.09,robot_orange)
        for xx in (x-1.18,x-.58):
            box(b,'Hero_Changer_gripper',(xx,1.90,z-.02),(.12,.22,.22),iron,.018)
    moving(b,'ToolChanger',(x-.88,1.90,z-.02),changer)
    box(b,'CNC_pendant',(x+1.58,1.70,z+.88),(.18,.72,.42),cabinet_grey,.025)
    b.beam('CNC_pendant_arm',(x+1.40,2.05,z+.80),(x+1.58,2.05,z+.88),.045,stainless)


def g4_edm(b):
    x,z=1.62,1.08
    # Open west-facing C-frame: plain lower base/column, painted upper bridge.
    box(b,'EDM_lower_base',(x, .67,z-.08),(1.56,.62,1.22),CASING,.055)
    box(b,'EDM_rear_column',(x+.56,1.42,z-.38),(.44,1.78,.78),CASING,.06)
    box(b,'EDM_upper_bridge',(x,2.18,z-.34),(1.56,.44,.86),blue,.055)
    box(b,'EDM_upper_band',(x,2.38,z-.34),(1.62,.12,.92),blue,.025)
    open_tray(b,'EDM_work_tank',(x,1.08,z+.26),(.82,.56,.62),stainless,.05)
    box(b,'EDM_tank_glass',(x-.42,1.10,z+.26),(.025,.40,.48),glass,.006)
    box(b,'EDM_dielectric_water',(x,1.24,z+.26),(.68,.025,.48),glass,.004)
    def wire_head():
        box(b,'EDM_upper_head',(x,1.74,z+.40),(.28,.34,.30),stainless,.025)
        box(b,'EDM_lower_head',(x,1.02,z+.40),(.24,.20,.26),stainless,.02)
        shaft(b,'EDM_wire',(x,1.05,z+.40),(x,1.72,z+.40),.006,iron)
        b.cyl('EDM_wire_spool',(x+.46,1.48,z-.90),.125,.12,iron,axis='z',n=18)
        b.cyl('EDM_takeup_drum',(x+.46,1.16,z-.90),.11,.12,iron,axis='z',n=16)
        pipe(b,'EDM_wire_guide',[(x+.46,1.48,z-.90),(x+.86,1.62,z-.90),
                                 (x+.86,1.68,z+.40),(x,1.72,z+.40)],.008,iron)
    moving(b,'WireHead',(x,1.65,z+.22),wire_head)


def g4_robot_and_guarding(b):
    base=(-.20,.90,.82)
    b.cyl('Robot_pedestal',(-.20,.58,.82),.34,.80,stainless,axis='y',n=lod_pick(b,24,16,10))
    box(b,'Robot_pedestal_sole',(-.20,.21,.82),(.86,.12,.86),iron,.035)
    def arm():
        # Folded parked pose sits south of the open CNC threshold. Link sum is
        # 1.55 m, leaving gripper/pallet allowance inside the 1.8 m rating.
        p0=Vector((-.20,.98,.82)); p1=Vector((-.20,1.62,1.02)); p2=Vector((.18,2.05,.76)); p3=Vector((.42,1.76,.58))
        for i,(a,c,r) in enumerate(((p0,p1,.13),(p1,p2,.11),(p2,p3,.085))):
            b.beam('Robot_link_%d'%i,tuple(a),tuple(c),r,robot_orange)
        for p,r in ((p0,.22),(p1,.18),(p2,.15),(p3,.11)):
            b.cyl('Robot_joint',tuple(p),r,.18,iron,axis='y',n=lod_pick(b,20,14,8))
        box(b,'Robot_two_jaw_gripper',tuple(p3),(.30,.16,.22),iron,.018)
        for dx in (-.16,.16):
            box(b,'Robot_gripper_jaw',(p3.x+dx,p3.y-.10,p3.z),(.06,.28,.08),iron,.008)
    moving(b,'RobotArm',base,arm)
    # Rack moved into the west bay; a shuttle exposes only the reachable handoff.
    box(b,'Pallet_rack_frame',(-3.02,1.04,1.30),(2.15,.14,.72),stainless,.015)
    for xx in (-3.95,-2.10):
        column(b,'Pallet_rack_post',xx,1.30,.18,1.58,.065,stainless)
    for y in (.70,1.42):
        box(b,'Pallet_rack_shelf',(-3.02,y,1.30),(2.15,.08,.72),stainless,.008)
    if b.lod!='far':
        for row,y in enumerate((.78,1.50)):
            for col in range(4 if b.lod=='near' else 2):
                xx=-3.76+col*.48*(2 if b.lod=='medium' else 1)
                box(b,'Pallet_fixture',(xx,y,1.30),(.38,.10,.38),iron,.01)
    # Glazing stops short of every port mouth; two wide transfer gaps remain.
    for x,z,sx,sz in ((-3.55,.72,.08,1.45),(-2.10,1.76,2.85,.08),(.20,1.76,1.20,.08)):
        if sx < sz:
            for zz in (z-sz/2,z+sz/2):
                box(b,'Guard_frame_post',(x,1.28,zz),(.08,2.05,.08),stainless,.012)
            for yy in (.295,2.265):
                box(b,'Guard_frame_rail',(x,yy,z),(.08,.08,sz),stainless,.012)
        else:
            for xx in (x-sx/2,x+sx/2):
                box(b,'Guard_frame_post',(xx,1.28,z),(.08,2.05,.08),stainless,.012)
            for yy in (.295,2.265):
                box(b,'Guard_frame_rail',(x,yy,z),(sx,.08,.08),stainless,.012)
        box(b,'Guard_glass',(x,1.28,z),(max(.025,sx-.035),1.78,max(.025,sz-.035)),glass,.004)
    for x,z in ((-3.55,-.10),(-3.55,1.55),(-1.62,1.76),(.82,1.76)):
        column(b,'Accent_06_Light_curtain',x,z,.18,2.05,.045,safety_yellow)
        b.cyl('Accent_06_Light_emitter',(x,1.25,z),.025,1.55,led_teal,axis='y',n=6)


def g4_fluids_chips_and_stack(b):
    # CNC soluble-coolant circuit from the only liquid port.
    coolant=port_back('coolant_in')
    pipe(b,'CNC_coolant_supply',[coolant,(-2,.65,2.45),(-1.15,.60,1.92),
                                 (.55,.60,-1.98),(-.25,.85,-1.55)],.055,stainless)
    open_tray(b,'CNC_coolant_tank',(.62,.62,-2.10),(1.55,.84,.82),stainless)
    box(b,'CNC_paper_filter',(.35,1.08,-2.10),(.66,.28,.62),stainless,.02)
    b.cyl('CNC_high_pressure_pump',(.92,1.22,-2.10),.18,.50,iron,axis='y',n=16)
    pipe(b,'CNC_pump_discharge',[(.92,1.22,-2.10),(.58,1.22,-1.86),
                                  (-.25,.85,-1.55)],.045,stainless)
    pipe(b,'CNC_coolant_return',[(-1.0,.45,-.15),(-.10,.42,-1.92),(.62,.42,-1.92)],.05,stainless)
    # EDM DI-water remains a visibly closed resin/filter loop.
    open_tray(b,'EDM_DI_tank',(3.25,.66,1.66),(1.12,.86,.78),stainless)
    for x in (3.02,3.34):
        b.cyl('EDM_resin_filter',(x,1.42,1.66),.13,.72,stainless,axis='y',n=16)
    pipe(b,'EDM_DI_supply',[(3.02,1.18,1.66),(2.72,1.05,1.20),(2.00,1.10,1.18)],.045,stainless)
    pipe(b,'EDM_DI_return',[(1.95,.72,1.52),(2.70,.55,1.95),(3.34,.72,1.66)],.045,stainless)
    box(b,'Shared_chiller',(2.62,1.00,-1.78),(.82,1.30,.72),cabinet_grey,.035)
    pipe(b,'CNC_chiller_heat_only',[(.62,.82,-2.10),(2.18,.88,-1.88)],.035,stainless)
    pipe(b,'EDM_chiller_heat_only',[(3.25,.82,1.66),(3.65,.86,-.85),(3.02,.88,-1.78)],.035,stainless)

    # CNC chip conveyor plus EDM residue press converge only after dewatering.
    def conveyor():
        b.beam('Chip_hinged_belt',(-.15,.48,-.05),(2.10,1.30,1.16),.34,stainless)
        b.cyl('Chip_drive_sprocket',(2.10,1.30,1.16),.16,.30,iron,axis='z',n=16)
    moving(b,'ChipConveyor',(2.10,1.30,1.16),conveyor)
    box(b,'Chip_briquetter',(2.52,.84,1.28),(.76,1.30,.66),stainless,.035)
    box(b,'EDM_residue_press',(3.45,.74,2.18),(.62,1.08,.52),stainless,.03)
    pipe(b,'EDM_contained_residue',[(3.25,1.20,1.72),(3.45,1.22,2.18),(2.64,1.24,2.34)],.11,stainless)
    frustum(b,'Solids_final_hopper',(2.34,1.34,2.26),(.34,.30),(.78,.64),.54,stainless,True)
    b.beam('CNC_briquette_closed_transfer',(2.48,1.28,1.56),(2.40,1.34,2.00),.22,stainless)
    b.beam('EDM_residue_final_transfer',(3.12,1.24,2.18),(2.66,1.34,2.26),.20,stainless)
    swarf=port_back('swarf_out')
    b.beam('Solids_downhill_chute',(2.34,1.18,2.34),swarf,.46,stainless)
    box(b,'Solids_slide_gate',(swarf[0],swarf[1]+.16,swarf[2]-.10),(.56,.11,.18),iron,.012)

    # Supported joined mist duct, 5.2 m cowl, 6.0 m light top; LED is 2.4 m.
    pipe(b,'Mist_CNC_branch',[(-.2,2.94,-1.55),(.80,3.18,-1.82),(3.00,3.18,-1.82)],.15,stainless)
    pipe(b,'Mist_EDM_branch',[(1.62,2.46,.72),(2.65,3.05,-.55),(3.00,3.18,-1.82)],.13,stainless)
    b.cyl('Mist_stack',(3.00,4.20,-1.82),.18,2.05,stainless,axis='y',n=lod_pick(b,24,16,10))
    b.cyl('Mist_stack_painted_shroud',(3.00,3.12,-1.82),.30,.46,blue,axis='y',n=lod_pick(b,20,14,8))
    b.cyl('Mist_cowl',(3.00,5.20,-1.82),.30,.18,stainless,axis='y',n=lod_pick(b,24,16,10))
    box(b,'Accent_07_LED_strip',(3.19,4.00,-1.82),(.035,2.40,.035),led_teal,.003)
    stack_light(b,'Accent_05_Stack_light',(3.00,5.2975,-1.82))


def g4_cabinets_and_cables(b):
    for i,x in enumerate((-3.72,-2.84,-1.96)):
        box(b,'Cabinet_row',(x,1.20,-2.28),(.74,2.00,.56),cabinet_grey,.035)
        for y in (.82,1.08,1.34):
            box(b,'Cabinet_louvre',(x,y,-1.99),(.48,.035,.025),iron,.002)
    striped_cable(b,'Accent_01_Robot_power',[(-3.40,.35,-2.48),(-1.20,.30,-2.25),(-.20,.40,.82)],.028)
    striped_cable(b,'Accent_02_CNC_power',[(-2.84,.40,-2.00),(-2.45,.60,-1.55)],.028)
    striped_cable(b,'Accent_03_EDM_power',[(-1.96,.40,-2.00),(.55,.32,-2.35),(1.62,.55,.20)],.028)
    striped_cable(b,'Accent_04_Transfer_power',[(-3.72,.40,-2.00),(-3.72,.32,.38),(-2.54,.52,.38)],.024)


def build_g4(b):
    g4_pad_and_transfers(b)
    g4_cnc(b)
    g4_edm(b)
    g4_robot_and_guarding(b)
    g4_fluids_chips_and_stack(b)
    g4_cabinets_and_cables(b)


def build(b):
    if SPEC['id'] == 'machine_tool_g1':
        build_g1(b)
        return
    if SPEC['id'] == 'machine_tool_g2':
        build_g2(b)
        return
    if SPEC['id'] == 'machine_tool_g3':
        build_g3(b)
        return
    if SPEC['id'] == 'machine_tool_g4':
        build_g4(b)
        return
    raise AssertionError('Fresh Dream geometry is not authored yet for ' + SPEC['id'])


PIVOTS.clear()
export_candidate(build, port_markers(), omit_prefixes=('Internal_', 'Envelope_'))
