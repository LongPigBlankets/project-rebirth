"""Offline launcher checks; no Blender execution or live asset replacement."""
import argparse
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import struct
import tempfile
import unittest

loader = importlib.machinery.SourceFileLoader('asset_build', str(Path(__file__).with_name('asset-build')))
spec = importlib.util.spec_from_loader(loader.name, loader)
asset_build = importlib.util.module_from_spec(spec)
loader.exec_module(asset_build)


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.project = self.root / 'project'
        (self.project / 'tools/blender').mkdir(parents=True)
        self.executable = self.root / 'blender'
        self.executable.write_text('# mock executable, never launched\n')
        self.executable.chmod(0o700)
        self.kit = self.root / 'sprite_kit.py'
        self.kit.write_text('# mock kit\n')
        for builder, _, _ in asset_build.EXAMPLES.values():
            (self.project / 'tools/blender' / builder).write_text('# mock builder\n')

    def args(self, example='retort', output=None):
        return argparse.Namespace(example=example, output=str(output or self.root / 'new'), blender=str(self.executable), kit=str(self.kit))

    def test_all_routes_and_exact_kinds(self):
        for name, (builder, kind, files) in asset_build.EXAMPLES.items():
            cmd, out, expected = asset_build.command(self.args(name), self.project)
            self.assertIn(str(self.project / 'tools/blender' / builder), cmd)
            self.assertEqual(expected, files)
            self.assertEqual(cmd[cmd.index('--python-exit-code') + 1], '1')
            self.assertIn('--factory-startup', cmd)
            self.assertFalse(out.exists())
            if kind:
                self.assertEqual(cmd[cmd.index('--kind') + 1], kind)
            else:
                self.assertNotIn('--kind', cmd)

    def test_missing_dependency_fails_without_writes(self):
        self.kit.unlink()
        with self.assertRaisesRegex(ValueError, 'kit missing'):
            asset_build.command(self.args(), self.project)
        self.assertFalse((self.root / 'new').exists())

    def test_existing_output_forbidden(self):
        out = self.root / 'already'
        out.mkdir()
        with self.assertRaisesRegex(ValueError, 'NEW directory'):
            asset_build.command(self.args(output=out), self.project)

    def test_live_destinations_forbidden(self):
        for folder in ['assets', 'art_source', 'tools', 'scripts', 'data', '.git']:
            with self.assertRaisesRegex(ValueError, 'staging folder'):
                asset_build.command(self.args(output=self.project / folder / 'new'), self.project)

    def test_symlink_into_assets_forbidden(self):
        (self.project / 'assets').mkdir()
        link = self.root / 'alias'
        link.symlink_to(self.project / 'assets')
        with self.assertRaisesRegex(ValueError, 'staging folder'):
            asset_build.command(self.args(output=link / 'new'), self.project)

    def test_missing_artifact_fails(self):
        with self.assertRaisesRegex(ValueError, 'Missing'):
            asset_build.validate_outputs(self.root, ['missing.glb'])

    def test_valid_glb_and_report_hash(self):
        payload = json.dumps({'asset': {'version': '2.0'}, 'meshes': [{}], 'nodes': [{}]}).encode()
        payload += b' ' * (-len(payload) % 4)
        blob = struct.pack('<4sII', b'glTF', 2, 20 + len(payload)) + struct.pack('<II', len(payload), 0x4E4F534A) + payload
        (self.root / 'test.glb').write_bytes(blob)
        result = asset_build.validate_outputs(self.root, ['test.glb'])
        self.assertEqual(result['test.glb']['bytes'], len(blob))
        self.assertEqual(len(result['test.glb']['sha256']), 64)

    def test_bad_glb_rejected(self):
        (self.root / 'test.glb').write_bytes(b'not gltf')
        with self.assertRaisesRegex(ValueError, 'Invalid GLB'):
            asset_build.validate_outputs(self.root, ['test.glb'])

    def test_candidate_routes_are_validated_before_blender(self):
        asset_build.check_spec('burner_g2')  # the committed spec and ladder pass
        asset_build.check_spec('retort')     # documented examples have no spec to check
        broken = self.root / 'broken'
        for folder in ['tools/candidates', 'data/catalog', 'tools/blender']:
            (broken / folder).mkdir(parents=True)
        real = Path(__file__).resolve().parent.parent
        for name in ['style_tokens.json', 'ladders.json', 'buildings.json']:
            (broken / 'data/catalog' / name).write_text((real / 'data/catalog' / name).read_text())
        (broken / 'tools/blender/burner_builder.py').write_text('# stand-in\n')
        family = json.loads((real / 'tools/candidates/burners.json').read_text())
        family['candidates'][1]['ports'][0]['height'] = 0.5
        (broken / 'tools/candidates/burners.json').write_text(json.dumps(family))
        with self.assertRaisesRegex(ValueError, 'height 0.5 is not a gas tier'):
            asset_build.check_spec('burner_g2', broken)

    def test_legacy_builder_dependency_provenance_detects_repairs(self):
        import asset_provenance
        builder = self.project / 'tools/blender/condenser_builder.py'
        helper = self.project / 'tools/blender/exhaust_builder.py'
        builder.write_text("source = 'tools/blender/exhaust_builder.py'\n")
        helper.write_text('# original geometry\n')
        manifest = asset_provenance.source_manifest(self.project, 'condenser', builder=builder)
        self.assertIn('tools/blender/condenser_builder.py', manifest['sources'])
        self.assertIn('tools/blender/exhaust_builder.py', manifest['sources'])
        helper.write_text('# changed geometry\n')
        self.assertIn('tools/blender/exhaust_builder.py', asset_provenance.verify_sources(manifest, self.project))


if __name__ == '__main__':
    unittest.main()
