"""Deterministic articulated machine-tool ladder for the three-ladder pilot.

Every rung is assembled from separate editable parts. Named moving groups are
parked rest-pose geometry only; this builder makes no animation claim.
"""
from pathlib import Path
import sys

project = sys.argv[sys.argv.index('--project') + 1]
exec(compile(Path(project, 'tools/blender/candidate_kit.py').read_text(), 'candidate_kit', 'exec'))


def _local(name):
    return paint(name)


def _pad(b, machine=None):
    b.box('Pad_concrete', (0, .15, 0), (9.6, .30, 5.6), concrete, bevel=.035)
    b.box('Workline_plinth', (0, .40, .35), (5.5, .20, 2.1), machine or iron, bevel=.018)
    channel_material = stainless if SPEC['grade'] >= 3 else iron
    b.box('South_service_channel', (.6, .34, 2.05), (6.4, .10, .30), channel_material, bevel=.01)


def _roller_table(b, name, x0, x1, z=0.0, width=.80):
    mid = (x0 + x1) / 2
    b.box(name + '_rail', (mid, .76, z - width / 2), (abs(x1-x0), .12, .09), iron, bevel=.012)
    b.box(name + '_rail', (mid, .76, z + width / 2), (abs(x1-x0), .12, .09), iron, bevel=.012)
    count = lod_pick(b, 11, 7, 4)
    for i in range(count):
        x = x0 + (x1-x0) * (i + .5) / count
        b.cyl(name + '_roller', (x, .81, z), .055, width-.06, iron, axis='z', n=lod_pick(b, 12, 8, 6))
    for x in (x0+.12, x1-.12):
        for zz in (z-width*.34, z+width*.34):
            b.beam(name + '_leg', (x, .30, zz), (x, .73, zz), .06, iron)


def _workline(b):
    _roller_table(b, 'Stock_infeed', -4.98, -2.65)
    _roller_table(b, 'Product_outfeed', 2.85, 4.98)
    port_fitting(b, 'stock_in', own_body=True, width=.80, band_u=.07)
    port_fitting(b, 'product_out', own_body=True, width=.80, band_u=.07)


def _coolant_path(b, tank_point):
    start = port_back('coolant_in', .02)
    pipe(b, 'Coolant_feed', [start, (start[0], .65, 2.35), tank_point], .055,
         stainless if SPEC['grade'] >= 3 else iron, bend=.18, sides=lod_pick(b, 10, 8, 6))


def _swarf_path(b, source):
    mouth = port_position(next(p for p in SPEC['ports'] if p['id'] == 'swarf_out'))
    material = stainless if SPEC['grade'] >= 3 else iron
    b.box('Swarf_hopper', source, (.82, .62, .72), material, bevel=.02)
    b.beam('Swarf_chute', (source[0], source[1]-.05, source[2]+.25),
           (mouth[0], mouth[1], 2.38), .38, material)
    b.box('Swarf_port_mouth', (mouth[0], mouth[1]+.02, 2.70), (.50, .18, .60), material, bevel=.01)
    port_fitting(b, 'swarf_out', own_body=True, width=.50, band_u=.12)


def _mechanical_riser(b, shaft_z=-1.62):
    start = port_back('mechanical_in', .02)
    pipe(b, 'Mechanical_drive_path', [start, (0, 1.05, -2.35), (0, 3.20, -2.05), (0, 3.20, shaft_z)],
         .075, iron, bend=.16, sides=lod_pick(b, 12, 8, 6))
    b.box('Mechanical_bevel_box', (0, 1.12, -2.35), (.42, .42, .42), iron, bevel=.04)


def _belt(b, name, upper, lower, r1=.23, r2=.22, width=.13):
    belt(b, name, upper, r1, lower, r2, 'x', width, .012, _local('Leather'), segments=lod_pick(b, 14, 9, 6))


def _pulley_hood(b, name, x, z):
    """Open-bottom sheet hood: a thin roof and cheeks, never a solid cube."""
    b.box(name + '_roof', (x, 3.84, z), (.78, .10, .56), blue, bevel=.035)
    for zz in (z-.24, z+.24):
        b.box(name + '_cheek', (x, 3.58, zz), (.78, .52, .08), blue, bevel=.025)


