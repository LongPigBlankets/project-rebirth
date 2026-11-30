"""Olefins (`olefins`): a storage sphere on short legs with a double-bond mark. Ethylene and
propylene are stored at the plant in spheres like this. Two marks:
  'cc'  C=C, the double bond spelled out.
  'r'   R on a single bond to a double bond (R-CH=CH2 drawn as a chemist would): the general
        formula of the family, with R = H in ethylene and methyl in propylene."""
OLEFINS_REVISION = 'olefins_v1'
OLEFINS_MARK = 'r'


def build_olefins(mark=None, name='olefins'):
    mark = mark or OLEFINS_MARK
    rb_setup('front'); K = Kit(open_collection('ICON_' + name))
    s = rb_storage_sphere(K, body='enamel_aqua', trim='steel_dark'); label = s['labels']['body']
    at = lambda lift, du, dv: (lambda u, v: s['on_ball'](lift)(u + du, v + dv))
    ink = rb_flat('ink_print')

    def letter(text, u, v, height):
        rb_on_surface(K, formula_mesh(K.col, '%s_%s_%d' % (name, text, len(K.col.objects)), text, ink, height * 1.2, height, chemical=False), at(0.006, u, v), label)

    def stroke_mark(points, width):
        rb_print(K, '%s_bond_%d' % (name, len(K.col.objects)), rb_polyline_outline(points, width), s['on_ball'](0.006), ink, label)
    if mark == 'cc':
        for u in (-0.170, 0.210):
            letter('C', u, -0.110, 0.22)
        for v in (-0.148, -0.072):
            stroke_mark([(-0.052, v), (0.092, v)], 0.038)
    else:
        letter(*RB_OLEFIN_MARK['letter'])
        for line in rb_olefin_strokes():
            stroke_mark(line, RB_OLEFIN_MARK['width'])
    info = rb_contract(K, s['hosts'], 'storage sphere on six short legs: girdle, flanged outlet on top, one pipe down the side, double-bond mark (%s)' % mark, OLEFINS_REVISION)
    info['dimensions'] = {'sphere': dict(s['P']), 'mark': mark}
    return info
