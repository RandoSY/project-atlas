"""Independent CLI integration checks for the synthetic template preview."""
from html.parser import HTMLParser
import json
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
WARNING = "SYNTHETIC DATA - NOT A REAL IAS REPORT"
# Independent test expectations; no importing the renderer or its parser.
AUDIT_WRAPPER = """
import runpy, sys
def audit(event, args):
    if event.startswith("socket.") or event in ("subprocess.Popen", "os.system"):
        raise RuntimeError("network/process launch refused by preview test audit hook: " + event)
sys.addaudithook(audit)
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""


class VisibleHTML(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.tags, self.text = [], []
        self.in_body = False
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, attrs))
        if tag == "body":
            self.in_body = True

    def handle_endtag(self, tag):
        if tag == "body":
            self.in_body = False

    def handle_data(self, text):
        if self.in_body:
            self.text.append(text)


class PreviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = tempfile.TemporaryDirectory(prefix="ias-m3-build-")
        cls.addClassCleanup(cls.build.cleanup)
        cls.binary = Path(cls.build.name) / "report-core"
        cls.command = ["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", "-O2",
                       str(HERE / "report_core.c"), "-o", str(cls.binary)]
        subprocess.run(cls.command, check=True, timeout=30)
        cls.binary_sha = cls.sha(cls.binary)
        cls.renderer_sha = cls.sha(HERE / "preview.py")
        print("compiled C stand-in exit=0, SHA-256=" + cls.binary_sha, flush=True)
        print("renderer SHA-256=" + cls.renderer_sha, flush=True)

    @staticmethod
    def sha(path):
        return subprocess.check_output(["sha256sum", str(path)], text=True).split()[0]

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="ias-m3-")
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / ".fixture").write_bytes(b"IAS M3 SYNTHETIC PREVIEW ONLY\n")
        (self.root / "ledger.txt").write_bytes(b"synthetic-day,1,fixed-ledger-row\n")
        (self.root / "outbox").mkdir()
        self.template = self.root / "report.html"
        self.original = (HERE / "layout-top.html").read_text()

    def snapshot(self):
        result = {}
        for p in self.root.rglob("*"):
            rel = str(p.relative_to(self.root))
            result[rel] = ("symlink", str(p.readlink())) if p.is_symlink() else (
                "dir" if p.is_dir() else self.sha(p))
        return result

    def core(self, mode):
        result = subprocess.run([str(self.binary), mode], capture_output=True, check=True, timeout=5)
        return result.stdout

    def call(self, raw, expected_exit=0, guarded=True):
        before = self.snapshot()
        argv = [sys.executable, "-B"]
        if guarded:
            argv += ["-c", AUDIT_WRAPPER]
        argv += [str(HERE / "preview.py"), str(self.root)]
        p = subprocess.run(argv, input=raw, capture_output=True, timeout=10)
        self.assertEqual(p.returncode, expected_exit, p.stderr.decode() + p.stdout.decode())
        result = json.loads(p.stdout)
        self.assertEqual(self.snapshot(), before, "preview wrote fixture files")
        self.assertEqual(self.sha(self.binary), self.binary_sha)
        self.assertEqual(self.sha(HERE / "preview.py"), self.renderer_sha)
        self.assertEqual((self.root / "ledger.txt").read_bytes(), b"synthetic-day,1,fixed-ledger-row\n")
        self.assertEqual(list((self.root / "outbox").iterdir()), [])
        return result

    def assert_semantics(self, result, raw, identity="SIMULATED-NODE-A", status="OBSERVATION_PRESENT"):
        expected = json.loads(raw)
        self.assertEqual(result["contract"], expected)
        self.assertEqual(expected["recipients"], [])
        self.assertEqual(expected["delivery"], "offline_capture_only")
        self.assertEqual(expected["schedule"], "manual_preview_only")
        self.assertEqual(expected["test_label"], "TEST ONLY")
        self.assertEqual(expected["warning"], WARNING)
        self.assertEqual(expected["status"], status)
        parsed = VisibleHTML(result["html"])
        for required in ("TEST ONLY", "Status: " + status, WARNING,
                         "Reporting computer: " + identity,
                         f"Synthetic sample count: {expected['sample_count']}",
                         "Offline preview only - no send, no scheduled delivery"):
            self.assertEqual(parsed.text.count(required), 1, parsed.text)
        self.assertFalse(any(t in ("script", "img", "iframe", "style", "a", "form") for t, _ in parsed.tags))
        self.assertFalse(any(attrs for t, attrs in parsed.tags if t not in ("html", "meta")))
        return parsed

    def fallback(self, diagnostic):
        raw = self.core("normal")
        result = self.call(raw)
        self.assertEqual(result["template"], "bundled")
        self.assertEqual(result["diagnostic"], diagnostic)
        parsed = self.assert_semantics(result, raw)
        self.assertIn("Template fallback: " + diagnostic, parsed.text)
        print("fallback=" + diagnostic + "; mandatory fields present; snapshot unchanged", flush=True)

    def test_layout_change_same_compiled_binary_and_renderer(self):
        raw = self.core("normal")
        self.template.write_text(self.original)
        top = self.call(raw, guarded=False)  # direct CLI path as documented
        self.template.write_text((HERE / "layout-bottom.html").read_text())
        bottom = self.call(self.core("normal"))
        self.assertEqual(top["template"], "external")
        self.assertEqual(bottom["template"], "external")
        self.assertIsNone(top["diagnostic"])
        self.assertIsNone(bottom["diagnostic"])
        a, b = self.assert_semantics(top, raw), self.assert_semantics(bottom, raw)
        signature, status = "Reporting computer: SIMULATED-NODE-A", "Status: OBSERVATION_PRESENT"
        self.assertLess(a.text.index(signature), a.text.index(status))
        self.assertGreater(b.text.index(signature), b.text.index(status))
        self.assertNotEqual(top["html"], bottom["html"])
        self.assertEqual(top["contract"], bottom["contract"])
        print("top=" + top["html"], flush=True)
        print("bottom=" + bottom["html"], flush=True)
        print("same executable/renderer digests; status, warning, test label, delivery, ledger unchanged", flush=True)

    def test_escape_identity(self):
        self.template.write_text(self.original)
        raw = self.core("escape")
        result = self.call(raw)
        self.assert_semantics(result, raw, identity="<script>alert(\"mock\")</script> & 'fixture'")
        self.assertIn("&lt;script&gt;alert(&quot;mock&quot;)&lt;/script&gt; &amp; &#x27;fixture&#x27;", result["html"])
        print("escaped malicious-looking identity as literal text, no script node", flush=True)

    def test_missing_identity_preserves_other_fields(self):
        self.template.write_text(self.original)
        raw = self.core("missing")
        self.assert_semantics(self.call(raw), raw, identity="Unavailable")

    def test_core_decides_no_evidence(self):
        self.template.write_text(self.original)
        raw = self.core("no-evidence")
        self.assert_semantics(self.call(raw), raw, status="NO_EVIDENCE")

    def test_missing_template(self):
        self.fallback("template_missing")

    def test_malformed_template(self):
        self.template.write_text(self.original.replace("</article>", "</wrong>"))
        self.fallback("malformed_template")

    def test_omitted_warning(self):
        self.template.write_text(self.original.replace("<p>{{warning}}</p>", ""))
        self.fallback("required_fields_missing_or_duplicated")

    def test_duplicate_required_field(self):
        self.template.write_text(self.original.replace("<p>{{warning}}</p>", "<p>{{warning}}</p><p>{{warning}}</p>"))
        self.fallback("required_fields_missing_or_duplicated")

    def test_incompatible_template_schema(self):
        self.template.write_text(self.original.replace("SCHEMA:1", "SCHEMA:2"))
        self.fallback("incompatible_template_schema")

    def test_executable_markup_and_hiding_refused(self):
        for fragment in ('<script>alert(1)</script>', '<p style="display:none">{{warning}}</p>',
                         '<p onclick="alert(1)">{{warning}}</p>', '<!-- hidden -->',
                         '<?bad instruction?>'):
            with self.subTest(fragment=fragment):
                self.template.write_text(self.original.replace("<p>{{warning}}</p>", fragment))
                self.fallback("forbidden_markup")

    def test_unknown_placeholder(self):
        self.template.write_text(self.original.replace("{{warning}}", "{{send_mail}}"))
        self.fallback("unknown_or_literal_text")

    def test_oversize_template(self):
        self.template.write_text(self.original + " " * 8192)
        self.fallback("template_too_large")

    def test_invalid_utf8(self):
        self.template.write_bytes(b"\xff")
        self.fallback("template_not_utf8")

    def test_symlink_refused_without_reading_target(self):
        # Point only to a second synthetic file within the fixture.
        (self.root / "linked.html").write_text(self.original)
        self.template.symlink_to("linked.html")
        self.fallback("template_unreadable")

    def test_incompatible_contract_refused_not_fallback(self):
        raw = json.loads(self.core("normal"))
        raw["schema_version"] = 2
        result = self.call(json.dumps(raw).encode(), expected_exit=2)
        self.assertEqual(result, {"result": "REFUSED", "error": "incompatible_contract_schema"})
        print("incompatible contract exit=2", flush=True)

    def test_unsafe_delivery_contract_refused(self):
        raw = json.loads(self.core("normal"))
        raw["delivery"] = "send_for_real"
        result = self.call(json.dumps(raw).encode(), expected_exit=2)
        self.assertEqual(result, {"result": "REFUSED", "error": "unsafe_contract"})
        print("unsafe delivery contract exit=2", flush=True)


if __name__ == "__main__":
    result = unittest.main(verbosity=2, exit=False).result
    print("Linux ru_maxrss KiB: runner=", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
          "largest waited child=", resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss, flush=True)
    sys.exit(not result.wasSuccessful())
