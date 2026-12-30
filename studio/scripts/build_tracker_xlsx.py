#!/usr/bin/env python3
"""Generate master 300-row Excel (.xlsx) + CSV tracker from studio/posts/001..300.json.

Zero external dependencies (pure stdlib zipfile + Office Open XML) so GitHub Actions
can regenerate and commit the updated Excel sheet after every publish run in <0.2s.
"""
from __future__ import annotations

import csv
import json
import xml.sax.saxutils as sx
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
POSTS_DIR = ROOT / "studio/posts"
OUT_XLSX = POSTS_DIR / "mayaChaya-300-tracker.xlsx"
OUT_CSV = POSTS_DIR / "mayaChaya-300-tracker.csv"

HEADERS = [
    "ID",
    "Sheet",
    "Series",
    "Title",
    "Bucket",
    "Object Path",
    "Ready",
    "YT Status",
    "YT URL",
    "YT Posted At",
    "IG Status",
    "IG URL",
    "IG Posted At",
    "Last Error",
    "Caption",
]

COL_WIDTHS = [7, 7, 15, 38, 20, 22, 8, 12, 34, 22, 12, 36, 22, 28, 48]


def col_letter(idx_1based: int) -> str:
    res = ""
    n = idx_1based
    while n > 0:
        n, r = divmod(n - 1, 26)
        res = chr(65 + r) + res
    return res


def xml_str(val: str) -> str:
    clean = "".join(ch for ch in str(val or "") if ch in ("\t", "\n", "\r") or ord(ch) >= 32)
    return sx.escape(clean)


def build_sheet_xml(rows: list[list[str]]) -> str:
    cols_xml = "".join(
        f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>'
        for i, w in enumerate(COL_WIDTHS, 1)
    )
    sheet_rows = []
    for r_idx, row in enumerate(rows, 1):
        style_attr = ' s="1"' if r_idx == 1 else ""
        cells = []
        for c_idx, val in enumerate(row, 1):
            ref = f"{col_letter(c_idx)}{r_idx}"
            cells.append(f'<c r="{ref}" t="inlineStr"{style_attr}><is><t>{xml_str(val)}</t></is></c>')
        sheet_rows.append(f'<row r="{r_idx}">{"".join(cells)}</row>')
    last_ref = f"{col_letter(len(HEADERS))}{len(rows)}"
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<sheetViews><sheetView workbookViewId="0">'
        '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>'
        '</sheetView></sheetViews>'
        f'<cols>{cols_xml}</cols>'
        f'<sheetData>{"".join(sheet_rows)}</sheetData>'
        f'<autoFilter ref="A1:{last_ref}"/>'
        '</worksheet>'
    )


def build_summary_xml(manifests: list[dict]) -> str:
    total = len(manifests)
    ready = sum(1 for m in manifests if m.get("ready_to_post"))
    yt_posted = sum(1 for m in manifests if m.get("youtube", {}).get("status") == "posted")
    ig_posted = sum(1 for m in manifests if m.get("instagram", {}).get("status") == "posted")
    both_posted = sum(
        1 for m in manifests
        if m.get("youtube", {}).get("status") == "posted" and m.get("instagram", {}).get("status") == "posted"
    )
    rows = [
        ["Metric", "Value"],
        ["Total Videos", str(total)],
        ["Ready To Post", str(ready)],
        ["YouTube Posted", str(yt_posted)],
        ["YouTube Pending", str(total - yt_posted)],
        ["Instagram Posted", str(ig_posted)],
        ["Instagram Pending", str(total - ig_posted)],
        ["Both Posted", str(both_posted)],
        ["Remaining Queue", str(total - both_posted)],
        ["Unified Bucket", "mayachaya-all-300"],
        ["Schedule", "2x daily (08:30 & 18:30 IST), 2 videos per slot (4/day)"],
    ]
    sheet_rows = []
    for r_idx, row in enumerate(rows, 1):
        style_attr = ' s="1"' if r_idx == 1 else ""
        cells = [
            f'<c r="{col_letter(c_idx)}{r_idx}" t="inlineStr"{style_attr}><is><t>{xml_str(val)}</t></is></c>'
            for c_idx, val in enumerate(row, 1)
        ]
        sheet_rows.append(f'<row r="{r_idx}">{"".join(cells)}</row>')
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<cols><col min="1" max="1" width="24" customWidth="1"/><col min="2" max="2" width="54" customWidth="1"/></cols>'
        f'<sheetData>{"".join(sheet_rows)}</sheetData>'
        '</worksheet>'
    )


def write_xlsx(path: Path, tracker_rows: list[list[str]], manifests: list[dict]) -> None:
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '<Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        '</Types>'
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        '</Relationships>'
    )
    workbook = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<sheets>'
        '<sheet name="Tracker 300" sheetId="1" r:id="rId1"/>'
        '<sheet name="Summary" sheetId="2" r:id="rId2"/>'
        '</sheets>'
        '</workbook>'
    )
    wb_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>'
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        '</Relationships>'
    )
    styles = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<fonts count="2">'
        '<font><sz val="11"/><name val="Calibri"/></font>'
        '<font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>'
        '</fonts>'
        '<fills count="3">'
        '<fill><patternFill patternType="none"/></fill>'
        '<fill><patternFill patternType="gray125"/></fill>'
        '<fill><patternFill patternType="solid"><fgColor rgb="FF1F2A44"/></patternFill></fill>'
        '</fills>'
        '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="2">'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
        '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>'
        '</cellXfs>'
        '</styleSheet>'
    )
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("xl/workbook.xml", workbook)
        zf.writestr("xl/_rels/workbook.xml.rels", wb_rels)
        zf.writestr("xl/styles.xml", styles)
        zf.writestr("xl/worksheets/sheet1.xml", build_sheet_xml(tracker_rows))
        zf.writestr("xl/worksheets/sheet2.xml", build_summary_xml(manifests))


def main() -> None:
    files = sorted(POSTS_DIR.glob("[0-9][0-9][0-9].json"))
    manifests = [json.loads(p.read_text(encoding="utf-8")) for p in files]
    rows: list[list[str]] = [HEADERS]
    for m in manifests:
        st = m.get("storage", {})
        yt = m.get("youtube", {})
        ig = m.get("instagram", {})
        errs = [x for x in (yt.get("last_error"), ig.get("last_error")) if x]
        rows.append([
            str(m.get("id", "")),
            str(m.get("sheet", "")),
            str(m.get("series", "")),
            str(m.get("title", "")),
            str(st.get("bucket", "")),
            str(st.get("object_path") or st.get("object") or ""),
            "yes" if m.get("ready_to_post") else "no",
            str(yt.get("status", "pending")),
            str(yt.get("url") or ""),
            str(yt.get("posted_at") or ""),
            str(ig.get("status", "pending")),
            str(ig.get("url") or ""),
            str(ig.get("posted_at") or ""),
            " | ".join(errs)[:200],
            str(ig.get("caption") or ""),
        ])

    with OUT_CSV.open("w", newline="", encoding="utf-8") as cf:
        csv.writer(cf).writerows(rows)
    write_xlsx(OUT_XLSX, rows, manifests)
    print(f"TRACKER_OK rows={len(manifests)} xlsx={OUT_XLSX.name} ({OUT_XLSX.stat().st_size}B) csv={OUT_CSV.name}")


if __name__ == "__main__":
    main()
