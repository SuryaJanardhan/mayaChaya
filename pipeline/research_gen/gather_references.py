#!/usr/bin/env python3
"""Module 0: research_gen — Multi-source, confidence-ranked research & reference gatherer.

Sources combined:
  1. Google News RSS (locale-aware: en / hi / te)
  2. Hacker News Algolia API (strong for Tech & Business stories)
  3. Wikipedia REST Summary API (factual baseline + dates)
  4. Wikimedia Commons API (CC0 / CC-BY reference images with attribution)
  5. Optional custom --rss-url, --article-url, and --pdf-url primary sources
"""

from __future__ import annotations

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

HIGH_CONFIDENCE_DOMAINS = {
    "reuters.com": 0.95,
    "bloomberg.com": 0.95,
    "ft.com": 0.92,
    "economictimes.indiatimes.com": 0.90,
    "livemint.com": 0.90,
    "business-standard.com": 0.90,
    "thehindu.com": 0.90,
    "indianexpress.com": 0.88,
    "moneycontrol.com": 0.86,
    "pib.gov.in": 0.98,
    "rbi.org.in": 0.98,
    "sec.gov": 0.98,
    "wikipedia.org": 0.82,
}


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._skip = False
        self.chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in {"script", "style", "nav", "footer", "header"}:
            self._skip = True

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "nav", "footer", "header"}:
            self._skip = False

    def handle_data(self, data: str) -> None:
        if not self._skip:
            txt = " ".join(data.split())
            if len(txt) > 35:
                self.chunks.append(txt)


def _domain_score(url: str, default: float = 0.65) -> float:
    host = urllib.parse.urlparse(url).netloc.lower().lstrip("www.")
    for dom, score in HIGH_CONFIDENCE_DOMAINS.items():
        if host.endswith(dom):
            return score
    return default


def _fetch_text_snippet(url: str, max_chars: int = 800) -> str:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            ctype = resp.headers.get("Content-Type", "")
            if "html" not in ctype:
                return ""
            html = resp.read(250_000).decode("utf-8", errors="ignore")
        parser = _TextExtractor()
        parser.feed(html)
        text = " ".join(parser.chunks)
        return text[:max_chars]
    except Exception:
        return ""


def fetch_google_news_rss(topic: str, language: str = "en", limit: int = 6) -> list[dict]:
    lang_cfg = {
        "en": ("en-IN", "IN", "IN:en"),
        "hi": ("hi", "IN", "IN:hi"),
        "te": ("te", "IN", "IN:te"),
    }
    hl, gl, ceid = lang_cfg.get(language, ("en-IN", "IN", "IN:en"))
    q = urllib.parse.quote_plus(topic)
    url = f"https://news.google.com/rss/search?q={q}&hl={hl}&gl={gl}&ceid={ceid}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    items: list[dict] = []
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            root = ET.fromstring(resp.read())
        for item in root.findall("./channel/item")[:limit]:
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            pub_date = (item.findtext("pubDate") or "").strip()
            source_el = item.find("source")
            source_name = (source_el.text or "News") if source_el is not None else "News"
            source_url = source_el.attrib.get("url", link) if source_el is not None else link
            items.append(
                {
                    "kind": "news_article",
                    "title": title,
                    "url": link,
                    "source": source_name,
                    "published": pub_date,
                    "confidence": _domain_score(source_url, 0.72),
                    "license": "FairUse-Citation",
                }
            )
    except Exception as exc:
        items.append({"kind": "warning", "error": f"news_rss_failed: {exc}", "confidence": 0.0})
    return items


def fetch_hn_algolia(topic: str, limit: int = 4) -> list[dict]:
    q = urllib.parse.quote_plus(topic)
    url = f"https://hn.algolia.com/api/v1/search?query={q}&tags=story&hitsPerPage={limit}"
    req = urllib.request.Request(url, headers={"User-Agent": "mayaChaya-research/1.0"})
    items: list[dict] = []
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for hit in data.get("hits", []):
            story_url = hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('objectID')}"
            points = int(hit.get("points") or 0)
            conf = min(0.92, _domain_score(story_url, 0.70) + (0.08 if points > 50 else 0.0))
            items.append(
                {
                    "kind": "tech_business_article",
                    "title": hit.get("title", ""),
                    "url": story_url,
                    "source": urllib.parse.urlparse(story_url).netloc or "HackerNews",
                    "published": hit.get("created_at", ""),
                    "points": points,
                    "confidence": round(conf, 2),
                    "license": "FairUse-Citation",
                }
            )
    except Exception:
        pass
    return items


