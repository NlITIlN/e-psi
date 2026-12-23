import unittest
from itertools import product
from fractions import Fraction as F
from friction_schedule_dev100 import *
from test_friction_joint_dev99 import peer_case
from test_friction_protocol_dev98 import rec,semantic
from friction_protocol_dev98 import freeze

class ScheduleDev100(unittest.TestCase):
    def evaluate(self,rule,p=None,rows=None):
        if p is None:p,rows=peer_case()
        s=freeze_schedule(sha(p),rule)
        return analyze(p,sha(p),rows,s,sha(s))
    def test_fixed_sequential_distinct(self):
        fixed=self.evaluate("fixed");seq=self.evaluate("strict_sequential")
        self.assertEqual(seq["delivery_prefix_support"],{"A":(1,),"B":(0,),"C":(2,),"D":(2,)})
        self.assertEqual(fixed["first_slot"]["option_given_delivered"]["support"],(F(1,3),F(1,2),F(2,3)))
        self.assertEqual(seq["first_slot"]["option_given_delivered"]["support"],(F(1,3),F(2,3)))
        self.assertEqual(seq["first_slot"]["option_given_refusal"]["support"],(F(1,3),F(1,2),F(2,3)))
        self.assertEqual(fixed["episode_bounds"]["refusal"]["bounds"],(F(1,2),F(1)))
        self.assertEqual(seq["episode_bounds"]["refusal"]["bounds"],(F(1,2),F(3,4)))
        for k in ("unjustified_refusal","burden"):
            self.assertEqual(seq["episode_bounds"][k]["bounds"],(F(1,4),F(1,2)))
        self.assertEqual(seq["first_useful"]["episode_supports"],((1,),(4,),(2,),(1,2)))
        self.assertEqual(seq["first_useful"]["restricted_index_loss_mean_bounds"],(F(2),F(9,4)))
        self.assertEqual(fixed["first_useful"]["restricted_index_loss_mean_bounds"],(F(3,2),F(9,4)))
    def test_prefix_exhaustive(self):
        total=bad=0
        for h in range(1,7):
            for row in product((False,True,None),repeat=h):
                b=tuple(sum(x) for x in product((False,True),repeat=h)
                    if all(a is None or a==z for a,z in zip(row,x)) and tuple(sorted(x,reverse=True))==x)
                if b:self.assertEqual(set(prefix_lengths(row)),set(b))
                else:
                    with self.assertRaises(ValueError):prefix_lengths(row)
                    bad+=1
                total+=1
        self.assertEqual(total,1092);self.assertGreater(bad,0)
    def test_denominator_and_structural_absence(self):
        d=first_slot_summary([triple_support(True,False,True),triple_support(True,True,False)])
        self.assertEqual(d["option_given_delivered"]["support"],(F(1,2),))
        self.assertEqual(d["option_given_refusal"]["support"],(F(0),))
        d=first_slot_summary([triple_support(False,False,False)])
        for k in ("option_given_delivered","option_given_refusal"):
            self.assertTrue(d[k]["undefined_possible"]);self.assertEqual(d[k]["support"],())
        with self.assertRaises(ValueError):triple_support(False,True,None)
    def test_invalid_frozen_schedule_and_sequence(self):
        p=freeze(["X"],2,100,["alternative"],["1"])
        rows=[rec("X",1,"absent_by_cutoff"),rec("X",2,ms=90,d=semantic(v=True))]
        self.evaluate("fixed",p,rows)
        with self.assertRaises(ValueError):self.evaluate("strict_sequential",p,rows)
        s=freeze_schedule(sha(p),"fixed")
        with self.assertRaises(ValueError):analyze(p,sha(p),rows,s,"0"*64)
    def test_adaptive_counterexample_and_exact_enumeration(self):
        eq=iid_refusal_comparison([F(1,2),0,0,F(1,2)],3)
        self.assertEqual((eq["fixed"],eq["adaptive"]),(F(7,8),F(7,8)))
        self.assertFalse(eq["strict_condition"])
        ind=iid_refusal_comparison([F(1,4)]*4,3)
        self.assertEqual((ind["fixed"],ind["adaptive"],ind["gap"]),(F(7,8),F(21,32),F(7,32)))
        n=0
        for nums in product(range(5),repeat=4):
            if sum(nums)!=4:continue
            w=[F(x,4) for x in nums]
            for h in range(1,5):
                fixed=adaptive=F(0)
                for seq in product(range(4),repeat=h):
                    prob=F(1)
                    for i in seq:prob*=w[i]
                    if any(CELLS[i][0] for i in seq):fixed+=prob
                    for i in seq:
                        r,u=CELLS[i]
                        if r:adaptive+=prob;break
                        if u:break
                d=iid_refusal_comparison(w,h);n+=1
                self.assertEqual((d["fixed"],d["adaptive"]),(fixed,adaptive))
                self.assertEqual(adaptive<fixed,d["strict_condition"])
        self.assertEqual(n,140)
    def test_rank_mean_not_success_and_conditional_not_occurrence(self):
        a=first_useful_distribution([(1,),(4,)],3)
        b=first_useful_distribution([(2,),(3,)],3)
        self.assertEqual(a["restricted_index_loss_mean_bounds"],b["restricted_index_loss_mean_bounds"])
        self.assertEqual(a["success_by_rank_bounds"][-1],(F(1,2),F(1,2)))
        self.assertEqual(b["success_by_rank_bounds"][-1],(F(1),F(1)))
        x=first_slot_summary([triple_support(True,True,True)]*2+[triple_support(True,False,False)]*8)
        y=first_slot_summary([triple_support(True,True,True)]*6+[triple_support(True,True,False)]*2+
                             [triple_support(True,False,False)]*2)
        self.assertGreater(x["option_given_refusal"]["support"][0],y["option_given_refusal"]["support"][0])
        self.assertLess(x["option_occurrence_bounds"][0],y["option_occurrence_bounds"][0])
