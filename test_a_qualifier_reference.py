import unittest
from a_qualifier_reference import qualifier_scope,exact_span_status

class TestProspectiveAnnotationGuards(unittest.TestCase):
    def test_publication_only_not_filing_qualifier(self):
        for state in ("preserved","omitted","contradicted","unclear"):
            self.assertEqual(qualifier_scope(True,False,state),"not_applicable")
    def test_no_numeric_value_can_still_assert_qualifier(self):
        self.assertEqual(qualifier_scope(True,True,"contradicted"),"contradicted")
    def test_requested_value_without_qualifier_is_omitted(self):
        self.assertEqual(qualifier_scope(True,True,"omitted"),"omitted")
    def test_uncertain_scope_is_not_omission_or_not_applicable(self):
        self.assertEqual(qualifier_scope(True,None,"omitted"),"unclear")
    def test_no_qualifier_requested(self):
        self.assertEqual(qualifier_scope(False,True,"omitted"),"not_applicable")
    def test_exact_quote_missing_word(self):
        self.assertEqual(exact_span_status("10.3 percentage points higher than in March","10.3 percentage points higher than March"),"mismatch")
    def test_repeated_quote_requires_location(self):
        self.assertEqual(exact_span_status("42 then 42","42"),"ambiguous_location")
        self.assertEqual(exact_span_status("42 then 42","42",8,10),"exact")
        self.assertEqual(exact_span_status("42 then 42","42",3,5),"mismatch")
    def test_offsets_are_codepoints_and_half_open(self):
        self.assertEqual(exact_span_status("🧪é 42","é",1,2),"exact")
        with self.assertRaises(ValueError): exact_span_status("🧪é 42","é",1)

