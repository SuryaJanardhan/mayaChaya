"""Copyright & provenance verification before rendering assets."""

from __future__ import annotations

from shared.schema import AssetProvenance, SegmentSpec

SAFE_LICENSES = {
    "Original",
    "CC0",
    "CC-BY-4.0",
    "CC-BY-3.0",
    "Pexels",
    "Pixabay",
    "Wikimedia-PD",
    "FairUse-Citation",
}


def verify_segment_provenance(seg: SegmentSpec) -> tuple[bool, str]:
    """Return (is_safe, reason). Unverified external assets fall back to editorial cards."""
    if seg.visual_kind in {"data_card", "text_card"} and seg.provenance is None:
        return True, "editorial_card"

    prov: AssetProvenance | None = seg.provenance
    if prov is None:
        return False, "missing_provenance"
    if not prov.verified:
        return False, "provenance_not_verified"
    if prov.license_name not in SAFE_LICENSES:
        return False, f"disallowed_license:{prov.license_name}"
    return True, "ok"


def enforce_copyright_fallback(segments: list[SegmentSpec]) -> list[str]:
    """Downgrade unsafe external media to clean editorial data/text cards."""
    warnings: list[str] = []
    for seg in segments:
        ok, reason = verify_segment_provenance(seg)
        if not ok:
            warnings.append(f"{seg.id}: downgraded {seg.visual_kind} -> data_card ({reason})")
            seg.visual_kind = "data_card"
            seg.asset_path = ""
            seg.provenance = AssetProvenance(
                source_url="original://editorial-fallback",
                license_name="Original",
                verified=True,
            )
    return warnings
