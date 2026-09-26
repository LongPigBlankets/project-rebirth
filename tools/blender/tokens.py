"""Loader for data/catalog/style_tokens.json: colours, materials, technology-level rules and port classes.

Plain Python with no Blender imports, so tools/validate_specs.py, the tests and the Blender scripts
(candidate_kit.py, review_render.py) all read the same table the game reads through
scripts/style_tokens.gd.

    import tokens
    T = tokens.load(project)
    T.material('Shared_Iron')            # albedo, roughness, metallic, factory names, ...
    T.material_problems(['Accent_Brass'], 4)   # -> ['Accent_Brass is not allowed at TL4 (TL2-TL3)']
"""
import json
import math
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import asset_contract
from pathlib import Path

TOKEN_PATH = 'data/catalog/style_tokens.json'
FACTORIES = ('power', 'retort', 'workshop')
PREFIXES = {'power': 'Power', 'retort': 'Retort', 'workshop': 'Workshop'}


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def linear_to_srgb(c):
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def hex_to_linear(text):
    """'ed9753' -> linear RGB triple."""
    text = text.lstrip('#')
    return tuple(srgb_to_linear(int(text[i:i + 2], 16) / 255) for i in (0, 2, 4))


class Tokens:
    def __init__(self, data):
        self.data = data
        self.industries = data['industries']
        self.tech_levels = data['tech_levels']
        self.materials = data['materials']
        self.local_materials = {k: v for k, v in data.get('local_materials', {}).items() if not k.startswith('_')}
        for entry in self.local_materials.values():
            # Family materials are named <Factory prefix>_<name> by the kit's paint() and glow().
            entry.setdefault('factory_names', {factory: prefix + '_' + entry['name'] for factory, prefix in PREFIXES.items()})
        self.ports = {k: v for k, v in data['ports'].items() if not k.startswith('_')}
        self.coverage = data['coverage']
        self.port_fitting = data['port_fitting']
        self.legibility = data['legibility']
        self._by_name = {}
        for token, entry in self.all_materials().items():
            self._by_name[token] = token
            for name in entry.get('factory_names', {}).values():
                self._by_name[name] = token

    # ---------------------------------------------------------------- materials
    def all_materials(self):
        return {**self.materials, **self.local_materials}

    def material(self, token):
        return self.all_materials()[token]

    def token_for_name(self, name):
        """Token for a token name or any factory material name ('Power_Iron' -> 'Shared_Iron'); None if unknown.

        Blender and glTF importers append '.001' to duplicate names, so that suffix is ignored."""
        base = name.rsplit('.', 1)[0] if name.rsplit('.', 1)[-1].isdigit() else name
        return self._by_name.get(base)

    def factory_name(self, token, factory):
        entry = self.material(token)
        return entry.get('factory_names', {}).get(factory, token)

    def accent_id(self, token):
        """'brass' for Accent_Brass, 'led_teal' for Emissive_LedTeal, None for base materials."""
        entry = self.material(token)
        if entry.get('accent'):
            return entry['accent']
        coverage = entry.get('coverage', '')
        return coverage.split('.', 1)[1] if coverage.startswith('accent.') else None

    def allowed_at(self, token, tech_level):
        low, high = self.material(token).get('tech_levels', [1, 5])
        return low <= int(tech_level) <= high

    def material_problems(self, used_tokens, tech_level, waived_accents=(), family=None, waived_materials=()):
        """Rule breaks for a set of material tokens at a technology level, as readable strings.

        waived_materials: tokens the spec may use outside their technology levels (material_waivers, with a reason)."""
        problems = []
        if str(tech_level) not in self.tech_levels:
            return ['Unknown tech_level %r' % (tech_level,)]
        accents = set()
        for token in sorted(set(used_tokens)):
            entry = self.material(token)
            scope = entry.get('families')
            if scope and family and family not in scope:
                problems.append('%s belongs to %s, not to the %s family' % (token, ' and '.join(scope), family))
            if not self.allowed_at(token, tech_level) and token not in waived_materials:
                low, high = entry.get('tech_levels', [1, 5])
                problems.append('%s is not allowed at TL%s (TL%d-TL%d)' % (token, tech_level, low, high))
            if self.accent_id(token):
                accents.add(self.accent_id(token))
        for accent in self.tech_levels[str(tech_level)].get('required_accents', []):
            if accent not in accents and accent not in waived_accents:
                problems.append('TL%s requires the %s accent (or an accent_waivers entry with a reason)' % (tech_level, accent))
        return problems

    # ---------------------------------------------------------------- ports
    def port_problems(self, port):
        """Rule breaks for one spec or catalog port dictionary."""
        cls = port.get('transport_class')
        if cls not in self.ports:
            return ['port %s: unknown transport_class %r' % (port.get('id'), cls)]
        heights = self.ports[cls]['heights']
        if not any(abs(float(port.get('height', -1)) - h) < 1e-6 for h in heights):
            return ['port %s: height %s is not a %s tier %s' % (port.get('id'), port.get('height'), cls, heights)]
        return []

    def band_area(self, port, own_body_width=None):
        """Square metres of class band a port's fitting presents, mirroring candidate_kit.port_fitting()."""
        cls = asset_contract.fitting(port, self.data)
        style = cls['fitting']
        band_w = self.port_fitting['band_width_m']
        if style == 'none_inboard_box':
            return 0.0
        if own_body_width and style in ('chute_mouth', 'roller_end', 'launder'):
            return own_body_width * band_w
        if 'radius_m' in cls:
            r = cls['radius_m']
            band_r = r + max(.04, r * .25) + .045
            return math.pi * (band_r ** 2 - (r * .6) ** 2)
        if style == 'square_throat':
            a = cls['aperture_m']
            return (a + 2 * band_w) ** 2 - a ** 2
        if style == 'chute_mouth':
            a = cls['aperture_m']
            return (a + .03) * (band_w if port['kind'] == 'out' else max(.30, a))
        if style == 'roller_end':
            return cls['width_m'] * (.314 if port['kind'] == 'out' else .05)
        return (cls.get('width_m', .4) + .12) * band_w   # launder

    def port_color_linear(self, cls):
        return hex_to_linear(self.ports[cls]['color'])


def load(project):
    return Tokens(json.loads(Path(project, TOKEN_PATH).read_text()))