def _g1(b):
    machine = _local('MachinePaint'); water = _local('Water')
    _pad(b, brick); _workline(b)
    b.box('Hero_Lathe_plinth', (-.55, .52, .62), (3.75, .18, .88), brick, bevel=.025)
    b.box('Hero_Lathe_bed', (-.55, .76, .62), (3.40, .30, .55), iron, bevel=.035)
    for z in (.43, .81): b.box('Hero_Lathe_way', (-.45, .94, z), (3.05, .07, .08), iron, bevel=.01)
    b.box('Hero_Headstock', (-1.74, 1.12, .62), (.72, .72, .64), machine, bevel=.055)
    b.box('Hero_Gap', (-1.23, .82, .62), (.36, .24, .58), brick, bevel=.01)
    b.box('Hero_Tailstock', (.80, 1.08, .62), (.52, .56, .52), iron, bevel=.04)
    b.cyl('Hero_Leadscrew', (-.52, .66, .94), .045, 3.22, iron, axis='x', n=lod_pick(b, 12, 8, 6))
    if b.lod != 'far':
        for i, r in enumerate((.36, .30, .24, .18)):
            b.cyl('Hero_Cone_step', (-1.58+i*.15, 1.13, .28), r, .13, iron, axis='x', n=lod_pick(b, 20, 12, 8))
        for i, r in enumerate((.19, .14, .11)):
            b.cyl('Hero_Change_gear', (-1.96, .82+i*.20, .94), r, .07, iron, axis='x', n=lod_pick(b, 18, 10, 8))
    moving(b, 'LatheSpindle', (-1.97, 1.125, .62), lambda: (
        b.cyl('Hero_Lathe_chuck', (-1.97, 1.125, .62), .31, .22, iron, axis='x', n=lod_pick(b, 20, 12, 8)),
        b.cyl('Hero_Workpiece', (-1.62, 1.125, .62), .12, .68, iron, axis='x', n=lod_pick(b, 14, 10, 6))))
    def saddle():
        b.box('Hero_Saddle_apron', (-.28, .92, .62), (.62, .48, .72), machine, bevel=.035)
        b.box('Hero_Cross_slide', (-.28, 1.15, .62), (.62, .14, .48), iron, bevel=.018)
        b.box('Hero_Toolpost', (-.28, 1.31, .62), (.20, .22, .20), iron, bevel=.012)
        if b.lod != 'far': handwheel(b, 'Hero_Saddle_handwheel', (-.28, 1.02, 1.03), 'z', .16, iron)
    moving(b, 'LatheSaddle', (-.28, .85, .62), saddle)
    b.box('Drill_plinth', (2.02, .48, -.25), (1.05, .36, 1.05), brick, bevel=.025)
    b.cyl('Drill_column', (2.02, 1.62, -.25), .14, 2.40, iron, n=lod_pick(b, 16, 10, 8))
    b.box('Drill_head', (2.02, 2.52, -.25), (.72, .48, .62), machine, bevel=.045)
    b.cyl('Drill_table', (2.02, 1.35, -.25), .43, .10, iron, n=lod_pick(b, 16, 10, 8))
    moving(b, 'DrillSpindle', (2.02, 1.60, -.25), lambda: (
        b.cyl('Drill_spindle', (2.02, 1.72, -.25), .045, .72, iron, n=lod_pick(b, 10, 8, 6)),
        b.cyl('Drill_chuck', (2.02, 1.34, -.25), .09, .16, iron, n=lod_pick(b, 12, 8, 6))))
    b.box('Marking_table', (3.25, .91, -.35), (1.55, .18, .95), iron, bevel=.018)
    for x in (2.62, 3.86): b.box('Marking_table_leg', (x, .54, -.35), (.10, .72, .70), iron, bevel=.01)
    _mechanical_riser(b)
    for x in (-3.35, 2.60): column(b, 'Line_shaft_post', x, -1.62, .30, 3.48, .18, iron)
    def line_shaft():
        b.cyl('Line_shaft', (-.38, 3.20, -1.62), .07, 6.02, iron, axis='x', n=lod_pick(b, 12, 8, 6))
        for x, r in ((-1.65, .34), (.05, .30), (2.02, .27)):
            b.cyl('Line_shaft_pulley', (x, 3.20, -1.62), r, .15, iron, axis='x', n=lod_pick(b, 18, 12, 8))
    moving(b, 'LineShaft', (-.38, 3.20, -1.62), line_shaft)
    for x in (-3.05, 2.30):
        pillow_block(b, 'Line_shaft_hanger', (x, 3.20, -1.62), 'x', .07, iron)
    _belt(b, 'Lathe_drive_belt', (-1.65, 3.20, -1.62), (-1.65, 1.13, .28), .34, .36)
    _belt(b, 'Drill_drive_belt', (2.02, 3.20, -1.62), (2.02, 2.53, -.52), .27, .24)
    for x in (-1.65, .05, 2.02): _pulley_hood(b, 'Pulley_hood', x, -1.62)
    b.box('Suds_tank', (-1.15, .58, 1.55), (1.20, .56, .58), iron, bevel=.025)
    b.box('Suds_surface', (-1.15, .87, 1.55), (1.02, .02, .42), water, bevel=0)
    _coolant_path(b, (-1.15, .65, 1.55))
    pipe(b, 'Swan_neck_lathe', [(-1.15, .88, 1.55), (-.70, 1.48, 1.32), (-.28, 1.48, .72)], .025, brass,
         bend=.12, sides=lod_pick(b, 8, 6, 4))
    _swarf_path(b, (1.62, .74, 1.72))
    b.cyl('Accent_01_Index_plate', (-2.105, 1.22, .62), .13, .018, brass, axis='x', n=lod_pick(b, 16, 10, 8))
    for x in (-1.86, -1.58): b.cyl('Accent_01_Spindle_oil_cup', (x, 1.52, .62), .045, .11, brass, n=lod_pick(b, 10, 8, 6))
    for x in (-2.5, 1.72): b.cyl('Accent_02_Hanger_oil_cup', (x, 3.44, -1.62), .045, .11, brass, n=lod_pick(b, 10, 8, 6))
    b.cyl('Accent_02_Suds_cock', (-.92, .98, 1.48), .045, .14, brass, axis='z', n=lod_pick(b, 10, 8, 6))
    for x in (-3.82, -2.58): b.beam('Tool_rack_post', (x, .34, 1.82), (x, 1.78, 1.82), .055, iron)
    for y in (.62, 1.18, 1.70): b.beam('Tool_rack_crossbar', (-3.82, y, 1.82), (-2.58, y, 1.82), .045, iron)
    b.box('Tool_rack_shelf', (-3.20, 1.32, 1.74), (1.38, .10, .34), wood, bevel=.01)
    b.cyl('Grindstone', (-2.20, .72, 1.72), .30, .18, iron, axis='z', n=lod_pick(b, 18, 12, 8))
    if b.lod == 'near':
        for i in range(7): b.beam('Rack_tool', (-3.72+i*.17, 1.45, 1.56), (-3.65+i*.17, 1.05, 1.56), .025, iron)


