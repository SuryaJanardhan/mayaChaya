#!/usr/bin/env python3
"""Module 1: script_gen — Generates Nihar-Explains-style documentary EpisodeSpec JSON.

Supports any OpenAI-compatible API (local Ollama, OpenRouter, etc.) via LLM_BASE_URL/LLM_API_KEY,
or falls back to a clean structured template for offline testing.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from shared.schema import AssetProvenance, EpisodeSpec, SegmentSpec  # noqa: E402


SYSTEM_PROMPT = """You are a documentary scriptwriter in the style of 'Nihar Explains'.
Rules:
- Balanced pacing: not rushed, not slow. Each segment = 12-18 words (~4.5 to 6 seconds spoken).
- Structure: 0-30s counter-intuitive hook -> Setup -> Real Math / Data breakdown -> Conclusion.
- Every claim should suggest a real primary source (news clipping, filing, chart, or data card).
- Output strict JSON matching:
  {
    "title": "...",
    "description": "Includes summary, chapters, and source attributions",
    "tags": ["..."],
    "segments": [
      {
        "id": "seg_001",
        "chapter": "Hook",
        "narration": "...",
        "visual_kind": "data_card|source_image|source_video|text_card",
        "headline": "...",
        "body_points": ["..."],
        "highlight_quote": "...",
        "sfx_cue": "none|whoosh|click|riser"
      }
    ]
  }
"""


def call_llm(topic: str, language: str, research_context: str = "") -> dict | None:
    base_url = os.getenv("LLM_BASE_URL", "").rstrip("/")
    api_key = os.getenv("LLM_API_KEY", "")
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")
    if not base_url:
        return None

    user_msg = f"Write a documentary script in language='{language}' about: {topic}. Return JSON only."
    if research_context:
        user_msg += f"\n\nUse these verified primary sources:\n{research_context}"

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        "temperature": 0.5,
        "response_format": {"type": "json_object"},
    }
    req = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            **({"Authorization": f"Bearer {api_key}"} if api_key else {}),
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    content = data["choices"][0]["message"]["content"]
    return json.loads(content)


def offline_template(topic: str, language: str) -> dict:
    return {
        "title": f"{topic} — The Real Numbers Explained",
        "description": (
            f"Deep-dive breakdown of {topic}.\n\n"
            "Chapters:\n00:00 Hook\n00:10 The Real Math\n00:20 Conclusion\n\n"
            "Sources & Fair Use: Public filings and editorial commentary."
        ),
        "tags": [topic.lower(), "explained", "case study", language],
        "segments": [
            {
                "id": "seg_001",
                "chapter": "Hook",
                "narration": f"Most people miss the real math behind {topic}, and that single gap changes everything.",
                "visual_kind": "data_card",
                "headline": "The Hidden Number",
                "body_points": ["Headline claim vs actual unit economics", "Why surface metrics mislead"],
                "highlight_quote": "",
                "sfx_cue": "riser",
            },
            {
                "id": "seg_002",
                "chapter": "Real Math",
                "narration": "When you strip away the marketing and check the primary filings, the margin story flips completely.",
                "visual_kind": "source_image",
                "headline": "Primary Source Breakdown",
                "body_points": ["Verified filing data", "3-year cost trend"],
                "highlight_quote": "Operating costs grew 2.4x faster than net retention.",
                "sfx_cue": "click",
            },
            {
                "id": "seg_003",
                "chapter": "Conclusion",
                "narration": "Watch the cash flow, not the headlines, before you trust the next big market narrative.",
                "visual_kind": "text_card",
                "headline": "Key Takeaway",
                "body_points": ["Verify primary sources", "Follow unit economics"],
                "highlight_quote": "",
                "sfx_cue": "whoosh",
            },
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Nihar-style EpisodeSpec JSON.")
    parser.add_argument("--topic", required=True)
    parser.add_argument("--language", choices=["en", "hi", "te"], default="en")
    parser.add_argument("--channel", default="main_en")
    parser.add_argument("--episode-id", default="")
    parser.add_argument("--research", default="", help="Optional research_bundle.json from research_gen")
    parser.add_argument("--out", required=True, help="Output episode.json path")
    args = parser.parse_args()

    slug = re.sub(r"[^a-z0-9]+", "-", args.topic.lower()).strip("-")[:40]
    episode_id = args.episode_id or f"{args.language}_{slug}"

    research_context = ""
    if args.research and Path(args.research).exists():
        research_context = Path(args.research).read_text(encoding="utf-8")[:6000]

    raw = call_llm(args.topic, args.language, research_context) or offline_template(args.topic, args.language)
    segments = [
        SegmentSpec(
            id=s["id"],
            chapter=s.get("chapter", "Main"),
            narration=s["narration"],
            visual_kind=s.get("visual_kind", "data_card"),
            headline=s.get("headline", ""),
            body_points=s.get("body_points", []),
            highlight_quote=s.get("highlight_quote", ""),
            sfx_cue=s.get("sfx_cue", "none"),
            provenance=AssetProvenance(
                source_url="original://editorial-card",
                license_name="Original",
                verified=True,
            ),
        )
        for s in raw["segments"]
    ]

    spec = EpisodeSpec(
        episode_id=episode_id,
        channel_key=args.channel,
        language=args.language,
        title=raw["title"],
        description=raw["description"],
        tags=raw.get("tags", []),
        segments=segments,
    )
    out_path = Path(args.out)
    spec.to_json(out_path)
    print(f"[script_gen] Wrote {len(segments)} segments -> {out_path}")


if __name__ == "__main__":
    main()
