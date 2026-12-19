import contextlib
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import Build_Docs as docs


class DocsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.data = {"schema_version": 1, "categories": [
            {"id": "start", "title": "Start", "summary": "Basics"}],
            "documents": [dict(path=p, category="start", title=p + " <review>",
                               summary="A & B", tags=["setup"])
                          for p in ("README.md", "START_HERE.md", "Docs_Maintenance.md")]}
        for name in ("README.md", "START_HERE.md", "Docs_Maintenance.md"):
            (self.root / name).write_text("[TOC](Index.html) [Map](Mind_Map.html)\n",
                                          encoding="utf-8")
        self.save()
    def save(self):
        (self.root / docs.MANIFEST).write_text(json.dumps(self.data), encoding="utf-8")
    def run_cmd(self, *args):
        output = StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            status = docs.main(args, self.root)
        return status, output.getvalue()
    def test_pages_generate_reproducibly_with_escaped_text(self):
        self.assertEqual(self.run_cmd("--write")[0], 0)
        index = (self.root / "Index.html").read_bytes()
        self.assertIn(b"A &amp; B", index)
        self.assertIn(b"&lt;review&gt;", index)
        self.assertEqual(self.run_cmd("--check")[0], 0)
        self.assertEqual(self.run_cmd("--write")[0], 0)
        self.assertEqual((self.root / "Index.html").read_bytes(), index)
    def test_doc_edit_invalidates_outputs(self):
        self.assertEqual(self.run_cmd("--write")[0], 0)
        with (self.root / "README.md").open("a", encoding="utf-8") as file:
            file.write("New content\n")
        status, output = self.run_cmd("--check")
        self.assertEqual(status, 1)
        self.assertIn("stale", output)
    def test_new_doc_requires_manifest_entry(self):
        (self.root / "Guide.md").write_text("Unindexed", encoding="utf-8")
        status, output = self.run_cmd("--check")
        self.assertEqual(status, 1)
        self.assertIn("Uncataloged docs: ['Guide.md']", output)
    def test_removed_doc_detected(self):
        (self.root / "START_HERE.md").unlink()
        self.assertIn("absent docs: ['START_HERE.md']", self.run_cmd("--check")[1])
    def test_duplicate_entry_rejected(self):
        self.data["documents"].append(self.data["documents"][0])
        self.save()
        self.assertEqual(self.run_cmd("--check")[0], 1)
    def test_path_traversal_rejected(self):
        self.data["documents"][0]["path"] = "../Escape.md"
        self.save()
        self.assertEqual(self.run_cmd("--write")[0], 1)
    def test_unsafe_or_duplicate_anchor_rejected(self):
        c, e, digest = docs.load(self.root)
        pages = docs.render(c, e, digest)
        pages["Mind_Map.html"] += '<a href="https://example.com">bad</a>'
        with self.assertRaisesRegex(ValueError, "unsafe link"):
            docs.audit_links(self.root, pages, e)
        pages = docs.render(c, e, digest)
        pages["Index.html"] += '<span id="tag_setup"></span>'
        with self.assertRaisesRegex(ValueError, "duplicate anchors"):
            docs.audit_links(self.root, pages, e)
    def test_broken_anchor_rejected(self):
        c, e, digest = docs.load(self.root)
        pages = docs.render(c, e, digest)
        pages["Index.html"] += '<a href="#tag_unknown">bad</a>'
        with self.assertRaisesRegex(ValueError, "broken anchor"):
            docs.audit_links(self.root, pages, e)
    def test_entrypoint_link_required(self):
        (self.root / "README.md").write_text("[TOC](Index.html)\n", encoding="utf-8")
        self.assertIn("missing discoverability link Mind_Map.html", self.run_cmd("--write")[1])
    def test_crlf_checkout_same_digest(self):
        first = docs.load(self.root)[2]
        p = self.root / "README.md"
        p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        self.assertEqual(docs.load(self.root)[2], first)


if __name__ == "__main__":
    unittest.main()
