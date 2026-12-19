"""Write or verify the exact documentation payload file manifest."""
import argparse
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "SHA256SUMS.txt"
OMIT = {".git", "__pycache__"}


def content():
    rows = []
    for f in sorted(ROOT.rglob("*")):
        rel = f.relative_to(ROOT)
        if OMIT.intersection(rel.parts) or f == MANIFEST:
            continue
        if f.is_symlink():
            raise ValueError(f"Link not permitted in release: {rel}")
        if f.is_file():
            rows.append(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {rel.as_posix()}\n")
    return "".join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    try:
        expected = content()
        if args.write:
            MANIFEST.write_text(expected, encoding="utf-8", newline="\n")
        elif MANIFEST.read_text(encoding="utf-8") != expected:
            raise ValueError("Payload does not match SHA256SUMS.txt")
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    print(f"PASS: {len(expected.splitlines())} payload file hashes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
