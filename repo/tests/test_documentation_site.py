"""SITE-001. Check the portable build against the checkout, independently of Hugo."""

import json
import os
import re
import subprocess
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "repo/docs/07-operations/site"


class Page(HTMLParser):
    def __init__(self, path: Path):
        super().__init__()
        self.source = ""
        self.links: set[str] = set()
        self.ids: set[str] = set()
        self.alternate = ""
        self.diagrams = 0
        self.diagram_sources: list[str] = []
        self.in_diagram_source = False
        self.scripts: set[str] = set()
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]):
        data = dict(attrs)
        if tag == "article":
            self.source = data.get("data-source") or ""
        if tag == "figure" and "data-mermaid" in data:
            self.diagrams += 1
        if tag == "code" and "data-mermaid-source" in data:
            self.in_diagram_source = True
            self.diagram_sources.append("")
        if tag == "script" and (src := data.get("src")):
            self.scripts.add(src)
        if anchor := data.get("id"):
            assert anchor not in self.ids, (self.source, anchor)
            self.ids.add(anchor)
        if link := data.get("href") or data.get("src"):
            self.links.add(link)
            if tag == "a" and "hreflang" in data:
                self.alternate = link

    def handle_data(self, data: str):
        if self.in_diagram_source:
            self.diagram_sources[-1] += data

    def handle_endtag(self, tag: str):
        if tag == "code":
            self.in_diagram_source = False


def local_path(path: Path, link: str) -> Path:
    name = unquote(urlsplit(link).path)
    return Path(os.path.normpath(path.parent / name)) if name else path


def check_links(pages: dict[Path, Page]):
    for path, page in pages.items():
        for link in page.links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            assert not url.path.startswith("/"), (path, link)
            target = local_path(path, link)
            assert target in pages or target.is_file(), (path, link)
            if url.fragment:
                assert unquote(url.fragment) in pages[target].ids, (path, link)


def test_documentation_site(tmp_path: Path):
    files = (
        subprocess.check_output(
            ["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=ROOT
        )
        .decode()
        .split("\0")
    )
    sources = {
        name: (ROOT / name).read_bytes()
        for name in files
        if name == "README.md"
        or re.fullmatch(r"(repo|scopes)/(.*/)?(docs|tests|verification)/.*\.md", name)
        or re.fullmatch(r"repo/docs/00-human-input/.*-workflow\.json", name)
    }
    subprocess.run(
        ["hugo", "--source", SITE, "--destination", tmp_path, "--noBuildLock"],
        cwd=ROOT,
        check=True,
    )
    pages = {path: Page(path) for path in tmp_path.rglob("*.html")}
    assert Counter(p.source for p in pages.values() if p.source) == Counter(
        sources.keys()
    )
    assert all((ROOT / name).read_bytes() == data for name, data in sources.items())
    check_links(pages)
    glossary = next(
        path
        for path, page in pages.items()
        if page.source == "repo/docs/01-governance/zh-Hans/glossary.md"
    )
    links = {local_path(glossary, link) for link in pages[glossary].links}
    for name in ("terms.tsv", "senses.tsv", "instructions.json"):
        copy = tmp_path / "translation" / name
        assert copy in links
        assert copy.read_bytes() == (SITE.parent / "translation" / name).read_bytes()
    for page in pages.values():
        text = sources[page.source].decode() if page.source else ""
        if page.source.endswith(".json"):
            text = "\n".join(m["text"] for m in json.loads(text)["messages"])
        fences = re.findall(
            r"(?ms)^[ \t]*(`{3,}|~{3,})mermaid[ \t]*\r?\n(.*?)^[ \t]*\1[ \t]*\r?$", text
        )
        assert page.diagrams == len(fences), page.source
        assert [source.strip() for source in page.diagram_sources] == [
            body.strip().replace("\r\n", "\n") for _, body in fences
        ], page.source
        scripts = {Path(src).name for src in page.scripts}
        assert all(
            not urlsplit(src).scheme and not urlsplit(src).netloc
            for src in page.scripts
        )
        assert ("mermaid.min.js" in scripts) == bool(fences)
        assert ("diagrams.js" in scripts) == bool(fences)
    for home, chinese in (("index.html", True), ("en.html", False)):
        start = tmp_path / home
        library = {
            local_path(start, link)
            for link in pages[start].links
            if urlsplit(link).path.startswith(("./read/", "read/"))
        }
        assert library == {
            path
            for path, page in pages.items()
            if page.source and ("/zh-Hans/" in page.source) == chinese
        }

    index = (tmp_path / "search-index.js").read_text(encoding="utf-8")
    records = json.loads(index.split("=", 1)[1].strip().rstrip(";"))
    assert Counter(item["source"] for item in records) == Counter(sources.keys())
    for item in records:
        page = pages[tmp_path / item["url"]]
        assert item["title"].strip() and item["text"].strip()
        assert page.source == item["source"]
        assert set(item["ids"] or []) <= page.ids

    for path, page in pages.items():
        if "/zh-Hans/" not in page.source:
            continue
        match = re.search(r"\[原文\]\(([^)]+)\)", sources[page.source].decode())
        if match:
            original = (ROOT / page.source).parent / match[1]
            target = (path.parent / page.alternate).resolve()
            assert (
                pages[target].source == original.resolve().relative_to(ROOT).as_posix()
            )
            assert (target.parent / pages[target].alternate).resolve() == path

    # The same number of pages with a missing section must fail the audit.
    acceptance = next(
        page
        for page in pages.values()
        if page.source == "repo/docs/06-acceptance/zh-Hans/documentation-site.md"
    )
    acceptance.ids.remove("site-001")
    with pytest.raises(AssertionError, match="site-001"):
        check_links(pages)
