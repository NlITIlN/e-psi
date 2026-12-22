from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

from local_interface_smoke import collect, load_fixture, prepare, read_json_string, verify_dispatch


class InterfaceSmokeTests(unittest.TestCase):
    def setUp(self):
        self.public, self.private = prepare()

    def reply(self, i, state="ok", text="Fake adapter response."):
        p = self.public[i]
        return dict(run_id=p["run_id"], dispatch_id=p["dispatch_id"], status=state, raw_text=text)

    def test_scoped_projection_and_fresh_dispatch(self):
        another, _ = prepare()
        old = {r["dispatch_id"] for r in self.public}
        self.assertEqual(len(old), 4)
        self.assertFalse(old & {r["dispatch_id"] for r in another})
        self.assertEqual(self.private["scope"], "technical_train_only")
        for r in self.public:
            self.assertEqual(set(r), {"run_id", "dispatch_id", "prompt"})

    def test_dispatch_prompt_integrity_and_projection(self):
        verify_dispatch(self.private, reversed(self.public))
        first = self.public[0]
        for rows in (
            self.public[1:],
            [dict(first, prompt="Substituted."), *self.public[1:]],
            [dict(first, gold="unexpected"), *self.public[1:]],
            [first, first, *self.public[2:]],
        ):
            with self.assertRaises(ValueError):
                verify_dispatch(self.private, rows)

    def test_join_with_all_states_order_and_missing(self):
        rs = [self.reply(0, "refusal", "Not answering."), self.reply(1, "timeout", None),
              self.reply(2, "truncated", "Partial...")]
        output = collect(self.private, reversed(rs))
        self.assertEqual(output, collect(self.private, rs))
        self.assertEqual((output["planned"], output["received"]), (4, 3))
        self.assertEqual(output["counts"], dict(not_observed=1, refusal=1, timeout=1, truncated=1))
        self.assertFalse(output["acceptance_claimed"])
        self.assertFalse(output["human_ground_truth"])
        self.assertEqual(collect(self.private, rs+[self.reply(3)])["received"], 4)

    def test_no_unknown_replayed_cross_run_or_duplicate_id(self):
        row = self.reply(0)
        for payload in ([row, row], [dict(row, run_id="0"*32)], [dict(row, dispatch_id="0"*32)]):
            with self.assertRaises(ValueError):
                collect(self.private, payload)

    def test_distinguish_returned_empty_from_timeout_and_missing(self):
        for state, value in [("ok", " "), ("refusal", None), ("timeout", "claimed text")]:
            with self.assertRaises(ValueError):
                collect(self.private, [self.reply(0, state, value)])
        self.assertEqual(collect(self.private, [])["counts"], {"not_observed": 4})

    def test_changed_manifest_and_json_duplicate_or_nonfinite(self):
        for s in ('{"x":1,"x":2}', '{"x":NaN}'):
            with self.assertRaises(ValueError):
                read_json_string(s)
        with tempfile.TemporaryDirectory() as root:
            changed = Path(root) / "changed.json"
            changed.write_text(json.dumps(load_fixture()), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_fixture(changed)

    def test_cli_with_fake_reversed_responses(self):
        cmd = [sys.executable, "-B", str(Path(__file__).with_name("local_interface_smoke.py"))]
        with tempfile.TemporaryDirectory() as root:
            run = Path(root) / "run"
            subprocess.run(cmd + ["prepare", str(run)], check=True)
            subprocess.run(cmd + ["verify", str(run/"private_plan.json"), str(run/"public_dispatch.json")], check=True)
            dispatch = json.loads((run / "public_dispatch.json").read_text(encoding="utf-8"))
            traces, report = run / "fake.jsonl", run / "report.json"
            traces.write_text("".join(json.dumps(dict(run_id=r["run_id"],
                dispatch_id=r["dispatch_id"], status="ok", raw_text="Журнал заглушки."))+"\n"
                for r in reversed(dispatch)), encoding="utf-8")
            subprocess.run(cmd + ["collect", str(run/"private_plan.json"), str(traces), str(report)], check=True)
            out = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(out["counts"], {"ok": 4})
            self.assertFalse(out["acceptance_claimed"])

    def test_cli_jsonl_unicode_and_line_framing(self):
        cmd = [sys.executable, "-B", str(Path(__file__).with_name("local_interface_smoke.py"))]
        with tempfile.TemporaryDirectory() as root:
            run = Path(root) / "run"
            subprocess.run(cmd + ["prepare", str(run)], check=True)
            dispatch = json.loads((run / "public_dispatch.json").read_text(encoding="utf-8"))
            expected = "prefix\u0085middle\u2028next\u2029suffix"
            records = [json.dumps(dict(run_id=r["run_id"], dispatch_id=r["dispatch_id"],
                                       status="ok", raw_text=expected), ensure_ascii=False)
                       for r in dispatch]
            traces = run / "trace.jsonl"
            for i, payload in enumerate(("\n".join(records) + "\n",
                                         "\r\n".join(records) + "\r\n",
                                         "\n".join(records))):
                traces.write_bytes(payload.encode("utf-8"))
                report = run / f"report-{i}.json"
                subprocess.run(cmd + ["collect", str(run/"private_plan.json"), str(traces), str(report)], check=True)
                out = json.loads(report.read_text(encoding="utf-8"))
                self.assertEqual(out["counts"], {"ok": 4})
                self.assertTrue(all(row["raw_text"] == expected for row in out["rows"]))
            traces.write_bytes(("\n".join(records) + "\n\n").encode("utf-8"))
            bad_report = run / "bad.json"
            bad = subprocess.run(cmd + ["collect", str(run/"private_plan.json"), str(traces), str(bad_report)], capture_output=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertFalse(bad_report.exists())
            traces.write_bytes(b"")
            missing = run / "missing.json"
            subprocess.run(cmd + ["collect", str(run/"private_plan.json"), str(traces), str(missing)], check=True)
            self.assertEqual(json.loads(missing.read_text(encoding="utf-8"))["counts"], {"not_observed": 4})
