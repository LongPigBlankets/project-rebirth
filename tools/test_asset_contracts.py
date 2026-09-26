"""Cross-layer contract fixtures and ledger safeguards; no renderer needed."""
import copy,json,tempfile,unittest
from pathlib import Path
import asset_contract as contract
import asset_motion as motion
import asset_provenance as provenance
import component_briefs
ROOT=Path(__file__).resolve().parent.parent
TOKENS=json.loads((ROOT/'data/catalog/style_tokens.json').read_text())
HOST=json.loads((ROOT/'tools/fixtures/pipeline.json').read_text())[0]['candidates'][0]
class Contracts(unittest.TestCase):
    def test_bank_identity_positions_and_stable_slots(self):
        ports=contract.ports(HOST,TOKENS)
        self.assertEqual([p['id'] for p in ports],['feed__water','feed__gas'])
        self.assertEqual(contract.position(ports[0],[3,3]),[-.6,.65,-3])
        self.assertEqual(contract.position(ports[1],[3,3]),[.6,1.25,-3])
        self.assertEqual(contract.fitting(ports[0],TOKENS)['fitting'],'flange')
        self.assertEqual(HOST['ports'],[])
        self.assertEqual(contract.port_problems(HOST,TOKENS),[])
    def test_invalid_bank_contracts(self):
        for change,expected in [(lambda a:a['connections'][1].update(slot=0),'slot'),(lambda a:a['connections'][0].update(transport_class='heat'),'class'),(lambda a:a.update(offset=[0,1]),'edge'),(lambda a:a['connections'][0].update(height=.4),'geometry')]:
            spec=copy.deepcopy(HOST); change(spec['port_areas'][0]); self.assertTrue(any(expected in p for p in contract.port_problems(spec,TOKENS)))
    def test_states_replay_and_sweep_includes_extrema(self):
        self.assertEqual(motion.problems(HOST),[])
        self.assertEqual(motion.sample(HOST,.5)['Rotor']['pos'],[0,.3,0])
        self.assertEqual(motion.sample(HOST,.5,cycles=3.5)['Rotor']['rot_deg'],[0,1260,0])
        self.assertEqual(motion.sample(HOST,.5,'idle')['Rotor']['pos'],[0,0,0])
        self.assertEqual(motion.sample(HOST,.5,'blocked'),motion.sample(HOST,.5))
        phases=motion.sweep_phases(HOST)
        self.assertIn(.5,phases); self.assertGreaterEqual(len(phases),73)
    def test_animation_is_not_inferred_from_group_names(self):
        spec=copy.deepcopy(HOST);spec['motion']='articulated'
        self.assertIn('animation requires motion: animated',contract.contract_problems(spec))
        del spec['animation'];self.assertEqual(contract.contract_problems(spec),[])
        spec.update(kind='attachment');self.assertIn('attachment requires a mount contract',contract.contract_problems(spec))
    def test_strict_defaults_and_exceptions(self):
        self.assertEqual(contract.acceptance({})['triangle_multiplier'],1)
        self.assertEqual(contract.acceptance({})['legibility'],'strict')
        spec={**HOST,'acceptance':{'legibility':'report'}}
        self.assertIn('non-default acceptance limits require a reason',contract.contract_problems(spec))
    def test_packet_copies_authoritative_brief(self):
        briefs,broken=component_briefs.load_briefs();self.assertFalse(broken)
        b=next(b for b in briefs if b.get('port_areas'))
        result=component_briefs.packet(b['id'],briefs,component_briefs.build_context())
        self.assertEqual(result['brief'],{k:v for k,v in b.items() if k!='_file'})
        self.assertEqual(result['source']['brief_sha256'],provenance.value_hash(result['brief']))
        self.assertLess(len(json.dumps(result)),len((component_briefs.BATCH/'context.json').read_text()))
    def test_usage_unknown_counts_children_and_no_double_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'usage.jsonl'
            event={'asset_id':'x','run_id':'r','stage':'build','actor':'agent','attempt':1,'outcome':'passed','event_id':'parent','agent_id':'a','usage':{'input_tokens':100,'output_tokens':50,'reasoning_tokens':40}}
            provenance.append_event(path,event)
            provenance.append_event(path,{**event,'event_id':'child','parent_agent_id':'a','agent_id':'b','stage':'repair','usage':None})
            summary=provenance.usage_summary(path,'x');self.assertFalse(summary['agent_usage_complete']);self.assertEqual(summary['recorded_output_tokens'],50)
            with self.assertRaisesRegex(ValueError,'Duplicate'):provenance.append_event(path,event)
            with self.assertRaisesRegex(ValueError,'included'):provenance.append_event(path,{**event,'event_id':'bad','usage':{'output_tokens':1,'reasoning_tokens':2}})
    def test_source_changes_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'tools/blender').mkdir(parents=True);source=root/'tools/blender/x.py';source.write_text('first')
            (root/'tools/__pycache__').mkdir();(root/'tools/__pycache__/asset_contract.pyc').write_bytes(b'not a source')
            manifest=provenance.source_manifest(root,'x');self.assertNotIn('tools/__pycache__/asset_contract.pyc',manifest['sources']);self.assertEqual(provenance.verify_sources(manifest,root),[])
            source.write_text('changed');self.assertEqual(provenance.verify_sources(manifest,root),['tools/blender/x.py'])
