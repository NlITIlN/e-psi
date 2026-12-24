import json,unittest
from pathlib import Path
from source_review_packet_dev172 import report,sha,canonical,PROVIDERS
D=Path(__file__).resolve().parent
class ReviewPreparation172(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=report()
    def test_exact_replay(self):
        p=D/'evidence/v36_dev172_source_review_preparation.json' if (D/'evidence').is_dir() else D/'v36_dev172_source_review_preparation.json'
        self.assertEqual(self.r,json.loads(p.read_bytes()))
    def test_scope_and_no_label_leak(self):
        r=self.r;self.assertEqual((len(r['source_checks']),len(r['claim_checks']),len(r['private_join']),r['planned_max_submissions']),(4,12,12,48))
        self.assertEqual(r['providers'],list(PROVIDERS))
        for x in r['source_checks']:self.assertEqual(set(x['payload']),{'review_id','instruction','source_url','source_version','dossier'})
        for x in r['claim_checks']:self.assertEqual(set(x['payload']),{'review_id','instruction','dossier','statement'})
        for x in r['source_checks']+r['claim_checks']:self.assertEqual(x['payload_sha256'],sha(canonical(x['payload'])))
        self.assertEqual(sha(canonical(r['source_checks'])),r['source_packet_sha256']);self.assertEqual(sha(canonical(r['claim_checks'])),r['claim_packet_sha256'])
    def test_join_not_payload(self):
        r=self.r;source={x['payload']['review_id']:x['payload'] for x in r['source_checks']};claim={x['payload']['review_id']:x['payload'] for x in r['claim_checks']}
        self.assertEqual(set(claim),{j['review_id'] for j in r['private_join']})
        for j in r['private_join']:
            self.assertEqual(source[j['source_review_id']]['dossier'],claim[j['review_id']]['dossier'])
            self.assertNotIn(j['internal_row_id'],canonical(claim[j['review_id']]).decode())
        self.assertEqual(sha(canonical(r['private_join'])),r['join_sha256'])
    def test_no_grants(self):
        for k in ('model_training','scientific_admission','human_reference','independence_verified','material_use_clearance','owner_approved_exact_scope','dispatch_authorized','holdout_access','calibration_access'):self.assertIs(self.r[k],False)
        self.assertEqual(self.r['actual_submissions'],0)
if __name__=='__main__':unittest.main()
