#!/usr/bin/env python3
"""Remap all 200 catalog scripts (#101-#300) to the 31 distinct character rigs & 14 sets.

Eliminates every generic mismatch (bear king -> bear_king, golden mountain -> mountain_spirit,
elephant -> elephant_noble, bull -> sacred_bull, Ravana -> multi_head_king, blind king ->
blind_king_robe, avatars -> fish/tortoise/boar/lion, goddesses -> white/prosperity, etc.).
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

CAT = Path(__file__).resolve().parents[1] / "src/epics/catalog"

TAG_TO_PRESET = {
    "JAMBAVAN": "bear_king",
    "MAINAKA": "mountain_spirit",
    "VINDHYA": "mountain_spirit",
    "GAJENDRA": "elephant_noble",
    "NANDI": "sacred_bull",
    "SURASA": "serpent_deity",
    "NAHUSHA": "serpent_deity",
    "RAVANA": "multi_head_king",
    "BHIMA": "golden_mace_warrior",
    "DURYODHANA": "golden_mace_warrior",
    "KUMBHAKARNA": "golden_mace_warrior",
    "BHISHMA": "white_elder_warrior",
    "DRONA": "white_elder_warrior",
    "SHANTANU": "white_elder_warrior",
    "SUGRIVA": "royal_vanara_warrior",
    "ANGADA": "royal_vanara_warrior",
    "DHRITARASHTRA": "blind_king_robe",
    "JANAKA": "blind_king_robe",
    "YAYATI": "blind_king_robe",
    "NARASIMHA": "lion_deity",
    "MATSYA": "fish_avatar",
    "KURMA": "tortoise_avatar",
    "VARAHA": "boar_avatar",
    "SARASWATI": "goddess_white_saree",
    "GANGA": "goddess_white_saree",
    "LAKSHMI": "goddess_prosperity",
    "PARVATI": "goddess_prosperity",
    "RUKMINI": "goddess_prosperity",
    "BRAHMA": "creator_four_face",
    "JATAYU": "bird_sage_winged",
    "SAMPATI": "bird_sage_winged",
    "HAMSA": "bird_sage_winged",
    "ARUNA": "bird_sage_winged",
    "KRISHNA": "divine_blue",
    "RAMA": "royal_blue_archer",
    "HANUMAN": "guardian_gold",
    "LAKSHMANA": "lakshmana_guard",
    "SITA": "woman_grace",
}

def pick_set(entry: dict) -> str:
    sid = int(entry["id"])
    title = (entry.get("title", "") + " " + entry.get("arc", "")).lower()
    tags = {t.upper() for t in entry.get("nameTags", [])}
    if sid == 102 or any(w in title for w in ("waves", "midway", "churning", "ocean", "matsya", "kurma")):
        if entry["set"] == "ocean_shore" and sid != 101:
            return "deep_ocean_surge"
    if sid == 105 or "ashoka" in title:
        return "ashoka_garden_night"
    if sid == 175 or any(w in title for w in ("snow", "himalaya", "kailash", "clouds and snow")):
        return "snow_himalaya_peak"
    if entry["set"] == "battlefield_dusk" and ("chariot" in title or "KURUKSHETRA" in title.upper() or "ARJUNA" in tags):
        return "battle_chariot_field"
    return entry["set"]

def main() -> None:
    char_changes = 0
    set_changes = 0
    preset_totals = Counter()
    set_totals = Counter()

    for fn in ("scripts_101_150.json", "scripts_151_200.json", "scripts_201_250.json", "scripts_251_300.json"):
        p = CAT / fn
        data = json.loads(p.read_text(encoding="utf-8"))
        for e in data["scripts"]:
            tags = e.get("nameTags", [])
            new_chars = []
            for i, c in enumerate(e["characters"]):
                t = tags[i].upper().strip() if i < len(tags) else ""
                mapped = TAG_TO_PRESET.get(t, c)
                if mapped != c:
                    char_changes += 1
                new_chars.append(mapped)
                preset_totals[mapped] += 1
            e["characters"] = new_chars

            new_set = pick_set(e)
            if new_set != e["set"]:
                set_changes += 1
            e["set"] = new_set
            set_totals[new_set] += 1

        p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"REMAP_DONE char_changes={char_changes} set_changes={set_changes} unique_presets={len(preset_totals)} unique_sets={len(set_totals)}")

if __name__ == "__main__":
    main()
