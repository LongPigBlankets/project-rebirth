"""Offline checks on data/catalog/style_tokens.json and its Python loader; no Blender or Godot."""
import json
from pathlib import Path
import sys
import unittest

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT / 'tools/blender'))
import tokens  # noqa: E402


class TokenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = tokens.load(PROJECT)

    def test_sections_and_levels(self):
        self.assertEqual(sorted(self.t.tech_levels), ['1', '2', '3', '4', '5', '6'])
        for industry in ['metallurgy', 'manufacturing', 'chemistry', 'power', 'agriculture', 'civic']:
            row = self.t.industries[industry]
            self.assertRegex(row['paint_color'], r'^#[0-9a-f]{6}$')
            self.assertLess(row['luminance_band'][0], row['luminance_band'][1])
        self.assertIn(self.t.data['default_industry'], self.t.industries)
        for row in self.t.tech_levels.values():
            for key in ['paint_share', 'accent_share']:
                self.assertLessEqual(row[key][0], row[key][1])

    def test_materials_bind_in_every_factory_under_one_name(self):
        seen = {}
        variables = set()
        for token, entry in self.t.materials.items():
            self.assertNotIn(entry['var'], variables, token)
            variables.add(entry['var'])
            for factory in tokens.FACTORIES:
                name = self.t.factory_name(token, factory)
                self.assertNotIn(name, seen, '%s and %s share the material name %s' % (token, seen.get(name), name))
                seen[name] = token
                self.assertEqual(self.t.token_for_name(name), token)
                self.assertEqual(self.t.token_for_name(name + '.001'), token)
            low, high = entry['tech_levels']
            self.assertTrue(1 <= low <= high <= 6, token)
        self.assertIsNone(self.t.token_for_name('Power_MachinePaint_Literal'))

    def test_only_the_shell_is_paintable_and_its_names_say_so(self):
        paintable = [k for k, v in self.t.materials.items() if v['paintable']]
        self.assertEqual(paintable, ['Shared_BlueShell'])

    def test_required_accents_exist_and_are_allowed_at_their_level(self):
        accents = {self.t.accent_id(k): k for k in self.t.materials if self.t.accent_id(k)}
        for level, row in self.t.tech_levels.items():
            for accent in row['required_accents']:
                self.assertIn(accent, accents)
                self.assertTrue(self.t.allowed_at(accents[accent], level), (accent, level))

    def test_technology_level_rules(self):
        self.assertEqual(self.t.material_problems(['Shared_Stainless','Emissive_LedTeal'], 6), [])
        problems = self.t.material_problems(['Shared_Iron', 'Shared_Stainless', 'Accent_Brass'], 2)
        self.assertEqual(problems, ['Shared_Stainless is not allowed at TL2 (TL4-TL6)'])
        problems = self.t.material_problems(['Shared_Iron', 'Accent_Brass', 'Accent_SafetyYellow'], 4)
        self.assertEqual(problems, ['Accent_Brass is not allowed at TL4 (TL2-TL3)'])
        self.assertIn('requires the safety_yellow accent', self.t.material_problems(['Shared_Iron'], 4)[0])
        self.assertEqual(self.t.material_problems(['Shared_Iron'], 3, waived_accents=['cable_black']), [])
        self.assertEqual(self.t.material_problems(['Shared_Iron'], 9), ['Unknown tech_level 9'])

    def test_every_port_in_the_catalog_and_the_specs_is_on_a_class_tier(self):
        ports = []
        for building in json.loads((PROJECT / 'data/catalog/buildings.json').read_text()):
            ports += [(building['id'], p) for p in building.get('ports', [])]
        for path in sorted((PROJECT / 'tools/candidates').glob('*.json')):
            for entry in json.loads(path.read_text())['candidates']:
                ports += [(entry['id'], p) for p in entry['ports']]
        self.assertGreater(len(ports), 150)
        for owner, port in ports:
            self.assertEqual(self.t.port_problems(port), [], owner)
        self.assertIn('not a gas tier', self.t.port_problems({'id': 'x', 'transport_class': 'gas', 'height': 0.5})[0])
        self.assertIn('unknown transport_class', self.t.port_problems({'id': 'x', 'transport_class': 'plasma', 'height': 1})[0])

    def test_colour_conversion(self):
        r, g, b = tokens.hex_to_linear('ffffff')
        self.assertAlmostEqual(r, 1.0)
        self.assertAlmostEqual(tokens.linear_to_srgb(tokens.srgb_to_linear(0.5)), 0.5)
        for cls, row in self.t.ports.items():
            self.assertEqual(len(row['color']), 6, cls)


if __name__ == '__main__':
    unittest.main()
