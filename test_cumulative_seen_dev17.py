import unittest
from cumulative_seen_dev17 import evaluate_latest
from a012_atomic_prereg import evaluate_current
from a011_local_plan import load
from a011_source_snapshot import RAW_SHA,ROOT
from a012_atomic_candidate import DOSSIER,ROOT as A012_ROOT

def unknown(text='unrelated source'):
    return dict(root='unseen_alias',aliases=[],source_urls=[],source_text=text,
        template_ids=['unrelated_template'],template_skeleton='unrelated skeleton',lineage_reviewed=True)

class CumulativeScreen(unittest.TestCase):
    def test_all_six_prompt_only_collisions(self):
        plan,_,_=load()
        for text in {r['payload']['messages'][0]['content'] for r in plan}:
            x=unknown(text)
            self.assertFalse(evaluate_current(x)['excluded'])
            self.assertIn(ROOT,evaluate_latest(x)['direct_collisions'])
    def test_raw_hash_only(self):
        x=unknown();x['source_snapshot_sha256']=RAW_SHA
        self.assertFalse(evaluate_current(x)['excluded'])
        self.assertIn(ROOT,evaluate_latest(x)['direct_collisions'])
    def test_a012_and_absent(self):
        self.assertIn(A012_ROOT,evaluate_latest(unknown(DOSSIER))['direct_collisions'])
        d=evaluate_latest(unknown());self.assertFalse(d['excluded']);self.assertFalse(d['admitted']);self.assertFalse(d['independence_verified'])
