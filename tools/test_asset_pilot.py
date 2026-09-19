import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import asset_pilot as pilot
import asset_provenance as provenance


class PilotTests(unittest.TestCase):
    def test_three_scoped_ladders_and_pending_gallery(self):
        manifest=pilot.read(pilot.PROJECT/pilot.PILOT/'pilot.json')
        self.assertEqual([len(l['assets']) for l in manifest['ladders']],[3,4,4])
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'gallery';r=pilot.gallery(out,[])
            self.assertEqual(len(r['rows']),3)
            self.assertEqual(sum(len(row['assets']) for row in r['rows']),11)
            text=(out/'index.html').read_text()
            self.assertEqual(text.count('<article>'),11);self.assertNotIn('<img ',text)
            self.assertFalse(r['accepted'])
            self.assertTrue(all(a['status']=='Pending production' for row in r['rows'] for a in row['assets']))
            with self.assertRaisesRegex(ValueError,'NEW'):pilot.gallery(out,[])

    def test_missing_results_stay_visible_as_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            file=Path(tmp)/'result.json';pilot.write(file,{'assets':{'gas_storage_g1':{'staging':tmp+'/missing'}}})
            result=pilot.gallery(Path(tmp)/'gallery',[file])
            self.assertEqual(result['rows'][0]['assets'][0]['status'],'Needs attention')
            self.assertTrue(result['rows'][0]['assets'][0]['issues'])

    def test_isometric_scale_uses_largest_envelope_not_individual_model(self):
        a={'footprint':[3,3],'height_max':4};b={'footprint':[6,6],'height_max':15}
        c=pilot.row_camera([a,b]);self.assertEqual(c,pilot.row_camera([b,a]))
        self.assertEqual(c['target'],[0,0,7.5]);self.assertEqual(c['direction'],[-1,-1,1])
        self.assertGreater(c['ortho_scale'],pilot.row_camera([a])['ortho_scale'])

    def test_shared_usage_linked_once_and_unknown_not_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'ledger.jsonl';event={'event_id':'request-1','asset_id':'ladder:test','asset_ids':['a','b'],'run_id':'run','stage':'build','actor':'agent','attempt':1,'outcome':'pending','usage':None}
            provenance.append_event(path,event)
            self.assertEqual(len(path.read_text().splitlines()),1)
            for asset in ['a','b']:
                result=provenance.usage_summary(path,asset);self.assertFalse(result['agent_usage_complete']);self.assertEqual(len(result['events']),1)

    def test_other_builder_changes_do_not_invalidate_transitive_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);builders=root/'tools/blender';builders.mkdir(parents=True)
            candidates=root/'tools/candidates';candidates.mkdir()
            (builders/'selected_builder.py').write_text("source = 'helper_builder.py'\n")
            (builders/'helper_builder.py').write_text('x=1\n')
            other=builders/'other_builder.py';other.write_text('x=1\n')
            pilot.write(candidates/'selected.json',{'builder':'selected_builder.py','candidates':[{'id':'selected'}]})
            manifest=provenance.source_manifest(root,'selected')
            self.assertNotIn('tools/blender/other_builder.py',manifest['sources'])
            other.write_text('x=2\n');self.assertEqual(provenance.verify_sources(manifest,root),[])
            (builders/'helper_builder.py').write_text('x=2\n')
            self.assertEqual(provenance.verify_sources(manifest,root),['tools/blender/helper_builder.py'])

    def test_absolute_builder_dependency_is_external_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp);root=base/'project';builders=root/'tools/blender';builders.mkdir(parents=True)
            candidates=root/'tools/candidates';candidates.mkdir()
            external=base/'sprite_kit.py';external.write_text('x=1\n')
            (builders/'selected_builder.py').write_text('kit = '+repr(str(external))+'\n')
            pilot.write(candidates/'selected.json',{'builder':'selected_builder.py','candidates':[{'id':'selected'}]})
            manifest=provenance.source_manifest(root,'selected')
            self.assertEqual(manifest['external_sources'],{str(external):provenance.digest(external)})
            self.assertNotIn(str(external),manifest['sources'])
            self.assertEqual(provenance.verify_sources(manifest,root),[])
            external.write_text('x=2\n')
            self.assertEqual(provenance.verify_sources(manifest,root),['external source: '+str(external)])

    def test_forged_or_changed_capture_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);stage=root/'stage';stage.mkdir();preview=root/'preview';(preview/'captures').mkdir(parents=True)
            source={'asset_id':'asset','sources':{}}
            metrics={'provenance':source};pilot.write(stage/'asset_metrics.json',metrics)
            (stage/'asset.glb').write_bytes(b'model');(stage/'asset.blend').write_bytes(b'source')
            report={name:{'sha256':provenance.digest(stage/name)} for name in ['asset.glb','asset.blend','asset_metrics.json']};report['provenance']=source
            pilot.write(stage/'build-report.json',report);pilot.write(stage/'source-check.json',{'status':'passed'})
            image=preview/'captures/asset-sw.png';image.write_bytes(b'image')
            p={'passed':True,'provenance':{'asset':source},'captures_sha256':{'asset-sw.png':provenance.digest(image)}};pilot.write(preview/'preview-report.json',p)
            row={'staging':str(stage),'preview':str(preview)}
            self.assertEqual(pilot.assess('asset',row,root)[-1],[])
            image.write_bytes(b'changed');self.assertIn('Preview capture changed: asset-sw.png',pilot.assess('asset',row,root)[-1])
            (stage/'asset.glb').write_bytes(b'changed');self.assertIn('Build artifact hash: asset.glb',pilot.assess('asset',row,root)[-1])

    def test_host_lock_serializes_separate_processes(self):
        # The child must not enter its critical section while this process holds the host lock.
        from asset_job import host_job
        with tempfile.TemporaryDirectory() as tmp:
            marker=Path(tmp)/'entered'
            code='import sys; from pathlib import Path; from asset_job import host_job\nwith host_job("test child"):\n Path(sys.argv[1]).write_text("entered")\n'
            with host_job('test parent'):
                child=subprocess.Popen([sys.executable,'-c',code,str(marker)],stderr=subprocess.PIPE,text=True)
                try:
                    self.assertIn('Waiting for',child.stderr.readline());self.assertFalse(marker.exists())
                except BaseException:child.kill();child.wait();raise
            child.communicate(timeout=10);self.assertEqual(child.returncode,0);self.assertTrue(marker.exists())


if __name__=='__main__':unittest.main()
