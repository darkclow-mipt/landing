"""Check local HTML links, fragment identifiers and CSS resources."""

from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
CSS_URL = re.compile(r'''url\(\s*(?:"([^"]*)"|'([^']*)'|([^)]*?))\s*\)''', re.IGNORECASE)


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.duplicate_ids = []
        self.references = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        line, _ = self.getpos()
        for attribute, value in attrs:
            if attribute == "id" and value is not None:
                if value in self.ids:
                    self.duplicate_ids.append((line, value))
                self.ids.add(value)
            elif attribute in ("href", "src") and value is not None:
                self.references.append((line, value))


def reference_error(source, value, pages):
    url = urlsplit(value.strip())
    if url.scheme or url.netloc:
        return None

    path = unquote(url.path)
    if path.startswith("/"):
        target = ROOT / path.lstrip("/")
    else:
        target = source.parent / path if path else source
    target = target.resolve()

    if not target.is_relative_to(ROOT):
        return "target lies outside the site"
    if target.is_dir():
        target /= "index.html"
    if not target.is_file():
        return "file does not exist"
    if target in pages and url.fragment and unquote(url.fragment) not in pages[target].ids:
        return "anchor does not exist"
    return None


def main():
    pages = {path: Page(path) for path in sorted(ROOT.rglob("*.html"))}
    if ROOT / "index.html" not in pages:
        print("index.html: landing page missing")
        return 1

    errors = []
    for path, page in pages.items():
        relative = path.relative_to(ROOT)
        for line, value in page.duplicate_ids:
            errors.append(f"{relative}:{line}: duplicate id {value!r}")
        for line, value in page.references:
            issue = reference_error(path, value, pages)
            if issue:
                errors.append(f"{relative}:{line}: {value!r}: {issue}")

    for path in sorted(ROOT.rglob("*.css")):
        source = path.read_text(encoding="utf-8")
        for match in CSS_URL.finditer(source):
            value = next(group for group in match.groups() if group is not None)
            issue = reference_error(path, value, pages)
            if issue:
                line = source.count("\n", 0, match.start()) + 1
                errors.append(f"{path.relative_to(ROOT)}:{line}: {value!r}: {issue}")

    if errors:
        print("\n".join(errors))
        return 1
    print(f"Checked local references and anchors on {len(pages)} HTML pages, plus CSS resources.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
