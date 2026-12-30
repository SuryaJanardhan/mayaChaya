# Epics #101–#300 Pre-Flight Director & Asset Audit

Pre-analyzed BEFORE heavy rendering so `build_batch_200.py` makes **zero render-time judgments**.

- **Total videos audited:** 200
- **Hard errors (invalid set/preset/prop/vfx):** **0**
- **Warnings (title wrap / consecutive set repeats):** 150
- **Pronunciation overrides locked (`tts_text` vs clean caption `text`):** 50 hits across 22 Sanskrit names

## Per-Sheet Readiness

| Sheet | Videos | Hard Errors | Long Titles (>32c) | Repeat Set Pairs | Locked Spec File | Status |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| Sheet 3 | 50 | 0 | 25 | 8 | `studio/src/epics/catalog/director_specs_101_150.json` | **PASS** |
| Sheet 4 | 50 | 0 | 33 | 10 | `studio/src/epics/catalog/director_specs_151_200.json` | **PASS** |
| Sheet 5 | 50 | 0 | 40 | 3 | `studio/src/epics/catalog/director_specs_201_250.json` | **PASS** |
| Sheet 6 | 50 | 0 | 19 | 12 | `studio/src/epics/catalog/director_specs_251_300.json` | **PASS** |

## Pre-Locked Beat Choreography (Action Distribution)

| Action | Beat-Puppet Instances |
| --- | ---: |
| `idle` | 1376 |
| `bow_deep` | 110 |
| `tremble_grief` | 62 |
| `walk_right` | 25 |
| `avatara_rise` | 17 |
| `raise_bow` | 6 |
| `lower_bow` | 4 |

## Top Sanskrit Pronunciation Overrides (`tts_text` only)

Clean spellings stay unchanged in captions (`text`); phonetic hints guide Chatterbox audio (`tts_text`).

| Name | Occurrences |
| --- | ---: |
| `Hanuman` | 18 |
| `Vibhishana` | 5 |
| `Bharata` | 4 |
| `Yudhishthira` | 2 |
| `Draupadi` | 2 |
| `Kunti` | 2 |
| `Parashurama` | 2 |
| `Jambavan` | 1 |
| `Mainaka` | 1 |
| `Shabari` | 1 |
| `Sugriva` | 1 |
| `Kumbhakarna` | 1 |
| `Jatayu` | 1 |
| `Nachiketa` | 1 |
| `Abhimanyu` | 1 |
| `Prahlada` | 1 |
| `Dhanvantari` | 1 |
| `Markandeya` | 1 |
| `Dhritarashtra` | 1 |
| `Shatrughna` | 1 |

## Sample Warnings (First 15)

- Sheet 3: #107: title 34 chars ('The Broken Friendship of Two Kings') — verify 2-line wrap
- Sheet 3: #110: title 36 chars ('The Wings That Returned at the Shore') — verify 2-line wrap
- Sheet 3: #112: repeats previous set 'golden_citadel'
- Sheet 3: #112: title 33 chars ('Walking Away From a Golden Palace') — verify 2-line wrap
- Sheet 3: #114: repeats previous set 'ocean_shore'
- Sheet 3: #117: repeats previous set 'golden_citadel'
- Sheet 3: #118: repeats previous set 'golden_citadel'
- Sheet 3: #118: title 37 chars ('The Messenger Who Burned No Innocents') — verify 2-line wrap
- Sheet 3: #119: repeats previous set 'golden_citadel'
- Sheet 3: #120: title 34 chars ('The Morning Before the Final Arrow') — verify 2-line wrap
- Sheet 3: #124: repeats previous set 'palace_arch_night'
- Sheet 3: #125: repeats previous set 'palace_arch_night'
- Sheet 3: #126: title 34 chars ('The Sage Who Forgave His Own Curse') — verify 2-line wrap
- Sheet 3: #127: title 41 chars ('Why Jatayu Chose a Battle He Couldn't Win') — verify 2-line wrap
- Sheet 3: #128: title 39 chars ('The Brother Who Slept in a Palace Alone') — verify 2-line wrap
