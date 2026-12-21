from fractions import Fraction as F
import unittest

from t05_rules_reference import inspect_rule, summarize


class T05ReferenceTests(unittest.TestCase):
    def test_conflict_requires_satisfiable_premises(self):
        same = inspect_rule(("a",),[["a"]],[["a"]])
        opposite = inspect_rule(("a",),[["a"]],[["!a"]])
        impossible = inspect_rule(("a",),[["a"],["!a"]],[["a"]])
        self.assertEqual((same.status,same.conflict,same.supports),("entailed",0,{"a":True}))
        self.assertEqual((opposite.status,opposite.conflict,opposite.violates),
                         ("contradicted",1,{"a":True}))
        self.assertEqual((impossible.status,impossible.conflict),("impossible_premises",None))

    def test_underdetermined_has_two_witnesses(self):
        result = inspect_rule(("a","b"),[["!a","b"]],[["b"]])
        self.assertEqual((result.status,result.conflict),("underdetermined",None))
        self.assertTrue(result.supports["b"])
        self.assertFalse(result.violates["b"])
        self.assertFalse(result.violates["a"])

    def test_empty_formula_and_no_variables(self):
        self.assertEqual(inspect_rule((),[],[]).supports,{})
        self.assertEqual(inspect_rule((),[],[[]]).violates,{})
        self.assertEqual(inspect_rule((),[[]],[]).status,"impossible_premises")

    def test_budget_not_a_negative_or_unsat(self):
        unknown = inspect_rule(("x","y"),[],[["x"]],budget=3)
        self.assertEqual((unknown.status,unknown.conflict),("budget_exceeded",None))
        self.assertEqual(inspect_rule(("x","y"),[],[["x"]],budget=4).status,"underdetermined")

    def test_weighted_denominator_and_critical_conflicts(self):
        known_no = inspect_rule(("x",),[["x"]],[["x"]])
        known_yes = inspect_rule(("x",),[["x"]],[["!x"]])
        unknown = inspect_rule(("x",),[],[["x"]])
        rows = [("a",2,False,known_no),("b",1,True,known_yes),("c",7,True,unknown)]
        result = summarize(rows)
        self.assertEqual((result["known_rate"],result["coverage"]),(F(1,3),F(3,10)))
        self.assertEqual(result["critical_conflicts"],("b",))
        self.assertIsNone(summarize(rows[2:])["known_rate"])
        self.assertIsNone(summarize([])["coverage"])
        with self.assertRaises(ValueError):
            summarize(rows+rows[:1])

    def test_bad_literal_fails_early(self):
        with self.assertRaises(ValueError):
            inspect_rule(("a",),[],[["!!a"]])
        with self.assertRaises(ValueError):
            inspect_rule(("a",),[],[["b"]])
