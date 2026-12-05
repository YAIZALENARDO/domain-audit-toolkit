import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from domain_audit.cli import main

class TestCLI(unittest.TestCase):
    @patch("domain_audit.checker.resolve_addresses", return_value=["8.8.8.8"])
    def test_csv(self, resolve):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "domains.txt"
            output = Path(tmp) / "report.csv"
            source.write_text("Example.COM\nexample.com\ninvalid domain\nexample.org\n", encoding="utf-8")
            self.assertEqual(main([str(source), "-o", str(output), "--dns-only"]), 0)
            with output.open(newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual([row["domain"] for row in rows], ["example.com", "example.org"])
            self.assertEqual(rows[0]["http_status"], "skipped")

if __name__ == "__main__":
    unittest.main()
