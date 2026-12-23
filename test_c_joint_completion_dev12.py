import unittest
from fractions import Fraction as F
from pathlib import Path
from b_runner_dev01 import sha,strict_json
from c_joint_completion_dev12 import build,attainable,direct_enumeration,CELLS,POLARITIES,pair,inverse
class CJointCompletionTests(unittest.TestCase):
    def test_pinned_actual_joint_receipt(self):
        raw=(Path(__file__).parent/"evidence/v36_c_joint_completion_dev12_2026-12-23.json").read_bytes()
        self.assertEqual(sha(raw),"13c3dfc4060a04d36395189cc9ef749b16f55772eac67862f022d342b45087ee")
        result=build();self.assertEqual(result,strict_json(raw))
        r={x["model"]:x for x in result["rows"] if x["mode"]=="unanimous_conservative"}
        for x in r.values():
            self.assertEqual((x["unknown_slots"],x["joint_points"],x["cartesian_marginal_points"],x["impossible_cartesian_points"]),(4,9,25,16))
        self.assertNotIn("--",r["1.7b"]["joint_signs"])
        self.assertIn("--",r["1.7b"]["independently_available_sign_pairs"])
        self.assertNotIn("0+",r["8b"]["joint_signs"])
        self.assertNotIn("0-",r["8b"]["joint_signs"])
        self.assertIn("0+",r["8b"]["independently_available_sign_pairs"])
        self.assertEqual(r["1.7b"]["first_impossible_pair"],["-1/8","-1/4"])
        self.assertEqual(r["8b"]["first_impossible_pair"],["0","-1/2"])
    def test_roundtrip(self):
        for a,b in [(F(0),F(1,2)),(F(-1,4),F(1)),(F(1,3),F(-2,3))]:
            self.assertEqual(inverse(*pair(a,b)),(a,b))
    def test_minimal_synthetic_unknown_lattice(self):
        c={f"Z{z}U{u}_{f}":dict(n=4,loss=0,unknown=0,retained=4) for z,u in CELLS for f in POLARITIES}
        c["Z1U1_adverse"].update(unknown=1,retained=3)
        v=attainable(c)
        self.assertEqual(v["attainable_pairs"],[["0","0"],["1/8","1/4"]])
        self.assertEqual(v["impossible_cartesian_points"],2)
        self.assertEqual({tuple(map(F,x)) for x in v["attainable_pairs"]},direct_enumeration(c))
    def test_invalid_roster_and_denominator(self):
        c={f"Z{z}U{u}_{f}":dict(n=4,loss=0,unknown=0,retained=4) for z,u in CELLS for f in POLARITIES}
        c["Z0U0_adverse"]["unknown"]=1
        with self.assertRaises(ValueError):attainable(c)
        del c["Z0U0_adverse"]
        with self.assertRaises(ValueError):attainable(c)
if __name__=="__main__":unittest.main()