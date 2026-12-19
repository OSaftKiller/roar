# CK3 1.21.2 port status

## Baseline

- **ROAR 1.0.0** continues Rajas of Asia and targets 1.18. The project imported the December 6, 2026 GitHub snapshot as commit `3b32343`.
- ROAR builds on the vanilla map. Of 13,475 vanilla province IDs, 13,232 retain their original colors. ROAR adds about 5,000 provinces and expands the map to 11680×5760.
- The earlier port based on the Workshop release (Rajas of Asia 4.1.0 for 1.17) remains available in Git under `1798fba` for reference.
- The tools are in `tools/roa_port/`. Generated data lives in `tools/roa_port/data/` and is excluded from Git.

## Guiding principle for ROAR

- ROAR is actively maintained. Most overrides are intentional, including empty vanilla Asian title files and reworked cultures.
- Preserve ROAR content. Adapt only features that 1.21 no longer recognizes or that cause crashes.
- Do not restore vanilla entries that ROAR removed.

## Completed work (in-game testing pending)

### Crash risks identified in the first port

- **Traditions.** `common/culture/traditions/99_traditions.txt` and `09_mpo_traditions.txt` contained old vanilla traditions with parameters from the discontinued building system. These caused the crash in the first port.
  - Rebuilt both files from the 1.21 versions (`tools/roa_port/rebase_traditions.py`).
  - Preserved ROAR exclusions for mod traditions in `can_pick`.
- **Districts.** Every building requires a district in 1.21.
  - Added `common/districts/roa_special_districts.txt` with 106 districts for special buildings and duchy capital buildings (`make_districts.py`).
  - Removed 140 lines containing `type = special/duchy_capital`.

### GUI

- `window_culture.gui` and `window_faith.gui` use vanilla 1.21 as their base, with ROAR's minority map mode block added.
- Removed `window_council.gui`, `window_county_view.gui` and `window_my_realm.gui`. Each lacked between 8 and over 100 types introduced in 1.21 for districts, markets and merchants.
- **TODO** Rebuild the minority display in the 1.21 county view window.

### Map and province IDs (`map_overrides.py`)

- **Roads**
  - Kept the 1,402 land and 1,761 sea routes valid on the ROAR map. The others crossed provinces without pixels or contained nonadjacent segments.
  - Filtered the lists in `00_road_modifiers.txt` to match these routes.
- **Spline network.** `gfx/map/spline_network/spline_network.splnet` is empty but valid. ROAR stretched the map unevenly, so the vanilla coordinates cannot be converted directly.
  - **TODO** Generate the network in game with `SplineNetwork.AppendAssets` and copy the file from `Documents/.../gfx/map/spline_network/` into the mod.
- **Trade goods.** Filtering for ROAR counties retained 12,547 entries and removed 1,684.
- **Silk Road arrows.** Removed three provinces without pixels.
- **`default.map`** Removed 12529 and 12546 (`river_mekong`/`river_pearl`) from `impassable_mountains` because they are river provinces.

### Titles and history

- **Titles.** Checks with `check_titles.py` confirmed all eight hegemonies, no missing capitals and no duplicate province assignments. No changes were necessary.
- **History** (`check_history.py`)
  - Added empty overrides for 19 vanilla province files. In China, Sakhalin, Zanj and Crete, the IDs point to different locations. ROAR supplies its own definitions for Baekje and Silla.
  - Added empty overrides for the vanilla title histories `e_goryeo`, `01_admin_titles` and `02_communes`.
  - Removed characters whose IDs conflicted with ROAR from 127 vanilla character files. This ensures ROAR's revised characters take precedence regardless of load order.
- **ROAR fixes**
  - In `history/titles/k_makran.txt`, removed one extra brace from `c_riqan`.
  - In `common/on_action/sea_minority_game_start.txt`, removed two extra braces from `c_shavaran`.
  - In `common/named_colors/sea_culture_colors.txt`, corrected a brace left outside a comment.

### Global renames for 1.21 (`global_renames.py`)

| 1.17/1.18 | 1.21 |
|---|---|
| `change_development_level`, `development_level`, `development_growth…` | `change_prosperity_level`, `prosperity_level`, `prosperity_growth…` |
| Terrain templates `<terrain>_development_growth_factor` | `<terrain>_prosperity_growth_factor` |
| `county_opinion…` | `popular_opinion…` |
| `county_control_growth_factor/_add` | `monthly_control_change_mult` / `monthly_control_change` |
| `has_doctrine = tenet_x` | `has_tenet = tenet_x` |
| `add_special_building(_slot)` | `add_special_district(_slot)` |

- **Religion.** In 111 doctrines and tenets, `piety_cost` now uses `rite_has_doctrine` / `rite_has_tenet` in place of `has_doctrine` because the scope in 1.21 is the rite (`fix_rite_scope.py`).
- **Removed special buildings.** Version 1.21 no longer includes `dvin_shuka_01/02` or `khiva_bazaar_01`. Commented out their references in `k_ayrarat.txt` and `k_transoxiana.txt`. The `ani_cathedral` entry now uses the district from `ani_temple`.

## Fixes after test run 1 (retesting pending)

The game starts. The `error.log` contained about 359,000 lines, almost all repeated runtime errors.

