import unittest
from phase0_trace_dev25 import build,PATH
from b_runner_dev01 import strict_json
class Phase0TraceDev25(unittest.TestCase):
    def test_exact_source_and_artifact_map(self):
        d=build();self.assertEqual(strict_json(PATH.read_bytes()),d);self.assertEqual(d['source_identifier_count'],14);self.assertEqual(d['historical_unmapped_count'],12)
        self.assertTrue(all(x['historical_T_assignment'] is None for x in d['rows']));self.assertFalse(d['all_requirements_verified']);self.assertFalse(d['scientific_acceptance'])
        self.assertEqual(next(x for x in d['rows'] if x['requirement_id']=='P0-R12-OUTPUT')['status'],'unverified')
