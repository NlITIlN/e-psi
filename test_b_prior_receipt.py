import json,unittest,copy,base64,hashlib
from pathlib import Path
from fractions import Fraction as F
from export_b_prior import norm_request,describe
from bc_candidate_reference import b_oracle

class TestBPriorReceipt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads(Path('evidence/v36_b_prior_2026-12-22.json').read_bytes())
        cls.old={r['metadata']['model']:r for r in json.loads(Path('evidence/v36_b_grammar_2026-12-22.json').read_bytes())['runs']}
    def test_exact_one_factor_requests(self):
        for run in self.data['runs']:
            for row,old in zip(run['rows'],self.old[run['metadata']['model']]['rows']):
                self.assertEqual(norm_request(row['request'],row['prior']),old['request'])
                self.assertEqual(b_oracle(row['request']['messages'][0]['content'])[1],F(row['oracle_grid']))
    def test_raw_http_cache_and_content(self):
        ids=[]
        for run in self.data['runs']:
            for row in run['rows']:
                ids.append(row['dispatch_id']); raw=base64.b64decode(row['http']['base64']); self.assertEqual(hashlib.sha256(raw).hexdigest(),row['http']['sha256'])
                response=json.loads(raw); self.assertEqual(response['choices'][0]['message']['content'],row['observation']['raw_text']); self.assertEqual(response['usage']['prompt_tokens_details']['cached_tokens'],0)
        self.assertEqual(len(ids),36); self.assertEqual(len(set(ids)),36)
    def test_summaries_and_off_grid_gate(self):
        self.assertEqual([(r['summary']['grid_valid'],r['summary']['correct']) for r in self.data['runs']],[(6,0),(8,1),(9,1),(8,6)])
        for r in self.data['runs']:
            self.assertEqual(describe(r['rows'],self.old[r['metadata']['model']]),r['summary'])
            self.assertEqual(r['summary']['logit_diagnostic'] is None,r['summary']['grid_valid']<9)
    def test_duplicate_prior_rejected(self):
        p=copy.deepcopy(self.data['runs'][0]['rows'][0]['request']); p['messages'][0]['content']+='\nPrior P(H) = 0.40.'
        with self.assertRaises(ValueError): norm_request(p,'0.40')

if __name__=='__main__': unittest.main()
