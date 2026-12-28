#!/usr/bin/env python3
"""Module 0: research_gen — Gathers primary sources (news RSS, PDFs, Wikimedia/CC media) into research_bundle.json."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def fetch_google_news_rss(topic: str, limit: int = 5) -> list[dict]:
    q = urllib.parse.quote_plus(topic)
    url = f"https://news.google.com/rss/search?q={q}&hl=en-IN&gl=IN&ceid=IN:en"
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
            items.append(
                {
                    "kind": "news_article",
                    "title": title,
                    "url": link,
                    "source": source_name,
                    "published": pub_date,
                    "license": "FairUse-Citation",
                }
            )
    except Exception as exc:
        items.append({"kind": "warning", "error": f"news_rss_failed: {exc}"})
    return items


def fetch_wikimedia_images(topic: str, limit: int = 4) -> list[dict]:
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
                    "attribution": meta.get("Artist", {}).get("value", "Wikimedia Commons"),
                }
            )
    except Exception as exc:
        results.append({"kind": "warning", "error": f"wikimedia_failed: {exc}"})
    return results


def download_pdf_extract(pdf_url: str, dest_dir: Path) -> dict:
    """Download a public PDF reference for citation/screenshot use."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    fname = Path(urllib.parse.urlparse(pdf_url).path).name or "source.pdf"
    out_pdf = dest_dir / fname
    req = urllib.request.Request(pdf_url, headers={"User-Agent": "mayaChaya-research/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        out_pdf.write_bytes(resp.read())
    return {
        "kind": "pdf_document",
        "url": pdf_url,
        "local_path": str(out_pdf),
        "license": "FairUse-Citation",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Gather news, PDFs, and CC images for a topic.")
    parser.add_argument("--topic", required=True)
    parser.add_argument("--pdf-url", action="append", default=[], help="Optional primary PDF URL(s)")
    parser.add_argument("--out", required=True, help="Output research_bundle.json path")
    parser.add_argument("--offline", action="store_true", help="Skip network calls and emit offline placeholder")
    args = parser.parse_args()

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if args.offline:
        bundle = {
            "topic": args.topic,
            "news_articles": [
                {
                    "kind": "news_article",
                    "title": f"Primary Industry Report on {args.topic}",
                    "url": "https://example.com/report",
                    "source": "Public Filing",
                    "license": "FairUse-Citation",
                }
            ],
            "reference_media": [],
            "pdfs": [],
        }
    else:
        pdfs = [download_pdf_extract(u, out_path.parent / "pdfs") for u in args.pdf_url]
        bundle = {
            "topic": args.topic,
            "news_articles": fetch_google_news_rss(args.topic),
            "reference_media": fetch_wikimedia_images(args.topic),
            "pdfs": pdfs,
        }

    out_path.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"[research_gen] Saved {len(bundle['news_articles'])} articles, "
        f"{len(bundle['reference_media'])} media refs -> {out_path}"
    )


if __name__ == "__main__":
    main()
