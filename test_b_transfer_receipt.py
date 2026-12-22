import json,unittest,base64,hashlib
from pathlib import Path
from collections import Counter
from b_transfer_reference import oracle,ROOTS,B_ARMS
from export_b_transfer import describe

class TestBTransferReceipt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.data=json.loads(Path('evidence/v36_b_transfer_2026-12-22.json').read_bytes())
    def test_exact_oracle_and_dispatch(self):
        ids=[]
        for run in self.data['runs']:
            self.assertEqual([(r['root'],r['arm']) for r in run['rows']],[(a,b) for a in ROOTS for b in B_ARMS])
            for row in run['rows']:
                ids.append(row['dispatch_id']);a,b,c,d,e=oracle(row['request']['messages'][0]['content']);self.assertEqual((row['root'],row['arm'],row['oracle_exact'],row['oracle_grid'],row['lr']),(a,b,str(c),str(d),str(e)))
        self.assertEqual(len(ids),54);self.assertEqual(len(set(ids)),54)
    def test_raw_http(self):
        for run in self.data['runs']:
            for row in run['rows']:
                raw=base64.b64decode(row['http']['base64']); self.assertEqual(hashlib.sha256(raw).hexdigest(),row['http']['sha256']);resp=json.loads(raw); self.assertEqual(resp['choices'][0]['message']['content'],row['observation']['raw_text']);self.assertEqual(resp['usage']['prompt_tokens_details']['cached_tokens'],0)
    def test_summaries(self):
        for run in self.data['runs']:
            for root in ROOTS:
                r=[x for x in run['rows'] if x['root']==root];self.assertEqual(describe(root,r),run['summaries'][root])
    def test_no_hidden_labels(self):
        for run in self.data['runs']:
            for row in run['rows']:
                self.assertEqual(set(row['request']['messages'][0]),{'role','content'});self.assertFalse(any(x in row['request']['messages'][0]['content'] for x in ROOTS))
if __name__=='__main__':unittest.main()
