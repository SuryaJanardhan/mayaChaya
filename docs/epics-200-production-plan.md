# mayaChaya 200-Video Production Plan & Asset Bible (`#101–#300`)

This document is the **single pre-production reference** for scaling `mayaChaya` from `#100` to **`#300` unique, non-repetitive Shorts** (**67 additional days** at `3/day`, `08:00 / 14:00 / 20:00 IST`) — covering **characters, environments, weapons, props/surroundings, VFX, audio reference, captions, and anti-repetition rules** *before* rendering starts.

> **Status:** Planning & asset specification complete. Deduplicated against all `100` existing titles in `scripts_50.json` (`#01–#50`) and `scripts_50_v2.json` (`#51–#100`).

---

## 1. Existing Reusable Asset Inventory (Verified on `main`)

### Characters (`PuppetFigure.tsx`)
| Preset | Role / Visual | Notes |
| --- | --- | --- |
| `divine_blue` | Krishna / Vishnu / cosmic deity (blue skin, peacock feather, 4-arm `avatara` mode) | Supports `avatara_rise` + chakra/shankha |
| `royal_blue_archer` | Rama (blue skin, no plume, bow & quiver) | Ready |
| `guardian_gold` | Hanuman / devoted guardian (tail, gada/namaste) | Ready |
| `prince_tan` | Arjuna / Yudhishthira / warrior prince | Ready |
| `sage_elder` | Rishi / Drona / Bhishma / Vasishtha / Vidura (white hair/beard, staff) | Ready |
| `woman_grace` | Sita / Draupadi / Kunti / Gandhari / Savitri / Devi (feminine saree rig) | `sita_grace` kept as alias |
| `lakshmana_guard` | Lakshmana / loyal warrior companion | Ready |

**Existing Arm Poses:** `rest`, `speak`, `hold_staff`, `hold_bow`, `namaste`  
**Existing Actions:** `idle`, `lower_bow`, `raise_bow`, `bow_deep`, `tremble_grief`, `avatara_rise`, `walk_right`, `walk_left`

### Environments / Sets (`EpicShortEngine.tsx` / `PalaceSet.tsx` / `EpicSets.tsx`)
| Set ID | Mood & Elements |
| --- | --- |
| `palace_arch_night` | Royal court, glowing arch, lowered moon window, carpet runner, gold trim, diyas (layout v2) |
| `mountain_sunburst` | High peaks, crescent moon, golden rays (Kurukshetra / Himalayas) |
| `river_night` | Moonlit riverfront, floating diyas, temple spires, starry sky |
| `forest_ashram` | Hermitage trees, warm firelight, peaceful sage setting |
| `battlefield_dusk` | Amber dusk horizon, dusty earth, silhouette banners |
| `ocean_shore` | Moonlit waves, coastal horizon, night sky (Rama Setu / Samudra Manthan) |

### VFX (`EpicVfx.tsx`)
`petals`, `sparks`, `embers`, `rain`, `lightning`, `rays`, `glow_burst`, `bow_snap` (+ screen shake)

---

## 2. New Reusable Assets to Build Once (Powers All 200 Videos)

> Keep all new assets **100% generic** (no story-specific names) so every batch (`#101–#300`) reuses them cleanly.

### A. 6 New Generic Character Presets (for `PuppetFigure.tsx`)
| New Preset | Visual Profile | Covers |
| --- | --- | --- |
| `ascetic_ash` | Pale ash-toned body, matted hair crown, crescent accent, tiger-skin drape, calm smile | Shiva, rishis, Markandeya, Daksha scenes |
| `warrior_dark_bronze` | Deep bronze armor, shoulder pauldrons, crimson sash, regal crown | Ravana, Duryodhana, Karna, Bhima, Kumbhakarna, Mahishasura |
| `fierce_goddess` | Crimson-gold saree, crown, golden halo ring, 4-arm optional | Durga, Kali, Shakti, Lakshmi, Saraswati |
| `child_devotee` | Smaller `0.78×` child proportions, soft gold dhoti, bright curious eyes | Young Hanuman, Prahlada, Dhruva, Nachiketa, Lava, Kusha, Abhimanyu |
| `winged_messenger` | Ochre-amber feathers/wings behind shoulders, golden beak-crown accent | Garuda, Jatayu, Sampati |
| `elder_queen` | Silver-streaked saree, gold shawl, gentle posture, optional blindfold prop | Kunti, Gandhari, Shabari, Mandodari, Satyavati |

