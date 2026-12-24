import unittest
from source_capture_dev244 import validate_url, notice, MainText, capture, digest

class Dev244Tests(unittest.TestCase):
    def test_allowed(self):
        self.assertTrue(validate_url("https://www.gov.uk/government/publications/test"))
        self.assertTrue(validate_url("https://assets.publishing.service.gov.uk/media/test.pdf"))
    def test_denied(self):
        for u in ["http://www.gov.uk/x","https://www.gov.uk.evil/x","https://user@www.gov.uk/x","https://www.gov.uk/x?token=abc","https://www.gov.uk/x#f","https://www.gov.uk:443/x","https://www.gov.uk/x\n"]:
            self.assertFalse(validate_url(u),u)
    def test_footer_excluded(self):
        p=MainText()
        p.feed("<main><p>Actual report</p><script>hidden</script></main><footer>Open Government Licence v3.0 Crown copyright except where otherwise stated third party copyright</footer>")
        self.assertEqual(p.normalized(),"Actual report")
        self.assertFalse(any(notice(p.normalized()).values()))
    def test_conditional_notice(self):
        self.assertTrue(all(notice("Crown copyright 2025 Open Government Licence v3.0 except where otherwise stated third party copyright").values()))
    def test_incomplete_notice(self):
        self.assertFalse(all(notice("Open Government Licence v3.0").values()))
    def test_bad_url_never_opened(self):
        r=capture({"slot":"G01","selected_url":"http://bad.example/x"},None)
        self.assertEqual(r["status"],"blocked_url")
    def test_g18_no_retrieval(self):
        r=capture({"slot":"G18","selected_url":"https://assets.publishing.service.gov.uk/media/test.pdf","sha256":"a"*64,"byte_count":12,"page_count":4},None)
        self.assertEqual(r["status"],"carried_forward_pinned")
        self.assertFalse(r["scientific_admission"])
    def test_hash(self):
        self.assertEqual(digest(b"abc"),"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
if __name__=="__main__":
    unittest.main()
