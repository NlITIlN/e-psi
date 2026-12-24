import json,unittest
from fractions import Fraction as F
import ftc_hsr_source_dev133 as m
class TestFtcSource(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d=m.build()
    def test_receipt_replay(self):
        self.assertEqual(self.d,json.loads((m.R/'evidence/v36_dev133_ftc_source_candidate.json').read_bytes()))
    def test_all_rows_and_discrepancies(self):
        z=self.d['reference'];self.assertEqual((z['years'],z['additivity_checks'],z['missing_cells']),(36,72,0))
        self.assertEqual([(x['year'],x['total_minus_sum']) for x in z['sum_discrepancies']],[(1993,40),(1999,-2)])
        self.assertIs(z['corrected_values_asserted'],False)
    def test_denominator_conflict(self):
        z=self.d['reference'];self.assertEqual(z['percentage_fields_checked'],72)
        self.assertEqual(z['literal_precision_nearest_interval_matches'],dict(dictionary_share=0,adjusted_transaction_rate=42,reported_transaction_rate=50))
        self.assertIs(z['rounding_convention_identified'],False)
        a=z['FY2025'];self.assertEqual(sum(map(F,a['dictionary_shares'])),1)
        self.assertNotEqual(sum(map(F,a['adjusted_rates'])),1)
    def test_zero_and_vintage(self):
        self.assertEqual(self.d['reference']['FY2023_grants'],0)
        self.assertEqual(len(self.d['rendered_public_crosschecks']),2)
        self.assertTrue(all(not x['raw_pdf_captured'] for x in self.d['rendered_public_crosschecks']))
        self.assertTrue(self.d['discovery_root_already_reserved'])
    def test_no_grants(self):
        for k in ('independence_verified','legal_clearance','human_reference','scientific_admission','scientific_acceptance','model_training','model_dispatch','holdout_access','calibration_access'):self.assertIs(self.d[k],False)
        self.assertTrue(self.d['seen'] and self.d['exclude_future_calibration_holdout'])
if __name__=='__main__':unittest.main()
