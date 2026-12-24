"""Verify the v3.7 development checkpoint, not a scientific release."""
import hashlib,json,re,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent
P=ROOT/'evidence/v37_development_checkpoint_manifest_dev194.json'
SHA='e2bde6da04ec5b7c30d98a62ce15c1e82c4504e19f9ef9bc422196568af89022'

def sha(b):return hashlib.sha256(b).hexdigest()
class Dev194Checkpoint(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data=P.read_bytes();assert sha(data)==SHA;cls.r=json.loads(data)
    def test_exact_documents_and_receipts(self):
        seen=set()
        for rec in self.r['files']:
            p=ROOT/rec['path'];self.assertTrue(p.resolve().is_relative_to(ROOT));self.assertNotIn(rec['path'],seen);seen.add(rec['path']);b=p.read_bytes();self.assertEqual((len(b),sha(b)),(rec['bytes'],rec['sha256']))
        self.assertEqual(len(seen),45)
        for name in ('E_Psi_Passport_v3_7_RU.md','E_Psi_Spec_v3_7_RU.md'):
            links=re.findall(r'\]\(([^)]+\.md)\)',(ROOT/'docs'/name).read_text(encoding='utf-8'));self.assertTrue(all('docs/'+l in seen for l in links))
    def test_pinned_outcome(self):
        actual=json.loads((ROOT/'evidence/v37_dev193_integrated_regression.json').read_text(encoding='utf-8'))
        self.assertEqual(actual['finish']['before']['head'],self.r['tested_commit']);self.assertEqual(actual['finish']['before'],actual['finish']['after']);self.assertEqual(actual['finish']['before']['tracked_count'],1658)
        self.assertEqual(self.r['regression'],{'total':actual['result']['total'],'passed':actual['result']['passed'],'historical_skip':actual['result']['skipped'],'errors':actual['result']['errors'],'failures':actual['result']['failures']})
    def test_formal_scope(self):
        actual=json.loads((ROOT/'evidence/v37_dev191_integrated_formal_receipt.json').read_text(encoding='utf-8'))
        self.assertEqual(self.r['formal_counts'],{'core':len(actual['core_theorems']),'real':len(actual['real_theorems']),'distinct':len(set(actual['core_theorems'])|set(actual['real_theorems']))})
    def test_no_scientific_adoption(self):
        self.assertEqual(self.r['version'],'v3.7-development');self.assertEqual(self.r['status'],'technical_development_checkpoint_not_scientifically_adopted');self.assertEqual(self.r['scientific_admitted_n'],0);self.assertEqual(self.r['readiness'],{'scoped_verified':2,'unmet':8,'unverified':5});self.assertEqual(self.r['historical_unmapped_ids'],12);self.assertIs(self.r['owner_approved_transition'],True)
if __name__=='__main__':unittest.main()
