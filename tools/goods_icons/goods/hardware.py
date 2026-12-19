"""Inventory views for the eight hardware models shared with the loose goods kit.

Keep the HUD composition separate from ground placement and cargo dimensions.
"""


def hardware_source(good):
    # Several source files define different versions of the same local helper.
    # Give each a private namespace while sharing the kit's active camera rig.
    source = RB_ROOT.parents[1] / 'art_source/goods_icons/kit/loose' / ('rb_' + good + '.py')
    env = globals().copy()

    def setup(view):
        camera = rb_setup(view)
        env.update(RB_VIEW=camera, SUN_DIR=SUN_DIR)
        return camera

    env['rb_setup'] = setup
    exec(compile(source.read_text(), str(source), 'exec'), env)
    return env


def build_fastener():
    model = hardware_source('fastener')
    # Preserve the crosshead revision, with deeper grooves and a longer bright crest.
    RB_VIEWS['fastener']['elevation'] = 21
    RB_PALETTE['fastener_steel']['ramp'] = ((56, 65, 83), (154, 155, 163), (207, 203, 199))
    parts = model['RB_FASTENER']
    parts['nail'].update(at=(-.53, 5.16), heading=46, shank=.091, head=.185)
    parts['bolt'].update(at=(-.11, 3.29), length=2.69, thread=(.18,.29,.23,.29))
    parts['screw'].update(length=3.03, heading=52, thread=(.21,.35,.25,.27))
    return model['build_fastener']()


def build_frame():
    model = hardware_source('frame')
    parts = model['RB_FRAME']
    parts['steel'].update(high=1.48, post=(.134,.24), beam=(.137,.02), brace=(.125,.09), edge=(.028,.026))
    parts['timber'].update(turn=-8, high=1.52)
    parts['ladder'].update(at=(.10,-1.455), heading=47, rail=(.26,.205,.99,.045))
    RB_PALETTE['fr_steel']['ramp'] = ((43,57,78),(81,101,128),(153,174,203))
    RB_PALETTE['fr_timber']['ramp'] = ((163,87,34),(233,151,63),(255,212,140))
    return model['build_frame']()


def build_insulator():
    model = hardware_source('insulator')
    parts = model['RB_INSULATOR']
    post = parts['post']
    post.update(stud=(.135,.31), nut=(.255,.2), glint=(.06,.95,.25),
                flange=(.50,.134), holes=(4,.057,.399,0))
    # Round the lips of the ceramic sheds and let the neck show between them.
    post['shed'] = ((.08,.27),(.04,.40),(.012,.54),(.0,.61),(.018,.644),(.045,.654),
                    (.084,.638),(.131,.604),(.222,.52),(.314,.401),(.386,.293),(.40,.27))
    parts['grommet'].update(at=(1.04,-.37), runs=39, size=1.24)
    RB_VIEWS['insulator']['elevation'] = 16
    RB_PALETTE['ins_steel']['ramp'] = ((60,71,91),(141,150,164),(206,205,199))
    # The glaze reflection turns along the lip rather than ending in a dot.
    lens = model['rb_ins_lens']
    def glint(a, b, width, **options):
        if (a, b, width) == post['glint']:
            return [(a,-.47),(.086,.31),(.15,.68),(.18,-.14),
                    (.55,-.24),(b,-.16),(.61,-.45),(.22,-.54)]
        return lens(a, b, width, **options)
    model['rb_ins_lens'] = glint
    return model['build_insulator']()


def build_moving_parts():
    model = hardware_source('moving_parts')
    # Show more of the tooth flanks and leave the connecting rod's bore open.
    parts = model['RB_MOVING']
    parts['gear'].update(turn=20, tooth=(.18,.32), root=.764, ring=(.45,.116))
    parts['stand'].update(across=1.36, back=16)
    parts['piston'].update(grooves=((.153,.203),(.25,.298)))
    parts['impeller'].update(at=(-.103,-.15), blades=6, sweep=-64, phase=27, blade_thick=.063)
    RB_PALETTE['mp_wheel']['ramp'] = ((25,38,58),(151,164,182),(199,206,213))
    RB_PALETTE['mp_piston']['ramp'] = ((23,36,54),(101,113,132),(179,185,196))
    info = model['build_moving_parts']()
    # Darken the recessed back plate so even the far vanes read against it.
    plate = bpy.data.objects['impeller'].data
    plate.materials.append(rb_flat('bore'))
    for face in plate.polygons:
        if .16 <= face.center.z < .34 and face.normal.z > 0:
            face.material_index = len(plate.materials) - 1
    return info


