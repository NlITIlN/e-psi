import unittest
from a019_loc_bilingual_local_receipt import OUT,replay
from b_runner_dev01 import sha,strict_json
PIN='7ce1176fb100e4d5a3f897378a8f8c001fcf8e3bd1580aa8f00178945353c326'
class A019LocalActual(unittest.TestCase):
    def setUp(self):
        raw=OUT.read_bytes();self.assertEqual(sha(raw),PIN)
        self.d=replay(strict_json(raw));self.r={x['model']:x for x in self.d['runs']}
    def test_completed_and_missing_distinct(self):
        self.assertEqual(self.d['qualified_transport'],6);self.assertEqual(self.d['missing'],6)
        self.assertFalse(self.d['comparison_complete']);self.assertFalse(self.d['scientific_acceptance'])
        self.assertEqual(len(self.r['1.7b']['rows']),6);self.assertEqual(len(self.r['8b']['rows']),0)
        self.assertTrue(self.r['8b']['report']['resource_guard'])
    def test_observed_material(self):
        x={z['observation']['label']:z['observation']['raw_text'] for z in self.r['1.7b']['rows']}
        self.assertIn('176.26 million',x['lower_bound'])
        self.assertIn('nearly 24.5 million',x['circulation_direction'])
        self.assertIn('indicates that the page contents were archived in 2023',x['edition_period'])
        self.assertIn('The total is 178.2 million',x['toy_compatibility'])
