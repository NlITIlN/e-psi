import copy,hashlib,json,unittest
from pathlib import Path
from episode_projection_dev216 import fixture,project,validate,sha
class Dev216(unittest.TestCase):
    def test_exact_projection_and_links(self):
        p,s,o,h=fixture();z=project(p,s,o,h);u=z["user_card"];r=z["research_card"]
        self.assertTrue(validate(z,p,s,o,h))
        self.assertEqual(z["manifest"]["user_sha256"],sha(u));self.assertEqual(z["manifest"]["research_sha256"],sha(r))
        self.assertEqual([u["components"][k]["value"] for k in ("received_coverage","qualified_planned","qualified_given_received","packet_gated_planned")],["2/3","1/2","3/4","1/3"])
        self.assertNotIn("source_text",u);self.assertNotIn("raw_observations",u)
        self.assertEqual(r["source_text"],s);self.assertEqual(r["raw_observations"],o)
        self.assertEqual(u["unreceived_packets"],["fictional-packet-c"]);self.assertEqual(u["partial_packets"],["fictional-packet-b"])
        self.assertEqual(set(u["quotes"]),{"fictional-packet-a","fictional-packet-b"})
        for k,v in u["components"].items():self.assertEqual(set(v["evidence_packet_ids"]),set(u["quotes"]));self.assertIsNone(v["interval"])
        self.assertEqual(u["semantic_assessment"]["state"],"unknown");self.assertIsNone(u["semantic_assessment"]["value"])
    def test_empty_not_semantic_zero(self):
        p,s,o,h=fixture(True);z=project(p,s,o,h);u=z["user_card"]
        self.assertEqual(u["components"]["qualified_planned"]["value"],"0")
        self.assertEqual(u["components"]["qualified_given_received"]["state"],"undefined")
        self.assertIsNone(u["components"]["qualified_given_received"]["value"])
        self.assertEqual(u["quotes"],{});self.assertIsNone(u["semantic_assessment"]["value"])
    def test_reject_input_changes_and_unused_source(self):
        p,s,o,h=fixture();s["fictional-extra"]="unused"
        with self.assertRaisesRegex(ValueError,"input digest"):project(p,s,o,h)
        h["sources"]=sha(s)
        with self.assertRaisesRegex(ValueError,"no unused"):project(p,s,o,h)
    def test_unicode_quote_and_packet_binding(self):
        p,s,o,h=fixture();o[0]["quote"]["start"]+=1;h["observations"]=sha(o)
        with self.assertRaises(ValueError):project(p,s,o,h)
        p,s,o,h=fixture();o[1]["quote"]=copy.deepcopy(o[0]["quote"]);s.pop("fictional-source-b");h["observations"]=sha(o);h["sources"]=sha(s)
        with self.assertRaises(ValueError):project(p,s,o,h)
    def test_reject_unspecified_scale_and_semantic_route(self):
        p,s,o,h=fixture();p["representation"]="centered_codes";h["plan"]=sha(p)
        with self.assertRaises(ValueError):project(p,s,o,h)
        p,s,o,h=fixture();z=project(p,s,o,h);z["user_card"]["route"]="operational"
        with self.assertRaises(ValueError):validate(z,p,s,o,h)
        z=project(p,s,o,h);z["user_card"]["semantic_assessment"]["value"]="0"
        with self.assertRaises(ValueError):validate(z,p,s,o,h)
    def test_no_aliases_or_hash_only_integrity(self):
        p,s,o,h=fixture();z=project(p,s,o,h);z["user_card"]["components"]["received_coverage"]["value"]="1"
        self.assertEqual(z["research_card"]["components"]["received_coverage"]["value"],"2/3")
        z["manifest"]["user_sha256"]=sha(z["user_card"])
        with self.assertRaises(ValueError):validate(z,p,s,o,h)
        r=project(p,s,o,h);r["research_card"]["raw_observations"][0]["qualified"]=0
        self.assertEqual(o[0]["qualified"],2)
    def test_actual_receipt(self):
        P=Path(__file__).resolve().parent;p=P/"evidence/v37_dev216_episode_projection.json"
        self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),"9e4e560b23f119cf169fa771891ce428ef6cd6acc91ac330de393368ee5c17e8")
        d=json.loads(p.read_bytes())
        for f,h in d["pins"].items():self.assertEqual(hashlib.sha256((P/f).read_bytes()).hexdigest(),h)
        for empty in (False,True):self.assertEqual(project(*fixture(empty)),d["cases"][str(empty)])
        self.assertEqual(d["historical_ids_closed"],0);self.assertEqual(d["scientific_actual_n"],0)
if __name__=="__main__":unittest.main()
