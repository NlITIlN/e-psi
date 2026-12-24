import json,unittest
from fractions import Fraction as F
from collections import Counter
from pathlib import Path
from synthetic_refinement_review_dev158 import packet,sha,canonical,CASES
D=Path(__file__).resolve().parent
class FictionalReview158(unittest.TestCase):
    def test_exact_packet(self):
        r=packet();self.assertEqual(r,json.loads((D/'evidence/v36_dev158_fictional_refinement_packet.json').read_bytes()));self.assertEqual(r['prompt_sha256'],sha(r['prompt'].encode()));self.assertEqual(r['key_sha256'],sha(canonical(r['key'])))
        self.assertEqual(Counter(x['label'] for x in r['key']),dict(S=5,C=5,U=5,I=3))
    def test_scope_and_no_key_in_prompt(self):
        r=packet();lines=[json.loads(s) for s in r['prompt'].splitlines()[2:]];self.assertEqual(len(lines),18);self.assertEqual([x['id'] for x in lines],[x['id'] for x in r['key']]);self.assertTrue(all(set(x)=={'id','dossier','statement'} for x in lines))
        self.assertFalse(any(x in r['prompt'] for x in ('NCUA','BLM','E+Psi','Dev157','e-psi','85466','2433.1')))
    def test_hypothetical_witnesses(self):
        # disjoint snapshots can have 42 records, plus 8 transient records; nested snapshots can have 17.
        self.assertEqual(14+17+11+8,50);self.assertEqual(max(14,17,11),17)
        self.assertEqual(8+6-2,12)
        for a,b in [(F('66.2'),F('72.9')),(F('66.21'),F('72.9'))]:
            self.assertLess(abs(a-F('66.2')),F('.05'));self.assertLess(abs(b-F('72.9')),F('.05'));self.assertLess(abs(b-a-7),F('.5'))
        self.assertNotEqual(F('72.9')-F('66.21'),F('6.7'))
if __name__=='__main__':unittest.main()