def build_sheet():
    model = hardware_source('sheet')
    parts = model['RB_SHEET']
    # Open the view into the copper curl. Keep the blue sheet's rolled lip clear.
    parts['plate'].update(scale=.958, at=(-.85,1.23))
    parts['corrugated'].update(at=(.792,1.73), turn=-19, wide=1.21, wave=.22, deep=1.68, crest=.44)
    parts['coated'].update(at=(.325,.515), wide=1.81, deep=1.08, hem=(.104,264,.25))
    parts['copper'].update(at=(.124,-1.17), turn=-14, long=1.84, wide=1.38, curl=(.575,222,.12))
    RB_VIEWS['sheet']['elevation'] = 42
    info = model['build_sheet']()
    # Separate the shadow inside the copper roll from the bright rolled edge.
    copper = bpy.data.objects['sheet_copper'].data
    copper.materials.append(rb_tone('sheet_copper', 0))
    copper.materials.append(rb_tone('sheet_copper_glow', 2))
    for face in copper.polygons:
        if face.index % 4 == 1 and face.center.z > .05:
            face.material_index = 1
        elif face.index % 4 == 0 and face.center.z > .05:
            face.material_index = 2
    return info


def build_tool():
    model = hardware_source('tool')
    parts = model['RB_TOOL']
    parts['mill'].update(scale=.81, turn=19)
    parts['hammer'].update(eye=(-.68,-1.24,2.34), roll=43, toward=.29, slope=54)
    # Keep the end of the handle tucked behind the drill, as drawn.
    width, depth, stations = parts['hammer']['handle']
    length = .765
    parts['hammer']['handle'] = (width, depth, tuple((u*length,r) for u,r in stations))
    # The grain is laid out separately in absolute handle coordinates.
    def detail(kit, name, path, *args, **kwargs):
        if name.startswith('tool_hammer_grain_'):
            path = [(u*length, t) for u,t in path]
        return rb_print(kit, name, path, *args, **kwargs)
    model['rb_print'] = detail
    parts['drill'].update(heading=23, tilt=16, scale=.825, at=(-.175,-4.735))
    RB_PALETTE['tl_red']['ramp'] = ((107,27,22),(176,42,27),(223,74,46))
    RB_PALETTE['tl_iron']['ramp'] = ((26,39,56),(68,81,103),(154,160,172))
    RB_PALETTE['tl_wood']['ramp'] = ((131,65,24),(205,113,36),(247,171,71))
    return model['build_tool']()


def build_vessel():
    model = hardware_source('vessel')
    parts = model['RB_VESSEL']
    shell = parts['steel']
    RB_VIEWS['vessel']['elevation'] = 21
    shell.update(runs=-1, clear=.245, holes=(6,.040,.284), streak=(.19,.086), shell=1.64, at=(.02,-1.285))
    parts['tank'].update(cap_plastic='vessel_steel', cap_ribs=14, corner=.21)
    RB_PALETTE['vessel_steel']['ramp'] = ((13,34,56),(146,151,163),(202,198,191))
    RB_PALETTE['vessel_teal']['ramp'] = ((8,43,60),(19,94,98),(48,142,138))
    RB_PALETTE['vessel_glaze']['ramp'] = ((138,46,19),(213,74,22),(236,107,40))
    info = model['build_vessel']()
    # The reference splits the steel reflection horizontally across both heads.
    body = bpy.data.objects['vessel_steel'].data
    body.materials.append(rb_tone('vessel_steel', 0))
    for face in body.polygons:
        if face.center.z < shell['clear'] + 1.25 * shell['radius']:
            face.material_index = len(body.materials) - 1
    return info


def build_wire():
    model = hardware_source('wire')
    parts = model['RB_WIRE']
    parts['coil'].update(at=(-.72,2.81), outer=.71, wire=.057, turns=2.04,
                         drift=(.06,.18), shrink=.078, tail=.39, slope=.21)
    parts['coil']['from'] = 320
    parts['spool'].update(at=(.77,2.635), flange=.585, hole=.265, high=.84)
    # Widen the cut end enough to separate the seven strands at inventory size.
    parts['cable'].update(centre=(-.96,-1.525), curve=1.76, radius=.71, soft_taper=True, taper=1.05, end=.4, to=102,
                          core=.60, strand=.188, glint=(.065,.86,.115))
    parts['cable']['from'] = 25
    RB_PALETTE['wire_jacket']['ramp'] = ((11,24,41),(22,36,53),(86,96,116))
    RB_PALETTE['wire_wound']['ramp'] = ((154,51,24),(218,74,32),(245,133,64))
    RB_PALETTE['wire_spool']['ramp'] = ((19,32,53),(52,66,85),(83,97,117))
    # Warm recessed copper between the strand faces.
    info = model['build_wire']()
    bpy.data.objects['wire_cable_core'].data.materials[0] = rb_tone('wire_strand', 0)
    return info
