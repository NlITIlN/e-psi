import copy,json,unittest
from pathlib import Path
from prospective_reference_protocol_dev198 import (fixture,packet,plan,sha,make_review,lock_reviews,triage,adjudication_packet,make_adjudication,resolve,REF_ROLES,ADVISOR_ROLES,ADJ_ROLE)
D=Path(__file__).resolve().parent
class Dev198(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=fixture();cls.p=cls.r['plan'];cls.l=cls.r['locked']
    def test_receipt_and_distinct_states(self):
        self.assertEqual(self.r,json.loads((D/'evidence/v37_dev198_fictional_reference_protocol.json').read_text(encoding='utf-8')))
        rows=self.r['resolved']['cases'];self.assertEqual([x['state'] for x in rows],['detached_agreement_provisional','adjudicated_provisional','unresolved_reference_uncertainty','missing_reference_review','invalid_dossier_requires_scope_review'])
        self.assertEqual([x['preliminary_label'] for x in rows],['supported','unsupported',None,None,None])
        self.assertEqual(self.r['scientific_actual_n'],0)
        for k in ('scientific_admission','human_reference','independence_verified','blinding_verified','model_training','calibration_access','holdout_access'):self.assertIs(self.r['resolved'][k],False)
        self.assertTrue(all(not row['human_gold'] for row in rows))
    def test_detached_packet_no_cross_votes_or_key(self):
        c='fictional-case-1';r1=packet(self.p,c,REF_ROLES[0]);r2=packet(self.p,c,REF_ROLES[1]);self.assertNotEqual(r1['sha256'],r2['sha256'])
        self.assertEqual(r1['payload']['source'],r2['payload']['source']);self.assertEqual(r1['payload']['claim'],r2['payload']['claim'])
        for r in (r1,r2):self.assertTrue({'label','anchor','answer_key','model_output','reference_reviews','advisor_labels'}.isdisjoint(r['payload']))
        adj=adjudication_packet(self.p,self.l,c)['payload'];self.assertEqual({q['payload']['role'] for q in adj['reference_reviews']},set(REF_ROLES));self.assertNotIn('advisor_labels',adj)
        self.assertEqual(adj['locked_sha256'],self.l['sha256'])
    def test_no_machine_majority_or_replacement(self):
        rows=triage(self.p,self.l);self.assertEqual(rows[1]['state'],'disagreement');self.assertEqual(rows[1]['advisor_labels'],['supported','supported']);self.assertIsNone(rows[3]['preliminary_label'])
        reviews=self.l['payload']['reviews'];with_dup=reviews+[reviews[0]]
        with self.assertRaises(ValueError):lock_reviews(self.p,with_dup)
        only_machine=[r for r in reviews if r['payload']['role'] in ADVISOR_ROLES];l=lock_reviews(self.p,only_machine);self.assertTrue(all(x['state']=='missing_reference_review' and x['preliminary_label'] is None for x in triage(self.p,l)))
    def test_adjudicator_requires_complete_disagreement(self):
        for i in (0,2,3,4):
            with self.assertRaises(ValueError):adjudication_packet(self.p,self.l,f'fictional-case-{i}')
        a=self.r['adjudications'][0]
        with self.assertRaises(ValueError):resolve(self.p,self.l,[a,a],self.l['sha256'])
        u=make_adjudication(self.p,self.l,'fictional-case-1','undetermined',[],'unresolved evidence');self.assertIsNone(resolve(self.p,self.l,[u],self.l['sha256'])['cases'][1]['preliminary_label'])
    def test_wrong_version_anchor_or_plan_rejected(self):
        src=packet(self.p,'fictional-case-0',REF_ROLES[0])['payload']['source'];i=src.index('12')
        with self.assertRaises(ValueError):make_review(self.p,'fictional-case-0',REF_ROLES[0],'supported',[dict(start=i,end=i+2,quote='21')],'wrong quote')
        with self.assertRaises(ValueError):make_review(self.p,'fictional-case-0',REF_ROLES[0],'supported',[],'missing anchor')
        rows=copy.deepcopy(self.p['payload']['rows']);rows[0]['version']='fictional-v2';p2=plan(rows)
        with self.assertRaises(ValueError):lock_reviews(p2,self.l['payload']['reviews'])
        rows[0]['answer_key']='supported'
        with self.assertRaises(ValueError):plan(rows)
    def test_lock_pin_even_if_rehashed(self):
        reviews=copy.deepcopy(self.l['payload']['reviews']);q=reviews[0]['payload'];q['reason']+=' changed';reviews[0]['sha256']=sha(q);new=lock_reviews(self.p,reviews);self.assertNotEqual(new['sha256'],self.l['sha256'])
        with self.assertRaises(ValueError):resolve(self.p,new,[],self.l['sha256'])
        with self.assertRaises(ValueError):resolve(self.p,new,self.r['adjudications'],new['sha256'])
    def test_unicode_anchor_offsets(self):
        p=plan([dict(case_id='fictional-unicode',component_id='fictional-family',version='fictional-v1',source='Ω🌙 = 12',claim='12')]);r=make_review(p,'fictional-unicode',REF_ROLES[0],'supported',[dict(start=5,end=7,quote='12')],'exact offsets');self.assertIsNotNone(r['sha256'])
        with self.assertRaises(ValueError):make_review(p,'fictional-unicode',REF_ROLES[0],'supported',[dict(start=6,end=8,quote='12')],'UTF-16 instead of code points')
if __name__=='__main__':unittest.main()