def _g2(b):
    machine = _local('MachinePaint')
    _pad(b, iron); _workline(b)
    b.box('Hero_Mill_base', (-.55, .66, .28), (1.45, .58, 1.25), iron, bevel=.055)
    b.box('Hero_Mill_column', (-.72, 1.55, -.05), (.92, 2.18, .82), machine, bevel=.07)
    b.box('Hero_Mill_knee', (-.22, 1.02, .35), (.82, .78, .88), iron, bevel=.045)
    b.box('Hero_Overarm', (-.08, 2.37, -.02), (2.05, .22, .30), machine, bevel=.035)
    for x in (.35, .78): b.box('Hero_Arbor_support', (x, 1.88, .03), (.16, .88, .28), iron, bevel=.02)
    def arbor():
        b.cyl('Hero_Mill_arbor', (.08, 1.45, .18), .055, 1.75, iron, axis='x', n=lod_pick(b, 12, 8, 6))
        b.cyl('Hero_Slab_cutter', (.25, 1.45, .18), .23, .20, iron, axis='x', n=lod_pick(b, 24, 14, 8))
        if b.lod != 'far':
            for x in (-.12, .56): b.cyl('Hero_Arbor_spacing_collar', (x, 1.45, .18), .11, .08, iron, axis='x', n=12)
    moving(b, 'MillArbor', (.08, 1.45, .18), arbor)
    def table():
        b.box('Hero_Mill_table', (-.10, 1.13, .40), (1.62, .16, .52), iron, bevel=.018)
        b.box('Hero_Dividing_head', (-.52, 1.40, .40), (.42, .48, .46), machine, bevel=.035)
        b.cyl('Hero_Dividing_spindle', (-.25, 1.40, .40), .12, .22, iron, axis='x', n=lod_pick(b, 14, 10, 6))
        if b.lod == 'near':
            for z in (.27, .40, .53): b.box('Hero_Table_T_slot', (-.10, 1.225, z), (1.46, .018, .025), iron, bevel=0)
    moving(b, 'MillTable', (-.10, 1.05, .40), table)
    if b.lod != 'far':
        handwheel(b, 'Mill_knee_elevating_wheel', (-.72, 1.02, .62), 'z', .20, iron)
        handwheel(b, 'Mill_table_feed_wheel', (.74, 1.13, .68), 'z', .16, iron)
    b.box('Shaper_body', (1.75, .88, .72), (1.45, 1.10, .94), machine, bevel=.065)
    b.box('Shaper_column', (1.42, 1.45, .72), (.72, .85, .80), iron, bevel=.05)
    moving(b, 'ShaperRam', (1.55, 1.42, .72), lambda: (
        b.box('Shaper_ram', (1.93, 1.48, .72), (1.34, .25, .34), iron, bevel=.025),
        b.box('Shaper_clapper', (2.58, 1.25, .72), (.22, .42, .28), iron, bevel=.015)))
    if b.lod != 'far': handwheel(b, 'Shaper_feed_wheel', (1.18, 1.02, 1.22), 'z', .18, iron)
    _mechanical_riser(b)
    for x in (-3.35, 2.60): column(b, 'Line_shaft_post', x, -1.72, .30, 3.48, .18, iron)
    def line_shaft():
        b.cyl('Line_shaft', (-.38, 3.20, -1.72), .07, 6.02, iron, axis='x', n=lod_pick(b, 12, 8, 6))
        for x in (-.70, 1.75): b.cyl('Countershaft_pulley', (x, 3.20, -1.72), .31, .16, iron, axis='x', n=lod_pick(b, 18, 12, 8))
    moving(b, 'LineShaft', (-.38, 3.20, -1.72), line_shaft)
    _belt(b, 'Mill_belt', (-.70, 3.20, -1.72), (-.70, 2.12, -.48), .31, .29)
    _belt(b, 'Shaper_belt', (1.75, 3.20, -1.72), (1.75, 1.72, .24), .31, .24)
    for x in (-.70, 1.75): _pulley_hood(b, 'Pulley_hood', x, -1.72)
    b.box('Cutter_guard', (.25, 1.66, .18), (.58, .45, .48), blue, bevel=.10)
    b.box('Coolant_tank', (-1.70, .60, 1.45), (1.35, .60, .68), iron, bevel=.025)
    _coolant_path(b, (-1.70, .65, 1.45))
    pipe(b, 'Flood_line', [(-1.70, .92, 1.45), (-1.15, 1.75, 1.05), (-.10, 1.70, .42)], .025, iron,
         bend=.15, sides=lod_pick(b, 8, 6, 4))
    _swarf_path(b, (1.60, .73, 1.86))
    column(b, 'Jib_post', 2.70, -1.35, .30, 4.10, .20, iron)
    def jib():
        b.beam('Jib_arm', (2.70, 4.10, -1.35), (.60, 4.10, -.35), .14, iron)
        b.box('Jib_trolley', (1.68, 4.02, -.86), (.34, .28, .28), iron, bevel=.025)
        if b.lod != 'far':
            b.beam('Jib_chain', (1.68, 3.96, -.86), (1.68, 1.48, -.86), .025, iron)
            b.cyl('Jib_hook_block', (1.68, 1.39, -.86), .10, .16, iron,
                  axis='z', n=lod_pick(b, 12, 8, 6))
            b.beam('Jib_hook', (1.68, 1.32, -.86), (1.54, 1.14, -.86), .045, iron)
    moving(b, 'JibArm', (2.70, 4.10, -1.35), jib)
    b.cyl('Jib_top_collar', (2.70, 4.32, -1.35), .30, .16, iron, n=lod_pick(b, 14, 10, 6))
    b.box('Junction_box', (-.95, 1.34, -.48), (.35, .44, .18), iron, bevel=.025)
    pipe(b, 'Accent_01_Pump_cable', [(-1.62, .82, 1.22), (-1.62, 1.30, -.58), (-.95, 1.30, -.58)], .040,
         cable_black, bend=.10, sides=lod_pick(b, 8, 6, 4))
    for x in (-.10, 1.75):
        pipe(b, 'Accent_02_Drop_light_cable', [(-.95, 1.45, -.58), (x, 2.35, -.58), (x, 2.35, .42)], .035,
             cable_black, bend=.12, sides=lod_pick(b, 8, 6, 4))
        b.cyl('Drop_light', (x, 2.24, .42), .11, .14, iron, n=lod_pick(b, 12, 8, 6))
    b.box('Cutter_grinder', (-2.45, 1.00, -1.32), (.85, 1.30, .58), machine, bevel=.045)
    pipe(b, 'Accent_03_Grinder_cable', [(-2.45, .72, -1.55), (-2.45, 1.45, -2.08), (-.95, 1.45, -2.08), (-.95, 1.35, -.58)],
         .040, cable_black, bend=.12, sides=lod_pick(b, 8, 6, 4))


