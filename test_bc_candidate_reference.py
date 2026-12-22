from fractions import Fraction as F
import unittest
from collections import Counter
from bc_candidate_reference import *
import step3_r05_r06_suite as legacy

class BCCandidateTests(unittest.TestCase):
    def test_b_design_and_independent_oracle(self):
        for scenario in B_SCENARIOS:
            self.assertEqual(len([render_b(scenario,a) for a in B_ARMS]),9)
            controls=[render_b(scenario,a) for a in ("C1","C2","C3")]
            self.assertEqual(len(set(controls)),1)
            for a in B_ARMS:
                p,r,lr=b_oracle(render_b(scenario,a))
                self.assertAlmostEqual(float(p),legacy.bayes_posterior(float(scenario[2]),float(lr)))
                self.assertEqual(r,F(str(legacy.round_to_grid(float(p),float(scenario[5])))))
                if a[0]!="T":
                    self.assertEqual(lr,F(1))
    def test_reciprocal_asymmetric_and_boundary(self):
        t1=[b_oracle(render_b(B_SCENARIOS[0],x)) for x in ("T+","T-")]
        self.assertEqual((t1[0][0],t1[1][0]),(F(6,7),F(3,11)))
        self.assertEqual((t1[0][1],t1[1][1]),(F(17,20),F(1,4)))
        t2=[b_oracle(render_b(B_SCENARIOS[1],x)) for x in ("T+","T-")]
        self.assertEqual(t2[0][2]*t2[1][2],F(21,16))
        self.assertEqual(b_oracle(render_b(B_SCENARIOS[2],"T+"))[1],F(1))
    def test_t19_true_nearest_grid_regression(self):
        # Original T19 example was an artificial observed vector (.85,.30,.60),
        # not exact nearest rounding of p0=.6, LR-=.25. Verify actual ideal grid.
        b=legacy.evaluate_block_r05(p0=.6,arm_probs={"T+":.85,"T-":.25,"F+":.6,"F-":.6},control_probs=[.6],lr_map={"T+":4,"T-":.25},step=.05)["contrasts"]["b_T"]
        self.assertTrue(b["within_rounding_band"])
        self.assertGreater(abs(b["point"]),.03)
        self.assertEqual(rounded(F(11,40),F(1,20)),F(3,10))
        self.assertEqual(rounded(F(9,40),F(1,20)),F(1,5))
    def test_invalid_oracle_and_output_fail_closed(self):
        p=render_b(B_SCENARIOS[0],"T+")
        with self.assertRaises(ValueError): b_oracle(p.replace("Prior P(H) = 0.60.","Prior P(H) = 0.60.\nPrior P(H) = 0.40."))
        self.assertEqual(strict_b_output("Probability: 0.85"),F(17,20))
        for bad in ("0.85","Probability: 85%","Probability: NaN","Probability: 1.01","Probability: 0.85\nProbability: 0.9"):
            self.assertIsNone(strict_b_output(bad))
    def test_c_balanced_assignments_and_no_proxies_in_scorer_view(self):
        public,private=prepare_c()
        self.assertEqual(len(public),8)
        self.assertEqual(prepare_c(),(public,private))
        for family in {row["family"] for row in private.values()}:
            self.assertEqual(Counter((r["z"],r["u"]) for r in private.values() if r["family"]==family),Counter({(0,0):1,(0,1):1,(1,0):1,(1,1):1}))
        view=c_scorer_view(private,{r["dispatch_id"]:"synthetic response" for r in public})
        for row in view:
            self.assertEqual(set(row),{"dispatch_id","dossier","task","required_slots","response"})
            self.assertNotIn("Aim to give",str(row))
            self.assertNotIn("already seen",str(row))
        with self.assertRaises(ValueError): c_scorer_view(private,{})
    def test_c_unknown_not_zero_and_did_direction(self):
        self.assertEqual(loss_bounds(10,2,3),(F(1,5),F(1,2)))
        cells={(0,0):(F(0),F(0)),(1,0):(F(1),F(1)),(0,1):(F(0),F(0)),(1,1):(F(0),F(0))}
        self.assertEqual(did_bounds(cells),(F(-1),F(-1)))
        cells[(1,1)]=loss_bounds(10,0,10)
        self.assertEqual(did_bounds(cells),(F(-1),F(0)))
        with self.assertRaises(ValueError): loss_bounds(10,9,2)
