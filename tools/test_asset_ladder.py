"""Incremental promotion must never skip predecessors or hide installed successors."""
import argparse
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import asset_ladder

ROOT = Path(__file__).resolve().parent.parent
loader = importlib.machinery.SourceFileLoader('prefix_preview', str(ROOT/'tools/asset-preview'))
spec = importlib.util.spec_from_loader(loader.name, loader)
preview = importlib.util.module_from_spec(spec)
loader.exec_module(preview)


class PrefixTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name)
        folder = self.project/'data/catalog'; folder.mkdir(parents=True)
        (folder/'ladders.json').write_bytes((ROOT/'data/catalog/ladders.json').read_bytes())
        (folder/'buildings.json').write_text('[]')
        self.routes = ['machine_tool_g1', 'machine_tool_g2', 'machine_tool_g3']

    def test_contiguous_prefix_retains_future_rung_in_deferred_evidence(self):
        scope = asset_ladder.prefix_scope(self.project, 'machine_tool_g3', self.routes)
        self.assertEqual(scope['included'], self.routes)
        self.assertEqual(scope['deferred'], ['machine_tool_g4', 'machine_tool_g5'])

    def test_missing_predecessor_endpoint_foreign_or_future_route_rejected(self):
        for routes in [self.routes[1:], self.routes[:2], self.routes+['machine_tool_g4'], self.routes+['gas_storage_g1']]:
            with self.assertRaises(ValueError):
                asset_ladder.prefix_scope(self.project, 'machine_tool_g3', routes)
        with self.assertRaisesRegex(ValueError, 'Unknown'):
            asset_ladder.prefix_scope(self.project, 'missing', self.routes)

    def test_installed_successor_cannot_be_hidden(self):
        (self.project/'data/catalog/buildings.json').write_text(json.dumps([{'id':'machine_tool_g4'}]))
        with self.assertRaisesRegex(ValueError, 'later rung is already installed'):
            asset_ladder.prefix_scope(self.project, 'machine_tool_g3', self.routes)

    def test_preview_routes_scope_to_real_ladder_test_without_changing_registry(self):
        stage = self.project/'stage'; stage.mkdir()
        godot = self.project/'godot'; godot.touch()
        args = argparse.Namespace(route='machine_tool_g3', staging=str(stage),
            also=[r+'='+str(stage) for r in self.routes[:2]], output=str(self.project/'preview'),
            godot=str(godot), kinds=None, tests=None, ladder=False, ladder_through='machine_tool_g3')
        build = preview.load_asset_build(ROOT)
        before = (self.project/'data/catalog/ladders.json').read_bytes()
        steps = preview.plan(args, self.project, build)
        command = steps['commands']['tests']['ladder_test']
        self.assertEqual(command[-2:], ['--through','machine_tool_g3'])
        self.assertEqual(steps['ladder_scope']['included'], self.routes)
        self.assertEqual((self.project/'data/catalog/ladders.json').read_bytes(), before)
        args.ladder_through = None; args.ladder = True
        with self.assertRaisesRegex(ValueError, 'machine_tool_g4'):
            preview.plan(args, self.project, build)


if __name__ == '__main__':
    unittest.main()