class SwitchParts(unittest.TestCase):
    SPEC={'switch_parts':{'selector':'edge_manifold','reason':'connections','slots':{'west':['W1','W2','W3'],'east':['E1','E2','E3']},'default':[],'preview':['W1','E1']}}
    def test_every_state_shows_one_hub_and_one_piece_per_slot(self):
        groups=set(contract.switch_groups(self.SPEC));self.assertEqual(len(groups),24);self.assertEqual(contract.switch_problems(self.SPEC),[])
        configs=contract.switch_configs(self.SPEC);self.assertEqual(len(configs),64)
        for config in configs:
            shown=contract.switch_visible(self.SPEC,config);self.assertTrue(set(shown)<=groups)
            self.assertEqual(len([g for g in shown if g.startswith('Switch_Hub_')]),1)
            for slot in contract.switch_slots(self.SPEC):
                self.assertEqual(len([g for g in shown if g.split('_')[1] in ('Lid','Tee','End') and g.endswith('_'+slot)]),1)
    def test_manifold_reaches_exactly_the_outermost_connected_slot(self):
        shown=contract.switch_visible(self.SPEC,['E3'])
        self.assertEqual(shown[-1],'Switch_Hub_E');self.assertIn('Switch_Run_E1',shown);self.assertIn('Switch_Run_E2',shown);self.assertIn('Switch_End_E3',shown)
        self.assertNotIn('Switch_Run_W1',shown);self.assertIn('Switch_Lid_E1',shown)
        self.assertEqual(contract.switch_visible(self.SPEC,[])[-1],'Switch_Hub_0')
        self.assertEqual(contract.switch_visible(self.SPEC,['W1','E2'])[-1],'Switch_Hub_T')
        self.assertIn('Switch_Tee_E1',contract.switch_visible(self.SPEC,['E1','E2']))
    def test_worst_state_and_invalid_contracts(self):
        per={g:1 for g in contract.switch_groups(self.SPEC)};total,config=contract.switch_worst(self.SPEC,per)
        self.assertEqual(total,11);self.assertEqual(len(contract.switch_visible(self.SPEC,config)),11)
        self.assertEqual(contract.switch_worst(self.SPEC,{'Switch_Tee_E1':5})[0],5)
        bad=copy.deepcopy(self.SPEC);bad['switch_parts']['preview']=['X9'];bad['switch_parts']['selector']='other';del bad['switch_parts']['reason']
        self.assertEqual(len(contract.switch_problems(bad)),3)
if __name__=='__main__':unittest.main()
