import tempfile
import unittest
from pathlib import Path
from qa import audit

class AuditTests(unittest.TestCase):
    def test_clean_site(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / "index.html"
            p.write_text('<html lang="en"><title>Home</title><a href="#main">Main</a><main id="main"><img alt="" src="x.png"></main></html>')
            self.assertEqual(audit(root), {"pages": 1, "issues": []})

    def test_detects_defects(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / "index.html"
            p.write_text('<html><img src="x"><a href="missing.html">Broken</a><a href="#no">Anchor</a><span id="x"></span><span id="x"></span></html>')
            issues = [item["issue"] for item in audit(root)["issues"]]
            self.assertIn("image missing alt attribute", issues)
            self.assertIn("missing html language", issues)
            self.assertIn("missing page title", issues)
            self.assertIn("broken internal link: missing.html", issues)
            self.assertIn("missing anchor: #no", issues)
            self.assertIn("duplicate id: x", issues)

    def test_external_not_fetched_and_escape_reported(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / "index.html"
            p.write_text('<html lang="en"><title>Home</title><a href="https://example.test">External</a><a href="../secret">Outside</a></html>')
            self.assertEqual(audit(root)["issues"][0]["issue"], "link escapes site: ../secret")