def fetch_wikipedia_context(topic: str) -> dict | None:
    q = urllib.parse.quote_plus(topic)
    search_url = (
        "https://en.wikipedia.org/w/api.php"
        f"?action=opensearch&search={q}&limit=1&namespace=0&format=json"
    )
    try:
        req = urllib.request.Request(search_url, headers={"User-Agent": "mayaChaya-research/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            arr = json.loads(resp.read().decode("utf-8"))
        if not arr[1]:
            return None
        title = arr[1][0]
        sum_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(title)}"
        sreq = urllib.request.Request(sum_url, headers={"User-Agent": "mayaChaya-research/1.0"})
        with urllib.request.urlopen(sreq, timeout=10) as sresp:
            sdata = json.loads(sresp.read().decode("utf-8"))
        return {
            "kind": "encyclopedia_baseline",
            "title": sdata.get("title", title),
            "url": sdata.get("content_urls", {}).get("desktop", {}).get("page", ""),
            "extract": sdata.get("extract", ""),
            "confidence": 0.85,
            "license": "CC-BY-SA-4.0",
        }
    except Exception:
        return None


def fetch_wikimedia_images(topic: str, limit: int = 5) -> list[dict]:
    q = urllib.parse.quote_plus(topic)
    url = (
        "https://commons.wikimedia.org/w/api.php"
        f"?action=query&generator=search&gsrsearch={q}&gsrnamespace=6&gsrlimit={limit}"
        "&prop=imageinfo&iiprop=url|extmetadata&format=json"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "mayaChaya-research/1.0"})
    results: list[dict] = []
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        pages = data.get("query", {}).get("pages", {})
        for page in pages.values():
            info = (page.get("imageinfo") or [{}])[0]
            meta = info.get("extmetadata", {})
            lic = (meta.get("LicenseShortName", {}).get("value") or "").strip()
            img_url = info.get("url", "")
            if not img_url:
                continue
            safe_lic = "CC-BY-4.0" if "CC BY" in lic else ("CC0" if "CC0" in lic or "Public domain" in lic else lic)
            results.append(
                {
                    "kind": "reference_image",
                    "title": page.get("title", ""),
                    "url": img_url,
                    "license": safe_lic or "Unknown",
                    "attribution": re.sub(r"<[^>]+>", "", meta.get("Artist", {}).get("value", "Wikimedia Commons")).strip(),
                }
            )
    except Exception as exc:
        results.append({"kind": "warning", "error": f"wikimedia_failed: {exc}"})
    return results


def download_pdf_extract(pdf_url: str, dest_dir: Path) -> dict:
    dest_dir.mkdir(parents=True, exist_ok=True)
    fname = Path(urllib.parse.urlparse(pdf_url).path).name or "source.pdf"
    out_pdf = dest_dir / fname
    req = urllib.request.Request(pdf_url, headers={"User-Agent": "mayaChaya-research/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        out_pdf.write_bytes(resp.read())

    text_preview = ""
    try:
        text_preview = subprocess.check_output(["pdftotext", str(out_pdf), "-"], text=True, stderr=subprocess.DEVNULL)[:2000]
    except Exception:
        pass
    return {
        "kind": "pdf_document",
        "url": pdf_url,
        "local_path": str(out_pdf),
        "text_preview": text_preview,
        "confidence": 0.95,
        "license": "FairUse-Citation",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-source confidence-ranked research gatherer.")
    parser.add_argument("--topic", required=True)
    parser.add_argument("--language", choices=["en", "hi", "te"], default="en")
    parser.add_argument("--article-url", action="append", default=[], help="Optional explicit article URL(s)")
    parser.add_argument("--pdf-url", action="append", default=[], help="Optional primary PDF URL(s)")
    parser.add_argument("--out", required=True, help="Output research_bundle.json path")
    parser.add_argument("--offline", action="store_true", help="Skip network calls and emit offline placeholder")
    args = parser.parse_args()

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if args.offline:
        bundle = {
            "topic": args.topic,
            "language": args.language,
            "news_articles": [
                {
                    "kind": "news_article",
                    "title": f"Primary Industry Report on {args.topic}",
                    "url": "https://example.com/report",
                    "source": "Public Filing",
                    "confidence": 0.9,
                    "license": "FairUse-Citation",
                }
            ],
            "wiki_baseline": None,
            "reference_media": [],
            "pdfs": [],
        }
    else:
        raw_articles = fetch_google_news_rss(args.topic, language=args.language) + fetch_hn_algolia(args.topic)
        for u in args.article_url:
            raw_articles.append(
                {
                    "kind": "explicit_article",
                    "title": u,
                    "url": u,
                    "source": urllib.parse.urlparse(u).netloc,
                    "snippet": _fetch_text_snippet(u),
                    "confidence": max(0.85, _domain_score(u, 0.85)),
                    "license": "FairUse-Citation",
                }
            )
        # Deduplicate & rank by confidence descending
        seen: set[str] = set()
        ranked: list[dict] = []
        for a in sorted(raw_articles, key=lambda x: x.get("confidence", 0.0), reverse=True):
            key = a.get("url") or a.get("title", "")
            if key and key not in seen:
                seen.add(key)
                ranked.append(a)

        pdfs = [download_pdf_extract(u, out_path.parent / "pdfs") for u in args.pdf_url]
        bundle = {
            "topic": args.topic,
            "language": args.language,
            "news_articles": ranked,
            "wiki_baseline": fetch_wikipedia_context(args.topic),
            "reference_media": fetch_wikimedia_images(args.topic),
            "pdfs": pdfs,
        }

    out_path.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"[research_gen] Saved {len(bundle['news_articles'])} ranked articles, "
        f"{len(bundle['reference_media'])} media refs -> {out_path}"
    )


if __name__ == "__main__":
    main()
