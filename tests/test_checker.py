import unittest
from unittest.mock import patch
from domain_audit.checker import _is_public, check_domain, check_domains

class TestChecker(unittest.TestCase):
    def test_public(self):
        self.assertTrue(_is_public(["8.8.8.8"]))
        self.assertFalse(_is_public(["8.8.8.8", "10.0.0.1"]))
    @patch("domain_audit.checker.http_check")
    @patch("domain_audit.checker.resolve_addresses", return_value=["127.0.0.1"])
    def test_private_skipped(self, resolve, http):
        self.assertEqual(check_domain("example.com").http_status, "skipped_non_public_ip")
        http.assert_not_called()
    @patch("domain_audit.checker.resolve_addresses", side_effect=OSError("missing"))
    def test_dns_failure(self, resolve):
        self.assertEqual(check_domain("example.com").http_status, "skipped_dns_failure")
    @patch("domain_audit.checker.http_check", return_value=("https", 200))
    @patch("domain_audit.checker.resolve_addresses", return_value=["8.8.8.8"])
    def test_order(self, resolve, http):
        results = check_domains(["example.com", "example.org"], workers=2)
        self.assertEqual([r.domain for r in results], ["example.com", "example.org"])
        self.assertEqual([r.http_code for r in results], [200, 200])

if __name__ == "__main__":
    unittest.main()
