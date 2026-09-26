"""Offline preview checks; no Godot run, no project copy of the real repository."""
import argparse
import importlib.machinery
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

loader = importlib.machinery.SourceFileLoader('asset_preview', str(Path(__file__).with_name('asset-preview')))
spec = importlib.util.spec_from_loader(loader.name, loader)
asset_preview = importlib.util.module_from_spec(spec)
loader.exec_module(asset_preview)
build = asset_preview.load_asset_build(Path(__file__).resolve().parent.parent)


class PreviewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.project = self.root / 'project'
        for folder in ['assets', 'art_source', 'scripts', '.git', '.asset-image', 'test-results']:
            (self.project / folder).mkdir(parents=True)
        (self.project / 'project.godot').write_text('; mock\n')
        self.godot = self.root / 'godot'
        self.godot.write_text('# mock, never launched\n')
        self.staging = self.root / 'staging'
        self.staging.mkdir()

    def args(self, route='water_wheel', output=None, kinds=None, tests=None):
        return argparse.Namespace(route=route, staging=str(self.staging), output=str(output) if output else None,
                                  kinds=kinds, tests=tests, godot=str(self.godot))

    def test_missing_script_error_fails_even_when_godot_exits_zero(self):
        import subprocess
        def missing_script(command, stdout, **kwargs):
            stdout.write("ERROR: Can't load script: res://tests/missing.gd\n")
            stdout.flush()
            return subprocess.CompletedProcess(command, 0)
        with patch.object(asset_preview.subprocess, 'run', side_effect=missing_script):
            result = asset_preview.run_step(['godot'], self.root / 'missing.log', 5)
        self.assertFalse(result['passed'])
        self.assertEqual(result['script_errors'], 1)

    def test_every_install_map_covers_its_outputs_and_stays_in_asset_folders(self):
        for route, installs in build.INSTALLS.items():
            _, _, files = build.EXAMPLES[route]
            self.assertEqual(sorted(files), sorted(installs))
            for destination in installs.values():
                self.assertTrue(destination.startswith(('assets/', 'art_source/')), destination)
            self.assertTrue(build.PREVIEW[route].get('kinds') or build.PREVIEW[route].get('candidate'))

    def test_commands_use_the_copy_never_the_live_project(self):
        steps = asset_preview.plan(self.args(output=self.root / 'preview'), self.project, build)
        copy = str(self.root / 'preview' / 'project')
        commands = [steps['commands']['import'], steps['commands']['capture'], *steps['commands']['tests'].values()]
        for command in commands:
            self.assertEqual(command[command.index('--path') + 1], copy)
        self.assertIn('water_wheel', steps['commands']['capture'])

    def test_candidate_routes_capture_and_validate_from_one_spec_file(self):
        route = next(name for name, preview in build.PREVIEW.items() if preview.get('candidate'))
        steps = asset_preview.plan(self.args(route=route, output=self.root / 'preview'), self.project, build)
        spec = str(self.root / 'preview' / 'candidates.json')
        self.assertEqual([c['id'] for c in steps['candidates']], [route])
        self.assertEqual(steps['commands']['capture'][steps['commands']['capture'].index('--candidates') + 1], spec)
        self.assertNotIn('--kinds', steps['commands']['capture'])
        test = steps['commands']['tests']['candidate_asset_test']
        self.assertEqual(test[test.index('--spec') + 1], spec)
        for destination in steps['installs'].values():
            self.assertTrue(destination.startswith(('assets/', 'art_source/')), destination)

    def test_also_merges_routes_into_one_copy(self):
        other = self.root / 'other-staging'
        other.mkdir()
        args = self.args(output=self.root / 'preview')
        args.also = ['shafts=' + str(other)]
        steps = asset_preview.plan(args, self.project, build)
        self.assertEqual(steps['routes'], ['water_wheel', 'shafts'])
        self.assertIn('piston_chamber', steps['kinds'])
        self.assertTrue(any(source.startswith(str(other)) for source in steps['installs']))
        args.also = ['shafts']
        with self.assertRaisesRegex(ValueError, 'ROUTE=STAGING'):
            asset_preview.plan(args, self.project, build)

    def test_default_output_is_a_new_preview_folder(self):
        steps = asset_preview.plan(self.args(), self.project, build)
        self.assertEqual(steps['output'], self.project / '.asset-image/previews' / 'water_wheel-staging')
        self.assertFalse(steps['output'].exists())

    def test_existing_output_forbidden(self):
        existing = self.root / 'already'
        existing.mkdir()
        with self.assertRaisesRegex(ValueError, 'NEW directory'):
            asset_preview.plan(self.args(output=existing), self.project, build)

    def test_live_destinations_forbidden(self):
        for folder in ['assets', 'art_source', 'scripts', '.git']:
            with self.assertRaisesRegex(ValueError, 'live project directory'):
                asset_preview.plan(self.args(output=self.project / folder / 'preview'), self.project, build)

    def test_routes_without_install_maps_are_refused(self):
        with self.assertRaisesRegex(ValueError, 'install map'):
            asset_preview.plan(self.args(route='template'), self.project, build)

    def test_missing_godot_or_staging_fails_without_writes(self):
        self.godot.unlink()
        with self.assertRaisesRegex(ValueError, 'Godot executable missing'):
            asset_preview.plan(self.args(output=self.root / 'preview'), self.project, build)
        self.assertFalse((self.root / 'preview').exists())

    def test_copy_skips_history_previews_and_test_outputs(self):
        copy = self.root / 'copy'
        asset_preview.copy_project(self.project, copy)
        names = {entry.name for entry in copy.iterdir()}
        self.assertIn('project.godot', names)
        self.assertIn('assets', names)
        self.assertFalse(names & {'.git', '.asset-image', 'test-results'})


if __name__ == '__main__':
    unittest.main()
