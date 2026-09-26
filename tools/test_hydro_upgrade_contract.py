"""Guard the player-facing space contract independently of the builder geometry."""
import json,unittest
from pathlib import Path
import asset_contract
ROOT=Path(__file__).resolve().parent.parent
class HydroUpgradeContract(unittest.TestCase):
 def test_existing_shaft_network_survives_upgrade(self):
  g1=next(x for x in json.loads((ROOT/'data/catalog/buildings.json').read_text()) if x['id']=='water_wheel')
  rows={x['id']:x for x in json.loads((ROOT/'tools/candidates/hydro.json').read_text())['candidates']}
  for kind in ('hydro_turbine','kaplan_turbine'):
   row=rows[kind];self.assertEqual(row['footprint'],g1['footprint'])
   shaft=next(p for p in row['ports'] if p['id']=='mechanical_out')
   self.assertEqual(shaft,g1['ports'][0])
   self.assertEqual(asset_contract.position(shaft,row['footprint']),[3,1.05,0])
  self.assertEqual(rows['kaplan_turbine']['stand_in'],'water_wheel')
  self.assertEqual(rows['kaplan_turbine']['below_ground'],[['Static',-.99,[-3,-1],[-3,3]]])
 def test_pelton_cannot_reenter_river_upgrade_ladder(self):
  ladders={x['id']:x for x in json.loads((ROOT/'data/catalog/ladders.json').read_text())['ladders']}
  self.assertEqual([r['building'] for r in ladders['hydro']['rungs']],['water_wheel','hydro_turbine','kaplan_turbine'])
  self.assertEqual(len(ladders['mountain_dam']['rungs']),1)
  self.assertEqual(ladders['mountain_dam']['status'],'draft')
if __name__=='__main__':unittest.main()
