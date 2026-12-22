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

    def test_directory_index_cannot_escape_root(self):
        with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as outside:
            root = Path(root)
            target = Path(outside) / "private.html"
            target.write_text("<html>outside</html>")
            (root / "nested").mkdir()
            (root / "nested" / "index.html").symlink_to(target)
            (root / "index.html").write_text('<html lang="en"><title>Home</title><a href="/nested/">Nested</a></html>')
            self.assertEqual(audit(root), {"pages": 1, "issues": [{"file": "index.html", "issue": "link escapes site: /nested/"}]})

    def test_encoded_fragment_and_invalid_path(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            (root / "nested").mkdir()
            (root / "nested" / "index.html").write_text('<html lang="en"><title>Nested</title><main id="café"></main></html>')
            (root / "index.html").write_text('<html lang="en"><title>Home</title><a href="/nested/#caf%C3%A9">OK</a><a href="/%00">Invalid</a></html>')
            self.assertEqual(audit(root)["issues"], [{"file": "index.html", "issue": "invalid link: /%00"}])