def _g3(b):
    machine = _local('MachinePaint'); water = _local('Water')
    # The existing manufacturing set is dominated by textured dark iron and
    # exposed structure. Keep stainless for wear surfaces, not the whole plinth.
    _pad(b, iron); _workline(b)
    b.box('Hero_Grinder_base', (-.65, .66, .58), (3.20, .72, 1.12), iron, bevel=.07)
    b.box('Hero_Grinder_bed', (-.65, 1.00, .58), (2.82, .25, .78), machine, bevel=.045)
    b.box('Hero_Grinder_painted_bed_stripe', (-.65, .96, 1.145),
          (2.92, .20, .035), blue, bevel=.008)
    b.box('Hero_Headstock', (-1.65, 1.30, .58), (.62, .62, .66), machine, bevel=.05)
    b.box('Hero_Tailstock', (.35, 1.27, .58), (.48, .54, .52), iron, bevel=.04)
    b.box('Hero_Wheelhead', (.92, 1.42, .05), (1.38, 1.14, .72), blue, bevel=.07)
    moving(b, 'GrinderWheel', (.76, 1.25, .42), lambda: (
        b.cyl('Hero_Grinding_wheel', (.76, 1.25, .42), .50, .09, iron, axis='x', n=lod_pick(b, 28, 16, 10)),
        b.cyl('Hero_Wheel_hub', (.76, 1.25, .42), .13, .16, iron, axis='x', n=lod_pick(b, 14, 10, 6))))
    def grinder_table():
        b.box('Hero_Grinder_table', (-.55, 1.08, .67), (1.82, .15, .48), stainless, bevel=.018)
        b.cyl('Hero_Work_between_centres', (-.55, 1.34, .67), .10, 1.45, iron, axis='x', n=lod_pick(b, 14, 10, 6))
    moving(b, 'GrinderTable', (-.55, 1.00, .67), grinder_table)
    b.box('Surface_grinder_base', (1.75, .70, -.82), (1.55, .82, 1.18), iron, bevel=.07)
    b.box('Surface_grinder_column', (2.15, 1.45, -1.10), (.92, 1.82, .90), blue, bevel=.06)
    b.box('Surface_grinder_service_panel', (2.15, 1.48, -.635),
          (.66, 1.22, .035), blue, bevel=.018)
    if b.lod != 'far':
        for y in (1.15, 1.35, 1.55):
            b.box('Surface_grinder_vent_slot', (2.15, y, -.612),
                  (.42, .035, .018), iron, bevel=.004)
        for x in (-1.90, .60):
            for z in (.18, .98):
                b.box('Grinder_anchor_foot', (x, .34, z), (.34, .08, .30),
                      iron, bevel=.012)
                b.cyl('Grinder_anchor_bolt', (x, .40, z), .035, .08,
                      stainless, n=8)
    b.box('Surface_wheel_guard', (1.78, 1.62, -.74), (.62, .62, .52), iron, bevel=.14)
    moving(b, 'SurfaceTable', (1.55, .95, -.62), lambda:
        b.box('Surface_magnetic_table', (1.55, .97, -.62), (.78, .16, .42), stainless, bevel=.018))
    b.box('Accent_01_Main_wheel_guard_band', (.76, 1.26, .475), (.12, .82, .76), safety_yellow, bevel=.05)
    b.box('Accent_01_Surface_guard_band', (1.78, 1.62, -.455), (.52, .12, .08), safety_yellow, bevel=.02)
    for x in (-2.2, .2): b.beam('Machine_guard_post', (x, .35, -.28), (x, 1.45, -.28), .05, iron)
    b.beam('Machine_guard_rail', (-2.2, 1.42, -.28), (.2, 1.42, -.28), .05, iron)
    b.box('Accent_01_Gate_post_band', (-2.12, 1.02, -.28), (.12, .36, .12), safety_yellow, bevel=.01)
    b.beam('Accent_02_Pull_wire_post', (-2.45, .35, -.35), (-2.45, 1.48, -.35), .07, signal_red)
    if b.lod != 'far': b.beam('Pull_wire', (-2.45, 1.26, -.35), (.15, 1.26, -.35), .018, signal_red)
    b.box('Filtration_cabinet', (3.10, 1.25, -1.55), (1.45, 2.20, 1.05), machine, bevel=.055)
    b.box('Filtration_painted_top', (3.10, 2.31, -1.55), (1.34, .18, .96), blue, bevel=.035)
    b.box('Filtration_painted_upper_face', (3.10, 1.86, -1.005), (1.34, .72, .08), blue, bevel=.025)
    b.box('Filter_sight_window', (2.36, 1.45, -1.55), (.025, .62, .48), water, bevel=.01)
    if b.lod != 'far':
        for y in (.64, .84, 1.04):
            b.box('Filtration_vent_slot', (3.10, y, -1.015),
                  (.82, .055, .025), iron, bevel=.006)
        for x in (2.55, 3.65):
            b.beam('Filtration_panel_seam', (x, .25, -1.012),
                   (x, 2.22, -1.012), .018, stainless)
    def separator():
        b.cyl('Separator_drum', (3.10, 2.46, -1.55), .44, .78, stainless, axis='x', n=lod_pick(b, 22, 14, 8))
        b.box('Separator_scraper', (3.10, 2.70, -1.12), (.86, .10, .35), iron, bevel=.01)
    moving(b, 'SeparatorDrum', (3.10, 2.46, -1.55), separator)
    _coolant_path(b, (2.85, .65, -1.35))
    pipe(b, 'Coolant_to_grinders', [(2.85, .90, -1.35), (1.20, .90, -1.70), (.76, 1.65, .20)], .045,
         stainless, bend=.20, sides=lod_pick(b, 10, 8, 6))
    _swarf_path(b, (2.45, .76, 1.82))
    pipe(b, 'Mist_header', [(.80, 1.85, .18), (1.25, 2.55, -1.65), (3.15, 2.55, -1.65), (3.15, 4.60, -1.65)],
         .20, stainless, bend=.30, sides=lod_pick(b, 14, 10, 6))
    column(b, 'Mist_header_support', 1.25, -1.65, .30, 2.48, .10, iron)
    b.box('Mist_stack_painted_shroud', (3.15, 3.30, -1.65), (.82, .72, .82), blue, bevel=.08)
    b.cyl('Mist_cowl', (3.15, 4.64, -1.65), .34, .18, stainless, n=lod_pick(b, 16, 10, 8))
    stack_light(b, 'Accent_03_Stack_light', (3.15, 4.50, -1.65), ('green', 'amber', 'red'), pole=.15)
    b.box('Accent_04_North_cable_tray', (.10, 2.35, -2.18), (5.95, .10, .18), cable_black, bevel=.01)
    for x in (-2.55, 2.55):
        column(b, 'North_cable_tray_post', x, -2.18, .30, 2.30, .07, iron)
    for x, y, z in ((-1.4, 1.45, .05), (.85, 1.55, .10), (2.0, 1.62, -1.10), (3.05, 1.55, -1.52)):
        pipe(b, 'Accent_04_Motor_drop', [(x, 2.35, -2.18), (x, y, z)], .026, cable_black,
             bend=.12, sides=lod_pick(b, 8, 6, 4))
        if b.lod != 'far': b.box('Accent_04_Isolator', (x, y+.22, z), (.20, .32, .14), cabinet_grey, bevel=.02)
    b.box('Part_washer', (2.35, 1.02, 1.38), (1.00, 1.40, .78), stainless, bevel=.05)
    b.box('Inspection_plate', (.95, .93, 2.12), (1.05, .14, .62), stainless, bevel=.018)
    b.box('Gauge_cabinet', (-.15, 1.20, 2.12), (.78, 1.72, .48), cabinet_grey, bevel=.045)