- **Counties without a culture were the main cause.** My history check compared province names. ROAR renamed many provinces, particularly in China, while keeping their IDs and colors.
  - This incorrectly cleared 16 vanilla province files, leaving 185 counties without a culture. It caused tens of thousands of `culture trigger [ Failed context switch ]` errors in epidemics, buildings and steward tasks, among other systems.
  - Restored the 16 files. The `check_history.py` tool now compares colors.
  - Restored vanilla cultures for 15 counties in `history/provinces/zz_roa_121_missing_culture.txt`.
  - Nine county capitals affected by ROAR's changes to barony order received the culture, rite and holding from their county or duchy. The file `zz_roa_121_county_capitals.txt` was generated with `fix_county_capitals.py`. The 1.21 province history field is `rite =`.
  - Checks with `check_culture.py` confirmed that every county now has a culture.
- **`e_goryeo`** now contains a vanilla copy excluding the 10 titles that ROAR defines itself. Previously the file was empty.
- **`task_invite_settlers`** generated about 10,000 errors. In 1.21, `ai_will_do` has no target scope. County evaluation now runs in `ai_target_score`, and `ai_will_do` was rewritten.
- **`title_province ?=` / `capital_province ?=`** account for the fact that `every_county` and `any_ruler` also include landless titles and rulers, respectively. This affected minority setup (about 2,000 occurrences) and the Circassian Church decision (972).
- **Great Wall.** Version 1.21 removed `add_great_building` and `set_great_building` (76 occurrences in `sea_game_start.txt`). Their replacements are `add_great_district = the_great_wall_01_district` and `remove_great_district_slot = yes`, respectively.
- **Missing regions.** `map_data/geographical_regions/zz_roa_121_rice_regions.txt` includes `RICE_red_sea_region`, `RICE_maritime_silk_road_region` and `RICE_land_silk_road_region` from Rajas of Asia using ROAR region names, plus the aliases `world_southeast_asia` and `world_annam`. This affected RICE travel options about 1,500 times.
- **Dynasties.** Restored 120 vanilla dynasties still used by vanilla characters in `common/dynasties/zz_roa_121_missing_dynasties.txt`.
- **Outstanding noncritical issues**
  - About 4,800 duplicate localization keys
  - Missing graphical regions for 320 provinces
  - Duplicate provinces within regions
  - 176 dynasty IDs in ROAR character files with no definition in either ROAR or vanilla

## Fixes after test run 2 (retesting pending)

The `error.log` still contained 344,000 lines. The culture errors had disappeared.

- **Ghost provinces.** The original ROAR `provinces.png` contained 120 blurred pixels in 33 colors absent from `definition.csv`. Version 1.21 interpreted them as untitled provinces 18492–18524 and warned “Game will probably crash”. The `fix_stray_pixels.py` tool replaces each pixel with the most common valid neighboring color. The original is in `tools/roa_port/data/provinces.roar.png`.
- **`task_invite_settlers`** accounted for about 80,000 lines.
  - Distance and capital checks now account for landless rulers (`exists = …capital_province`, `capital_county ?=`).
  - The comparison for `faith_hostility_level` now runs in the faith scope.
- **Caucasus events.** Events 035 and 038 used the trigger `any_neighboring_and_across_water_top_liege_realm_owner` as an effect. The parser skipped the rest of the file, leaving events 036–998 missing. The script now uses `random_…`. Also changed `160032 = {` to `character:160032 = {`.
- **`sea_gov_events.txt`** was missing the line `namespace = sea_gov_event` in ROAR.
- **`ROAintro.001–004`** no longer exist in ROAR. Commented out the calls in `sea_caucasus_on_actions.txt`.
- **Heritage parameters.** ROAR's `00_heritage.txt` dates from 1.18. It lacked the 1.21 trade goods parameters that buildings check, including `votive_incense_demand` and `housing_olive_oil_demand`. The `merge_heritage_params.py` tool added 214 parameters across 48 heritages.
- **Modifiers**
  - `tax_mult` no longer exists (233 occurrences). Holy sites now use `religious_tax_mult` as in vanilla. Other contexts use `all_tax_mult`.
  - `monthly_income` now applies only to characters (88 occurrences in `province_modifier`). Mines use `monthly_mining_tax` and other cases use `monthly_generic_tax`.
- **Renames**
  - `innovation_development_0X` → `innovation_prosperity_0X` (190 culture history files and `80_major_decisions.txt`)
  - `faction_county_opinion_*` → `faction_popular_opinion_*`
