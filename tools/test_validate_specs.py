"""validate_specs.py against the real specs, and against copies with one fault injected each."""
import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT / 'tools'))
import validate_specs  # noqa: E402


class ValidateSpecsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name)
        for folder in ['tools/candidates', 'data/catalog', 'tools/blender']:
            (self.project / folder).mkdir(parents=True)
        for path in (PROJECT / 'tools/candidates').glob('*.json'):
            shutil.copy(path, self.project / 'tools/candidates')
        for name in ['style_tokens.json', 'ladders.json', 'buildings.json']:
            shutil.copy(PROJECT / 'data/catalog' / name, self.project / 'data/catalog')
        for path in (PROJECT / 'tools/blender').glob('*_builder.py'):
            (self.project / 'tools/blender' / path.name).write_text('# stand-in\n')

    def edit(self, relative, change):
        path = self.project / relative
        data = json.loads(path.read_text())
        change(data)
        path.write_text(json.dumps(data, indent=2))

    def candidate(self, family, index, change):
        self.edit('tools/candidates/' + family, lambda data: change(data['candidates'][index]))

    def errors(self, only=None):
        return [message for _, message in validate_specs.validate(self.project, only).errors]

    def assertError(self, fragment, only=None):
        found = self.errors(only)
        self.assertTrue(any(fragment in message for message in found), '%r not in %s' % (fragment, found))

    def test_the_committed_specs_and_ladders_pass(self):
        report = validate_specs.validate(PROJECT)
        self.assertEqual(report.errors, [])
        self.assertEqual(self.errors(), [])

    def test_unknown_industry_and_tech_level(self):
        self.candidate('burners.json', 0, lambda c: c.update(industry='alchemy'))
        self.candidate('burners.json', 1, lambda c: c.update(tech_level=7))
        self.assertError("unknown industry 'alchemy'")
        self.assertError('unknown tech_level 7')

    def test_legacy_category_is_named(self):
        def legacy(c):
            c['category'] = c.pop('industry')
        self.candidate('lances.json', 0, legacy)
        self.assertError('renamed to "industry"')
        self.assertEqual(validate_specs.fix(self.project, None), ['lances.json'])
        self.assertEqual(self.errors(), [])

    def test_port_class_height_and_edge(self):
        self.candidate('burners.json', 0, lambda c: c['ports'][0].update(transport_class='plasma'))
        self.candidate('burners.json', 1, lambda c: c['ports'][0].update(height=0.5))
        self.candidate('compressors.json', 0, lambda c: c['ports'][0].update(offset=[1, 1]))
        self.assertError("unknown transport_class 'plasma'")
        self.assertError('height 0.5 is not a gas tier')
        self.assertError('is not on the west edge it faces')

    def test_rung_contract_needs_a_declared_delta(self):
        self.candidate('burners.json', 2, lambda c: c['ports'][2].update(direction='south', offset=[1, 2]))
        self.assertError('port heat_out direction is south, the ladder contract says east')
        self.candidate('compressors.json', 3, lambda c: c['ports'].append({'id': 'oil_in', 'offset': [1, 0], 'direction': 'north', 'kind': 'in', 'transport_class': 'liquid', 'height': 0.65}))
        self.assertError('port oil_in is not in the ladder contract')

    def test_delta_needs_a_reason_and_accumulates(self):
        def strip(data):
            del data['ladders'][0]['rungs'][1]['contract_delta']['reason']
        self.edit('data/catalog/ladders.json', strip)
        self.assertError('contract_delta needs a "reason"')
        # G3 inherits G2's added exhaust port without repeating the delta.
        self.assertFalse(any('burner_g3' in message for message in self.errors()))

    def test_tech_level_and_grade_order(self):
        def lower(data):
            data['ladders'][0]['rungs'][2]['tech_level'] = 2
        self.edit('data/catalog/ladders.json', lower)
        self.assertError('tech_level 2 is lower than the rung before it (3)')
        self.assertError('spec tech_level 4 differs from the ladder registry (2)')

    def test_budget_order_and_missing_builder(self):
        self.candidate('compressors.json', 2, lambda c: c['budget'].update(near=9000, medium=4000, far=2000))
        self.assertError('near budget 9000 is smaller than the rung before it')
        (self.project / 'tools/blender/lance_builder.py').unlink()
        self.assertError('builder tools/blender/lance_builder.py does not exist')

    def test_catalog_must_agree_with_an_installed_spec(self):
        def move(rows):
            row = next(r for r in rows if r['id'] == 'injection_lance')
            row['ports'][0]['height'] = 1.2
        self.edit('data/catalog/buildings.json', move)
        self.assertError('catalog port lance_out height is 1.2')

    def test_enclosure_fields(self):
        self.candidate('generators.json', 0, lambda c: c.update(tall_elements=[{'name': 'Exciter', 'x': 2.9, 'z': 0, 'radius': 0.4, 'height': 3.0}]))
        self.candidate('generators.json', 1, lambda c: c.update(height_max=9.0))
        self.assertError('tall element Exciter lies outside the footprint')
        self.assertError('exceeds the high roof class')

    def test_a_rung_the_registry_does_not_list_is_refused(self):
        def add_rung(data):
            rung = copy.deepcopy(data['candidates'][3])
            rung.update(id='burner_g5', name='Burner G5', grade=5)
            data['candidates'].append(rung)
        self.edit('tools/candidates/burners.json', add_rung)
        self.assertError('burner ladder, but data/catalog/ladders.json lists no such rung')
        self.assertError('lists no such rung', {'burner_g5'})

    def test_ladder_field_is_required_and_null_is_explicit(self):
        self.candidate('compressors.json', 0, lambda c: c.pop('ladder'))
        self.assertError('no "ladder" field')
        self.candidate('compressors.json', 0, lambda c: c.update(ladder=None, grade=None))
        warnings = [message for _, message in validate_specs.validate(self.project).warnings]
        self.assertTrue(any('on no ladder, although other candidates of this family are rungs' in message for message in warnings))

    def test_strict_is_the_default_and_report_is_a_visible_opt_out(self):
        warnings = [(scope, message) for scope, message in validate_specs.validate(PROJECT).warnings if 'style_enforcement is "report"' in message]
        flagged = sorted(path.name for path in (PROJECT / 'tools/candidates').glob('*.json') if json.loads(path.read_text()).get('style_enforcement') == 'report')
        self.assertEqual(sorted(scope for scope, _ in warnings), flagged)
        for migrated in ['burners.json', 'process_chambers.json', 'compressors.json', 'shops.json']:
            self.assertNotIn(migrated, flagged)
        self.edit('tools/candidates/burners.json', lambda data: data.update(style_enforcement='lenient'))
        self.assertError('style_enforcement must be one of strict, report')

    def test_single_candidate_scope(self):
        self.candidate('shops.json', 0, lambda c: c.update(industry='alchemy'))
        self.assertEqual(self.errors({'burner_g2'}), [])
        self.assertError('no candidate spec for nothing_here', {'nothing_here'})


if __name__ == '__main__':
    unittest.main()
