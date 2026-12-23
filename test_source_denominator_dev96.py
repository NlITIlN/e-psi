from unittest import TestCase
from unittest.mock import patch
from copy import deepcopy
from b_runner_dev01 import strict_json,canonical,sha
import source_denominator_dev96 as d

class DenominatorReport(TestCase):
    def row(self,i,root,url=None):
        rows,*_=d.registry()
        return dict(record_id=str(i),root=root,url=url or rows[root]["urls"][0])
    def test_exact_registry_join(self):
        rows,c,urls,edges,s=d.registry()
        self.assertEqual(len(rows),25)
        self.assertEqual(len(set(c.values())),23)
        self.assertEqual(c[d.eia.ROOT],c[d.eia.VARIANT])
        self.assertEqual(c["bls_april_2020_employment_snapshot"],c["bls_atus_2025_cps_linked"])
        self.assertEqual(len({*urls}),sum(len(row["urls"]) for row in rows.values()))
        self.assertTrue(all(not row["scientific_admission"] and
            row["exclude_future_calibration_holdout"] for row in rows.values()))
        self.assertFalse(s["LOC"]["excluded"])
        self.assertFalse(s["LOC"]["admitted"])
        self.assertFalse(s["LOC"]["independence_verified"])
        self.assertTrue(s["EIA"]["excluded"])
        self.assertFalse(s["EIA"]["admitted"])
    def test_actual_provenance_row_replication_and_cp_boundary(self):
        # Same root, two actual edition URLs, synthetic records only.
        r=d.report([self.row(i,d.loc.ROOT,d.loc.URLS[i%2]) for i in range(59)])
        self.assertEqual(r["diagnostic_records"],59)
        self.assertEqual(r["distinct_registered_roots"],1)
        self.assertEqual(r["represented_known_lineage_components"],1)
        self.assertEqual(r["known_component_record_counts"],{d.loc.ROOT:59})
        self.assertTrue(all(x["independent_unit_id"] is None for x in r["rows"]))
        for key in ("nominal_n","nominal_cp_bound","nominal_fpr_pass"):self.assertIsNone(r[key])
        self.assertEqual(r["scientifically_admitted_units"],0)
        self.assertFalse(r["scientific_acceptance"])
        a,b=d.conditional_boundary(58),d.conditional_boundary(59)
        self.assertEqual(a["arithmetic_result"]["sensitivity"],"criterion_not_met")
        self.assertEqual(b["arithmetic_result"]["sensitivity"],"robust_pass")
        for q in (a,b):
            self.assertEqual(q["status"],"conditional_reference_only")
            self.assertFalse(q["scientific_acceptance"])
            self.assertFalse(q["operational_release"])
    def test_mixed_linked_report(self):
        r=d.report([self.row(0,d.loc.ROOT,d.loc.URLS[0]),self.row(1,d.loc.ROOT,d.loc.URLS[1]),
            *[self.row(i+2,root) for i,root in enumerate((d.eia.ROOT,d.eia.VARIANT,
            "bls_april_2020_employment_snapshot","bls_atus_2025_cps_linked"))]])
        self.assertEqual((r["diagnostic_records"],r["distinct_registered_roots"],r["represented_known_lineage_components"]),(6,5,3))
        self.assertEqual(sorted(r["known_component_record_counts"].values()),[2,2,2])
        self.assertIsNone(r["nominal_n"])
    def test_report_all_registered_roots(self):
        rows,*_=d.registry()
        r=d.report([self.row(i,root) for i,root in enumerate(rows)])
        self.assertEqual((r["diagnostic_records"],r["distinct_registered_roots"],r["represented_known_lineage_components"]),(25,25,23))
        self.assertEqual(r["scientifically_admitted_units"],0)
        self.assertIsNone(r["nominal_fpr_pass"])
    def test_bad_joins_fail_closed(self):
        x=self.row(0,d.loc.ROOT)
        for roster in ([x,x],[dict(x,root="made_up")],[dict(x,url=d.eia.URL)],
                       [dict(x,record_id=0)],[dict(x,extra=True)],[dict(x,url="file:///not-public")]):
            with self.assertRaises(ValueError):d.report(roster)
    def test_pinned_false_admission_claim_rejected(self):
        actual=d.pinned
        def tampered(path):
            z=deepcopy(actual(path))
            if "registry" in path:z["prior_rows"][0]["scientific_admission"]=True
            return z
        with patch.object(d,"pinned",side_effect=tampered):
            with self.assertRaises(ValueError):d.registry()
    def test_receipt_replays_report_without_requiring_external_originals(self):
        b=d.OUT.read_bytes();x=strict_json(b)
        self.assertEqual(sha(b),"0100e33e4b02e6a8c2c462611e15a8ca1e69cd353db3765608042454dd742343")
        for name in ("repeated_LOC_report","mixed_linked_report"):
            q=x[name]
            obs=[dict(record_id=r["record_id"],root=r["root"],url=r["canonical_url"]) for r in q["rows"]]
            self.assertEqual(canonical(d.report(obs)),canonical(q))
        self.assertEqual(x["counts"]["local_original_documents"],4)
        self.assertEqual(x["counts"]["restricted_roots"],6)
        self.assertEqual(x["counts"]["roots_or_variants_by_original_evidence"],
                         {"historical_hash":4,"summary_only":18,"current_local_bytes_verified":3})
        self.assertFalse(x["legal_clearance"])
        self.assertFalse(x["scientific_acceptance"])
