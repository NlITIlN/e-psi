import unittest,json
import ab_local_dev273_plan as p
import run_ab_local_dev273_windows as r
def resources(host=None,gpu=None,temp=65,util=0,disk=2**31):
    return dict(host_bytes=host if host is not None else p.GUARD["host_preload_bytes"],disk_bytes=disk,gpu=dict(free_mib=gpu if gpu is not None else p.GUARD["gpu_preload_mib"],temperature_c=temp,utilization_percent=util))
class TestDev273(unittest.TestCase):
    def test_exact_plan(self):self.assertEqual(p.load(r.PIN),p.build())
    def test_32_modes(self):
        d=p.load(r.PIN);self.assertEqual(len(d["rows"]),32);self.assertEqual(d["planned_by_mode"],{"B_exact":12,"A_generation":4,"A_annotation":16})
    def test_offline_no_grammar(self):
        args=p.ARGS;self.assertIn("--offline",args);self.assertEqual(args[args.index("--host")+1],"127.0.0.1");self.assertNotIn("--grammar",args);self.assertIn("--no-cache-prompt",args)
    def test_clean_payloads(self):
        for x in p.build()["rows"]:
            q=x["payload"];self.assertFalse(q["cache_prompt"] or q["stream"]);self.assertEqual(q["seed"],42);self.assertEqual(q["temperature"],0);self.assertNotIn(x["id"],q["messages"][0]["content"]);self.assertEqual(len(q["messages"]),1)
    def test_no_private_keys_prompts(self):
        for x in p.build()["rows"]:
            q=x["payload"];self.assertNotIn("author_flags",q["messages"][0]["content"]);self.assertNotIn("author_expected",q["messages"][0]["content"])
    def test_preload_bound(self):
        self.assertTrue(r.preload(resources(),p.GUARD))
        self.assertFalse(r.preload(resources(host=p.GUARD["host_preload_bytes"]-1),p.GUARD))
        self.assertFalse(r.preload(resources(gpu=5399),p.GUARD))
        self.assertFalse(r.preload(resources(temp=71),p.GUARD))
        self.assertFalse(r.preload(resources(util=6),p.GUARD))
    def test_resource_stop_bound(self):
        self.assertTrue(r.safe(resources(host=p.GUARD["host_floor_bytes"],gpu=1536,temp=79.9),p.GUARD))
        for x in (resources(host=p.GUARD["host_floor_bytes"]-1),resources(gpu=1535),resources(temp=80),resources(disk=2**30-1)):
            self.assertFalse(r.safe(x,p.GUARD))
    def test_classify_preserve_raw(self):
        x=r.classify_http(json.dumps({"choices":[{"finish_reason":"stop","message":{"content":" ```json\\n{}\\n``` ","reasoning_content":"hidden"}}]}).encode())
        self.assertEqual(x["status"],"ok");self.assertEqual(x["raw_text"]," ```json\\n{}\\n``` ");self.assertTrue(x["reasoning_present"])
    def test_truncation_not_ok(self):
        d={"choices":[{"finish_reason":"length","message":{"content":"{"}}]};self.assertEqual(r.classify_http(json.dumps(d).encode())["status"],"truncated")
    def test_empty_not_ok(self):
        d={"choices":[{"finish_reason":"stop","message":{"content":""}}]};self.assertEqual(r.classify_http(json.dumps(d).encode())["status"],"empty_or_other")
    def test_bad_props_rejected(self):
        with self.assertRaises(RuntimeError):r.props_check({"model_alias":"wrong"},p.build())
    def test_localized_process_inventory(self):
        self.assertFalse(r.process_list_has_server(bytes([0x88,0x8d,0x94,0x8e])+b": none\r\n"))
        self.assertTrue(r.process_list_has_server(b'"llama-server.exe","123","Console","1","1 K"\r\n'))
        with self.assertRaises(RuntimeError):r.process_list_has_server(b"")
    def test_retired_not_in_plan(self):
        self.assertEqual(p.MODEL["file"],"Qwen3-4B-Q4_K_M.gguf")