- **New validation tools.** `check_rite.py` and `check_start_history.py` check the culture and rite of county capitals at the start date. Both report zero gaps.
- **Outstanding noncritical issues**
  - ROAR province history still uses the old building syntax `buildings = { … }` (118 occurrences of “Unknown {”). Version 1.21 expects `districts = { district = { type = … buildings = { … } } }` with new building names. These provinces therefore start without buildings.
  - CCU `culture_acceptance_baseline` (about 1,000 occurrences at startup only)
  - Coat of arms triggers using `scope:culture`
  - `k_swabia` in the vanilla election law
  - Languages in `gdp_starting_merchants`
  - Roads with an endpoint outside a trade market

## Fixes after test run 3 (retesting pending)

- **Duplicate localization keys (4,759).** Ran `loc_dupes.py --apply` for English only, applying the following rules.
  - If the mod text exactly matches vanilla, delete the mod line (2,829).
  - If the mod supplies custom text, move it to `localization/english/replace/zz_roa_121_loc_overrides_l_english.yml` to override vanilla without a duplicate (451).
  - For repeated keys within the mod, keep the last copy loaded in file path order and delete the others (1,471).
  - A second run reported zero duplicates.
- **Great Wall** (about 63,000 lines). The vanilla `great_wall` project checks 18 baronies missing from ROAR, including `b_fengan`, `b_helan` and `b_Liao_*`. The file `common/great_projects/types/00_great_project_types.txt` is a vanilla copy with only those 42 checks changed to `?=` and marked with `# roa`.
- **Conversion tasks** now use the 1.21 names.
  - `convert_faith_prosperity_value`, `converted_prosperity`, `convert_faith_prosperity_loss`, `promote_culture_prosperity_penalty`
  - Version 1.21 has no replacement for `convert_faith_development_penalty`. Added `roa_convert_faith_prosperity_penalty` in `common/script_values/roa_121_council_values.txt` following the pattern of vanilla's `promote_culture_prosperity_penalty`.
- **`caucasianroa.044/045`** now accounts for rulers without a domicile in `capital_province ?=` and `domicile.domicile_location ?=`.
- **`task_invite_settlers`** now uses `scope:target_county_dev` only when a target county has been found.
- **Outstanding issues**
  - About 7,000 “Could not find spline network strip” messages because the spline network is empty
  - `empire_faith_gate` GUIs (vanilla script with an empty character scope)
  - CCU acceptance
  - Coat of arms triggers

## Fixes after test run 4 (retesting pending)

The `error.log` shrank from 331,000 to 33,000 lines. Most remaining errors occur during loading.

- **Regions.** `fix_regions.py --apply` uses `error.log` as input and writes corrected copies of 165 regions to `map_data/geographical_regions/zzz_roa_121_region_fixes.txt`. This file loads last and overrides the originals.
  - Removed 802 entries covering titles missing from ROAR (790 instances of “… defined in region … not found”) and direct entries already covered by other entries in the region.
  - Four regions contained only missing titles and are now empty (`amur_river_region`, `custom_jurchen_heartland`, `custom_jurchen_outer_manchuria`, `world_asia_shiwei_steppe`). They were already empty in game.
  - Left the remaining “multiple entries” reports (about 2,000) unchanged. They come from overlaps between ROAR's base regions, such as 5285 in `graphical_steppe` and `graphical_western`. Each parent region counts the overlap again. Resolving these would change the geography.
- **Minority map mode.** ROAR lacks `title:e_rajasthan` (360 occurrences). The map now uses `d_map_color_small_minority`, ROAR's own color title for small minorities.
- **Provinces without pixels** (about 3,000 harmless messages)
  - Of the 3,544 entries in `definition.csv` with no pixels in `provinces.png`, 1,967 are vanilla IDs retired during ROAR's map redesign and 1,577 are ROAR-specific IDs.
  - Only one appears in `landed_titles` (`b_forest_of_dean`).
  - Do not delete these entries. IDs must remain consecutive or all subsequent provinces will shift.
- **Unresolved road errors.** “isn't trade market location” appeared 359 times across 54 provinces. The cause remains unclear, as only 31 of these are outside county capitals.

## Spline network, roads and source verification

- **Spline network.** The user regenerated it in game. The file now totals 2.7 MB with 55,815 nodes and 5,288 strips. Checks used `splnet_dump.py` and `splnet_roads.py`.
  - Section `#05f5` stores the strips. The first and last anchors each equal the corresponding province ID × 100.
  - Each strip corresponds to a land road segment in `road_types`. All 1,402 land roads have full coverage.
  - Sea routes have no splines, as in vanilla.
- **Road tiers.** All 3,163 roads match their vanilla tiers (89 at tier 1, the rest at tier 0). No discrepancies or new roads exclusive to ROAR provinces were found.
- **Legacy RoA content (Workshop 2509174436)**
  - The tracked files contain no remnants. The 68 character files with RoA names are filtered vanilla files.
  - The `zz_asdac_*` character files belong to ROAR itself, as confirmed in the December 6, 2026 clone.
  - The only content imported from RoA was the three RICE regions in `zz_roa_121_rice_regions.txt`. They fix errors in ROAR's own RICE scripts.
- **Cause of the Saxony and Holy Roman Empire issues**
  - ROAR overrides `common/landed_titles/00_landed_titles.txt` with an older vanilla version. European history (`k_east_francia`, `k_bavaria`, `k_italy`, etc.) still loads from vanilla 1.21 because ROAR provides no overrides.
  - This history references around 80 titles missing from ROAR's hierarchy, including `d_liege`, `d_passau`, `d_cham`, `d_rugen`, `d_kolobrzeg`, `c_andechs`, `c_kiel`, `c_piacenza` and `c_arles`. The corresponding provinces exist but belong to different counties in ROAR.
  - This mismatch between liege relationships and title holders produces a patchwork of independent counties.
  - The team decided to leave Europe to the ROAR developers. Europe remains unchanged and the Saxony fix was reverted.

## Fixes after test run 5 (retesting pending)

- **Spline network.** Zero “Could not find spline network strip” messages. The regenerated network works.
- **`invite_islamic_settlers_decision`** (4,124 occurrences). The `any_county` iterator includes landless titles without a province. Both checks now begin with `exists = title_province`.
- **Rite minorities**
  - Minority updates now use `on_county_rite_change` with `scope:old_rite`, replacing `on_county_faith_change` with `scope:old_faith`. This keeps faiths out of rite lists (342 instances of “left was 'rite', right was 'faith'”).
  - The referenced value `rite_minority_post_conversion_threshold` did not exist. Its replacement `faith_minority_post_conversion_threshold` derives the previous faith via `scope:old_rite.faith`.
  - Rite scopes now use the 1.21 triggers. The trigger `rite_has_tenet` replaces `has_tenet` or `rite_has_doctrine = tenet_…`, `rite_has_doctrine` replaces `has_doctrine`, and `rite_has_parameter` replaces `has_doctrine_parameter`. This affects `minority_script_values.txt`, `sea_minority_game_start.txt` and `00_hunt_triggers.txt`.
  - The nomad domicile block now uses the parameter `CULTURE =` in place of `RITE =`. Fixed the typo `promomote_rite_minority_effect` and moved the effect into county scope (`scope:title ?=`).
- **`caucasianroa.998` (Ramadan)** now checks exclusions per character because `alawite`, `druze` and `qarmatian` are rites in 1.21. The check uses `rite = rite:…`.
- **`spawn_lesbian_culture`** now guards `domicile.domicile_location ?=` because domiciles can lack a location.
- **Vanilla behavior.** `empire_faith_gate_*` (about 2,500 occurrences) comes from vanilla's `window_title.gui` when displaying a title without a holder.

## Merchant fixes after test run 6 (retesting pending)

This run used the 1178 bookmark.

- **Italian communes**
  - The 22 `d_commune_*` titles (republican duchies without provinces) were missing because ROAR overrides `00_landed_titles.txt` with an older version. This left the vanilla merchant and patrician families in `02_merchant_and_patrician_family.txt` without a liege (about 120 references).
  - Added `common/landed_titles/zz_roa_121_communes.txt` from vanilla with one exception. The title `d_commune_roma` uses `c_roma` as its capital because ROAR lacks `c_roma_urbs`.
  - Deleted the empty override `history/titles/02_communes.txt` so vanilla commune history loads again. All referenced holders and lieges exist.
- **Languages.** Both `language_arpitan` (used by the vanilla culture `arpitan` and starting merchants) and `language_hmongic` (used by starting merchants) were missing from ROAR's older `00_language.txt`. Added `common/culture/pillars/zz_roa_121_missing_languages.txt`.
- **Expected behavior.** The 47 coat of arms warnings for `c_merchant_*` also occur in vanilla. These titles have holders on 867.1.1 and become vacant on 868.1.1.
- **Update after test run 7**
  - The communes now work. “unknown liege title” dropped from about 120 occurrences to zero.
  - The commune file lacked a definition for `@correct_government_primary_score` because script variables are local to each file. Added it with the vanilla value of 200.
  - About 20 vanilla starting companies (`c_merchant_starting_*`, including Idiqut, Jaqeli, Nalan, Livo and Rees) have holders only from 1066.9.15 to 1067.9.15. Their domiciles have no owners at the 1178 start, producing empty character messages. This is vanilla behavior with no mod override. Deletion via `destroy_title` was deliberately avoided.
  - Remaining issue. The title `d_commune_roma` lacks a county because vanilla grants `c_roma_urbs`, which is absent from ROAR (nine “has no capital” messages).
- **Update after test run 8** (about 400,000 lines in roughly two minutes of gameplay)
  - Almost all remaining messages share one source. According to `debug.log`, messages reading “Script location: Unknown” always appear between the `can_construct` checks in `00_merchant_company_buildings.txt`. The AI continually evaluates construction projects for 47 ownerless company domiciles, producing about 600 lines per second.
  - These domiciles come from vanilla titles held only in 1066 (`c_merchant_starting_*`, `c_merchant_polkarios` and others). The mod leaves this logic untouched. Its only vanilla on-action file override is `culture_on_actions.txt` and it does not override `game_start.txt`. A short unmodded run is needed to check whether vanilla behaves the same way in 1178.
  - King Duan Zhixing of Dali (domain 14/7) receives six counties containing eight castles as well as cities and temples from ROAR's `k_dali.txt`. He holds every castle barony personally. This comes from ROAR's history.
  - After ten in-game years he was bankrupt and the AI had granted no land. The investigation used `check_admin_domains.py`.
    - `meritocratic_government` comes from vanilla 1.21 (`mechanic_type = administrative`, `main_administrative_tier = duchy`). Land is granted only through duchy-level governorships.
    - The mod leaves governments intact (ROAR adds only `anarchist_government`), along with religion (rite `acharya`, faith `vajrayana_faith`, `buddhism_religion`), interactions and `game_start.txt`. No vanilla files are missing.
    - ROAR redrew this region (`d_nongdong`, “ported from old RoA”, plus new counties `c_sufu` and `c_shisang`). The king holds six counties across `d_dali` and `d_nongdong`. Neither duchy has a holder. In vanilla he holds three counties.
    - One possible fix is to grant `d_nongdong` and its counties to a governor. A candidate is `duan0107` Zhilian (born 1161). ROAR's Duan records contain duplicates (`duan0106` alongside `dali_duan_29`).
    - Correction. According to `00_grant_titles_interaction.txt`, the AI grants titles through C++ code. Administrative realms use `grant_governorship_interaction`, and **the recipient must also have an administrative government**. In practice this means members of noble families (`c_nf_*`). The noble families in Dali (`c_nf_nanzhao_duan`, `c_nf_nanzhao_gao`) and Vietnam (five) match vanilla (`check_noble_families.py`). The cause in Dali remains unresolved and requires an in-game test.
    - **Related issue found and fixed.** The mod lacked Byzantine noble families. Vanilla defines the 61 `c_nf_*` titles and two `d_laamp_*` titles in `00_landed_titles.txt`, which ROAR overrides. We had also supplied an empty override for `history/titles/01_admin_titles.txt`.
      - Added `common/landed_titles/zz_roa_121_admin_titles.txt` with 64 unmodified landless vanilla titles, plus `@never_primary_score`.
      - Deleted the empty override `01_admin_titles.txt`. All 141 holders and all lieges exist.
      - Without these noble families, Byzantium had no eligible recipients for governorships.
    - Similar cases in ROAR's 1178 start include `viet_tran_2` (11 counties across `d_cu_duc`/`d_muong`), `viet_dam_1` (10) and `dali_gao_32` (eight in `d_hkamti`). Byzantium shows the same pattern in unmodded vanilla.
- **After test run 9**, the new noble families and adventurer titles loaded without errors. Vanilla also lacks the two references `c_nf_ai_827E_2` and `d_laamp_wang_brothers`. The log still reached about 340,000 lines in roughly two minutes.
  - An experiment used `common/on_action/zz_roa_121_game_start.txt` to destroy ownerless company titles at startup (1,042 times). The change was reverted and the file moved to `tools/roa_port/data/zz_roa_121_game_start.removed.txt`. It had no effect on the problem, and `destroy_title` invokes vanilla's `on_title_lost` with follow-up logic for the ruler destroying the title.

## Fixes after test run 10 (retesting pending)

- **Main source of excessive logging.** ROAR's `on_title_gain` in `zz_minorities_on_action.txt` replaced vanilla's `effect` with an outdated version missing about 418 vanilla lines.
  - The missing 1.21 noble family condition required a title other than a barony and `scope:title.tier >= min_appointment_tier`. Without it, the republic branch of `give_noble_family_title_effect` repeatedly created patrician titles without holders (over 4,500 “add_title_law … Title has no holder” messages). The repeated calls came from `on_rank_up`.
  - This produced ownerless company domiciles for which the AI continually checked `can_construct` (over 50,000 “no character” messages with “Script location: Unknown”). It also caused rulers to become their own vassals in `resolve_title_and_vassal_change`.
  - Rebuilt `on_title_gain` on vanilla 1.21.2. Only ROAR's minority additions were retained and marked with `# roa`. Nomad conquests promote minorities using `domicile_rite` in place of `domicile_faith`. After a county changes hands, `update_minority_majority_modifiers_effect` runs. The previous version is in `tools/roa_port/data/zz_minorities_on_action.before_otg_rebase.txt`.
- **CCU**
  - Updated `01_starting_values_CCU_overwrite.txt` with `title_province ?=` and `faith`/`religion ?=` (about 820 occurrences).
  - In `ccu_API.txt`, the CCU variables are numbers. Removed comparisons with `flag:none` and switched to `has_variable` (about 850 occurrences).
- **ROAR triggers.** `sea_religious_triggers.txt` now uses `culture ?=` (about 320 occurrences).
- **Caucasus** (`sea_caucasus_on_actions.txt`)
  - Updated `thamade_action` to use `culture ?=`.
  - Only living characters receive regnal name flags (26 occurrences).
  - Commented out the lines referring to `trait_pro_roman`/`trait_pro_persian` because they do not exist.
  - Use `learn_language` only if the language is still unknown. Use `set_culture` with `?=`.
- **Minorities**
  - In `update_minority_majority_all_counties`, the effect was outside `every_held_county` and therefore ran in character scope.
  - Changed the debug `custom_tooltip` with the unknown localization key to `debug_log`.
  - Renamed `rite:coptic` to `rite:coptic_rite`. Replaced `rite:muwalladi` with `rite:maliki` following vanilla al-Andalus.
  - Updated `sea_minority_game_start.txt` to use `rite ?=`. In `minorities_events_global_culture.txt`, applied `title_province ?=` throughout.
- **`sea_game_start.txt`**
  - In `sea_936_conquerors`, `create_story` followed an empty `if` and ran at every start for the deceased Otto I and Deguang. It now runs inside the `if` only for starts before 1000.
  - The Great Wall now uses `title_province ?=` (76 occurrences).
- **Deliberately left unchanged** (vanilla files using ROAR data)
  - 164 “Hole in history” messages from deceased holders in ROAR's 1178 history, mainly in the steppe and Siberia
  - `pool_repopulate_local_flavor` (14×).
  - `add_great_district` in vanilla's `game_start.txt` for baronies absent from ROAR (12 occurrences)
  - `title:b_dunhuang_2` in the vanilla Silk Road decision
  - `republican_despot_succession_law` for the Commune of Rome without a county
## Cleanup after test run 11

The log shrank from 414,000 to 41,000 lines, confirming that the fix to `on_title_gain` works.

- **Log summary.** `python tools/roa_port/log_report.py` writes `tools/roa_port/data/log_report.md`.
  - The report separates script errors from other errors and groups them by message and file, largest groups first.
  - It records only counts for known harmless noise, including provinces without pixels, coat of arms notices, unused modifiers, gaps in history and European titles.
- **“Title does not exist”.** ROAR overrides the file containing 44 Chinese noble families (`c_nf_*`) from vanilla's `04_china_noble_families.txt`. The missing families caused 728 lines of errors in vanilla's `01_admin_titles_tgp.txt`.
  - Added the families to `zz_roa_121_admin_titles.txt`.
  - Updated capitals to ROAR names (`c_lingzhou` → `c_lingzhou_xia`, `c_linzhou` → `c_linzhou_shaan`).
  - Only vanilla European history references remain. The ROAR team will handle those.
- **Missing name localization (1,269 occurrences).** Added `localization/english/names/zz_roa_121_missing_names_l_english.yml` with 1,208 names, almost all from ROAR's RICE name lists for Micronesia, Melanesia and other regions. In the keys, `_` is written as ' and `__`/`___` as ʻ.
- **Duplicate region entries (1,879 occurrences).** `tools/roa_port/flatten_regions.py` writes the exact province sets for the 31 affected regions to `zzz_roa_121_region_fixes.txt`. It preserves attributes such as `graphical` and `color`. Verification confirmed that membership stayed the same across all 826 regions.
- **UTF-8 BOM.** Added the BOM to 70 ROAR files (“should be in utf8-bom”) without changing their contents.
- **Provinces without pixels (December 18, 2026, 13:51 log).** All 3,030 reported IDs lack pixels in `provinces.png`. Another 515 IDs without pixels already had blank name fields and generated no messages.
  - In `map_data/definition.csv`, the 3,030 names are preserved as comments. Their name fields are blank like those of the other 515 IDs. IDs, order, colors and the map are unchanged. In-game verification is pending.
  - `b_forest_of_dean` still references ID 12826, which has no pixels. The change restores no map area.

## Script errors after test run 12

The starting point was 2,523 lines of script errors across 214 locations, including 153 lines at 75 locations in mod files. The previous count was 88,000 lines.

**Fixes in mod files** used the batch script `tools/roa_port/fix_script_errors_r12.py` and individual edits.

- **Corrections to my earlier faith → rite rename**
  - The modifiers use `majority_minority_small/large_faith`. The `_rite` suffix was incorrect.
  - Restored references to `_faith` in 10 localization keys, including `invite_settlers_different_faith_culture_tt`, `begin_expel_faith_tt`, `msg_faith_migration` and `ep3_convert_county_to_state_faith`.
- **Rites and faiths.** Version 1.21 treats `mtielta`, `nasraniyab`, `nasrani` and `ari` as rites. The scripts use `set_character_rite(_with_conversion)` and `set_county_rite`, with `rite:x.faith` for faith effects.
- **Tenets**
  - Tenets are now separate from doctrines. Use `add_tenet`/`remove_tenet` in faith scope.
  - Replaced `tenet_monasticism` with `doctrine_monasticism_encouraged`.
- **Bureaucracy decision (`sea_decisions_effects.txt`).** Changed `chinese_government` → `meritocratic_government`. Commented out the obsolete laws `bureaucratic_*_authority_0` and modifier `converted_to_feudal_county_modifier`. Also added a missing `trigger_else`.
- **Updated ROAR's copies of vanilla files to 1.21**
  - Updated `culture_on_actions.txt` with `NOT = { min_appointment_tier = tier_duchy }`.
  - Updated `00_hunt_triggers.txt` with `hunt_cannot_hunt_rite_parameter_tt`, `special_doctrine_nothing_of_the_slain` and `has_hunting_district_or_building`.
  - Updated `mpo_decisions.txt` to use the localization keys `*_prosperity_tt`.
- **Tributary setup**
  - Each obligation changes only if the contract group supports it. Taxes apply to settled, subjugated, steppe and wanua. Levies apply to settled. Prestige applies to settled, subjugated and wanua.
  - Also added `title:x.holder ?=` (554 occurrences).
- **Anarchists.** `common/defines/zz_roa_121_defines.txt` adds `anarchist_government` to `GOVERNMENT_TYPES`, keeping the complete vanilla list plus this entry. Replaced the missing opinion modifier with `grateful_opinion`.
- **Duplicate event IDs.** ROAR replacement events now use `id_override_priority = 1`. This affects 23 instances of `south_asia.*` (vanilla now stores these under `events/decisions_events/`) and eight instances of `global_culture.*`.
- **Minor fixes**
  - Removed incorrect `has_cultural_parameter` lines from CCU.
  - Changed `heritage_vietic` → `heritage_viet` and `name_list_chamic` → `heritage_chamic`.
  - For missing regions, changed `struggle_region_armenia` → `world_armenia` and `circassian_raid_region` → `is_coastal`, and removed `world_southern_china`.
  - Changed `add_gold = -25` → `remove_short_term_gold` and used `caucasus_build_tower_effect = yes`. Calls to `create_character` without a template now supply `gender`, `age`, `culture` and `faith`.
  - Replaced missing RICE doctrines, game rules and parameters, `austronesian_unit_gfx`, `nasrani_partition_law` and missing innovations with `always = no/yes`.
  - `weight = { base = 0 modifier = { add = *_migration_attraction } }`.
  - Corrected the name to `county_has_specific_culture_minority`.
  - Excluded a culture's acceptance of itself.
  - Used `capital_county ?=` / `title_province ?=` in Caucasus decisions.
  - In history files, commented out `RICE_terton`, `RICE_milarepa_modifier`, a duplicate friendship and an invalid designated heir. Assigned a culture to `sea_pahlavuni_2` and corrected swapped culture and rite values for `papua079`.
  - Added missing text for `localization/english/zz_roa_121_misc_l_english.yml`.
- **Remaining issues in vanilla scripts caused by data or engine behavior**
  - About 1,000 culture scope messages involving coats of arms, diarchies, chaplains and the character pool. “Culture - 4294967295” indicates an invalid culture at runtime. The source remains unclear.
  - `on_building_completed` without a builder (engine behavior)
  - Luxury contracts involving domiciles without a location
  - The Commune of Rome lacks `c_roma_urbs` (Europe, assigned to the ROAR team).
  - Missing European titles in vanilla's monastic order setup

## Review after test run 13

- **No accidental deletions**
  - Compared with the ROAR clone, the only missing files are developer files (`ccu_scripts/`, `Minority System.md`, `ck3-tiger.conf`), three intentionally removed 1.18 GUIs and three name lists verified as identical to vanilla.
  - Only three files have fewer top-level definitions than ROAR, all intentionally. Extra braces were fixed in `k_makran.txt` and `sea_minority_game_start.txt`. The file `on_county_faith_change` was replaced by `on_county_rite_change`.
  - All 72,176 ROAR localization keys remain available in the mod or vanilla.
- **Verified fixes.** The log showed zero messages for the noble family loop, the “no character” flood, CCU, duplicates, regions, communes, Chinese noble families, name localization, BOMs, duplicate event IDs, the spline network, `tax_mult`, innovations and Otto/Deguang.
- **New fixes**
  - Corrected leftover renames in `ep3_state_faith_conversion_mult_value`, `faith_fully_accepted_level` and `faith_migration_attraction`. A systematic search now finds no undefined rite names with a corresponding defined faith name.
  - In `zz_minority_value_overrides.txt`, rebuilt `faith_conversion_cost_mult` on vanilla 1.21 (`scope:new_rite`) and added ROAR's minority condition. Previously `scope:new_faith` generated about 450 errors.
  - In `minorities_decisions.txt`, the simplified branch now uses the rite API (`rite_migration_effect`, `rite_minorities_large`, `scope:islamic_rite`). The `$FAITH$` placeholders in the decision had interfered with parsing.
  - Added the decision group `minorities` in `common/decision_group_types/zz_roa_121_decision_groups.txt`.
  - In `combined_migration_effect`, the parameter is `RITE`. Changed `FAITH =` → `RITE =` in every `*_rite_minority*` call and `weight base` → `modifier add`.
  - Added 36 more 1.21 heritage parameters to ROAR's `sea_heritage.txt`, including `votive_ceramics_demand`.
  - Commented out references to nonexistent religions (`amazigh`, `oceanic`, `palau`).
  - Fixed parser errors by removing a stray rite block `smartism` from `sea_hindu_faith_types.txt` (a ROAR error) and the old `doctrine_types` entries from RICE doctrine groups.
  - Addressed crash warnings (“to avoid CTD” and assertions). Recolored the stray pixel that constituted province 18470 and added 10228 to `impassable_mountains`.
  - Changed message types `event_steward_task_bad` → `event_steward_bad` and `sea_caucasus_join_war_*` → `event_generic_good/bad`.
- **Unresolved visual issues.** ROAR's `kyoto_palace`/`chinese_palace` models reference textures missing from the package. Several coat of arms emblems are also missing (`ce_chechen`, `ce_chinese_clerical_script_*`).

## Map resources and trade goods

- **Baseline.** Vanilla 1.21 assigns potential trade goods to all 3,549 counties (`county_potential_trade_goods.txt`). In the mod, the 1,152 ROAR-specific counties had none, leaving coverage at 73%.
- **`tools/roa_port/assign_trade_goods.py --apply`** applies the following rules in order of priority.
  1. **Historical assignments** for new ROAR territory without a vanilla equivalent (184 counties)
     - New Guinea (`k_*iri-an`, `k_panua`) — fish, fruit, timber and spices
     - Micronesia and Palau — fish, fruit and timber
     - Timor — timber, incense (sandalwood), honey and fish
     - Mongolian steppe (`k_khamag`, `k_gobi`, `k_bargujin`, `k_shiwei`) — horses, cattle and wool, plus iron, salt or furs depending on the region
     - Nenets — furs, fish and ivory. The good `meat` appears in no vanilla list and is never assigned.
     - Komi (`k_vychegda`) — furs, timber, honey and salt
  2. **Vanilla equivalents** (403 counties). If a county contains a province matching an unchanged vanilla province by ID and color, it inherits that province's vanilla trade goods.
  3. **Map neighbors** (744 counties). Assign up to four of the most common goods in adjacent counties. For islands, include counties across neighboring sea provinces.
- **Result.** All 4,239 counties have trade goods, averaging 4.03 per county compared with 4.01 in vanilla.
  - Removed 13 vanilla counties absent from ROAR from the lists (62 entries previously reporting “Failed to read key reference”).
  - The previous version is in `tools/roa_port/data/county_potential_trade_goods.before_assign.txt`.
- **Province terrain remains unchanged.** The ROAR team plans to update it separately.
- **White areas in production map mode.** At the 1178 start, 146 county capitals lacked a holding, compared with one in vanilla. Most were in India, Mesopotamia and Dzungaria. ROAR had reordered the baronies, making an empty barony the new capital. A county without a capital holding produces nothing.
  - The tool `tools/roa_port/fix_capital_holdings.py` writes `history/provinces/zz_roa_121_capital_holdings.txt`. It selects the most common holding type among neighboring capitals, resulting in 133 castles, six temple citadels, four nomad holdings and three tribal holdings.
  - The white areas in the Kazakh steppe also appear in vanilla. The user's comparison showed that vanilla displays no resources there even though nomads produce horses (e.g. Kyz-Yar +34).

## Review after test run 14

- **Regression introduced and fixed during the port.** The value `faith_migration_attraction` generated over 5,000 lines. Fixing `rite_migration_attraction` caused the game to evaluate this value. It still checked `scope:faith` even though migrations store `scope:rite`. It now uses `scope:rite.faith` with an `exists` check.
- **Crash warning for 18470** (“FIX THIS”, “to avoid CTD”). The warning appears for every untitled province, even those without pixels. Both 18470 and 10228 are now in `impassable_mountains`.
- Fixed a parser error in `world_region_override.txt` by changing `generate_modifiers` → `generate_prosperity_modifiers`.
- Added the region `hunt_animal_gaur_region` in `zz_roa_121_hunt_regions.txt` for ROAR's gaur hunts. It covers India, Burma and mainland Southeast Asia.
- No script errors remained in mod files after these changes.
- **Remaining ROAR history issues during loading.** One assertion occurs because `c_angkor` receives an empty holder on 713.1.1. Another reports “breaking tier conditions for de jure hierarchy”.

- **Still open** (see updates). About 36,000 “Scoped object of type 'character' is not valid (no character)” messages occurred during gameplay, mostly with “Script location: Unknown”. Other sources include `can_raid` in `00_rules.txt` and `can_construct` in `00_merchant_company_buildings.txt`. Both files are unmodified vanilla. The engine checks an empty character in each. Ownerless merchant domiciles may be involved, but the cause is unconfirmed.

## Outstanding work

- Test in game, then review the new `error.log`.
- ROAR's terrain measures 9216×4608 (masks and `detail_index`), while the province map measures 11680×5760. ROAR shipped with these dimensions and ran on 1.18. Keep monitoring this.
- The static check (`lint_keys.py`) still reports the following unknown keys.
  - `monthly_county_control_decline_factor` (5×)
  - `building_spice_plantation_requirement_terrain` (4×)
  - `SOURCE_COUNTY` (8×)
- Mod-specific counties without trade goods.

## Log review for December 18, 2026 at 13:59

Before this round of fixes, the log contained 7,940 messages, including 2,592 script errors. The 3,030 pixel messages, missing culture `serbi` and court poet errors had disappeared. Twelve script errors pointed directly to the location check in `zz_minorities_on_action.txt` and two to conversion to Mtielta. The others pointed directly to vanilla, although mod data could still be responsible.

### Changes

- Corrected calls to 29 tribute effects and fixed scopes for culture ancestry, tenets and location checks. Updated hunting and culture triggers, decision conditions, events and rites.
- Converted 150 slots and 147 special buildings to districts. Levels follow the chains in `primary_building` and `next_building`. Nine castle-only entries retain the existing castle level. Updated 99 icon references to point to existing files. Removed obsolete Cupellation blocks because vanilla now ties the mining bonus directly to the innovation.
- Removed eight illegal attempts to destroy landed counties between start dates. Preserved the subsequent historical holders. Kvemo Svaneti remains under the Duchy of Svaneti, which passes to Georgia in 1008.
- Restored eleven missing dynasty IDs using family names and cultures. Added 122 English texts to `roa_121_missing_names_l_english.yml`. Updated 20 coat of arms lists to use available motifs with unchanged weights. Kris motifs serve as substitutes for Sulu and Sulawesi.
- Mapped legacy Ashari references to Sunni with Hanafi as the main rite. The Maturidi reference follows the Hanafi assignment in other Caucasus files. Garo and Tani use domain-based cultural leadership. These mappings were decisions made during the port.

### Checks for the next run

- Start a new game in 1178 and compare loading errors, then repeat for 867 and 1066. Pay particular attention to Angkor, Kvemo Svaneti, Ani, Delhi, the new families and their coats of arms. The cathedral reconstruction in Ani still needs an in-game test.
- The remaining work includes 110 legacy building lists without a clear mapping for every entry and 14 special building entries with missing settlements or ambiguous assignments in Jambi.
- The log shows a failed conversion to Mtielta from a non-Christian religion. The decision specifically requires a non-Christian religion. No blanket restriction or forced conversion was added.
- Script definitions are missing for Aluank, Armenian Cilicia and the terrain requirement for spice plantations. The old control loss modifiers have no direct equivalents. Other open issues include historical holders and family relationships, trade markets, graphics sequences and vanilla runtime errors. European title structure and province terrain remain unchanged.