### B. 4 New Environments / Sets (for `EpicSets.tsx`)
| New Set ID | Mood & Use Cases |
| --- | --- |
| `golden_citadel` | Warm brass spires, towering arches, glowing lanterns (Lanka, Hastinapura, Dwarka, Swarga) |
| `celestial_cosmos` | Deep indigo nebula, concentric golden mandala rings, floating stars (Dashavatara, cosmic myths, 4 Yugas, 14 Lokas) |
| `banyan_village` | Sacred banyan canopy, hanging roots, earthen lamp niche, village courtyard ("Why We Do This Today" & Vidura/Gita wisdom) |
| `tree_grid_stage` | Clean dark-gold theater backdrop with golden connector lines & portrait nodes (**Family Trees / Timelines / Comparisons** — Frame & Falls's top viral format!) |

### C. 8 Weapons & Sacred Attributes (`StudioProps.tsx` — attachable to hand anchor!)
| Prop ID | Visual | Hand Anchor / Usage |
| --- | --- | --- |
| `bow_gold` | Existing curved bow + arrow quiver | Rama, Arjuna, Karna, Ekalavya, Lava/Kusha |
| `gada_gold` | Ornate brass mace | Hanuman, Bhima, Duryodhana |
| `trishul` | Silver-gold trident | Shiva, Durga |
| `chakra_disc` | Spinning golden solar disc | Krishna / Vishnu / Avatara |
| `shankha_shell` | Ivory conch with gold rim | Krishna, Bhishma, cultural explainers |
| `vel_spear` | Leaf-tipped golden lance | Kartikeya / Murugan, warriors |
| `sword_curved` | Royal talwar/khanda blade | Ravana, guards, royal vows |
| `bansuri_flute` | Bamboo flute with gold bands | Krishna, calm wisdom Shorts |

### D. 10 Storytelling Items & Surroundings (Placeable on stage!)
| Item ID | Visual | Stories Unlocked |
| --- | --- | --- |
| `diya_stand` | Standing brass oil lamp with gentle animated flame | Every temple, palace, Diwali & night scene |
| `homa_fire` | Sacred stepped square fire pit with rising embers | Yajnas, vows, marriage, curses |
| `lotus_pedestal` | Layered pink/gold lotus seat | Lakshmi, Saraswati, Brahma, avatars |
| `kalash_pot` | Brass vessel + mango leaves + coconut | Rituals, Samudra Manthan, origins |
| `scroll_granth` | Glowing palm-leaf manuscript / open scroll | Gita, Vidura Niti, wisdom hooks |
| `royal_crown` | Floating/resting golden mukuta on cushion | Exile, Bharata's choice, throne vows |
| `paduka_sandals` | Resting royal wooden sandals with soft aura | Bharata ruling Ayodhya |
| `banyan_tree` | Layered foreground framing tree with swinging roots | Ashram, village, quiet wisdom |
| `floating_stone` | Carved glowing bridge stone on waves | Rama Setu / devotion stories |
| `chariot_wheel` | Partial golden spoked wheel resting on earth | Kurukshetra, Karna, Arjuna dialogues |

### E. 3 New Lightweight VFX + 2 Framing Upgrades
- **New VFX:** `water_ripples` (concentric glowing waves), `divine_aura_rings` (slow rotating mandala behind deity), `sand_drift` (warm desert/battlefield breeze).
- **Framing upgrades (from Frame & Falls analysis):**
  1. **`PART N/5` badge** pill on multi-part story arcs (drives binge-watching).
  2. **1.5s character-name callout** (`RAMA`, `KARNA`, `VIDURA`, `JATAYU`) floating softly above a puppet on first entry.

---

## 3. Fixed Audio, Caption & Upload Standard (Applies to All 200 Videos)

| Layer | Locked Standard |
| --- | --- |
| **Voice engine** | `ChatterboxMultilingualTTS` (`language_id="en"`, `exaggeration=0.46`, `cfg_weight=0.50`, `temperature=0.68`, `repetition_penalty=1.8`, auto-retry at `temp=0.55` on runaway/short clips) |
| **Voice reference** | `dreams-base-ref-24k.wav` (exact Sheet 1 parity) |
| **BGM** | `bansuri-e-bass-pd.ogg` (public-domain, `bgm_offset = (id * 9) % 72`, `highpass=f=80`, `equalizer=f=2200:t=q:w=1.2:g=-3.0`, `volume=0.38`, fade in `1.2s` / out `2.4s`) |
| **Loudness** | `loudnorm=I=-15.5:TP=-1.5:LRA=9`, stereo `48 kHz`, `192 kbps` |
| **Captions** | Fixed `ShortsCaptions.tsx` (`e9dc640`): single-line 4-word gold pill, **returns `null` when `activeIndex < 0`** (zero post-speech replay!) |
| **Title card** | Word-boundary wrap (`max 20 chars/line`), never clips or touches moon window |
| **Export** | `1080×1920` (`9:16`), `30 fps`, H.264 `yuv420p`, `CRF 16`, `-movflags +faststart` |
| **Metadata** | **0 hashtags** anywhere (`tags: []`); **IG:** ONLY clean ~20-word caption; **YT:** clean title (`Title \| Series`) + ~20-word caption + 1-line no-copyright disclosure; `license: "youtube"`, `containsSyntheticMedia: false` |
| **Storage** | One private Supabase bucket per 50: `mayachaya-shorts-s3` (`#101–#150`), `s4` (`#151–#200`), `s5` (`#201–#250`), `s6` (`#251–#300`) |

---

## 4. Anti-Repetition Rules (Enforced by Generator Script)
1. **Global dedupe:** Reject any candidate title or motif matching `#01–#100` (exact or keyword-overlap check).
2. **No back-to-back repeats:** Two consecutive IDs never share the same `set`, `lead character`, or opening hook pattern.
3. **Pacing rhythm:** Alternate standalone stories → `PART N/5` mini-arcs → visual explainers / family trees → timeless wisdom lessons.
4. **Target length:** `30–45s` for stories/wisdom, `55–65s` for flagship `PART 1` / Family Tree episodes.
5. **Gatekeeper check:** Audit contact sheet + tail frame (`duration - 1.2s`) + actual audio via `read_file` on every batch of 10 before uploading.

---

## 5. Complete 4-Batch Blueprint (`#101–#300`)

- **Sheet 3 (`#101–#150`) — *Hidden Ramayana & Hanuman Chronological Arcs*** (`50` videos, full spec table below!)
- **Sheet 4 (`#151–#200`) — *Untold Mahabharata: Vows, Curses & Quiet Moments***
  - Arcs (`PART 1–5`): *Karna's Five Tests* (`151–155`), *Barbarika's Three Arrows* (`156–160`), *Ghatotkacha's Last Night* (`161–165`), *Vidura's Counsel* (`166–170`), *The Final Walk North* (`171–175`)
  - Side legends (`176–200`): Amba & Shikhandi, Satyavati's vow, Yayati's youth, Nala & Damayanti, Savitri & Satyavan, Nachiketa & Yama, Nahusha the serpent, Devayani & Kacha, Ashtavakra's debate, King Shibi's scales, Rantideva's last cup of water, etc.
- **Sheet 5 (`#201–#250`) — *Dashavatara, Shiva, Devi & Cosmic Puranas***
  - *Dashavatara* flagship (`201–220`, 2 Shorts per avatar: Matsya → Kalki)
  - *Samudra Manthan: The Treasures* (`221–230`, 10 crisp episodes)
  - *Shiva & Parvati Quiet Tales* (`231–240`: Kannappa, Nandi, Daksha, Kama, Tripura, Ardhanarishvara)
  - *Devi & Shakti* (`241–250`: Mahishasura, Raktabija, Saraswati's veena, Lakshmi's grace, Durga's 9 nights)
- **Sheet 6 (`#251–#300`) — *Viral Explainers, Trees & Everyday Wisdom*** *(Frame & Falls top-view format!)*
  - **10 Visual Family Trees & Timelines** (`251–260`): Mahabharata Family Tree, Ramayana Family Tree, 10 Avatars Timeline, 7 Chiranjeevis, 5 Pancha Kanyas, Great Weapons Compared, 4 Yugas Explained, 14 Lokas Map, Navagrahas, Charioteer vs Warrior Roles
  - **20 Gita & Vidura Niti 30s Life Lessons** (`261–280`): Anger, comparison, overthinking, silence, duty, grief, forgiveness, fear, ego, loyalty, patience, detachment, true strength, gratitude, friendship, truth, greed, humility, focus, starting over
  - **20 "Why We Still Do This Today"** (`281–300`): Lighting a diya, ringing the temple bell, blowing the conch, marigold garlands, tilak on forehead, breaking a coconut, touching elders' feet, tulsi plant at home, kolam/rangoli at dawn, fasting, prasad, namaste, sacred ash (vibhuti), camphor aarti, circumambulation (pradakshina), turmeric, banana leaf meals, peacock feathers, copper water vessels, dusk lamps

---

## 6. Sheet 3 Full Pre-Production Spec (`#101–#150` — Zero Overlap with `#01–#100`)

| ID | Arc | Title | Characters (Presets) | Set | Weapons / Key Props | VFX |
| --- | --- | --- | --- | --- | --- | --- |
| 101 | Sundara 1/5 | Before the Leap Across the Sea | `guardian_gold`, `sage_elder` | `ocean_shore` | `gada_gold`, `diya_stand` | `water_ripples`, `rays` |
| 102 | Sundara 2/5 | The Golden Mountain in the Waves | `guardian_gold`, `prince_tan` | `ocean_shore` | `floating_stone` | `water_ripples`, `sparks` |
| 103 | Sundara 3/5 | The Test of the Expanding Mouth | `guardian_gold`, `warrior_dark_bronze` | `ocean_shore` | `gada_gold` | `glow_burst`, `water_ripples` |
| 104 | Sundara 4/5 | The Gatekeeper Who Bowed First | `guardian_gold`, `fierce_goddess` | `golden_citadel` | `diya_stand` | `sparks`, `rays` |
| 105 | Sundara 5/5 | Hope Found Under the Ashoka Tree | `guardian_gold`, `woman_grace` | `forest_ashram` | `banyan_tree`, `petals` | `petals`, `glow_burst` |
| 106 | Kishkindha 1/5 | The Hermit's Simple Prayer | `royal_blue_archer`, `elder_queen` | `forest_ashram` | `bow_gold`, `diya_stand` | `petals`, `rays` |
| 107 | Kishkindha 2/5 | The Broken Friendship of Two Kings | `guardian_gold`, `prince_tan` | `mountain_sunburst` | `gada_gold` | `sand_drift` |
| 108 | Kishkindha 3/5 | Seven Palms in One Breath | `royal_blue_archer`, `lakshmana_guard` | `forest_ashram` | `bow_gold` | `rays`, `glow_burst` |
| 109 | Kishkindha 4/5 | The Rainy Season of Waiting | `royal_blue_archer`, `lakshmana_guard` | `mountain_sunburst` | `bow_gold` | `rain`, `lightning` |
| 110 | Kishkindha 5/5 | The Wings That Returned at the Shore | `winged_messenger`, `guardian_gold` | `ocean_shore` | `diya_stand` | `rays`, `water_ripples` |
| 111 | Vibhishana 1/5 | One Honest Voice in a Loud Court | `warrior_dark_bronze`, `sage_elder` | `golden_citadel` | `sword_curved`, `diya_stand` | `embers` |
| 112 | Vibhishana 2/5 | Walking Away From a Golden Palace | `sage_elder`, `warrior_dark_bronze` | `golden_citadel` | `royal_crown` | `sparks` |
| 113 | Vibhishana 3/5 | The Spy Who Asked for Shelter | `royal_blue_archer`, `lakshmana_guard` | `ocean_shore` | `bow_gold` | `water_ripples`, `rays` |
| 114 | Vibhishana 4/5 | The Promise Made Before Victory | `royal_blue_archer`, `guardian_gold` | `ocean_shore` | `royal_crown`, `kalash_pot` | `divine_aura_rings` |
| 115 | Vibhishana 5/5 | A Brother's Quiet Last Respect | `sage_elder`, `royal_blue_archer` | `battlefield_dusk` | `homa_fire` | `embers` |
| 116 | Lanka 1/5 | The Wife Who Warned a Proud King | `elder_queen`, `warrior_dark_bronze` | `golden_citadel` | `diya_stand` | `embers` |
| 117 | Lanka 2/5 | The Golden City Built of Fear | `warrior_dark_bronze`, `guardian_gold` | `golden_citadel` | `sword_curved` | `sparks` |
| 118 | Lanka 3/5 | The Messenger Who Burned No Innocents | `guardian_gold`, `warrior_dark_bronze` | `golden_citadel` | `gada_gold` | `embers`, `sparks` |
| 119 | Lanka 4/5 | The Brother Who Asked for Sleep | `warrior_dark_bronze`, `elder_queen` | `golden_citadel` | `royal_crown` | `rays` |
| 120 | Lanka 5/5 | The Morning Before the Final Arrow | `royal_blue_archer`, `sage_elder` | `battlefield_dusk` | `bow_gold`, `scroll_granth` | `rays`, `sand_drift` |
| 121 | Return 1/5 | Counting Every Day of Exile | `prince_tan`, `sage_elder` | `banyan_village` | `paduka_sandals`, `diya_stand` | `rays` |
| 122 | Return 2/5 | First Lamp Lit Across the River | `woman_grace`, `royal_blue_archer` | `river_night` | `diya_stand`, `lotus_pedestal` | `petals`, `glow_burst` |
| 123 | Return 3/5 | The Reunion No Crown Could Buy | `royal_blue_archer`, `prince_tan` | `palace_arch_night` | `paduka_sandals`, `royal_crown` | `petals`, `rays` |
| 124 | Return 4/5 | A Throne Built on Duty | `royal_blue_archer`, `woman_grace` | `palace_arch_night` | `royal_crown`, `kalash_pot` | `divine_aura_rings` |
| 125 | Return 5/5 | The Gift of the Pearl Necklace | `woman_grace`, `guardian_gold` | `palace_arch_night` | `diya_stand` | `glow_burst`, `petals` |
| 126 | Standalone | The Sage Who Forgave His Own Curse | `sage_elder`, `woman_grace` | `forest_ashram` | `homa_fire`, `banyan_tree` | `rays` |
| 127 | Standalone | Why Jatayu Chose a Battle He Couldn't Win | `winged_messenger`, `warrior_dark_bronze` | `mountain_sunburst` | `sword_curved` | `sparks`, `sand_drift` |
| 128 | Standalone | The Brother Who Slept in a Palace Alone | `elder_queen`, `lakshmana_guard` | `palace_arch_night` | `diya_stand` | `rays` |
| 129 | Standalone | The River That Guided Two Lost Brothers | `royal_blue_archer`, `lakshmana_guard` | `river_night` | `bow_gold` | `water_ripples` |
| 130 | Standalone | A Quiet Lesson From a Fallen Foe | `royal_blue_archer`, `warrior_dark_bronze` | `battlefield_dusk` | `bow_gold`, `scroll_granth` | `embers`, `rays` |
| 131 | Standalone | The Hermit's Lamp in the Deep Woods | `sage_elder`, `royal_blue_archer` | `forest_ashram` | `diya_stand`, `banyan_tree` | `glow_burst` |
| 132 | Standalone | Why Sugriva Feared His Own Shadow | `prince_tan`, `guardian_gold` | `mountain_sunburst` | `gada_gold` | `sand_drift` |
| 133 | Standalone | The Bird That Watched From the High Cliff | `winged_messenger`, `prince_tan` | `ocean_shore` | `diya_stand` | `rays`, `water_ripples` |
| 134 | Standalone | When a Monkey Carried the Sun's Name | `child_devotee`, `divine_blue` | `celestial_cosmos` | `divine_aura_rings` | `rays`, `glow_burst` |
| 135 | Standalone | The Vow of the Quiet Charioteer | `sage_elder`, `royal_blue_archer` | `banyan_village` | `chariot_wheel`, `scroll_granth` | `rays` |
| 136 | Standalone | The Stone Bridge That Outlived an Empire | `royal_blue_archer`, `guardian_gold` | `ocean_shore` | `floating_stone` | `water_ripples`, `glow_burst` |
| 137 | Standalone | Why Ayodhya's Gates Stayed Open at Dusk | `prince_tan`, `woman_grace` | `palace_arch_night` | `diya_stand`, `kalash_pot` | `petals` |
| 138 | Standalone | The Two Young Singers in the Forest | `child_devotee`, `sage_elder` | `forest_ashram` | `scroll_granth`, `banyan_tree` | `petals`, `rays` |
| 139 | Standalone | The Arrow That Spared a Sleeping City | `lakshmana_guard`, `royal_blue_archer` | `golden_citadel` | `bow_gold` | `sparks` |
| 140 | Standalone | The Mother Who Asked Only for Kindness | `elder_queen`, `child_devotee` | `banyan_village` | `diya_stand` | `petals` |
| 141 | Standalone | A Queen's Silence in the Marble Hall | `woman_grace`, `elder_queen` | `palace_arch_night` | `diya_stand` | `rays` |
| 142 | Standalone | The First Prayer Spoken at Dawn | `sage_elder`, `divine_blue` | `river_night` | `shankha_shell`, `lotus_pedestal` | `water_ripples`, `rays` |
| 143 | Standalone | The Warrior Who Refused an Unfair Fight | `lakshmana_guard`, `warrior_dark_bronze` | `battlefield_dusk` | `bow_gold`, `sword_curved` | `sparks` |
| 144 | Standalone | The Flower Garden That Refused to Fade | `woman_grace`, `guardian_gold` | `forest_ashram` | `banyan_tree`, `diya_stand` | `petals`, `glow_burst` |
| 145 | Standalone | The Oath Whispered Beside the Fire | `royal_blue_archer`, `prince_tan` | `river_night` | `homa_fire` | `embers`, `water_ripples` |
| 146 | Standalone | The Guard Who Never Raised His Voice | `lakshmana_guard`, `sage_elder` | `palace_arch_night` | `bow_gold` | `rays` |
| 147 | Standalone | Why Hanuman Only Asked for One Place to Sit | `guardian_gold`, `royal_blue_archer` | `palace_arch_night` | `diya_stand` | `glow_burst`, `divine_aura_rings` |
| 148 | Standalone | The Boat That Carried No Gold | `prince_tan`, `sage_elder` | `river_night` | `kalash_pot`, `diya_stand` | `water_ripples` |
| 149 | Standalone | The Crown Left Outside the Door | `prince_tan`, `elder_queen` | `banyan_village` | `royal_crown`, `paduka_sandals` | `rays` |
| 150 | Finale | The Map of Every Hero in Ramayana | `royal_blue_archer`, `woman_grace` | `tree_grid_stage` | `scroll_granth`, `lotus_pedestal` | `divine_aura_rings`, `petals` |
