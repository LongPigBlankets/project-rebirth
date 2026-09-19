#!/usr/bin/env python3
"""tools/dedupe_textures.py: a GLB's embedded pictures become references to the project's one copy."""
import io, json, struct, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dedupe_textures as dedupe
from PIL import Image


def png(colour, optimise=False):
    buffer = io.BytesIO(); Image.new('RGB', (4, 4), colour).save(buffer, 'PNG', optimize=optimise); return buffer.getvalue()


def glb_with(images):
    binary = b'\x01\x02\x03\x04\x05\x06\x07\x08'          # a mesh buffer view that must survive
    views = [{"buffer": 0, "byteOffset": 0, "byteLength": 8}]
    document = {"asset": {"version": "2.0"}, "accessors": [{"bufferView": 0, "componentType": 5121, "count": 8, "type": "SCALAR"}], "images": []}
    for name, data in images:
        binary += b'\x00' * (-len(binary) % 4)
        views.append({"buffer": 0, "byteOffset": len(binary), "byteLength": len(data)}); binary += data
        document["images"].append({"name": name, "mimeType": "image/png", "bufferView": len(views) - 1})
    document["bufferViews"] = views; document["buffers"] = [{"byteLength": len(binary)}]
    return document, binary


class DedupeTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.project = Path(self.temp.name)
        for folder in ('assets/buildings/shared', 'assets/buildings/power', 'scripts'):
            (self.project / folder).mkdir(parents=True)
        # The project's copy is encoded differently from the embedded one: only the pixels match.
        (self.project / 'assets/buildings/shared/Iron_color.png').write_bytes(png((10, 20, 30), optimise=True))
        (self.project / 'assets/buildings/power/model_Iron_color.png').write_bytes(png((10, 20, 30)))
        (self.project / 'assets/buildings/power/model_Iron_color.png.import').write_text('[remap]')
        (self.project / 'scripts/factory.gd').write_text('load("res://assets/buildings/shared/Iron_color.png")')
        document, binary = glb_with([('Iron_color', png((10, 20, 30))), ('Brand_new', png((200, 0, 0)))])
        dedupe.write_glb(self.project / 'assets/buildings/power/model.glb', document, binary)

    def tearDown(self): self.temp.cleanup()

    def test_known_picture_is_referenced_and_mesh_data_survives(self):
        _groups, canonical, keep, _glbs = dedupe.survey(self.project)
        self.assertIn(Path('assets/buildings/shared/Iron_color.png'), keep)        # the one code names
        self.assertNotIn(Path('assets/buildings/power/model_Iron_color.png'), keep)
        with self.assertRaises(ValueError):                                       # an unknown picture is refused in a sweep
            dedupe.rewrite(self.project, Path('assets/buildings/power/model.glb'), dict(canonical), execute=False)
        _b, _a, created = dedupe.rewrite(self.project, Path('assets/buildings/power/model.glb'), canonical, execute=True, write_new_into='assets/buildings/power')
        self.assertEqual([p.as_posix() for p in created], ['assets/buildings/power/model_Brand_new.png'])
        document, binary = dedupe.read_glb(self.project / 'assets/buildings/power/model.glb')
        self.assertEqual([i['uri'] for i in document['images']], ['../shared/Iron_color.png', 'model_Brand_new.png'])
        self.assertTrue(all('bufferView' not in i for i in document['images']))
        self.assertEqual(len(document['bufferViews']), 1)
        view = document['bufferViews'][document['accessors'][0]['bufferView']]
        self.assertEqual(binary[view['byteOffset']:view['byteOffset'] + view['byteLength']], bytes(range(1, 9)))

    def test_sweep_deletes_only_unreferenced_duplicates(self):
        (self.project / 'assets/buildings/power/model.glb').unlink()
        document, binary = glb_with([('Iron_color', png((10, 20, 30)))])
        dedupe.write_glb(self.project / 'assets/buildings/power/model.glb', document, binary)
        self.assertEqual(dedupe.main(['--project', str(self.project), '--execute']), 0)
        self.assertFalse((self.project / 'assets/buildings/power/model_Iron_color.png').exists())
        self.assertFalse((self.project / 'assets/buildings/power/model_Iron_color.png.import').exists())
        self.assertTrue((self.project / 'assets/buildings/shared/Iron_color.png').exists())


if __name__ == '__main__':
    unittest.main()
