"""Integrity checks for the consolidated checkpoint; not proof execution."""
import base64,hashlib,json,re,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def sha(data):return hashlib.sha256(data).hexdigest()
LEDGER=ROOT/'evidence/v36_dev88_consolidated_formal_ledger.json'
class FormalLedger(unittest.TestCase):
    def test_roster_and_sources(self):
        j=json.loads(LEDGER.read_bytes())
        self.assertEqual((j['core_count'],j['real_count'],j['total']),(203,90,293))
        self.assertEqual(len({r['theorem'] for r in j['rows']}),293)
        for row in j['rows']:
            p=ROOT/row['lean_file'];data=p.read_bytes()
            self.assertEqual(sha(data),row['lean_sha256'])
            name=row['theorem'].split('.')[-1]
            self.assertRegex(data.decode('utf-8').splitlines()[row['line']-1],r'^theorem '+re.escape(name)+r'\b')
            self.assertEqual(row['proof_status'],'kernel_checked')
            self.assertLessEqual(set(row['axioms']),{'propext','Classical.choice','Quot.sound'})
            for f in row['functions']+row['tests']:
                self.assertTrue((ROOT/f.split(':')[0]).is_file())
    def test_receipt_integrity(self):
        j=json.loads(LEDGER.read_bytes())
        for p,d in j['previous_receipt_sha256'].items():
            self.assertEqual(sha((ROOT/p).read_bytes()),d)
        for v in j['core_replay'].values():
            b=base64.b64decode(v['base64'],validate=True)
            self.assertEqual(len(b),v['bytes'])
            self.assertEqual(sha(b),v['sha256'])
        self.assertEqual(j['integrated_pre_f11_f12'],{'passed':929,'skipped':1,'failed':0,'tests':930})
if __name__=='__main__':unittest.main()
