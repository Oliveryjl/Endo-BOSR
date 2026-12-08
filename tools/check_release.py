"""Allowlisted packaging guardrail. Never scans outside the public repository."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = set("""
.github/workflows/preview-checks.yml
.gitignore
LICENSE
README.md
RELEASE_SCOPE.md
VALIDATION.md
pyproject.toml
release-assets.json
docs/.nojekyll
docs/index.html
docs/preview.js
docs/site.css
docs/scope.html
docs/mark.svg
docs/media/architecture-preview.webp
docs/media/paired-input.webp
docs/media/paired-restored.webp
examples/observed.json
examples/restored.json
examples/occupancy.json
examples/support.json
src/bosr_audit/__init__.py
src/bosr_audit/contracts.py
src/bosr_audit/io.py
src/bosr_audit/cli.py
src/bosr_audit/release.py
tests/test_contracts.py
tools/check_release.py
tools/check_site.cjs
""".split())
MANIFEST = "release-files.json"
IGNORED_DIRS = {".git", "__pycache__", ".venv", ".pytest_cache"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(seal=False):
    files = {}
    for path in ROOT.rglob("*"):
        relative = path.relative_to(ROOT)
        if any(part in IGNORED_DIRS for part in relative.parts):
            continue
        if path.is_symlink():
            raise ValueError(f"Symlink not allowed: {relative}")
        if path.is_file():
            files[relative.as_posix()] = path
    unexpected = set(files) - EXPECTED - {MANIFEST}
    missing = EXPECTED - set(files)
    if unexpected or missing:
        raise ValueError(f"Inventory differs. Unexpected={sorted(unexpected)} Missing={sorted(missing)}")
    # Defense in depth; this is not a comprehensive secret detector.
    patterns = [r"[A-Z]:[\\/]Users[\\/]", r"[A-Z]:[\\/]Documents[\\/]",
                r"gh[pousr]_[A-Za-z0-9]{30,}", r"github_pat_[A-Za-z0-9_]{30,}",
                r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"]
    for name in EXPECTED:
        if name.startswith("docs/media/"):
            if files[name].stat().st_size > 300_000:
                raise ValueError(f"Preview asset unexpectedly large: {name}")
            continue
        body = files[name].read_text(encoding="utf-8")
        if any(re.search(pattern, body) for pattern in patterns):
            raise ValueError(f"Possible local path or credential in {name}")
    assets = json.loads(files["release-assets.json"].read_text(encoding="utf-8"))["assets"]
    if {a["path"] for a in assets} != {name for name in EXPECTED if name.startswith("docs/media/")}:
        raise ValueError("Asset inventory must contain exactly the three approved raster previews")
    for item in assets:
        if digest(files[item["path"]]) != item["sha256"]:
            raise ValueError(f"Asset changed: {item['path']}")
    hashes = {name: digest(files[name]) for name in sorted(EXPECTED)}
    if seal:
        (ROOT / MANIFEST).write_text(json.dumps({"schema": 1, "files": hashes}, indent=2) + "\n", encoding="utf-8")
    else:
        recorded = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))["files"]
        if hashes != recorded:
            raise ValueError("A reviewed file changed. Review it before resealing the release inventory.")
    print(f"Release guardrail passed: {len(EXPECTED) + 1} public files; 3 approved raster assets; no extra research files.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal", action="store_true", help="Rebuild hashes AFTER manually reviewing every changed file")
    args = parser.parse_args()
    try:
        check(args.seal)
    except (ValueError, OSError, KeyError) as error:
        parser.exit(1, str(error) + "\n")
