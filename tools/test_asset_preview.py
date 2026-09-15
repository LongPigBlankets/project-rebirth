"""Offline preview checks; no Godot run, no project copy of the real repository."""
import argparse
import importlib.machinery
import importlib.util
from pathlib import Path
import tempfile
import unittest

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

    def test_every_install_map_covers_its_outputs_and_stays_in_asset_folders(self):
        for route, installs in build.INSTALLS.items():
            _, _, files = build.EXAMPLES[route]
            self.assertEqual(sorted(files), sorted(installs))
            for destination in installs.values():
                self.assertTrue(destination.startswith(('assets/', 'art_source/')), destination)
            self.assertTrue(build.PREVIEW[route]['kinds'])

    def test_commands_use_the_copy_never_the_live_project(self):
        steps = asset_preview.plan(self.args(output=self.root / 'preview'), self.project, build)
        copy = str(self.root / 'preview' / 'project')
        commands = [steps['commands']['import'], steps['commands']['capture'], *steps['commands']['tests'].values()]
        for command in commands:
            self.assertEqual(command[command.index('--path') + 1], copy)
        self.assertIn('water_wheel', steps['commands']['capture'])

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
