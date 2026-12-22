from fractions import Fraction as F
from decimal import Decimal
import unittest
from a009_denominator_reference import rounded_product_hull,nearest_integer_count_interval
class DenominatorTests(unittest.TestCase):
    def test_published_product_not_exact(self):
        self.assertEqual(F("0.809")*F("2.46"),F(99507,50000))
        self.assertNotEqual(F(99507,50000),F("1.99"))
        self.assertEqual(rounded_product_hull("0.809","2.46",".001",".01"),(F(793947,400000),F(798167,400000)))
    def test_distinct_rounded_witnesses(self):
        # Both published operands and population mean unchanged; inferred exact population mean differs.
        witnesses=[(Decimal(".809"),Decimal("2.46")),(Decimal(".8091"),Decimal("2.459"))]
        products=[]
        for p,x in witnesses:
            self.assertEqual(p.quantize(Decimal(".001")),Decimal(".809"))
            self.assertEqual(x.quantize(Decimal(".01")),Decimal("2.46"))
            self.assertEqual((p*x).quantize(Decimal(".01")),Decimal("1.99"))
            products.append(p*x)
        self.assertNotEqual(*products)
    def test_nsf_rounded_response_count(self):
        self.assertEqual(F("0.915")*58131,F(10637973,200))
        r=nearest_integer_count_interval(58131,".915",".001")
        self.assertEqual(r,dict(lo=53161,hi=53218,lower_endpoint_integral=False,upper_endpoint_integral=False))
        self.assertEqual(r["hi"]-r["lo"]+1,58)
    def test_integral_endpoints_reported_not_assumed(self):
        r=nearest_integer_count_interval(200,".5",".01")
        self.assertEqual(r,dict(lo=99,hi=101,lower_endpoint_integral=True,upper_endpoint_integral=True))
if __name__=="__main__":unittest.main()
