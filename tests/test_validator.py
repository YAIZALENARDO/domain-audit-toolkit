import unittest
from domain_audit.validator import normalize_domain, unique_domains

class TestValidator(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(normalize_domain(" HTTPS://Example.COM:443/path "), "example.com")
        self.assertEqual(normalize_domain("bücher.de"), "xn--bcher-kva.de")
        self.assertEqual(normalize_domain("example.com."), "example.com")
    def test_invalid(self):
        for value in ("", "localhost", "example..com", "-foo.example", "192.168.0.1", "https://a:b@example.com", "example.com foo", "ftp://example.com"):
            with self.subTest(value=value):
                self.assertIsNone(normalize_domain(value))
    def test_unique(self):
        self.assertEqual(unique_domains(["Example.com", "# comment", "https://example.com/path", "bad domain", "example.org"]), (["example.com", "example.org"], 1, 1))

if __name__ == "__main__":
    unittest.main()
