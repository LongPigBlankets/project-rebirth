"""G4 grows north while retaining all output docks and the west water inlet."""
import copy,json,unittest
from pathlib import Path
from asset_contract import ports,position,port_problems
ROOT=Path(__file__).resolve().parents[1]
def rotate_position(p,turns):
 x,y,z=p
 for _ in range(turns):x,z=-z,x
 return [x,y,z]

class SeparatorUpgradeContract(unittest.TestCase):
 def test_growth_and_connections(self):
  old=json.loads((ROOT/'docs/asset-workflow/reviews/separator-g3/scoped-contract.json').read_text())
  new=json.loads((ROOT/'docs/asset-workflow/reviews/separator-g4/scoped-contract.json').read_text())
  tokens=json.loads((ROOT/'data/catalog/style_tokens.json').read_text())
  self.assertEqual(new['footprint'],[old['footprint'][0],old['footprint'][1]+2]);self.assertFalse(port_problems(new,tokens))
  a={p['id']:p for p in ports(old,tokens)};b={p['id']:p for p in ports(new,tokens)}
  self.assertEqual(a.keys(),b.keys());self.assertEqual(new['upgrade']['centre_translation_m'],[0,0,-2])
  for id,p in b.items():
   for key in ['direction','kind','transport_class','carries','area_id','area_type','row','column','height']:
    self.assertEqual(p.get(key),a[id].get(key),(id,key))
   before=position(a[id],old['footprint']);after=[x+d for x,d in zip(position(p,new['footprint']),new['upgrade']['centre_translation_m'])]
   want=[0,0,-4] if id=='feed_in' else [0,0,0]
   for turn in range(4):
    for actual,expected in zip(rotate_position(after,turn),rotate_position([x+d for x,d in zip(before,want)],turn)):self.assertAlmostEqual(actual,expected,msg=str((id,turn)))
  # Two new complete northern rows; old rectangle remains within the shifted new one.
  self.assertEqual(new['upgrade']['placement_origin_tile_delta_unrotated'],[0,-2])
  self.assertEqual(new['port_areas'][0]['offset'],[3,3])
  self.assertEqual(b['black_water_out']['offset'],[0,4])
if __name__=='__main__':unittest.main()
