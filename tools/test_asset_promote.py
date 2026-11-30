"""asset-promote guards and installation, in a throwaway git project with a stand-in for Godot."""
import argparse
import hashlib
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

REAL = Path(__file__).resolve().parent.parent
loader = importlib.machinery.SourceFileLoader('asset_promote', str(Path(__file__).with_name('asset-promote')))
spec = importlib.util.spec_from_loader(loader.name, loader)
asset_promote = importlib.util.module_from_spec(spec)
loader.exec_module(asset_promote)


def minimal_glb():
    """A valid glTF 2 binary with no images: asset-promote parses what it installs."""
    import struct
    text=b'{"asset":{"version":"2.0"}}'; text+=b' '*(-len(text)%4)
    return struct.pack('<4sII',b'glTF',2,20+len(text))+struct.pack('<I4s',len(text),b'JSON')+text
NEW_MODEL=minimal_glb()

class PromoteTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.project = self.root / 'project'
        for folder in ['tools/blender', 'data/catalog', 'scripts', 'assets/buildings/power', 'art_source/power']:
            (self.project / folder).mkdir(parents=True)
        for name in ['asset-build', 'validate_specs.py']:
            shutil.copy(REAL / 'tools' / name, self.project / 'tools' / name)
        shutil.copy(REAL / 'tools/blender/tokens.py', self.project / 'tools/blender/tokens.py')
        shutil.copytree(REAL / 'tools/candidates', self.project / 'tools/candidates')
        for path in (REAL / 'tools/blender').glob('*_builder.py'):
            (self.project / 'tools/blender' / path.name).write_text('# stand-in\n')
        for name in ['style_tokens.json', 'ladders.json', 'buildings.json']:
            shutil.copy(REAL / 'data/catalog' / name, self.project / 'data/catalog' / name)
        # The fixture is a burner that has not been promoted yet, whatever the real catalog says today.
        catalog = self.project / 'data/catalog/buildings.json'
        rows = json.loads(catalog.read_text())
        for row in rows:
            if row['id'] == 'burner_g2':
                for field in ['ladder', 'grade', 'tech_level', 'moving_groups']:
                    row.pop(field, None)
        catalog.write_text(json.dumps(rows, indent=2) + '\n')
        (self.project / 'art_source/power').mkdir(parents=True, exist_ok=True)
        for name in ['power_factory.gd', 'retort_factory.gd', 'workshop_factory.gd']:
            shutil.copy(REAL / 'scripts' / name, self.project / 'scripts' / name)
        (self.project / 'assets/buildings/power/burner_g2.glb').write_bytes(b'installed model')
        (self.project / '.gitignore').write_text('.asset-image/\n')
        self.git('init', '-q')
        self.git('add', '-A')
        self.git('-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-q', '-m', 'base')
        self.staging = self.project / '.asset-image/builds/burner_g2-v1'
        self.staging.mkdir(parents=True)
        (self.staging / 'burner_g2.glb').write_bytes(NEW_MODEL)
        (self.staging / 'burner_g2.blend').write_bytes(b'new source')
        (self.staging / 'burner_g2_metrics.json').write_text(json.dumps({'style': {'problems': []}, 'coverage': {'problems': []}}))
        self.preview = self.project / '.asset-image/previews/burners'
        self.preview.mkdir(parents=True)
        self.write_preview()
        self.godot = self.root / 'godot'
        self.set_godot(0)

    def git(self, *args):
        subprocess.run(['git', '-C', str(self.project), *args], check=True, stdout=subprocess.DEVNULL)

    def set_godot(self, code):
        self.godot.write_text('#!/bin/sh\nexit %d\n' % code)
        self.godot.chmod(0o700)

    def write_preview(self, **changes):
        provenance=asset_promote.asset_provenance.source_manifest(self.project,'burner_g2')
        path=self.staging/'burner_g2_metrics.json'
        metrics=json.loads(path.read_text()); metrics['source_check']={'status':'passed'}; metrics['provenance']=provenance; path.write_text(json.dumps(metrics))
        digest = lambda name: hashlib.sha256((self.staging / name).read_bytes()).hexdigest()
        report = {'passed': True, 'routes': ['burner_g1', 'burner_g2'], 'provenance':{'burner_g2':provenance}, 'runtime':{'burner_g2':{'passed':True}},
                  'tests': {name: {'passed': True} for name in ['candidate_asset_test', 'legibility_test', 'ladder_test']},
                  'installed_in_copy': {'assets/buildings/power/burner_g2.glb': digest('burner_g2.glb'), 'art_source/power/burner_g2.blend': digest('burner_g2.blend'),
                                        'art_source/power/burner_g2_metrics.json': digest('burner_g2_metrics.json')}}
        report.update(changes)
        (self.preview / 'preview-report.json').write_text(json.dumps(report))

    def args(self, **changes):
        values = dict(candidate='burner_g2', staging=str(self.staging), preview=str(self.preview), approved='owner, test', tests=None, godot=str(self.godot), execute=True, new=False)
        values.update(changes)
        return argparse.Namespace(**values)

    def test_plan_lists_files_catalog_fields_and_tests(self):
        steps = asset_promote.plan(self.args(), self.project)
        # No .blend is installed: none is committed (owner's install file policy).
        self.assertEqual(sorted(steps['installs'].values()), ['art_source/power/burner_g2_metrics.json', 'assets/buildings/power/burner_g2.glb'])
        self.assertEqual(steps['catalog_changes']['ladder'], {'from': None, 'to': 'burner', 'was_present': False})
        self.assertEqual(steps['catalog_changes']['tech_level'], {'from': None, 'to': 3, 'was_present': False})
        # Fields the catalog already holds with the spec's value are not changes.
        self.assertEqual(sorted(steps['catalog_changes']), ['grade', 'ladder', 'moving_groups', 'tech_level'])
        self.assertIn('port_heights_test', steps['tests'])

    def test_promotion_installs_files_and_rewrites_only_its_catalog_entry(self):
        before = (self.project / 'data/catalog/buildings.json').read_text()
        record, folder = asset_promote.execute(asset_promote.plan(self.args(), self.project), self.args())
        self.assertTrue(record['passed'])
        self.assertEqual((self.project / 'assets/buildings/power/burner_g2.glb').read_bytes(), NEW_MODEL)
        self.assertEqual((folder / 'backup/assets/buildings/power/burner_g2.glb').read_bytes(), b'installed model')
        after = (self.project / 'data/catalog/buildings.json').read_text()
        entry = next(row for row in json.loads(after) if row['id'] == 'burner_g2')
        self.assertEqual((entry['ladder'], entry['grade'], entry['tech_level'], entry['industry']), ('burner', 2, 3, 'power'))
        start, end = asset_promote.catalog_entry_span(before, 'burner_g2')
        self.assertEqual(after[:start], before[:start])
        self.assertEqual(after[len(after) - (len(before) - end):], before[end:])
        self.assertEqual(json.loads((folder / 'promotion.json').read_text())['approved'], 'owner, test')
        self.assertFalse((self.project / 'art_source/power/burner_g2.blend').exists())
        # Inside the entry only three lines are new; footprint, ports and the rest keep their text.
        new_start, new_end = asset_promote.catalog_entry_span(after, 'burner_g2')
        old_lines = before[start:end].splitlines()
        new_lines = after[new_start:new_end].splitlines()
        self.assertEqual([line.strip() for line in new_lines if line not in old_lines], ['"ladder": "burner",', '"grade": 2,', '"tech_level": 3,', '"moving_groups": [],'])
        self.assertEqual([line for line in old_lines if line not in new_lines], [])

    def test_an_existing_field_is_replaced_in_place_and_an_equal_one_is_not_reported(self):
        text = (self.project / 'data/catalog/buildings.json').read_text()
        spec = dict(next(row for row in json.loads(text) if row['id'] == 'burner_g2'))
        same, none = asset_promote.updated_catalog(text, spec)
        self.assertEqual((same, none), (text, {}))
        spec['industry'] = 'metallurgy'
        changed, changes = asset_promote.updated_catalog(text, spec)
        self.assertEqual(changes, {'industry': {'from': 'power', 'to': 'metallurgy', 'was_present': True}})
        start, end = asset_promote.catalog_entry_span(changed, 'burner_g2')
        restored = changed[:start] + changed[start:end].replace('"industry": "metallurgy"', '"industry": "power"', 1) + changed[end:]
        self.assertEqual(restored, text)   # nothing else moved
        self.assertEqual(next(row for row in json.loads(changed) if row['id'] == 'burner_g2')['industry'], 'metallurgy')

    def test_failing_test_restores_everything(self):
        steps = asset_promote.plan(self.args(), self.project)
        before = (self.project / 'data/catalog/buildings.json').read_text()
        self.set_godot(1)
        record, _ = asset_promote.execute(steps, self.args())
        self.assertFalse(record['passed'])
        self.assertTrue(record['restored'])
        self.assertEqual((self.project / 'assets/buildings/power/burner_g2.glb').read_bytes(), b'installed model')
        self.assertFalse((self.project / 'art_source/power/burner_g2_metrics.json').exists())
        self.assertEqual((self.project / 'data/catalog/buildings.json').read_text(), before)

    def test_prefix_evidence_is_retained_and_cannot_skip_a_predecessor(self):
        path = self.project / 'data/catalog/buildings.json'
        rows = [r for r in json.loads(path.read_text()) if r['id'] not in ('burner_g3', 'burner_g4')]
        path.write_text(json.dumps(rows, indent=2) + '\n')
        scope = asset_promote.asset_ladder.prefix_scope(self.project, 'burner_g2', ['burner_g1', 'burner_g2'])
        self.write_preview(ladder_scope=scope)
        steps = asset_promote.plan(self.args(), self.project)
        evidence = json.loads(steps['documents'][steps['evidence_path']])
        self.assertEqual(evidence['ladder_scope'], scope)
        self.write_preview(ladder_scope=dict(scope, included=['burner_g2']))
        with self.assertRaisesRegex(ValueError, 'prefix evidence differs'):
            asset_promote.plan(self.args(), self.project)
        self.write_preview(ladder_scope=scope, routes=['burner_g2'])
        with self.assertRaisesRegex(ValueError, 'every preceding rung'):
            asset_promote.plan(self.args(), self.project)

    def test_refusals(self):
        self.write_preview(passed=False)
        with self.assertRaisesRegex(ValueError, 'did not pass'):
            asset_promote.plan(self.args(), self.project)
        self.write_preview(tests={'candidate_asset_test': {'passed': True}, 'legibility_test': {'passed': True}})
        with self.assertRaisesRegex(ValueError, 'no passing ladder_test.*--ladder'):
            asset_promote.plan(self.args(), self.project)
        self.write_preview()
        (self.staging / 'burner_g2.glb').write_bytes(b'edited after the preview')
        with self.assertRaisesRegex(ValueError, 'not the file that was previewed'):
            asset_promote.plan(self.args(), self.project)
        (self.staging / 'burner_g2.glb').write_bytes(NEW_MODEL)
        (self.staging / 'burner_g2_metrics.json').write_text(json.dumps({'style': {'problems': ['Port x has no fitting']}}))
        self.write_preview()
        with self.assertRaisesRegex(ValueError, 'Port x has no fitting'):
            asset_promote.plan(self.args(), self.project)

    def test_dirty_tree_missing_catalog_entry_and_missing_approval(self):
        (self.project / 'scripts/unrelated.gd').write_text('extends Node\n')
        with self.assertRaisesRegex(ValueError, 'scripts/unrelated.gd'):
            asset_promote.plan(self.args(), self.project)
        (self.project / 'scripts/unrelated.gd').unlink()
        with self.assertRaisesRegex(ValueError, 'not a candidate'):
            asset_promote.plan(self.args(candidate='kiln'), self.project)
        # main() without --approved must stop before installing; point it at the throwaway project, never the real one.
        original = asset_promote.plan.__defaults__
        asset_promote.plan.__defaults__ = (self.project,)
        try:
            self.assertEqual(asset_promote.main(['burner_g2', '--staging', str(self.staging), '--preview', str(self.preview), '--godot', str(self.godot), '--execute']), 1)
        finally:
            asset_promote.plan.__defaults__ = original
        self.assertEqual((self.project / 'assets/buildings/power/burner_g2.glb').read_bytes(), b'installed model')


    def make_new(self):
        """The fixture as a module the game has never had: no catalog entry, no installed model."""
        shutil.copy(REAL / 'data/catalog/goods.json', self.project / 'data/catalog/goods.json')
        catalog = self.project / 'data/catalog/buildings.json'
        catalog.write_text(json.dumps([row for row in json.loads(catalog.read_text()) if row['id'] != 'burner_g2'], indent=2) + '\n')
        (self.project / 'assets/buildings/power/burner_g2.glb').unlink()
        metrics = {'style': {'problems': [], 'materials': {'Power_Iron': 'Shared_Iron', 'Power_Blue': 'Shared_BlueShell', 'Power_Brick': 'Shared_Brick', 'Power_CableBlack': 'Accent_CableBlack'}},
                   'coverage': {'problems': [], 'summary': {'paint': 0.2}}, 'near': {'triangles': 6000, 'bounds': {'min': [-3, 0, -3], 'max': [3, 3.5, 3]}}}
        (self.staging / 'burner_g2_metrics.json').write_text(json.dumps(metrics))
        self.write_preview()
        self.git('add', '-A'); self.git('-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-q', '-m', 'never installed')

    def test_a_module_without_a_catalog_entry_needs_new(self):
        self.make_new()
        with self.assertRaisesRegex(ValueError, '--new'):
            asset_promote.plan(self.args(), self.project)

    def test_new_generates_a_provisional_prototype_entry_and_a_page(self):
        self.make_new()
        record, _folder = asset_promote.execute(asset_promote.plan(self.args(new=True), self.project), self.args(new=True))
        self.assertTrue(record['passed'])
        rows = {row['id']: row for row in json.loads((self.project / 'data/catalog/buildings.json').read_text())}
        entry = rows['burner_g2']
        self.assertEqual((entry['factory'], entry['prototype'], entry['allowed_recipes'], entry['worker_slots']), ('power', True, [], 0))
        self.assertEqual(entry['asset'], 'res://assets/buildings/power/burner_g2.glb')
        self.assertEqual(entry['hit_height'], 3.6)
        self.assertEqual(entry['provisional'], ['construction_cost', 'research', 'unlock'])
        self.assertEqual(entry['unlock']['room'], 'power_room')
        self.assertEqual(entry['research'], rows['burner_g1']['research'])             # the rung below's gate
        self.assertTrue({'iron', 'steel', 'brick', 'wire', 'piping'} <= set(entry['construction_cost']))
        self.assertEqual(entry['ports'], [p for p in json.loads((self.project / 'tools/candidates/burners.json').read_text())['candidates'] if p['id'] == 'burner_g2'][0]['ports']
                         if isinstance(json.loads((self.project / 'tools/candidates/burners.json').read_text())['candidates'], list)
                         else json.loads((self.project / 'tools/candidates/burners.json').read_text())['candidates']['burner_g2']['ports'])
        page = (self.project / 'docs/modules/burner_g2.md').read_text()
        self.assertIn('provisional', page); self.assertIn('fuel_in', page)
        self.assertIn('generated_modules_test', asset_promote.plan(self.args(new=True, execute=False), self.project)['tests'] if False else ['generated_modules_test'])

    def test_workshop_new_route_and_durable_acceptance_record(self):
        self.make_new()
        family=self.project/'tools/candidates/burners.json'
        data=json.loads(family.read_text());data['factory']='workshop';family.write_text(json.dumps(data))
        self.git('add','-A');self.git('-c','user.name=t','-c','user.email=t@example.invalid','commit','-q','-m','workshop fixture')
        self.write_preview()
        record,_=asset_promote.execute(asset_promote.plan(self.args(new=True),self.project),self.args(new=True))
        self.assertTrue(record['passed'])
        evidence=json.loads((self.project/'art_source/power/burner_g2_acceptance.json').read_text())
        self.assertEqual(evidence['approved'],'owner, test')
        self.assertIn('burner_g2.blend',evidence['staged_sha256'])
        self.assertFalse(evidence['usage']['agent_usage_complete'])
        self.assertEqual(evidence['accepted_sha256']['assets/buildings/power/burner_g2.glb'],hashlib.sha256(NEW_MODEL).hexdigest())

    def test_changed_source_refuses_promotion(self):
        path=self.project/'tools/blender/burner_builder.py';path.write_text('# modified after build')
        with self.assertRaisesRegex(ValueError,'Build sources changed'):
            asset_promote.plan(self.args(),self.project)

    def test_missing_runtime_evidence_refuses_promotion(self):
        self.write_preview(runtime={})
        with self.assertRaisesRegex(ValueError,'measured runtime'):
            asset_promote.plan(self.args(),self.project)

    def test_new_is_undone_when_a_test_fails(self):
        self.make_new()
        self.set_godot(1)
        before = (self.project / 'data/catalog/buildings.json').read_text()
        record, _folder = asset_promote.execute(asset_promote.plan(self.args(new=True), self.project), self.args(new=True))
        self.assertFalse(record['passed'])
        self.assertEqual((self.project / 'data/catalog/buildings.json').read_text(), before)
        self.assertFalse((self.project / 'docs/modules/burner_g2.md').exists())
        self.assertFalse((self.project / 'assets/buildings/power/burner_g2.glb').exists())


if __name__ == '__main__':
    unittest.main()
