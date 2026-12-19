#!/usr/bin/env python3
"""Build and audit the offline documentation files."""
import argparse
import hashlib
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
import re
import sys
from urllib.parse import quote, unquote, urlsplit

OUTPUTS = ("Index.html", "Mind_Map.html")
MANIFEST = "Docs_Catalog.json"
ROOT = Path(__file__).resolve().parent
SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "build", "dist"}
SLUG = re.compile(r"[a-z0-9]+(?:_[a-z0-9]+)*\Z")
STYLE = """*{box-sizing:border-box}body{margin:0;color:#edf0ff;background:#16182b;
font:1rem/1.55 system-ui,sans-serif}main{max-width:76rem;margin:auto;padding:2rem 1rem}
h1,h2,h3{line-height:1.2;color:#f7edff}h1{font-size:clamp(2rem,5vw,3.4rem)}
a{color:#baf3ee;text-underline-offset:.17em}a:focus-visible{outline:.18rem solid #ffce77}
nav,article,.legend{border:1px solid #66627d;border-radius:.75rem;padding:1rem;background:#22243c}
nav ul,.legend ul{display:flex;flex-wrap:wrap;gap:.5rem 1.5rem;padding-left:1.25rem}
article{margin:.65rem 0}article p{margin:.35rem 0}small,.note{color:#ddd8ec}
.tags{display:flex;flex-wrap:wrap;gap:.4rem;list-style:none;padding:0;margin:.5rem 0 0}
.tags li{background:#3e375a;border-radius:1rem;padding:.1rem .55rem;font-size:.87rem}
.map{list-style:none;padding-left:.5rem}.map>li{border-left:.2rem solid #c9a8ff;
margin:.7rem 0;padding:.2rem .8rem}.map ul{margin:.35rem 0 .7rem;padding-left:1.4rem}
code{overflow-wrap:anywhere}footer{border-top:1px solid #66627d;padding:1rem 0;margin-top:2rem}
@media(prefers-color-scheme:light){body{background:#fcfaff;color:#262335}h1,h2,h3{color:#302145}
a{color:#08554d}nav,article,.legend{background:#f4ecff;border-color:#9a8dac}
.tags li{background:#e8dcfa}small,.note{color:#4e425a}}"""


def read(root, path):
    return (root / path).read_text(encoding="utf-8")


def discover(root):
    pending = [root]
    docs = set()
    while pending:
        for child in pending.pop().iterdir():
            if child.name.startswith(".") or child.name in SKIP or child.is_symlink():
                continue
            if child.is_dir():
                pending.append(child)
            elif child.suffix.lower() in {".md", ".html", ".htm"}:
                path = child.relative_to(root).as_posix()
                if path not in OUTPUTS:
                    docs.add(path)
    return docs


def clean_slug(value):
    return isinstance(value, str) and SLUG.fullmatch(value)


def safe_path(root, path):
    return (isinstance(path, str) and path and "\\" not in path
            and not PurePosixPath(path).is_absolute()
            and path == PurePosixPath(path).as_posix()
            and ".." not in PurePosixPath(path).parts
            and (root / path).resolve().is_relative_to(root.resolve()))


def load(root):
    raw = read(root, MANIFEST)
    data = json.loads(raw)
    if data["schema_version"] != 1:
        raise ValueError("Unsupported catalog schema")
    categories = {}
    for cat in data["categories"]:
        key = cat["id"]
        if not clean_slug(key) or key in categories or not cat["title"].strip():
            raise ValueError(f"Invalid or repeated category: {key!r}")
        categories[key] = cat
    entries = {}
    for item in data["documents"]:
        path, cat, tags = item["path"], item["category"], item["tags"]
        if not safe_path(root, path) or path in entries or cat not in categories:
            raise ValueError(f"Invalid path, duplicate, or unknown category: {path!r}")
        if not item["title"].strip() or not item["summary"].strip() or not tags:
            raise ValueError(f"Title, summary and tags required: {path}")
        if not all(clean_slug(tag) for tag in tags) or len(set(tags)) != len(tags):
            raise ValueError(f"Invalid or duplicate tags: {path}")
        entries[path] = item
    seen = discover(root)
    missing = seen - entries.keys()
    removed = entries.keys() - seen
    if missing or removed:
        raise ValueError(f"Uncataloged docs: {sorted(missing)}; absent docs: {sorted(removed)}")
    if {item["category"] for item in entries.values()} != set(categories):
        raise ValueError("Each category must have at least one document")
    digest = hashlib.sha256()
    for path, source in [(MANIFEST, raw), *((p, read(root, p)) for p in sorted(entries))]:
        digest.update(path.encode() + b"\0" + source.encode() + b"\0")
    return categories, entries, digest.hexdigest()


def a(path, title):
    return f'<a href="{escape(quote(path, safe="/#"), quote=True)}">{escape(title)}</a>'


def page(title, description, body, count, digest):
    return f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} | NVIDIA eGPU AI Rig</title><style>{STYLE}</style></head>