def _g4(b):
    casing = _local('CasingGrey'); water = _local('Water'); air_band = _local('AirBand')
    _pad(b, iron); _workline(b)
    b.box('Hero_CNC_base', (-.90, .58, -.72), (3.30, .66, 2.55), casing, bevel=.07)
    b.box('Hero_CNC_back', (-.90, 1.70, -1.83), (3.00, 2.55, .18), casing, bevel=.03)
    b.box('Hero_CNC_roof', (-.90, 2.82, -.72), (3.00, .18, 2.40), blue, bevel=.04)
    b.box('Hero_CNC_west_wall', (-2.31, 1.68, -.72), (.18, 2.42, 2.30), casing, bevel=.025)
    b.box('Hero_CNC_east_wall', (.51, 1.68, -.72), (.18, 2.42, 2.30), casing, bevel=.025)
    b.box('Hero_CNC_south_lintel', (-.90, 2.44, .38), (3.00, .58, .18), casing, bevel=.025)
    # Panel breaks and anchor hardware give the large late-tech enclosure the
    # same believable construction density as the established casting assets.
    for x in (-1.72, -.90, -.08):
        b.beam('Hero_CNC_back_panel_seam', (x, .48, -1.935),
               (x, 2.72, -1.935), .018, iron)
    if b.lod != 'far':
        for y in (.82, 1.04, 1.26):
            b.box('Hero_CNC_back_vent', (-.90, y, -1.945),
                  (.72, .045, .025), iron, bevel=.004)
        for x in (-2.18, .38):
            for z in (-1.58, .12):
                b.box('Hero_CNC_anchor_foot', (x, .34, z), (.34, .08, .34),
                      iron, bevel=.012)
                b.cyl('Hero_CNC_anchor_bolt', (x, .40, z), .035, .08,
                      stainless, n=8)
    for name, x in (('left', -1.84), ('right', .05)):
        b.box('Hero_Open_door_' + name, (x, 1.58, .48), (.92, 1.95, .08), stainless, bevel=.02)
        b.box('Hero_Door_glass_' + name, (x, 1.62, .525), (.42, 1.05, .018), glass, bevel=.008)
    b.box('Hero_Internal_bed', (-.90, .95, -.70), (1.65, .32, 1.35), iron, bevel=.04)
    b.box('Hero_Spindle_head', (-.90, 2.05, -1.12), (.72, .92, .65), casing, bevel=.06)
    if b.lod != 'far':
        for x in (-2.18, -1.68, -1.18, -.68, -.18, .32):
            b.box('Hero_CNC_lower_vent', (x, .68, .565), (.30, .055, .025),
                  stainless, bevel=.006)
        for x in (-2.25, .45):
            b.beam('Hero_CNC_corner_trim', (x, .42, .48),
                   (x, 2.70, .48), .025, stainless)
    moving(b, 'Trunnion', (-.90, 1.25, -.58), lambda: (
        b.cyl('Hero_Trunnion_cradle', (-.90, 1.25, -.58), .50, 1.10, iron, axis='x', n=lod_pick(b, 24, 14, 8)),
        b.cyl('Hero_Trunnion_table', (-.90, 1.43, -.58), .40, .12, stainless, n=lod_pick(b, 20, 12, 8))))
    b.cyl('Hero_Tool_magazine', (-2.42, 1.90, -1.03), .60, .82, casing, axis='x', n=lod_pick(b, 24, 14, 8))
    def tool_changer():
        b.cyl('ToolChanger_hub', (-1.72, 1.90, -1.10), .16, .18, casing, axis='z', n=lod_pick(b, 14, 10, 6))
        b.beam('ToolChanger_twin_arm', (-2.02, 1.90, -1.10), (-1.42, 1.90, -1.10), .09, casing)
        if b.lod != 'far':
            for x in (-2.06, -1.38): b.box('ToolChanger_gripper', (x, 1.90, -1.10), (.16, .22, .16), casing, bevel=.02)
    moving(b, 'ToolChanger', (-1.72, 1.90, -1.10), tool_changer)
    b.box('EDM_base', (1.70, .68, .92), (1.78, .72, 1.55), casing, bevel=.065)
    b.box('EDM_column', (2.15, 1.58, .62), (.78, 1.72, .72), casing, bevel=.06)
    b.box('EDM_painted_upper_band', (1.70, 2.31, .92), (1.68, .26, 1.45), blue, bevel=.045)
    b.box('EDM_tank', (1.45, 1.10, 1.00), (.92, .64, .78), glass, bevel=.04)
    b.box('EDM_dielectric', (1.45, 1.00, 1.00), (.82, .35, .68), water, bevel=.02)
    def wire_head():
        b.box('WireHead_upper', (1.55, 1.72, .86), (.35, .42, .35), casing, bevel=.035)
        b.cyl('WireHead_guide', (1.55, 1.42, .86), .05, .38, stainless, n=lod_pick(b, 10, 8, 6))
    moving(b, 'WireHead', (1.55, 1.65, .86), wire_head)
    b.cyl('Robot_pedestal', (-.05, .58, .78), .43, .58, stainless, n=lod_pick(b, 18, 12, 8))
    def robot():
        b.cyl('Accent_03_Robot_shoulder', (-.05, 1.05, .78), .28, .42, robot_orange, axis='z', n=lod_pick(b, 18, 12, 8))
        b.beam('Accent_03_Robot_upper_arm', (-.05, 1.12, .78), (.45, 1.82, .55), .20, robot_orange)
        b.cyl('Accent_03_Robot_elbow', (.45, 1.82, .55), .22, .30, robot_orange, axis='z', n=lod_pick(b, 16, 10, 8))
        b.beam('Accent_03_Robot_forearm', (.45, 1.82, .55), (.08, 2.12, .22), .16, robot_orange)
        b.cyl('Accent_03_Robot_wrist', (.08, 2.12, .22), .13, .28, robot_orange, axis='z', n=lod_pick(b, 14, 10, 6))
        if b.lod != 'far': b.beam('Accent_03_Robot_gripper', (-.08, 2.15, .12), (.24, 2.15, .12), .055, robot_orange)
    moving(b, 'RobotArm', (-.05, .87, .78), robot)
    b.box('Pallet_rack', (-2.85, 1.05, 1.65), (2.10, 1.52, .62), stainless, bevel=.025)
    for y in (.58, 1.05, 1.52): b.box('Pallet_shelf', (-2.85, y, 1.42), (1.95, .09, .70), stainless, bevel=.01)
    if b.lod != 'far':
        for y in (.68, 1.15):
            for x in (-3.55, -2.95, -2.35): b.cyl('Fixture_pallet', (x, y, 1.35), .22, .08, iron, n=10)
    b.box('Coolant_plant', (.95, .78, -2.22), (1.55, .92, .78), stainless, bevel=.05)
    b.box('Coolant_filter', (.55, 1.28, -2.22), (.62, .48, .62), casing, bevel=.045)
    _coolant_path(b, (.95, .65, -2.22))
    for i, target in enumerate(((-.90, 2.12, -1.25), (1.65, 1.35, .62))):
        pipe(b, 'High_pressure_feed', [(.95, 1.12, -2.22), target], .045, stainless,
             bend=.20, sides=lod_pick(b, 10, 8, 6))
        b.cyl('Accent_07_Coolant_line_band', (.75+i*.28, 1.18, -2.22), .075, .08, air_band,
              axis='x', n=lod_pick(b, 12, 8, 6))
    def chip_conveyor():
        b.beam('ChipConveyor_belt', (.10, .65, -1.65), (2.65, 1.32, .05), .34, iron)
        b.cyl('ChipConveyor_drive', (2.65, 1.32, .05), .24, .48, iron, axis='z', n=lod_pick(b, 16, 10, 8))
    moving(b, 'ChipConveyor', (2.65, 1.30, .05), chip_conveyor)
    b.box('Briquetter', (2.65, .82, .72), (.92, 1.22, .72), casing, bevel=.055)
    _swarf_path(b, (2.40, .76, 1.74))
    for x in (-3.80, 3.25): b.beam('Guard_frame', (x, .35, 1.95), (x, 2.35, 1.95), .07, stainless)
    b.beam('Guard_head_rail', (-3.80, 2.35, 1.95), (3.25, 2.35, 1.95), .07, stainless)
    for x in (-2.70, 2.20):
        b.box('Guard_glass_panel', (x, 1.35, 1.98), (.80, 1.20, .035), glass, bevel=.006)
    b.box('Accent_02_Guard_LED', (-.25, 2.30, 2.02), (5.30, .055, .035), led_teal, bevel=.004)
    for x in (-3.55, 2.95): b.beam('Accent_04_Light_curtain_post', (x, .35, 1.72), (x, 2.28, 1.72), .075, safety_yellow)
    for x in (-3.25, -2.35, -1.45):
        b.box('Control_cabinet', (x, 1.25, -2.36), (.72, 1.82, .52), casing, bevel=.045)
        b.box('Control_cabinet_door', (x, 1.25, -2.085), (.62, 1.62, .035), cabinet_grey, bevel=.018)
        if b.lod != 'far':
            for j in range(3): b.cyl('Cabinet_selector', (x-.18+j*.18, 1.62, -2.64), .035, .035, iron, axis='z', n=8)
    b.box('Accent_06_Cable_tray', (-.45, 2.42, -2.50), (6.10, .10, .18), cable_black, bevel=.01)
    for x in (-3.18, 2.28):
        column(b, 'Cable_tray_support', x, -2.50, .30, 2.37, .07, iron)
    for x, y, z in ((-1.0, 2.0, -1.65), (-.05, .75, .78), (1.85, 1.65, .45), (.95, 1.15, -2.22)):
        pipe(b, 'Accent_06_Cable_drop', [(x, 2.42, -2.50), (x, y, z)], .026, cable_black,
             bend=.12, sides=lod_pick(b, 8, 6, 4))
    b.box('Metrology_plate', (3.28, .91, .22), (.82, .14, .62), stainless, bevel=.018)
    b.beam('Metrology_column', (3.28, .98, .04), (3.28, 2.08, .04), .12, cabinet_grey)
    b.box('Accent_02_Metrology_LED', (3.28, 2.12, .10), (.76, .08, .12), led_teal, bevel=.01)
    pipe(b, 'Mist_stack', [(-.90, 2.90, -1.72), (2.95, 3.15, -1.72), (2.95, 5.20, -1.72)], .18,
         stainless, bend=.28, sides=lod_pick(b, 14, 10, 6))
    column(b, 'Mist_header_support', 1.05, -1.72, .30, 2.98, .10, iron)
    b.box('Mist_stack_painted_shroud', (2.95, 3.34, -1.72), (.82, .72, .82), blue, bevel=.08)
    b.cyl('Mist_cowl', (2.95, 5.24, -1.72), .31, .16, stainless, n=lod_pick(b, 16, 10, 8))
    b.beam('Beacon_mast', (2.95, 5.28, -1.72), (2.95, 5.50, -1.72), .045, stainless)
    b.box('Accent_01_Mast_LED', (2.99, 4.48, -1.72), (.035, 2.42, .055), led_teal, bevel=.004)
    stack_light(b, 'Accent_05_Stack_light', (2.95, 5.48, -1.72),
                ('green', 'amber', 'red'), pole=.12)


def build(b):
    {'machine_tool_g1': _g1, 'machine_tool_g2': _g2,
     'machine_tool_g3': _g3, 'machine_tool_g4': _g4}[SPEC['id']](b)


export_candidate(build, port_markers())
