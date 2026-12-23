"""Checkpoint identity and evidence integrity; not proof execution."""
import base64,hashlib,json,re,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def sha(data):return hashlib.sha256(data).hexdigest()
LEDGER=ROOT/'evidence/v36_dev93_consolidated_formal_ledger.json'
class FormalLedgerFinal(unittest.TestCase):
    def test_roster_and_sources(self):
        j=json.loads(LEDGER.read_bytes())
        self.assertEqual((j['core_count'],j['real_count'],j['total']),(203,207,410))
        self.assertEqual(len({r['theorem'] for r in j['rows']}),410)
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
        count=0
        for p,d in j['previous_receipt_sha256'].items():
            b=(ROOT/p).read_bytes()
            self.assertEqual(sha(b),d)
            for v in json.loads(b).get('raw_files',{}).values():
                raw=base64.b64decode(v['base64'],validate=True)
                self.assertEqual(len(raw),v.get('size_bytes',v.get('bytes')))
                self.assertEqual(sha(raw),v['sha256'])
                count+=1
        self.assertEqual(count,j['raw_real_files_verified'])
        self.assertEqual(count,309)
        self.assertEqual(j['joined_real_build_jobs'],4454)
if __name__=='__main__':unittest.main()
