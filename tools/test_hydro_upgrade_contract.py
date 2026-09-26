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
 def test_g2_g3_share_vertical_and_hydraulic_contract(self):
  family=json.loads((ROOT/'tools/candidates/hydro.json').read_text())
  rows={x['id']:x for x in family['candidates']}
  g2,g3=rows['hydro_turbine'],rows['kaplan_turbine']
  self.assertEqual(g2['hydraulic_contract'],g3['hydraulic_contract'])
  contract=family['hydraulic_contracts'][g3['hydraulic_contract']]
  self.assertEqual(contract,json.loads((ROOT/'docs/asset-workflow/briefs/hydro/g2-g3-hydraulics.json').read_text()))
  self.assertEqual(contract['foundation_datum_m'],0)
  self.assertEqual(contract['lowest_wet_foundation_m'],-.99)
  for row in (g2,g3):
   self.assertLessEqual(row['height_max'],contract['reserved_height_above_datum_m'])
   self.assertEqual(row['footprint'],contract['footprint_tiles'])
   self.assertEqual(row['below_ground'][0][1],contract['lowest_wet_foundation_m'])
  for port in g3['ports']:
   self.assertEqual(asset_contract.position(port,g3['footprint']),contract['ports_local_m'][port['id']])
  tokens=json.loads((ROOT/'data/catalog/style_tokens.json').read_text())
  self.assertEqual(tokens['ports']['hydro_water']['radius_m'],contract['pipe_bore_radius_m'])
  ref=contract['reference_site']
  self.assertAlmostEqual(ref['upstream_surface_m']-ref['downstream_surface_m'],ref['gross_head_m'])
  self.assertEqual(ref['gross_head_m'],1.52)
  for key in ('retain_foundation_elevation','retain_dam_crest_and_water_levels','retain_supply_return_routes_and_bores','retain_shaft_network'):
   self.assertIs(contract['upgrade_invariants'][key],True)
  scoped=json.loads((ROOT/'docs/asset-workflow/briefs/hydro/kaplan-g3.json').read_text())
  for key,value in g3.items():self.assertEqual(scoped[key],value,key)
  self.assertNotIn('design_net_head_m',scoped['hydraulics'])
 def test_dam_grade_height_ranges_are_nested(self):
  water=json.loads((ROOT/'docs/asset-workflow/briefs/hydro/water-system.json').read_text())
  allowed=[g['crest_heights_above_local_bed_m'] for g in water['river_dam']['grades']]
  self.assertEqual(allowed,[list(range(1,3)),list(range(1,6)),list(range(1,11))])
  self.assertTrue(set(allowed[0])<=set(allowed[1])<=set(allowed[2]))
  self.assertEqual(water['river_dam']['crest_heights_above_local_bed_m'],allowed[2])
  self.assertEqual(water['surface_water']['ordinary_river_max_depth_m'],10)
  self.assertEqual(water['mountain_dam']['max_height_m'],80)
 def test_adjustable_connection_contract_matches_grade_limits(self):
  root=ROOT/'docs/asset-workflow/briefs/hydro'
  water=json.loads((root/'water-system.json').read_text())
  editing=json.loads((ROOT/'data/catalog/hydro_connections.json').read_text())
  mirror=json.loads((root/'adjustable-heights.json').read_text())
  self.assertEqual(mirror['authoritative'],'data/catalog/hydro_connections.json')
  self.assertEqual(mirror['grade_ranges_m'],editing['grade_ranges_m'])
  for g in water['river_dam']['grades']:
   limits=g['crest_heights_above_local_bed_m']
   self.assertEqual(editing['grade_ranges_m'][str(g['grade'])],[min(limits),max(limits)])
  self.assertEqual(editing['step_m'],.5)
  self.assertEqual(editing['save_rule'],'output < input')
  self.assertIs(editing['equal_heights_saveable'],False)
  self.assertEqual(water['river_dam']['adjustable_connections']['contract'],'adjustable-heights.json')
 def test_pelton_cannot_reenter_river_upgrade_ladder(self):
  ladders={x['id']:x for x in json.loads((ROOT/'data/catalog/ladders.json').read_text())['ladders']}
  self.assertEqual([r['building'] for r in ladders['hydro']['rungs']],['water_wheel','hydro_turbine','kaplan_turbine'])
  self.assertEqual(len(ladders['mountain_dam']['rungs']),1)
  self.assertEqual(ladders['mountain_dam']['status'],'draft')
if __name__=='__main__':unittest.main()
