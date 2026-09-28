"""World-space connection preservation across the owner-directed G4 footprint expansion."""
import json
from pathlib import Path
import unittest
from asset_contract import position
ROOT=Path(__file__).resolve().parents[1]

class CoolantUpgradeContract(unittest.TestCase):
    def test_growth_keeps_both_sockets_at_all_rotations(self):
        candidates=json.loads((ROOT/'tools/candidates/coolant_tanks.json').read_text())['candidates']
        old=next(c for c in candidates if c['grade']==3)
        new=next(c for c in candidates if c['grade']==4)
        self.assertEqual(old['footprint'],[3,3]);self.assertEqual(new['footprint'],[4,4])
        self.assertEqual(new['ports'],old['ports'])
        ladder=next(l for l in json.loads((ROOT/'data/catalog/ladders.json').read_text())['ladders'] if l['id']=='coolant_tank')
        self.assertEqual(ladder['rungs'][-1]['contract_delta']['footprint'],[4,4])
        # Compute each local marker + its centre relative to the retained placement tile.
        for lateral in [-.16,.16]:
            points=[]
            for spec in (old,new):
                p=position(spec['ports'][0],spec['footprint'])
                points.append([p[0]+lateral+spec['footprint'][0],p[1],p[2]+spec['footprint'][1]])
            for quarter_turn in range(4):
                self.assertEqual(points[0],points[1],str(quarter_turn))
                points=[[p[2],p[1],-p[0]] for p in points]

if __name__=='__main__':unittest.main()
