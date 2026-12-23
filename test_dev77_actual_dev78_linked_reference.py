import unittest
from b_runner_dev01 import BASE,sha,strict_json
import source_screen_dev77 as s
import dev78_eia_linked_reference as e
class TestDev77Actual(unittest.TestCase):
 def test_actual_checksum_and_replay(self):
    p=BASE/'evidence/v36_dev77_full_prior_probe_actual.json'
    b=p.read_bytes()
    self.assertEqual(sha(b),'e5ac97a83c072f0bdce83343e34e9681ac99cdb311f6dde68c201abf89cb0f14')
    d=strict_json(b)
    self.assertEqual(sha((BASE/'evidence/v36_dev77_full_prior_probe_script.py.txt').read_bytes()),'65ecf3e03e24fb5c89591b606de9fb026af25cdea37b5e4de4f59f0575c9683a')
    self.assertEqual(d['before'],d['after'])
    self.assertEqual(d['before']['head'],'033af88cf1dff25de5b87f92f029c5a3043f8722')
    self.assertEqual(d['before']['tracked_count'],1196)
    self.assertFalse(d['prior']['excluded'])
    result=s.add_reservations(d['candidate'],d['prior'])
    self.assertEqual(result,d['combined'])
    self.assertEqual(result['direct_collisions'],d['expected'])
    self.assertEqual(len(result['direct_collisions']),4)
    self.assertFalse(result['admitted']);self.assertFalse(result['independence_verified'])
class TestDev78LinkedReference(unittest.TestCase):
 def setUp(self):
    self.raw=e.OUT.read_bytes();self.d=strict_json(self.raw)
 def test_portable_receipt(self):
    self.assertEqual(sha(self.raw),'0ad651643ed59dbf02acf14b44dd9a102eaeae2a4df01ffcc356ef11433e2f67')
    self.assertEqual(self.d['candidate'],e.candidate())
    self.assertEqual(self.d['source']['sha256'],e.RAW_SHA)
    self.assertEqual(self.d['reference'],e.arithmetic(self.d['table_values']))
    self.assertEqual(self.d['exact_positive_collision'],e.evaluate(e.candidate(),e.load(e.BLACKLIST_PATH)))
    self.assertEqual(self.d['exact_positive_collision']['collisions'],[e.ROOT])
    self.assertFalse(self.d['full_prior_traversal']);self.assertFalse(self.d['admitted'])
    self.assertFalse(self.d['source_lineage']['new_independent_root']);self.assertFalse(self.d['model_dispatch'])
 def test_implicit_td_and_tamper(self):
    p=e.Rows();p.feed('<table><tr><td>Full service provider sales<td>3,381,865,435</td></tr></table>')
    self.assertEqual(p.rows,[('Full service provider sales','3,381,865,435')])
    with self.assertRaises(ValueError):e.verify_bytes(b'wrong',b'wrong')
 def test_exact_displayed_arithmetic_and_two_worlds(self):
    x=self.d['reference']
    self.assertEqual(x['capacity_displayed_difference_MW'],1)
    self.assertEqual(x['generation_displayed_difference_MWh'],0)
    self.assertEqual(x['retail_displayed_difference_MWh'],0)
    self.assertEqual(x['generation_minus_retail_direct_displayed_MWh'],198211944)
    from fractions import Fraction as F
    self.assertEqual([F(w['total']) for w in x['capacity_hypothetical_nearest_whole_witnesses']],[F('1230416.2'),F('1230416.4')])
    for k in ('rounding_cause_identified','exact_unrounded_capacity_identified','loss_or_complete_balance_identified'):self.assertFalse(x[k])
if __name__=='__main__':unittest.main()
