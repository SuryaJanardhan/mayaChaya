#!/usr/bin/env python3
"""Pre-Flight Director & Asset Analyzer for mayaChaya Sheets 3-6 (#101-#300).

Eliminates render-time guesswork by auditing and pre-locking ALL 200 videos BEFORE
heavy rendering:
  1. Body/character rig audit (preset existence, scale, facing, opposing eyelines)
  2. Beat-by-beat movement & action choreography (explicit leftArm, rightArm, action, speaking)
  3. Collision-free prop placement relative to puppets[]
  4. Per-beat camera framing (zoom, originX, originY, panX, panY) & VFX anchors
  5. Script quality, title-wrap length, consecutive-set variety & Sanskrit pronunciation overrides
     (clean spelling stays in captions; optional tts_text guides Chatterbox!)

Outputs:
  - studio/src/epics/catalog/director_specs_{101_150,151_200,201_250,251_300}.json
  - docs/epics-200-preflight-audit.md
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STUDIO = ROOT / "studio"
CATALOG = STUDIO / "src/epics/catalog"

VALID_PRESETS = {
    "divine_blue",
    "royal_blue_archer",
    "guardian_gold",
    "prince_tan",
    "sage_elder",
    "woman_grace",
    "lakshmana_guard",
    "sita_grace",
    "ascetic_ash",
    "warrior_dark_bronze",
    "fierce_goddess",
    "child_devotee",
    "winged_messenger",
    "elder_queen",
    "bear_king",
    "mountain_spirit",
    "elephant_noble",
    "sacred_bull",
    "serpent_deity",
    "multi_head_king",
    "golden_mace_warrior",
    "white_elder_warrior",
    "royal_vanara_warrior",
    "blind_king_robe",
    "lion_deity",
    "fish_avatar",
    "tortoise_avatar",
    "boar_avatar",
    "goddess_white_saree",
    "goddess_prosperity",
    "creator_four_face",
    "bird_sage_winged",
}

VALID_SETS = {
    "palace_arch_night",
    "mountain_sunburst",
    "river_night",
    "forest_ashram",
    "battlefield_dusk",
    "ocean_shore",
    "golden_citadel",
    "celestial_cosmos",
    "banyan_village",
    "tree_grid_stage",
    "deep_ocean_surge",
    "ashoka_garden_night",
    "snow_himalaya_peak",
    "battle_chariot_field",
}

VALID_PROPS = {
    "bow_gold", "gada_gold", "trishul", "chakra_disc", "shankha_shell",
    "vel_spear", "sword_curved", "bansuri_flute",
    "diya_stand", "homa_fire", "lotus_pedestal", "kalash_pot",
    "scroll_granth", "royal_crown", "paduka_sandals", "banyan_tree",
    "floating_stone", "chariot_wheel",
}

VALID_VFX = {
    "petals", "sparks", "embers", "rain", "lightning", "rays",
    "glow_burst", "bow_snap", "water_ripples", "divine_aura_rings", "sand_drift",
}

BOW_PRESETS = {"royal_blue_archer", "prince_tan", "lakshmana_guard"}
CHILD_PRESETS = {"child_devotee"}

# Hyphen-FREE smooth phonetic hints ONLY for TTS audio (captions always keep exact clean spelling).
PHONETIC_OVERRIDES: list[tuple[str, str]] = [
    (r"\bHanuman\b", "Hanoomaan"),
    (r"\bJambavan\b", "Jaambavaan"),
    (r"\bMainaka\b", "Mainaaka"),
    (r"\bYudhishthira\b", "Yoodhishtheera"),
    (r"\bDhritarashtra\b", "Dhritaraashtra"),
    (r"\bDhrtarashtra\b", "Dhritaraashtra"),
    (r"\bGhatotkacha\b", "Ghatotkacha"),
    (r"\bDuryodhana\b", "Dooryodhana"),
    (r"\bDushasana\b", "Dooshaasana"),
    (r"\bKumbhakarna\b", "Koombhakarna"),
    (r"\bVibhishana\b", "Vibheeshana"),
    (r"\bShurpanakha\b", "Shoorpanakha"),
    (r"\bAshwatthama\b", "Ashwatthaama"),
    (r"\bJatayu\b", "Jataayu"),
    (r"\bAbhimanyu\b", "Abhimanyoo"),
    (r"\bPrahlada\b", "Prahlaada"),
    (r"\bNachiketa\b", "Nachiketa"),
    (r"\bMarkandeya\b", "Markandeya"),
    (r"\bBrihaspati\b", "Brihaspati"),
    (r"\bDhanvantari\b", "Dhanvantari"),
    (r"\bSugriva\b", "Soogreeva"),
    (r"\bDraupadi\b", "Drowpadi"),
    (r"\bKunti\b", "Koonti"),
    (r"\bBharata\b", "Bhaarata"),
    (r"\bShatrughna\b", "Shatrooghna"),
    (r"\bKarthikeya\b", "Kartikeya"),
    (r"\bMurugan\b", "Mooroogan"),
    (r"\bGanesha\b", "Ganesha"),
    (r"\bVishvamitra\b", "Vishvaamitra"),
    (r"\bParashurama\b", "Parashooraama"),
    (r"\bShabari\b", "Shabari"),
    (r"\bAhalya\b", "Ahalya"),
]


def apply_phonetic(text: str) -> tuple[str, list[str]]:
    out = text
    hits: list[str] = []
    for pat, repl in PHONETIC_OVERRIDES:
        if re.search(pat, out):
            word = pat.replace(r"\b", "")
            hits.append(word)
            out = re.sub(pat, repl, out)
    return out, hits


def pick_beat_choreography(preset: str, text: str, beat_idx: int, total: int, is_active: bool) -> dict:
    low = text.lower()
    has_grief = any(w in low for w in ("wept", "grief", "tears", "sorrow", "fell", "broken", "loss", "died", "dying", "trembl", "afraid", "fear", "doubt", "heavy"))
    has_bow = any(w in low for w in ("bow", "arrow", "aim", "shot", "string", "archery", "quiver", "gandiva", "pinaka"))
    has_divine = any(w in low for w in ("cosmic", "avatara", "universe", "radiance", "divine", "infinite", "blessed", "blessing", "grace", "light", "sun", "glow"))
    has_walk = any(w in low for w in ("walk", "cross", "leap", "journey", "left", "entered", "stepped", "came", "arrived", "path"))
    has_namaste = any(w in low for w in ("bow", "folded", "prayer", "pray", "honor", "respect", "humble", "devotion", "forgiveness", "remind", "quiet", "peace", "calm", "lesson", "remember", "thank"))

    if is_active:
        if beat_idx == total - 1:
            action = "bow_deep" if has_namaste else "idle"
            left_arm = "namaste" if has_namaste else "rest"
            right_arm = "namaste" if has_namaste else "speak"
        elif has_grief:
            action = "tremble_grief"
            left_arm = "rest"
            right_arm = "rest"
        elif has_bow and preset in BOW_PRESETS:
            action = "raise_bow" if beat_idx >= 1 else "lower_bow"
            left_arm = "rest"
            right_arm = "hold_bow"
        elif has_divine and preset in {"divine_blue", "fierce_goddess", "ascetic_ash"}:
            action = "avatara_rise"
            left_arm = "rest"
            right_arm = "speak"
        elif has_walk and beat_idx == 1:
            action = "walk_right"
            left_arm = "rest"
            right_arm = "speak"
        else:
            action = "idle"
            left_arm = "rest"
            right_arm = "speak"
    else:
        action = "bow_deep" if (beat_idx == total - 1 and has_namaste) else "idle"
        left_arm = "namaste" if (beat_idx == 0 or beat_idx == total - 1 or has_namaste) else "rest"
        right_arm = "hold_staff" if preset == "guardian_gold" else ("hold_bow" if preset in BOW_PRESETS else "rest")

    return {"leftArm": left_arm, "rightArm": right_arm, "action": action}


def pick_beat_camera(beat_idx: int, total: int, active_x: int, has_divine: bool) -> dict:
    origin_x = 50 if abs(active_x - 360) < 40 else (36 if active_x < 360 else 64)
    if beat_idx == 0:
        return {"zoom": 1.0, "originX": 50, "originY": 56, "panX": 0, "panY": -8}
    if beat_idx == total - 1:
        return {"zoom": 1.06, "originX": 50, "originY": 56, "panX": 0, "panY": -10}
    if beat_idx == 1:
        return {"zoom": 1.16 if not has_divine else 1.12, "originX": origin_x, "originY": 58, "panX": -8 if active_x < 360 else 8, "panY": -4}
    return {"zoom": 1.22, "originX": origin_x, "originY": 57, "panX": 6 if active_x < 360 else -6, "panY": -6}


def place_props_collision_free(prop_ids: list[str], char_xs: list[int]) -> list[dict]:
    # Ground-safe slots that avoid overlapping character torsos & captions (y<=890 keeps clear of bottom scrim).
    if len(char_xs) == 1:
        slots = [(140, 868, 0.92), (580, 868, 0.92), (105, 760, 0.78), (615, 760, 0.78)]
    elif len(char_xs) == 2:
        slots = [(92, 872, 0.88), (628, 872, 0.88), (360, 892, 0.76), (360, 775, 0.72)]
    else:
        slots = [(72, 876, 0.78), (648, 876, 0.78), (262, 898, 0.68), (458, 898, 0.68)]

    out = []
    for i, pid in enumerate(prop_ids[:4]):
        sx, sy, sc = slots[i]
        # Background-scale items like banyan_tree anchor higher and behind characters
        if pid == "banyan_tree":
            sx, sy, sc = (360 if len(char_xs) != 2 else 360, 745, 1.05)
        elif pid == "floating_stone":
            sx, sy, sc = (slots[i][0], 812, 0.82)
        elif pid == "lotus_pedestal":
            sx, sy, sc = (char_xs[0], 902, 0.90)
        elif pid == "chariot_wheel":
            sx, sy, sc = (slots[i][0], 865, 0.85)
        out.append({"id": pid, "x": sx, "y": sy, "scale": sc})
    return out


def anchor_vfx(vfx_ids: list[str], set_id: str, aura_x: int) -> list[dict]:
    out = []
    for v in vfx_ids:
        item: dict = {"type": v, "intensity": 0.72}
        if v == "rays":
            item["x"] = 360
            item["y"] = 430 if set_id in {"ocean_shore", "river_night", "celestial_cosmos"} else 380
        elif v == "water_ripples":
            item["x"] = 360
            item["y"] = 665 if set_id == "ocean_shore" else 710
        elif v == "divine_aura_rings":
            item["x"] = aura_x
            item["y"] = 720
        elif v in {"glow_burst", "bow_snap"}:
            item["x"] = aura_x
            item["y"] = 700
            item["atFrame"] = 14
        out.append(item)
    return out


def analyze_sheet(sheet: int, fname: str, bucket: str) -> dict:
    data = json.loads((CATALOG / fname).read_text(encoding="utf-8"))
    entries = data["scripts"]

    errors: list[str] = []
    warnings: list[str] = []
    phonetic_hits = Counter()
    action_counts = Counter()
    set_counts = Counter()
    long_titles = 0
    same_set_pairs = 0
    prev_set = None

    director_entries = []
    for e in entries:
        sid = e["id"]
        set_id = e["set"]
        chars = e["characters"]
        props = e.get("props", [])
        vfx = e.get("vfx", [])
        tags = e.get("nameTags", [])
        dialogues = e["dialogues"]

        if set_id not in VALID_SETS:
            errors.append(f"#{sid}: invalid set '{set_id}'")
        if set_id == prev_set:
            same_set_pairs += 1
            warnings.append(f"#{sid}: repeats previous set '{set_id}'")
        prev_set = set_id
        set_counts[set_id] += 1

        for c in chars:
            if c not in VALID_PRESETS:
                errors.append(f"#{sid}: invalid preset '{c}'")
        for p in props:
            if p not in VALID_PROPS:
                errors.append(f"#{sid}: invalid prop '{p}'")
        for v in vfx:
            if v not in VALID_VFX:
                errors.append(f"#{sid}: invalid vfx '{v}'")

        if len(e["title"]) > 32:
            long_titles += 1
            warnings.append(f"#{sid}: title {len(e['title'])} chars ('{e['title']}') — verify 2-line wrap")
        if len(dialogues) < 3 or len(dialogues) > 5:
            warnings.append(f"#{sid}: unusual beat count {len(dialogues)}")
        if len(tags) > len(chars):
            warnings.append(f"#{sid}: more nameTags ({len(tags)}) than characters ({len(chars)})")

        xs = [360] if len(chars) == 1 else ([220, 500] if len(chars) == 2 else [165, 360, 555])
        base_scale = 1.08 if len(chars) <= 2 else 0.98
        placed_props = place_props_collision_free(props, xs)

        beats = []
        for bi, text in enumerate(dialogues):
            tts_text, hits = apply_phonetic(text)
            for h in hits:
                phonetic_hits[h] += 1

            active_idx = bi % len(chars)
            aura_x = xs[active_idx]
            has_divine = any(w in text.lower() for w in ("cosmic", "avatara", "divine", "radiance", "universe", "infinite", "blessed"))

            puppets = []
            for ci, preset in enumerate(chars[:3]):
                is_act = ci == active_idx
                ch = pick_beat_choreography(preset, text, bi, len(dialogues), is_act)
                action_counts[ch["action"]] += 1
                scale = round(base_scale * (0.84 if preset in CHILD_PRESETS else 1.0), 3)
                pup = {
                    "preset": preset,
                    "x": xs[ci],
                    "y": 890,
                    "scale": scale,
                    "facing": "right" if xs[ci] < 340 else ("left" if xs[ci] > 380 else "front"),
                    "leftArm": ch["leftArm"],
                    "rightArm": ch["rightArm"],
                    "speaking": is_act,
                    "action": ch["action"],
                }
                if bi == 0 and ci < len(tags):
                    pup["nameTag"] = tags[ci]
                puppets.append(pup)

            beats.append({
                "id": f"b{bi+1}",
                "set": set_id,
                "text": text,
                **({"tts_text": tts_text} if tts_text != text else {}),
                "auraAtX": aura_x,
                "camera": pick_beat_camera(bi, len(dialogues), aura_x, has_divine),
                "puppets": puppets,
                "props": placed_props,
                "vfx": anchor_vfx(vfx, set_id, aura_x),
            })

        director_entries.append({
            "id": sid,
            "sheet": sheet,
            "bucket": bucket,
            "series": e["series"],
            "arc": e.get("arc", ""),
            "title": e["title"],
            "subtitle": e["subtitle"],
            "partBadge": e.get("partBadge", ""),
            "audio": e["audio"],
            "beats": beats,
        })

    out_name = fname.replace("scripts_", "director_specs_")
    out_path = CATALOG / out_name
    out_path.write_text(
        json.dumps({"version": 1, "sheet": sheet, "bucket": bucket, "total": len(director_entries), "specs": director_entries}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    return {
        "sheet": sheet,
        "count": len(entries),
        "errors": errors,
        "warnings": warnings,
        "long_titles": long_titles,
        "same_set_pairs": same_set_pairs,
        "phonetic_hits": phonetic_hits,
        "action_counts": action_counts,
        "set_counts": set_counts,
        "spec_file": out_path.name,
    }


def main() -> None:
    specs = [
        (3, "scripts_101_150.json", "mayachaya-shorts-s3"),
        (4, "scripts_151_200.json", "mayachaya-shorts-s4"),
        (5, "scripts_201_250.json", "mayachaya-shorts-s5"),
        (6, "scripts_251_300.json", "mayachaya-shorts-s6"),
    ]
    results = [analyze_sheet(s, f, b) for s, f, b in specs]

    total_err = sum(len(r["errors"]) for r in results)
    total_warn = sum(len(r["warnings"]) for r in results)
    all_phon = Counter()
    all_actions = Counter()
    for r in results:
        all_phon.update(r["phonetic_hits"])
        all_actions.update(r["action_counts"])

    lines = [
        "# Epics #101–#300 Pre-Flight Director & Asset Audit",
        "",
        "Pre-analyzed BEFORE heavy rendering so `build_batch_200.py` makes **zero render-time judgments**.",
        "",
        f"- **Total videos audited:** {sum(r['count'] for r in results)}",
        f"- **Hard errors (invalid set/preset/prop/vfx):** **{total_err}**",
        f"- **Warnings (title wrap / consecutive set repeats):** {total_warn}",
        f"- **Pronunciation overrides locked (`tts_text` vs clean caption `text`):** {sum(all_phon.values())} hits across {len(all_phon)} Sanskrit names",
        "",
        "## Per-Sheet Readiness",
        "",
        "| Sheet | Videos | Hard Errors | Long Titles (>32c) | Repeat Set Pairs | Locked Spec File | Status |",
        "| --- | ---: | ---: | ---: | ---: | --- | --- |",
    ]
    for r in results:
        status = "PASS" if not r["errors"] else "FIX"
        lines.append(f"| Sheet {r['sheet']} | {r['count']} | {len(r['errors'])} | {r['long_titles']} | {r['same_set_pairs']} | `studio/src/epics/catalog/{r['spec_file']}` | **{status}** |")

    lines += [
        "",
        "## Pre-Locked Beat Choreography (Action Distribution)",
        "",
        "| Action | Beat-Puppet Instances |",
        "| --- | ---: |",
    ]
    for act, cnt in all_actions.most_common():
        lines.append(f"| `{act}` | {cnt} |")

    lines += [
        "",
        "## Top Sanskrit Pronunciation Overrides (`tts_text` only)",
        "",
        "Clean spellings stay unchanged in captions (`text`); phonetic hints guide Chatterbox audio (`tts_text`).",
        "",
        "| Name | Occurrences |",
        "| --- | ---: |",
    ]
    for name, cnt in all_phon.most_common(20):
        lines.append(f"| `{name}` | {cnt} |")

    if total_err:
        lines += ["", "## Hard Errors", ""]
        for r in results:
            for er in r["errors"]:
                lines.append(f"- Sheet {r['sheet']}: {er}")

    lines += [
        "",
        "## Sample Warnings (First 15)",
        "",
    ]
    shown = 0
    for r in results:
        for w in r["warnings"]:
            if shown >= 15:
                break
            lines.append(f"- Sheet {r['sheet']}: {w}")
            shown += 1

    doc = ROOT / "docs/epics-200-preflight-audit.md"
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"PREFLIGHT_DONE total={sum(r['count'] for r in results)} errors={total_err} warnings={total_warn} phonetic_hits={sum(all_phon.values())}")
    for r in results:
        print(f"  Sheet {r['sheet']}: count={r['count']} err={len(r['errors'])} long_title={r['long_titles']} repeat_set={r['same_set_pairs']} -> {r['spec_file']}")


if __name__ == "__main__":
    main()
