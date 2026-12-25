#!/usr/bin/env python3
"""
Generate 100 clean, per-video social post manifests (studio/posts/001.json .. 100.json)
from Sheet 1 (scripts_50.json) and Sheet 2 (scripts_50_v2.json).

Each file holds:
- Human-like varied hook, YouTube title/description/tags, Instagram caption/hashtags
- Supabase video URL slot (filled once uploaded to Storage)
- Independent publish tracking for YouTube Shorts & Instagram Reels
- Preserves existing publish state if re-run!
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CAT_1 = ROOT / "studio/src/epics/catalog/scripts_50.json"
CAT_2 = ROOT / "studio/src/epics/catalog/scripts_50_v2.json"
POSTS_DIR = ROOT / "studio/posts"

# Rotated natural openings & closings so captions feel human, never copy-pasted spam
OPENERS = [
    "Most people skip this moment.",
    "This tiny scene stays with you.",
    "Funny how quietly the best lessons arrive.",
    "Every time I revisit this one, it hits differently.",
    "Still thinking about this story today.",
    "A quick pause in the middle of a noisy day.",
    "Not a war story — a heart story.",
    "You probably heard the epic, not this detail.",
    "One calm moment from a very loud age.",
    "Worth 40 seconds of your time today.",
]

CLOSERS_YT = [
    "What part stayed with you most? Let me know in the comments.",
    "Have you heard this version growing up? Drop a note below.",
    "Which story should we animate next? Tell me below.",
    "If this made you pause for a second, share it with someone who'd appreciate it.",
    "Simple line, deep meaning. Curious how you read it.",
]

CLOSERS_IG = [
    "Save this for a quiet minute later. Which story next?",
    "Send this to the one friend who loves these stories.",
    "What's your take on this moment? Drop it below.",
    "Quiet reminder for today. Save it if it resonated.",
    "Heard this growing up, or new to you? Tell me below.",
]

SERIES_TAGS = {
    "Ramayana": ["#Ramayana", "#UntoldRamayana", "#Rama", "#Hanuman", "#Sita"],
    "Mahabharata": ["#Mahabharata", "#UntoldMahabharata", "#Krishna", "#Arjuna", "#Karna"],
    "Puranas": ["#Puranas", "#IndianMythology", "#AncientWisdom", "#HinduStories", "#Shiva"],
}

BASE_TAGS = ["#IndianEpics", "#Storytelling", "#Animation", "#Kathputli", "#DailyWisdom"]


def load_all_scripts() -> list[dict]:
    s1 = json.loads(CAT_1.read_text(encoding="utf-8"))["scripts"]
    s2 = json.loads(CAT_2.read_text(encoding="utf-8"))["scripts"]
    combined = s1 + s2
    assert len(combined) == 100, f"Expected 100 scripts, got {len(combined)}"
    return combined


def build_manifest(s: dict, idx: int) -> dict:
    pid = f"{int(s['id']):03d}"
    series = s["series"]
    title = s["title"].strip()
    hook = s["hook"].strip()
    catch = s["catch"].strip()
    opener = OPENERS[idx % len(OPENERS)]
    closer_yt = CLOSERS_YT[idx % len(CLOSERS_YT)]
    closer_ig = CLOSERS_IG[(idx + 2) % len(CLOSERS_IG)]

    series_tags = SERIES_TAGS.get(series, ["#IndianEpics"])
    yt_tags_list = [t.lstrip("#") for t in (series_tags + BASE_TAGS + ["#Shorts"])]
    ig_hashtags = " ".join(series_tags + BASE_TAGS[:4] + ["#Reels", "#Explore"])

    yt_title = f"{title} | {series}"
    if len(yt_title) < 88:
        yt_title = f"{yt_title} #Shorts"
    if len(yt_title) > 100:
        yt_title = yt_title[:97].rstrip() + "..."

    yt_description = (
        f"{hook}\n\n"
        f"{catch}\n\n"
        f"{closer_yt}\n\n"
        f"—\n"
        f"Original 2D Kathputli-style animation crafted in-house for mayaChaya.\n"
        f"Series: {series} · Episode {pid}/100\n"
        f"Audio: Locally synthesized narration + original/public-domain ambient music.\n\n"
        f"{' '.join(series_tags + ['#Shorts', '#IndianEpics', '#Mythology'])}"
    )

    ig_caption = (
        f"{opener}\n\n"
        f"{hook}\n\n"
        f"{catch}\n\n"
        f"{closer_ig}\n\n"
        f"{ig_hashtags}"
    )

    bucket_hint = "mayachaya-sheet1" if int(s["id"]) <= 50 else "mayachaya-sheet2"
    filename_hint = Path(s["local_render"]).name if s.get("local_render") else f"epic-short-{int(s['id']):02d}.mp4"

    return {
        "id": pid,
        "script_id": s["id"],
        "sheet": 1 if int(s["id"]) <= 50 else 2,
        "series": series,
        "title": title,
        "subtitle": s.get("subtitle", f"Untold {series}"),
        "hook": hook,
        "catch": catch,
        "local_render": s.get("local_render"),
        "storage": {
            "provider": "supabase",
            "bucket": bucket_hint,
            "object_path": filename_hint,
            "video_url": None,
        },
        "youtube": {
            "title": yt_title,
            "description": yt_description,
            "tags": yt_tags_list,
            "category_id": "24",
            "privacy": "public",
            "status": "pending",
            "video_id": None,
            "url": None,
            "posted_at": None,
        },
        "instagram": {
            "caption": ig_caption,
            "share_to_feed": True,
            "status": "pending",
            "media_id": None,
            "url": None,
            "posted_at": None,
        },
        "ready_to_post": False,
        "scheduled_slot": ["morning", "afternoon", "evening"][idx % 3],
        "notes": "",
    }


def main() -> None:
    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    scripts = load_all_scripts()
    written = 0
    preserved = 0

    for idx, s in enumerate(scripts):
        pid = f"{int(s['id']):03d}"
        out = POSTS_DIR / f"{pid}.json"
        fresh = build_manifest(s, idx)

        if out.exists():
            old = json.loads(out.read_text(encoding="utf-8"))
            # Preserve live publish state & filled Supabase URLs
            if old.get("storage", {}).get("video_url"):
                fresh["storage"] = old["storage"]
            for plat in ("youtube", "instagram"):
                if old.get(plat, {}).get("status") == "posted":
                    fresh[plat] = old[plat]
                    preserved += 1
            if "ready_to_post" in old:
                fresh["ready_to_post"] = old["ready_to_post"]
            if old.get("notes"):
                fresh["notes"] = old["notes"]

        out.write_text(json.dumps(fresh, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        written += 1

    print(f"OK: wrote {written} manifests in {POSTS_DIR} (preserved {preserved} posted platform states)")


if __name__ == "__main__":
    main()
