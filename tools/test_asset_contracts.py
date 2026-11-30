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
    def test_component_clearance_requires_identity_and_positive_box(self):
        spec=copy.deepcopy(HOST)
        extension={'part_id':'workshop_room_forge','group':'ForgeStack','min':[-1,0,2],'max':[0,8,3],'reason':'Open chimney above host roof'}
        spec['sockets'][0]['component_clearances']=[extension]
        self.assertEqual(contract.contract_problems(spec),[])
        for change in [{'part_id':''},{'group':''},{'max':[-1,8,3]},{'reason':''},{'min':[float('nan'),0,2]}]:
            bad=copy.deepcopy(spec);bad['sockets'][0]['component_clearances'][0].update(change)
            self.assertTrue(contract.contract_problems(bad))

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
    def test_payload_visibility_steps_without_scaling(self):
        spec=copy.deepcopy(HOST)
        spec['animation']['keys']=[{'phase':0,'groups':{'Rotor':{'visible':True}}},{'phase':.4,'groups':{'Rotor':{'visible':False}}},{'phase':.7,'groups':{'Rotor':{'visible':True}}}]
        self.assertEqual(motion.problems(spec),[])
        for phase,visible in [(.399,True),(.4,False),(.699,False),(.7,True),(.2,True)]:
            self.assertEqual(motion.sample(spec,phase)['Rotor']['visible'],visible)
            self.assertEqual(motion.sample(spec,phase)['Rotor']['scale'],[1,1,1])
        spec['animation']['states']['disabled']={'Rotor':{'visible':False}}
        self.assertFalse(motion.sample(spec,.2,'disabled')['Rotor']['visible'])
        spec['animation']['keys'][0]['groups']['Rotor']['visible']=.5
        self.assertIn('animation visible must be boolean',motion.problems(spec))
    def test_casting_g3_handoff_keeps_full_size_and_reaches_output(self):
        spec=json.loads((ROOT/'tools/candidates/casting_automated.json').read_text())['candidates'][0]
        for phase in [i/1000 for i in range(1001)]:
            self.assertEqual(motion.sample(spec,phase)['HotCasting']['scale'],[1,1,1])
        for event in spec['animation']['output_handoff']['phases']:
            before=motion.sample(spec,event-.00001)['HotCasting']
            after=motion.sample(spec,event)['HotCasting']
            self.assertTrue(before['visible']);self.assertFalse(after['visible'])
            self.assertGreaterEqual(before['pos'][2]-.2+.215,2.99)
            self.assertEqual(after['pos'],[0,.45,2.98])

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
if __name__=='__main__':unittest.main()
