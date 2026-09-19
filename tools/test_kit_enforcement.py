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
        (self.project / 'tools/blender').mkdir()
        for path in (PROJECT / 'tools/blender').iterdir():
            if path.suffix == '.py':
                os.symlink(path, self.project / 'tools/blender' / path.name)
        shutil.copytree(PROJECT / 'tools/candidates', self.project / 'tools/candidates')
        shutil.copytree(PROJECT / 'data/catalog', self.project / 'data/catalog')

    def edit(self, relative, change):
        path = self.project / relative
        data = json.loads(path.read_text())
        change(data)
        path.write_text(json.dumps(data, indent=2))

    def build(self, kind, builder='burner_builder.py'):
        output = Path(self.tmp.name, 'out-' + kind)
        result = subprocess.run([str(BLENDER), '--background', '--factory-startup', '--python-exit-code', '1', '--python', str(self.project / 'tools/blender' / builder),
                                 '--', '--project', str(self.project), '--output', str(output), '--kit', str(KIT), '--kind', kind],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=600)
        return result, output

    def test_strict_family_builds_clean_and_records_style_and_fittings(self):
        result, output = self.build('burner_g2')
        self.assertEqual(result.returncode, 0, result.stdout[-2000:])
        self.assertNotIn('STYLE_PROBLEM', result.stdout)
        metrics = json.loads((output / 'burner_g2_metrics.json').read_text())
        # burners.json carries no style_enforcement flag: strict is the default.
        self.assertNotIn('style_enforcement', json.loads((self.project / 'tools/candidates/burners.json').read_text()))
        self.assertEqual(metrics['style']['enforcement'], 'strict')
        self.assertEqual(metrics['style']['problems'], [])
        self.assertEqual(metrics['style']['materials']['Power_Iron'], 'Shared_Iron')
        self.assertIn('cable_black', metrics['style']['accents'])
        self.assertEqual(metrics['port_fittings']['exhaust_out'], {'node': 'PortFitting_exhaust_out_out', 'class': 'exhaust', 'kind': 'out', 'fitting': 'duct_flange_soot', 'own_body': False, 'own_body_width': None})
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

    def test_a_token_name_with_another_colour_is_refused(self):
        # The same builder, but it repaints the iron after the kit made it, and makes a red material called Power_Brick.
        source = (PROJECT / 'tools/blender/burner_builder.py').read_text()
        marker = "exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))\n"
        self.assertIn(marker, source)
        tampered = source.replace(marker, marker + "iron.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.8,.05,.05,1)\nbrick=mat('Power_Brick',(.9,.1,.1))\n", 1)
        (self.project / 'tools/blender/tampered_builder.py').write_text(tampered)
        result, _ = self.build('burner_g1', 'tampered_builder.py')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Material Power_Iron (Shared_Iron) has albedo [0.8, 0.05, 0.05], the token says [0.115, 0.14, 0.145]', result.stdout)
        self.assertIn('is not from style_tokens.json (a literal colour under the name of Shared_Brick)', result.stdout)

    def test_coverage_pass_does_not_trust_a_token_name_either(self):
        # In report mode the tampered model still exports; the flat-colour pass then has to call the red "brick" unknown.
        source = (PROJECT / 'tools/blender/burner_builder.py').read_text()
        marker = "exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))\n"
        (self.project / 'tools/blender/tampered_builder.py').write_text(source.replace(marker, marker + "brick=mat('Power_Brick',(.9,.1,.1))\n", 1))
        self.edit('tools/candidates/burners.json', lambda data: data.update(style_enforcement='report'))
        result, output = self.build('burner_g1', 'tampered_builder.py')
        self.assertEqual(result.returncode, 0, result.stdout[-1500:])
        measured = subprocess.run([str(BLENDER), '--background', '--factory-startup', '--python-exit-code', '1', '--python', str(PROJECT / 'tools/blender/review_render.py'),
                                   '--', '--glb', str(output / 'burner_g1.glb'), '--out', str(output / 'coverage'), '--views', 'none', '--coverage', '--project', str(self.project)],
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=600)
        self.assertRegex(measured.stdout, r"COVERAGE_PROBLEM burner_g1 Power_Brick\S* is named after Shared_Brick but its colour is \[0\.9, 0\.1, 0\.1\]")
        coverage = json.loads((output / 'burner_g1_metrics.json').read_text())['coverage']
        self.assertGreater(coverage['summary']['unknown'], 0.05)

    def test_safety_yellow_near_a_port_is_refused(self):
        self.edit('data/catalog/style_tokens.json', lambda data: data['coverage'].update(yellow_clearance_m=1.6))
        result, _ = self.build('burner_g3')
        self.assertNotEqual(result.returncode, 0)
        self.assertRegex(result.stdout, r'Port \w+: safety yellow \(\w+\) within 1\.6 m of the port')


if __name__ == '__main__':
    unittest.main()
