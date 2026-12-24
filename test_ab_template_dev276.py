import unittest,json,hashlib
from pathlib import Path
import ab_template_dev276_plan as n
import ab_local_dev273_plan as p
import run_ab_template_dev276_windows as r
class TestDev276(unittest.TestCase):
    def test_exact_plan(self):self.assertEqual(n.load(r.PIN),n.build())
    def test_first_each_family(self):
        old=p.load(n.PRIOR_PIN);new=n.build();self.assertEqual([x["prior_dispatch_id"] for x in new["rows"]],[old["rows"][i]["dispatch_id"] for i in n.PICKS]);self.assertEqual(new["planned_by_mode"],{"B_exact":4,"A_annotation":4})
    def test_unchanged_payload(self):
        old=p.load(n.PRIOR_PIN);new=n.build()
        for row,i in zip(new["rows"],n.PICKS):
            self.assertEqual(row["payload"],old["rows"][i]["payload"]);self.assertEqual(row["prompt_sha256"],old["rows"][i]["prompt_sha256"])
    def test_one_factor(self):
        new=n.build();old=p.load(n.PRIOR_PIN)
        self.assertEqual(new["args"],old["args"]+["--chat-template-kwargs",'{"enable_thinking":false}'])
        for k in ("guard","model","runtime"):self.assertEqual(new[k],old[k])
    def test_runner_only_allowlisted_changes(self):
        a=Path(r.__file__).with_name("run_ab_local_dev273_windows.py").read_text();s=Path(r.__file__).read_text()
        changes={'import ab_local_dev273_plan as p':'import ab_template_dev276_plan as p','625ba20e5567f7f6fa960d45b8753bbea0ae7fbb2fe26c8af2b66d3f09ab2dfd':r.PIN,'v37_dev273_ab_4b_local_run_observation':'v37_dev276_template_kwargs_local_observation','Dev273: one bounded, isolated, local-only 4B run':'Dev276: single-factor isolated local-only 4B template control'}
        for old,new in changes.items():self.assertEqual(a.count(old),1);a=a.replace(old,new)
        self.assertEqual(a,s)
    def test_existing_run_preserved(self):self.assertNotEqual(n.build()["run_directory"],p.build()["run_directory"])
    def test_static_fixture(self):
        f=Path(r.__file__).parent/"evidence/v37_dev276_static_template_render.json";self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(),"12e6a7b639794f8a737ccf73a8fcb8942619f9f68e343329ded36621a08ffede")
        d=json.loads(f.read_bytes());self.assertEqual([x["empty_envelope_at_end"] for x in d["rows"]],[False,True,False]);self.assertEqual(d["model_calls"],0)
    def test_no_scope_upgrade(self):
        d=n.build();self.assertFalse(any(d[k] for k in ("actual_scientific_n","human_gold","scientific_admission","model_training","external_source_dispatch")))
