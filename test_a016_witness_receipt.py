import unittest
from a016_witness_receipt import build,PATH
from b_runner_dev01 import strict_json
class A016FinalReceipt(unittest.TestCase):
    def test_exact(self):
        d=build();self.assertEqual(strict_json(PATH.read_bytes()),d)
        self.assertEqual(d['per_provider']['qwen']['all_match'],11)
        self.assertEqual(d['per_provider']['deepseek']['all_match'],12)
        self.assertEqual(d['per_provider']['studio']['qualified'],0)
        self.assertEqual([d['paired']['qwen:deepseek'][f+'_agree'] for f in ('coverage','truth','literal','unique','sufficient')],[12,11,12,12,12])
        self.assertEqual([(r['provider'],r['case']) for r in d['rows'] if r['match'] and not all(r['match'].values())],[('qwen','k')])