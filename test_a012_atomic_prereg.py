import unittest
from a012_atomic_candidate import key,exhaustive,DOSSIER,ROOT
from a012_atomic_prereg import verify_candidate,verify,evaluate_current,TEMPLATE
from a011_source_snapshot import verify as a011_source
class A012Preregistered(unittest.TestCase):
    def test_candidate(self):
        d,b,r=verify_candidate()
        self.assertEqual(len(d["candidates"]),16)
        self.assertEqual(d["planned_unique_slots"],32)
        self.assertEqual(b["planned_votes"],96)
        k=key()
        self.assertEqual(k["d2"],(("M","NA"),("P","C")))
        self.assertEqual(k["d3"],(("M","NA"),("M","NA")))
        self.assertEqual(k["d4"],(("M","NA"),("P","S")))
        self.assertEqual(k["e2"],(("P","U"),("P","C")))
        self.assertEqual(k["s2"],(("M","NA"),("P","S")))
        self.assertEqual(exhaustive()["lossy_projection_counts"],{"False":7,"True":9})
    def test_current_screen_includes_both_late_deltas(self):
        d=verify()
        self.assertEqual((d["known_roots"],d["known_components"]),(47,46))
        x=dict(root=ROOT,aliases=[],source_urls=[],source_text=DOSSIER,template_ids=[TEMPLATE],template_skeleton=TEMPLATE,lineage_reviewed=True)
        a=evaluate_current(x)
        self.assertTrue(a["excluded"]);self.assertIn(ROOT,a["direct_collisions"]);self.assertFalse(a["admitted"])
        y=a011_source()["candidate"].copy()
        y["lineage_reviewed"]=True
        r=evaluate_current(y);self.assertTrue(r["excluded"]);self.assertIn("usgs_mcs_lithium_series",r["direct_collisions"])
        self.assertFalse(r["independence_verified"])

    def test_independent_manual_cell_roster(self):
        expected={("M","NA"):{("d2",1),("d3",1),("d3",2),("d4",1),("d6",2),("d7",2),("d8",1),("d8",2),("e1",1),("e3",2),("e4",1),("e4",2),("s2",1)},
                  ("P","C"):{("d2",2),("d5",1),("e2",2),("s3",1),("s4",2)},
                  ("P","U"):{("e2",1),("e3",1)},
                  ("P","S"):{("d1",1),("d1",2),("d4",2),("d5",2),("d6",1),("d7",1),("e1",2),("s1",1),("s1",2),("s2",2),("s3",2),("s4",1)}}
        k=key()
        actual={label:{(id,i) for id,r in k.items() for i,t in enumerate(r,1) if t==label} for label in expected}
        self.assertEqual(actual,expected)
        self.assertEqual(len(set.union(*actual.values())),32)