<body><main><header><p>NVIDIA eGPU AI Rig / Documentation</p><h1>{escape(title)}</h1>
<p>{escape(description)}</p></header>
{body}
<footer><p>{count} cataloged documents. This generated page has no network or script dependencies.</p>
<p>Source digest: <code>{digest}</code></p>
<p>Regenerate with <code>python Build_Docs.py --write</code>. Audit with
<code>python Build_Docs.py --check</code>. Read {a("Docs_Maintenance.md", "Documentation maintenance")}.</p>
</footer></main></body></html>
"""


def grouped(categories, entries):
    return {
        key: [item for item in entries.values() if item["category"] == key]
        for key in categories
    }


def render(categories, entries, digest):
    groups = grouped(categories, entries)
    tags = sorted({tag for item in entries.values() for tag in item["tags"]})
    category_links = "".join(f'<li>{a("#" + key, cat["title"])}</li>' for key, cat in categories.items())
    tag_links = "".join(f'<li>{a("#tag_" + tag, tag.replace("_", " "))}</li>' for tag in tags)
    toc = [f'<nav aria-label="Table of contents"><h2>Contents</h2><ul><li>{a("Mind_Map.html", "Mind map")}</li>'
           f'{category_links}<li>{a("#tag_index", "Tag index")}</li></ul></nav>']
    branches = ['<nav aria-label="Documentation navigation"><ul><li>'
                + a("Index.html", "HTML table of contents")
                + '</li></ul></nav><h2>eGPU AI Rig map</h2><ul class="map">']
    for key, cat in categories.items():
        title, desc = escape(cat["title"]), escape(cat["summary"])
        toc.append(f'<section id="{key}"><h2>{title}</h2><p>{desc}</p>')
        branches.append(f'<li><h3>{title}</h3><p>{desc}</p><ul>')
        for item in groups[key]:
            link = a(item["path"], item["title"])
            labels = "".join(f'<li>{a("#tag_" + tag, tag.replace("_", " "))}</li>' for tag in item["tags"])
            toc.append(f'<article><h3>{link}</h3><p>{escape(item["summary"])}</p><ul class="tags">{labels}</ul></article>')
            branches.append(f'<li>{link}</li>')
        toc.append('</section>')
        branches.append('</ul></li>')
    toc.append(f'<section id="tag_index"><h2>Tag index</h2><div class="legend"><ul>{tag_links}</ul></div>')
    for tag in tags:
        links = "".join(f'<li>{a(item["path"], item["title"])}</li>'
                        for item in entries.values() if tag in item["tags"])
        toc.append(f'<h3 id="tag_{tag}">{escape(tag.replace("_", " "))}</h3><ul>{links}</ul>')
    toc.append('</section>')
    branches.append('</ul>')
    return {
        "Index.html": page("Table of contents", "Pick a workflow, then browse by topic or tag.", "\n".join(toc), len(entries), digest),
        "Mind_Map.html": page("Mind map", "Follow a branch from the rig to the guides for that decision.", "\n".join(branches), len(entries), digest),
    }


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.hrefs = []
        self.duplicates = set()
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "id" and value:
                if value in self.ids:
                    self.duplicates.add(value)
                self.ids.add(value)
            if tag == "a" and key == "href" and value:
                self.hrefs.append(value)


def audit_links(root, outputs, entries):
    parsed = {}
    for name, content in outputs.items():
        parser = parsed[name] = Links()
        parser.feed(content)
        if parser.duplicates:
            raise ValueError(f"{name}: duplicate anchors {sorted(parser.duplicates)}")
    for name, parser in parsed.items():
        covered = set()
        for href in parser.hrefs:
            url = urlsplit(href)
            target = unquote(url.path) or name
            anchor = unquote(url.fragment)
            if url.scheme or url.netloc or url.query or not safe_path(root, target):
                raise ValueError(f"{name}: unsafe link {href}")
            if target not in outputs and target not in entries:
                raise ValueError(f"{name}: unindexed link {href}")
            if anchor and (target not in parsed or anchor not in parsed[target].ids):
                raise ValueError(f"{name}: broken anchor {href}")
            if url.path:
                covered.add(target)
        if set(entries) - covered:
            raise ValueError(f"{name}: missing entries {sorted(set(entries) - covered)}")
    for name in ("README.md", "START_HERE.md"):
        body = read(root, name)
        for output in OUTPUTS:
            if f"]({output})" not in body:
                raise ValueError(f"{name}: missing discoverability link {output}")


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="regenerate both HTML pages")
    mode.add_argument("--check", action="store_true", help="audit catalog, links and freshness without writes")
    args = parser.parse_args(argv)
    try:
        categories, entries, digest = load(root)
        outputs = render(categories, entries, digest)
        audit_links(root, outputs, entries)
        for path, content in outputs.items():
            if args.write:
                with (root / path).open("w", encoding="utf-8", newline="\n") as file:
                    file.write(content)
            elif not (root / path).is_file() or read(root, path) != content:
                raise ValueError(f"{path} is stale or missing; run python Build_Docs.py --write")
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f"Documentation check failed: {error}", file=sys.stderr)
        return 1
    print(f"PASS: {len(entries)} documents, {len(categories)} categories, {len(outputs)} HTML pages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
