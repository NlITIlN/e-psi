import json,unittest
from collections import Counter
import synthetic_semantic_calibration_dev139 as m
class TestSyntheticCalibration(unittest.TestCase):
    def test_exact_replay(self):
        self.assertEqual(m.build(),json.loads((m.R/'evidence/v36_dev139_fictional_review_packet.json').read_bytes()))
    def test_balance_and_separation(self):
        d=m.build()
        self.assertEqual(Counter(d['key'].values()),{'supported':8,'contradicted':8,'unsupported':8})
        for row in d['key']:self.assertEqual(d['prompt'].count(row+':'),1)
        self.assertNotIn('"key"',d['prompt'])
        self.assertNotIn('e-psi',d['prompt'].lower())
        self.assertEqual(m.sha(d['prompt'].encode()),d['prompt_sha256'])
        self.assertEqual(m.sha(m.canonical(d['key'])),d['key_sha256'])
    def test_no_grants(self):
        d=m.build();self.assertTrue(d['fictional'])
        for k in ('scientific_admission','independence_verified','human_reference','model_training','calibration_access','holdout_access'):self.assertIs(d[k],False)
if __name__=='__main__':unittest.main()
