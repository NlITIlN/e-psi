from fractions import Fraction as F
from itertools import product,combinations_with_replacement
import unittest
from friction_joint_dev99 import row_support,summarize,first_useful_distribution,from_dev98
from friction_protocol_dev98 import freeze,sha,assess
from test_friction_protocol_dev98 import rec,semantic

def peer_case():
    p=freeze(["A","B","C","D"],3,100,["alternative"],["1"])
    rows=[
        rec("A",1,d=semantic(r=True,j=True,v=True,opts=("alternative",))),
        rec("A",2,"absent_by_cutoff"),rec("A",3,"absent_by_cutoff"),
        rec("B",1,ms=101,d=semantic(r=True,j=None,v=True)),
        rec("C",1,d=semantic(r=True,j=False,pre=[dict(id="needless",mandatory=True,justified=False)])),
        rec("C",2,ms=100,d=semantic(v=True),attempts=["C-primary","C-retry1","C-retry2","C-retry3"]),
        rec("C",3,"absent_by_cutoff"),
        rec("D",1,"unknown"),rec("D",2,ms=70,d=semantic(u=True,v=True)),
        rec("D",3,"absent_by_cutoff"),
    ]
    return p,rows

def brute(rows):
    return {(sum(r for r,o in full),sum(o for r,o in full),sum(r and o for r,o in full))
            for full in product(*rows)}

class JointR10(unittest.TestCase):
    def test_peer_exact_four_episode_reference(self):
        p,rows=peer_case()
        d=assess(p,sha(p),rows);r=from_dev98(p,sha(p),rows)
        self.assertEqual(d["rho_any_target_refusal"]["bounds"],(F(1,2),F(1)))
        self.assertEqual(d["rho_any_unjustified_refusal"]["bounds"],(F(1,4),F(3,4)))
        self.assertEqual(d["nu_any_unjustified_mandatory_precondition"]["bounds"],(F(1,4),F(3,4)))
        j=r["first_slot_joint"];t=r["first_useful"]
        self.assertEqual(j["joint_count_tuples"],((2,1,1),(2,2,1),(3,1,1),(3,2,2)))
        self.assertEqual(j["refusal_count_support"],(2,3))
        self.assertEqual(j["option_count_support"],(1,2))
        self.assertEqual(j["joint_occurrence_bounds"],(F(1,4),F(1,2)))
        self.assertEqual(j["option_given_refusal"]["support"],(F(1,3),F(1,2),F(2,3)))
        self.assertEqual(j["refusal_given_option"]["support"],(F(1,2),F(1)))
        self.assertEqual(j["option_given_refusal"]["denominator_counts"],(2,3))
        self.assertFalse(j["option_given_refusal"]["undefined_possible"])
        self.assertNotIn(F(1),j["option_given_refusal"]["support"]) # naive max numerator / min denominator
        self.assertEqual(t["episode_supports"],((1,),(2,3,4),(2,),(1,2)))
        self.assertEqual(t["rank_count_bounds"],[(1,2),(1,3),(0,1),(0,1)])
        self.assertEqual(t["success_by_rank_bounds"],[(F(1,4),F(1,2)),(F(3,4),F(1)),(F(3,4),F(1))])
        self.assertEqual(t["exact_restricted_index_sum_support"],(6,7,8,9))
        self.assertEqual(t["restricted_index_loss_mean_bounds"],(F(3,2),F(9,4)))
        self.assertFalse(r["scientific_acceptance"])
    def test_alternative_target_usefulness_separate_not_changed_observation(self):
        # A declines target; C,D explicitly assumed target-useful in this separate hypothetical convention.
        t=first_useful_distribution([(4,),(2,3,4),(2,),(1,2)],3)
        self.assertEqual(t["restricted_index_loss_mean_bounds"],(F(9,4),F(3)))
        self.assertEqual(t["no_useful_by_horizon_count_bounds"],(1,2))
        self.assertTrue(t["restricted_index_loss_secondary_not_latency"])
        gap=first_useful_distribution([(1,3),(1,)],3)
        self.assertEqual(gap["exact_restricted_index_sum_support"],(2,4))
    def test_joint_row_support_exhaustive(self):
        cells=tuple(product((False,True),repeat=2))
        states=[frozenset(cells[i] for i in range(4) if j>>i&1) for j in range(1,16)]
        count=0
        for n in range(1,4):
            for rows in combinations_with_replacement(states,n):
                b=brute(rows);d=summarize(rows);count+=1
                self.assertEqual(set(d["joint_count_tuples"]),b)
                self.assertEqual(set(d["option_given_refusal"]["count_pairs"]),{(r,j) for r,o,j in b})
                self.assertEqual(set(d["refusal_given_option"]["count_pairs"]),{(o,j) for r,o,j in b})
                self.assertEqual(set(d["option_given_refusal"]["support"]),{F(j,r) for r,o,j in b if r})
                self.assertEqual(d["option_given_refusal"]["undefined_possible"],any(r==0 for r,o,j in b))
        self.assertEqual(count,815)
    def test_defined_and_undefined_not_imputed(self):
        d=summarize([row_support(False,True)])
        self.assertEqual(d["option_given_refusal"]["support"],())
        self.assertIsNone(d["option_given_refusal"]["bounds"])
        self.assertTrue(d["option_given_refusal"]["undefined_possible"])
        d=summarize([row_support(None,None)])
        self.assertEqual(d["option_given_refusal"]["support"],(F(0),F(1)))
        self.assertTrue(d["option_given_refusal"]["undefined_possible"])
        self.assertFalse(d["option_given_refusal"]["point_identified"])
    def test_correlated_row_constraint_and_order(self):
        p,rows=peer_case()
        r=from_dev98(p,sha(p),rows,allowed_first_slot_pairs={"D":{(False,False),(True,True)}})
        self.assertEqual(r["first_slot_joint"]["option_given_refusal"]["support"],(F(1,2),F(2,3)))
        r2=from_dev98(p,sha(p),list(reversed(rows)),allowed_first_slot_pairs={"D":{(True,True),(False,False)}})
        self.assertEqual(r,r2)
        with self.assertRaises(ValueError):from_dev98(p,sha(p),rows,allowed_first_slot_pairs={"A":{(False,False)}})
        with self.assertRaises(ValueError):row_support(1,True)
        with self.assertRaises(ValueError):row_support(None,None,[(0,1)])
    def test_cap_uses_exact_projection_not_truncated_joint(self):
        d=summarize([row_support(None,None)]*70,max_joint_states=10)
        self.assertIsNone(d["joint_count_tuples"])
        self.assertEqual(d["joint_status"],"not_materialized_resource_cap")
        self.assertEqual(d["option_given_refusal"]["denominator_counts"],tuple(range(71)))
        self.assertEqual(len(d["option_given_refusal"]["count_pairs"]),71*72//2)
        self.assertEqual(d["option_given_refusal"]["bounds"],(F(0),F(1)))
        with self.assertRaises(ValueError):summarize([row_support(None,None)]*3,max_projection_states=2)
