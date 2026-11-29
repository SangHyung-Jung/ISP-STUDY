#!/usr/bin/env python3
"""Validate the generated atlas without network access or third-party packages.

Run `python3 build.py` first. This command checks the files on disk; it does not
silently regenerate or repair them. Browser testing remains necessary for layout
and interaction behavior.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
TOPICS = {
    "sr", "optics", "multicam", "reconstruction", "lighting", "reflection",
    "flare", "temporal", "aiisp", "blender",
}
EXPECTED_PAGES = {name + ".html" for name in TOPICS} | {
    "index.html", "paths.html", "path-a.html", "path-b.html", "path-c.html",
    "compare.html", "sources.html",
    "library.html", "report-proposal.html", "report-options.html", "report-engineering.html", "report-review.html", "report-brief.html", "report.html", "report-strategy.html", "report-data.html", "report-evidence.html", "report-full.html",
}
PORTFOLIO_PATH = ROOT / "data/portfolio.json"
if PORTFOLIO_PATH.exists():
    EXPECTED_PAGES |= {'proposal-' + t['id'] + '.html' for t in json.loads(PORTFOLIO_PATH.read_text()) if t['id'] != 'zoom'}
REPORT_PAPERS_PATH = ROOT / "data/report_papers.json"
if REPORT_PAPERS_PATH.exists():
    import re
    _papers = json.loads(REPORT_PAPERS_PATH.read_text())
    if isinstance(_papers, dict):
        _papers = _papers.get("papers", [])
    EXPECTED_PAGES |= {"paper-" + re.sub("[^a-z0-9-]", "-", str(p["id"]).lower()).strip("-") + ".html" for p in _papers}
ERRORS: list[str] = []


def require(condition: bool, message: str) -> None:
    if not condition:
        ERRORS.append(message)


class Page(HTMLParser):
    def __init__(self, name: str) -> None:
        super().__init__(convert_charrefs=True)
        self.name = name
        self.lang = ""
        self.counts: Counter[str] = Counter()
        self.ids: dict[str, dict[str, str | None]] = {}
        self.classes: Counter[str] = Counter()
        self.links: list[tuple[str, str]] = []
        self.elements: list[dict[str, str | None]] = []
        self.in_head = False
        self.in_title = False
        self.title = ""
        self.heading = ""
        self.in_heading = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        self.counts[tag] += 1
        self.elements.append(a)
        self.classes.update((a.get("class") or "").split())
        if tag == "html":
            self.lang = a.get("lang") or ""
        if tag == "head":
            self.in_head = True
        if tag == "title" and self.in_head:
            self.in_title = True
            self.counts["document_title"] += 1
        if tag == "h1":
            self.in_heading = True
        if a.get("id") is not None:
            ident = a["id"] or ""
            require(bool(ident), f"{self.name}: empty id")
            require(ident not in self.ids, f"{self.name}: duplicate id #{ident}")
            self.ids[ident] = a
        for attr in ("href", "src", "poster"):
            if attr in a:
                self.links.append((attr, a[attr] or ""))
        if tag == "img":
            require("alt" in a, f"{self.name}: image has no alt attribute")
        if tag == "a" and a.get("target") == "_blank":
            require("noopener" in (a.get("rel") or "").split(),
                    f"{self.name}: new-window link lacks rel=noopener")

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag == "head":
            self.in_head = False
        if tag == "title":
            self.in_title = False
        if tag == "h1":
            self.in_heading = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title += data
        if self.in_heading:
            self.heading += data


def load_json(relative: str):
    try:
        return json.loads((ROOT / relative).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        ERRORS.append(f"{relative}: {exc}")
        return None


def check_source(source, where: str) -> None:
    require(isinstance(source, dict), f"{where}: source must be an object")
    if not isinstance(source, dict):
        return
    for key in ("title", "finding", "limit", "url"):
        require(isinstance(source.get(key), str) and bool(source.get(key, "").strip()),
                f"{where}: missing source {key}")
    parsed = urlsplit(source.get("url", ""))
    require(parsed.scheme == "https" and bool(parsed.netloc),
            f"{where}: source must use a complete HTTPS URL")


def check_data() -> None:
    topics = []
    for part in "abc":
        data = load_json(f"data/{part}.json")
        require(isinstance(data, list), f"data/{part}.json: expected a topic array")
        if isinstance(data, list):
            topics.extend(data)
    ids = [t.get("id") for t in topics if isinstance(t, dict)]
    require(len(topics) == len(ids) == 10 and set(ids) == TOPICS,
            "Topic data must contain each of the 10 topic IDs exactly once")
    for topic in topics:
        if not isinstance(topic, dict):
            continue
        name = topic.get("id", "unknown")
        require(bool(topic.get("title")), f"{name}: missing title")
        require(isinstance(topic.get("sources"), list) and bool(topic.get("sources")),
                f"{name}: no research sources")
        for source in topic.get("sources", []):
            check_source(source, name)
        for related in topic.get("related", []):
            require(related in TOPICS, f"{name}: unknown related topic {related}")
    details = {}
    for part in "abc":
        data = load_json(f"data/detail_{part}.json")
        require(isinstance(data, dict), f"detail_{part}: expected an object")
        if isinstance(data, dict):
            require(not (details.keys() & data.keys()), f"detail_{part}: duplicate topic")
            details.update(data)
    require(set(details) == TOPICS, "Detailed explanations must cover all 10 topics")
    for ident, topic in details.items():
        require(isinstance(topic, dict) and bool(topic.get("problem_detail"))
                and bool(topic.get("solution_detail")),
                f"{ident}: missing detailed problem or solution")
    edge_ids = []
    for part in "abc":
        route = load_json(f"data/path_{part}.json")
        if not isinstance(route, dict):
            require(False, f"path_{part}: expected an object")
            continue
        require(route.get("id") == part, f"path_{part}: incorrect route ID")
        require(bool(route.get("thesis")) and bool(route.get("robot")),
                f"path_{part}: missing rationale or robotics discussion")
        for edge in route.get("edges", []):
            edge_ids.append(edge.get("id"))
            for endpoint in ("from", "to"):
                require(edge.get(endpoint) in TOPICS,
                        f"path_{part}: unknown {endpoint} topic")
            for key in ("rationale", "scene", "reuse", "new_research", "data", "gate", "stop"):
                require(bool(edge.get(key)), f"{edge.get('id')}: missing {key}")
            require(bool(edge.get("sources")), f"{edge.get('id')}: no evidence")
            for source in edge.get("sources", []):
                check_source(source, str(edge.get("id")))
    require(len(edge_ids) == 7 and len(set(edge_ids)) == 7 and all(edge_ids),
            "Roadmap data must contain 7 uniquely identified transitions")


def check_pages() -> None:
    files = {p.name: p for p in ROOT.glob("*.html")}
    require(set(files) == EXPECTED_PAGES,
            f"Expected {len(EXPECTED_PAGES)} HTML pages; missing={sorted(EXPECTED_PAGES - files.keys())}, "
            f"unexpected={sorted(files.keys() - EXPECTED_PAGES)}")
    pages = {}
    for name, path in files.items():
        page = Page(name)
        try:
            page.feed(path.read_text(encoding="utf-8"))
            page.close()
        except (OSError, ValueError) as exc:
            ERRORS.append(f"{name}: cannot parse HTML: {exc}")
            continue
        pages[name] = page
        require(page.lang == "ko", f"{name}: html lang must be ko")
        require(page.counts["document_title"] == 1 and bool(page.title.strip()),
                f"{name}: expected one non-empty document title")
        require(page.counts["main"] == 1, f"{name}: expected one main landmark")
        require(page.counts["h1"] == 1 and bool(page.heading.strip()),
                f"{name}: expected one non-empty h1")
        if path.stem in TOPICS:
            require(page.classes["explain-figure"] >= 1,
                    f"{name}: missing explanatory figure")
        if path.stem in {"path-a", "path-b", "path-c"}:
            require(page.classes["path-visual"] >= 1,
                    f"{name}: missing roadmap visualization")
        for element in page.elements:
            for attr in ("aria-controls", "aria-labelledby", "aria-describedby"):
                for target in (element.get(attr) or "").split():
                    require(target in page.ids, f"{name}: {attr} points to missing #{target}")
            if element.get("role") == "tab":
                target = element.get("aria-controls") or ""
                require(target in page.ids and page.ids[target].get("role") == "tabpanel",
                        f"{name}: tab must control a tabpanel")
                require(element.get("aria-selected") in ("true", "false"),
                        f"{name}: tab lacks valid aria-selected")
    for name, page in pages.items():
        for attr, link in page.links:
            require(bool(link.strip()), f"{name}: empty {attr}")
            url = urlsplit(link)
            if url.scheme or url.netloc:
                require(url.scheme not in ("javascript", "file"),
                        f"{name}: unsafe or machine-specific URL {link}")
                continue
            destination = (ROOT / unquote(url.path.lstrip("/"))).resolve() if url.path else ROOT / name
            if destination.is_dir():
                destination /= "index.html"
            require(destination.is_relative_to(ROOT), f"{name}: URL escapes site root: {link}")
            require(destination.is_file(), f"{name}: broken local {attr}: {link}")
            if url.fragment and destination.suffix == ".html" and destination.name in pages:
                fragment = unquote(url.fragment)
                require(fragment in pages[destination.name].ids,
                        f"{name}: broken fragment {link}")


def check_javascript() -> None:
    node = shutil.which("node")
    if not node:
        print("NOTE: Node.js is unavailable; JavaScript syntax check skipped.")
        return
    for script in sorted((ROOT / "assets").glob("*.js")):
        result = subprocess.run([node, "--check", str(script)], capture_output=True, text=True)
        require(result.returncode == 0,
                f"{script.relative_to(ROOT)}: JavaScript syntax error\n{result.stderr.strip()}")


def check_report() -> None:
    editorial = load_json('data/report_editorial.json')
    papers = load_json('data/report_papers.json')
    if not isinstance(editorial, dict) or not isinstance(papers, list):
        require(False, 'Report data must contain an editorial object and paper array')
        return
    require(len(editorial.get('tracks', [])) == 3, 'Report must distinguish two primary tracks and one exploration track')
    require(len(editorial.get('decisions', [])) == 10, 'Report decisions must account for original ten topics')
    identifiers = [p.get('id') for p in papers]
    require(len(set(identifiers)) == len(papers), 'Paper dossier IDs must be unique')
    for p in papers:
        ident = p.get('id', 'unknown')
        for key in ('title', 'venue', 'url', 'method', 'evaluation', 'hardware', 'results', 'our_use', 'verification'):
            require(bool(p.get(key)), f'Report paper {ident}: missing {key}')
        require(bool(p.get('limitations') or p.get('limits')), f'Report paper {ident}: missing limits')
        require(urlsplit(p.get('url','')).scheme == 'https', f'Report paper {ident}: source must be HTTPS')
        for f in [p.get('figure', {})] + p.get('additional_figures', []):
            if f.get('path'):
                require((ROOT / f['path']).is_file(), f'Report figure {ident}: missing local asset')
                for key in ('source_url', 'license', 'license_url', 'attribution', 'changes', 'alt'):
                    require(bool(f.get(key)), f'Report figure {ident}: missing reuse metadata {key}')


def check_portfolio() -> None:
    topics = load_json('data/portfolio.json')
    if not isinstance(topics, list):
        require(False, 'Portfolio must be an array')
        return
    expected = {'zoom','optics','hdr','flicker','reflection','flare','lighting','multicam','memory','interpolation','aiisp','blender'}
    require({t.get('id') for t in topics} == expected and len(topics) == 12, 'Portfolio must cover the twelve distinct subjects')
    counts = Counter(t.get('kind') for t in topics)
    require(counts == {'product':7,'research':3,'foundation':2}, 'Portfolio grouping must match the introduction')
    paper_ids = {p['id'] for p in load_json('data/report_papers.json')}
    for t in topics:
        for key in ('title','summary','status'):
            require(bool(t.get(key)), f"Portfolio {t.get('id')}: missing {key}")
        if t['id'] == 'zoom':
            continue
        for key in ('problem','scenes','solution','team','evolution','data','success','robot','bounds','sources'):
            require(bool(t.get(key)), f"Portfolio {t['id']}: missing {key}")
        for source in t.get('sources',[]):
            require(source.get('id') in paper_ids or urlsplit(source.get('url','')).scheme == 'https', f"Portfolio {t['id']}: invalid source")
            require(bool(source.get('reason')), f"Portfolio {t['id']}: source needs relevance and limits")


def main() -> int:
    check_data()
    check_pages()
    check_javascript()
    check_report()
    check_portfolio()
    if ERRORS:
        print(f"FAIL: {len(ERRORS)} issue(s)", file=sys.stderr)
        for error in ERRORS:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print(f"PASS: {len(EXPECTED_PAGES)} pages, 10 topics, 7 transitions; local links, accessibility "
          "references, figures, source URLs, and JavaScript syntax checked.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
