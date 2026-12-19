# Documentation maintenance

The [HTML table of contents](Index.html) and [mind map](Mind_Map.html) are generated from `Docs_Catalog.json`. For a new Markdown or HTML guide, add its category, title, tags and short description to the catalog. Run `python Build_Docs.py --write` followed by `python Build_Docs.py --check`. A source digest detects stale generated output. Do not edit generated pages by hand.

See [Verify](VERIFY.md) for checkout, privacy and release checks. Source review includes upstream links separately; a local check cannot ensure a web URL remains available.
