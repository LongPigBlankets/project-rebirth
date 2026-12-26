# The water droplets (Water), after the approved Sunburst mockup (owner: "three droplets, front one bigger"): one big
# droplet in front and two smaller ones behind it, up to the left and the right. Each is a solid of revolution with the
# mockup's outline (a round bottom rising to a point), upright; lit by the set's light in three flat tones, so the lit
# patch and the shaded crescent fall where the light puts them. The cream glints are traced off the mockup
# (prints_water.json) and laid flat just in front of their droplet. The two behind float 0.8 D further back than the
# front one, so nothing passes through anything. Lengths are in the front droplet's width (D = 1).
RB_DROPLETS = {
    # the front droplet's outline, fitted to the mockup's (measured within 0.01 D): a half ellipse below its widest point,
    # 0.5 D across and 0.461 D deep, then r = 0.5 cos(90 deg x s) ** 1.33 up to the point, s rising 0 to 1 over 0.92 D.
    # A smooth curve: the measured points' small bumps put ripples in the tone edges.
    'shape': (0.5, 0.461, 0.92, 1.33),
    'bulb': 0.461,
    # name: (scale, its bulb's centre on screen from the front one's: right, up; how far behind), the mockup's sizes
    # (the two behind 0.012 D further out than in the mockup, to fill the frame's width)
    'drops': {'front': (1.0, 0.0, 0.0, 0.0), 'left': (0.689, -0.397, 0.457, 0.8), 'right': (0.622, 0.469, 0.432, 0.8)},
    # the tones by the cosine between the surface and the set's light: below the first the shade, above the second
    # the lit patch (where the mockup's tone edges fall: the front droplet's lit patch is the bigger)
    'steps': {'front': (0.23, 0.62), 'back': (0.23, 0.74)},
}


def rb_droplet_toon(name, steps, colours):
    """Three flat tones by the cosine between the surface and the set's light, worked out from the normal itself: the
    renderer's ambient light is noisy enough to break up a toon edge on a smooth round surface."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); emis = nt.nodes.new('ShaderNodeEmission')
    geo = nt.nodes.new('ShaderNodeNewGeometry'); dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = SUN_DIR
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    els = ramp.color_ramp.elements
    els[0].position = 0.0; els[0].color = (*colours[0], 1)
    els[1].position = steps[0]; els[1].color = (*colours[1], 1)
    e = els.new(steps[1]); e.color = (*colours[2], 1)
    nt.links.new(geo.outputs['Normal'], dot.inputs[0]); nt.links.new(dot.outputs['Value'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], emis.inputs['Color']); emis.inputs['Strength'].default_value = 1.0
    nt.links.new(emis.outputs[0], out.inputs[0])
    return m


def rb_droplets(K, P=RB_DROPLETS, palettes=None):
    L = {'front': 1, 'left': 2, 'right': 3}; hosts = []
    right, up, back = RB_VIEW['right'], RB_VIEW['up'], RB_VIEW['back']
    prints = json.loads((RB_PARTS_DIR / 'prints_water.json').read_text())
    R0, zb, top, pw = P['shape']
    prof = [(R0 * math.sin(math.radians(90.0 * j / 60)), zb * (1 - math.cos(math.radians(90.0 * j / 60)))) for j in range(61)]
    prof += [(R0 * math.cos(math.radians(90.0 * s)) ** pw, zb + top * s) for s in (j / 120 for j in range(1, 120))] + [(0.0, zb + top)]
    bulb0 = Vector((0.0, 0.0, P['bulb']))
    out = {}
    for key, (k, du, dv, depth) in P['drops'].items():
        tone = '' if key == 'front' else 'back_'
        colours = (palettes or {}).get(key)
        if colours is None:
            colours = [RB_FLAT['water_%s%s' % (tone, s)] for s in ('shade', 'mid', 'lit')]
        mat = rb_droplet_toon('rb_water_%s' % key, P['steps']['front' if key == 'front' else 'back'],
                              [rb_lin(c) for c in colours])
        centre = bulb0 + right * du + up * dv - back * depth          # its bulb's centre
        base = centre - Vector((0.0, 0.0, P['bulb'] * k))
        ob = pw_lathe_z(K, 'rb_water_' + key, [(r * k, z * k) for r, z in prof], mat, (0.0, 0.0), 384)     # fine, so the tone edges run smooth
        for v in ob.data.vertices:
            v.co += base
        ob['part_label'] = L[key]; noink(ob); pw_smooth(ob, 180); pw_clean_water(ob); hosts.append(ob.name)
        # its cream glints, flat in front of it
        lift = back * (0.5 * k + 0.01)
        for j, outline in enumerate(prints[key]):
            rb_print(K, 'rb_water_%s_glint_%d' % (key, j), [tuple(p) for p in outline],
                     lambda u, v, c=centre: c + right * u + up * v + lift, rb_flat('cream_print'), L[key], max_edge=0.03)
        out[key] = tuple(round(c, 3) for c in base)
    return {'hosts': hosts, 'labels': L, 'P': out}
