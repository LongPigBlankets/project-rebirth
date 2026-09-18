"""Candidate-kit enforcement, run through Blender. Skipped when Blender or the sprite kit is missing.

A throwaway project (links to the real assets and builders, copies of the specs and catalog) lets the
tests break a spec or a token and watch export_candidate() refuse the build.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parent.parent
BLENDER = Path(os.environ.get('BLENDER_BIN') or shutil.which('blender') or '/Applications/Blender.app/Contents/MacOS/Blender')
KIT = Path(os.environ.get('REBIRTH_SPRITE_KIT') or '/Users/crisu/Price of Everything/blender-assets/sprite_kit.py')


@unittest.skipUnless(BLENDER.is_file() and KIT.is_file(), 'needs Blender and the sprite kit')
class KitEnforcementTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name, 'project')
        (self.project / 'tools').mkdir(parents=True)
        (self.project / 'data').mkdir()
        os.symlink(PROJECT / 'assets', self.project / 'assets')
        os.symlink(PROJECT / 'tools/blender', self.project / 'tools/blender')
        shutil.copytree(PROJECT / 'tools/candidates', self.project / 'tools/candidates')
        shutil.copytree(PROJECT / 'data/catalog', self.project / 'data/catalog')

    def edit(self, relative, change):
        path = self.project / relative
        data = json.loads(path.read_text())
        change(data)
        path.write_text(json.dumps(data, indent=2))

    def build(self, kind, builder='burner_builder.py'):
        output = Path(self.tmp.name, 'out-' + kind)
        result = subprocess.run([str(BLENDER), '--background', '--factory-startup', '--python-exit-code', '1', '--python', str(PROJECT / 'tools/blender' / builder),
                                 '--', '--project', str(self.project), '--output', str(output), '--kit', str(KIT), '--kind', kind],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=600)
        return result, output

    def test_strict_family_builds_clean_and_records_style_and_fittings(self):
        result, output = self.build('burner_g2')
        self.assertEqual(result.returncode, 0, result.stdout[-2000:])
        self.assertNotIn('STYLE_PROBLEM', result.stdout)
        metrics = json.loads((output / 'burner_g2_metrics.json').read_text())
        self.assertEqual(metrics['style']['enforcement'], 'strict')
        self.assertEqual(metrics['style']['problems'], [])
        self.assertEqual(metrics['style']['materials']['Power_Iron'], 'Shared_Iron')
        self.assertIn('cable_black', metrics['style']['accents'])
        self.assertEqual(metrics['port_fittings']['exhaust_out'], {'node': 'PortFitting_exhaust_out_out', 'class': 'exhaust', 'kind': 'out', 'fitting': 'duct_flange_soot', 'own_body': False})
        self.assertTrue(metrics['port_fittings']['heat_out']['own_body'])
        self.assertLessEqual(metrics['near']['surfaces'], metrics['budget']['surfaces'])

    def test_material_outside_its_technology_level_is_refused(self):
        # Brass is a TL2-TL3 accent; a TL4 rung also needs safety yellow.
        self.edit('tools/candidates/burners.json', lambda data: data['candidates'][0].update(tech_level=4))
        result, _ = self.build('burner_g1')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Accent_Brass is not allowed at TL4 (TL2-TL3)', result.stdout)
        self.assertIn('TL4 requires the safety_yellow accent', result.stdout)

    def test_report_mode_records_the_same_problems_without_failing(self):
        def loosen(data):
            data['style_enforcement'] = 'report'
            data['candidates'][0]['tech_level'] = 4
        self.edit('tools/candidates/burners.json', loosen)
        result, output = self.build('burner_g1')
        self.assertEqual(result.returncode, 0, result.stdout[-2000:])
        problems = json.loads((output / 'burner_g1_metrics.json').read_text())['style']['problems']
        self.assertTrue(any('Accent_Brass' in problem for problem in problems))

    def test_literal_colour_is_refused(self):
        # The burners' air band is a listed family material; without its token it is a literal colour.
        self.edit('data/catalog/style_tokens.json', lambda data: data['local_materials'].pop('Local_AirBand'))
        result, _ = self.build('burner_g3')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("paint('AirBand') is a literal colour", result.stdout)

    def test_safety_yellow_near_a_port_is_refused(self):
        self.edit('data/catalog/style_tokens.json', lambda data: data['coverage'].update(yellow_clearance_m=1.6))
        result, _ = self.build('burner_g3')
        self.assertNotEqual(result.returncode, 0)
        self.assertRegex(result.stdout, r'Port \w+: safety yellow \(\w+\) within 1\.6 m of the port')


if __name__ == '__main__':
    unittest.main()
