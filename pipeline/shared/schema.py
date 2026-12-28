"""Shared data contracts between script_gen, audio_gen, video_gen, and yt_pusher."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
from typing import Literal

LanguageCode = Literal["en", "hi", "te"]
VisualKind = Literal["source_video", "source_image", "data_card", "text_card"]


@dataclass
class AssetProvenance:
    """Copyright and attribution metadata verified before rendering."""

    source_url: str
    license_name: str  # e.g. "CC0", "CC-BY-4.0", "Pexels", "FairUse-Citation", "Original"
    attribution: str = ""
    verified: bool = False


@dataclass
class SegmentSpec:
    """One 4-6s balanced documentary beat in Nihar Explains style."""

    id: str
    chapter: str
    narration: str
    visual_kind: VisualKind
    headline: str = ""
    body_points: list[str] = field(default_factory=list)
    highlight_quote: str = ""
    sfx_cue: Literal["none", "whoosh", "click", "riser"] = "none"
    target_duration_sec: float = 5.0
    asset_path: str = ""
    provenance: AssetProvenance | None = None


@dataclass
class EpisodeSpec:
    """Full episode contract produced by script_gen and consumed downstream."""

    episode_id: str
    channel_key: str
    language: LanguageCode
    title: str
    description: str
    tags: list[str]
    bgm_mood: str = "investigative_ambient"
    privacy_status: Literal["public", "unlisted", "private"] = "public"
    segments: list[SegmentSpec] = field(default_factory=list)

    def to_json(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(self), indent=2, ensure_ascii=False), encoding="utf-8")

    @classmethod
    def from_json(cls, path: Path) -> "EpisodeSpec":
        raw = json.loads(path.read_text(encoding="utf-8"))
        segments: list[SegmentSpec] = []
        for s in raw.get("segments", []):
            prov_raw = s.pop("provenance", None)
            prov = AssetProvenance(**prov_raw) if prov_raw else None
            segments.append(SegmentSpec(**s, provenance=prov))
        raw["segments"] = segments
        return cls(**raw)


@dataclass
class TimedSegment:
    """Aligned timing produced by audio_gen for video_gen and SRT generation."""

    id: str
    start_sec: float
    end_sec: float
    narration: str
    audio_file: str
