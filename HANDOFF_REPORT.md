# Handoff report for the CK3 mod “roa” (ROAR → CK3 1.21.2)

Report dated 2026-12-18, based on `C:/Users/Stefan/Desktop/logs 1.21/error.log` from the 13:42 test run with the 1178 bookmark.
The full change list is in `PORT_1.21.md` and the working guidelines are in `CLAUDE.md`. Run `python tools/roa_port/log_report.py` to generate the full grouped report in `tools/roa_port/data/log_report.md`.

## Summary

- **No critical errors**
  - 0 occurrences of “FIX THIS” or “to avoid CTD” and no crash dump
  - 0 occurrences of “Malformed token” or “could not be found in the database”
- **Log size** reached 10,556 errors. The project peaked at about 414,000 lines.
- **Script errors** accounted for 2,339 lines. **Only 23 came from mod files**. The others occurred where vanilla scripts interacted with ROAR data or the engine.
- **Known noise** accounted for about 4,056 harmless messages (see below).

## 1. Remaining script errors in mod files (23 lines)

| Count | File | Message | Likely cause and proposed fix |
|---:|---|---|---|
| 22 | `common/court_positions/types/sea_override_court_position.txt` | `culture trigger [ Failed context switch ]` | The script accesses a culture scope without `?=`. Use `culture ?= { … }`. |
| 1 | `common/scripted_effects/sea_government_effects.txt` | `change_government [ Trying to set illegal government ]` | ROAR registers `anarchist_government` in `common/defines/zz_roa_121_defines.txt`. The `can_get_government` condition or holding type probably blocks the change. |

## 2. Other open issues

- **Two assertions during loading** involved ROAR's Asian history and produced no follow-up errors.
  - `c_angkor` receives an empty holder on 713.1.1.
  - “breaking tier conditions for de jure hierarchy” indicates a de jure change involving the wrong tier, probably around Persia or Rayy.
- **4 occurrences of `Unexpected token: invalid … in file ""`** have an unknown source because the filename is empty.
- **119 occurrences of “Unknown {” in `history/provinces`** result from ROAR's old building syntax `buildings = { … }`. Version 1.21 expects `districts = { district = { type = … level = … buildings = { … } } }` with new building names. Affected provinces start without buildings.
- **671 occurrences of “Failed to read key reference”** mostly concern missing dynasties and characters in ROAR data files such as `serbi.txt`, `zz_asdac_*`, `sea_china_e_song.txt` and `zz_sea_overwrite_tangut.txt`.
- **About 360 road errors reading “isn't trade market location”** involve roads ending in provinces without a trade market. The cause is unclear.
- **The following areas were left to the ROAR team at the user's request.**
  - Europe's title structure comes from an older vanilla version. Vanilla European history refers to titles such as `c_konstanz`, `d_liege` and `c_roma_urbs`.
  - As a result, the Commune of Rome has no county (`republican_despot_succession_law`, about 105 lines).
  - Province terrain was also left unchanged.
- **Visual issues only**
  - ROAR's `kyoto_palace` and `chinese_palace` models refer to textures missing from the package.
  - Some coat of arms emblems are missing (`ce_chechen`, `ce_chinese_clerical_script_*`).

## 3. Largest script error groups overall (vanilla scripts)

| Count | Message | Location |
|---:|---|---|
| 401 | `scope:culture trigger [ Failed context switch ]` | `common/coat_of_arms/template_lists/color_lists.txt` |
| 164 | `Scoped object of type 'character' is not valid (no character)` | `common/scripted_rules/00_rules.txt` (`can_raid`) |
| 92 | `domicile.domicile_location trigger [ Failed context switch ]` | `gdp_merchant_luxury_contract_scripted_effects.txt` |
| 155 | Missing `county` / `character` | `common/on_action/province_on_actions.txt` (`on_building_completed`) |
| ~400 | `scope:culture … Failed context switch` | `common/scripted_triggers/00_coa_triggers.txt` (various `coa_*_trigger`) |
| 48 | `scope:culture … Failed context switch` | `common/coat_of_arms/template_lists/coa_templates.txt` |
| 45 | `culture … Failed context switch` | `common/pool_character_selectors/00_clergy.txt` |
| 44 | `culture … Failed context switch` | `common/dynasty_house_motto_inserts/00_inserts.txt` |
| 72 | `Could not fetch title or province from scope 'county'` | `00_interaction_effects.txt` (`start_tributary_interaction_effect`) |
| 105 | `Oddone Frangipani … has no capital` | `00_succession_laws.txt` (Commune of Rome, see above) |
| 33 | `is_valid_agent_standard_trigger [ Owner not defined ]` | `gdp_merchant_trade_opportunity_schemes.txt` |
| 30 | `culture … Failed context switch` | `00_pool_effects.txt` |

**Interpretation**
- **“culture … Failed context switch” (about 1,000 in total)** occurs when characters or titles have an invalid culture at runtime (“Culture - 4294967295”).
  - The cause remains unclear. Character history no longer contains missing or unknown cultures.
  - Possible sources include character templates such as `pool_repopulate_local_flavor` (“No culture had a fulfilled trigger in HandleCulture”) and dynamic titles.
- The vanilla engine calls **`can_raid` and `on_building_completed`** with an empty character scope.
- **Luxury contracts and merchant schemes** also show vanilla behavior involving domiciles without a location or owner.

## 4. Largest remaining error groups

| Count | Message | Location |
|---:|---|---|
| 359 | `Road type … isn't trade market location` | Roads (`common/roads/road_types/`) |
| 188 | `Failed to read key reference: serbi` | `history/characters/serbi.txt` |
| 112 | `Failed to read key reference: 567` | `history/characters/zz_asdac_bedouin.txt` |
| 71 | `Trying to update domicile … new owner (no character)` | Vanilla starting companies staffed only in 1066 |
| 51 | `Failed to read key reference: 1059992` | `history/characters/zz_asdac_levantine.txt` |
| 49 | `Failed to fetch a valid landed title 'e_maluku'` | `common/scripted_effects/sea_decisions_effects.txt:236` |
| 49 | `d_monyul … holder 304111 … no such character` | ROAR title history |
| 44 | `Failed to fetch a valid landed title 'b_fengan'` | `common/great_projects/types/00_great_project_types.txt` (reported during loading, guarded by `?=`) |
| 42 | `Failed to fetch … 'c_piacenza'` | Vanilla `00_gdp_guelph_ghibelline_scripted_effects.txt` (Europe) |
| 40 | `No emblem texture … sea_random_templates.txt:18` | ROAR coat of arms templates |
| 40 | `Failed to read key reference: song_d01` | `history/characters/sea_china_e_song.txt` |
| 33 | `AI tried to create an invalid 'activity_hunt'` | AI |
| 23 | `Unknown { … k_langkasuka.txt:13` | Old building syntax (see above) |

## 5. Known noise (unavoidable or harmless)

- 3,030 occurrences of “Province … has no pixels in provinces.bmp”. ROAR's `definition.csv` contains 3,544 unused IDs. The sequence must remain continuous, so **do not delete these entries**.
- 420 occurrences of “no visual geographical region assigned”
- 251 messages about coat of arms generation
- 176 warnings about unused modifiers, variables and flags
- 164 occurrences of “Hole in history discovered”. Holders in ROAR history are already dead at the 1178 start.
- 15 occurrences of “Title does not exist” caused by differences between vanilla European history and ROAR titles (see above)

## 6. Reference for the next AI assistant

**Paths**
- Mod — `C:/Users/Stefan/Documents/Paradox Interactive/Crusader Kings III/mod/roa`
- Read-only resources
  - Vanilla — `C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game`
  - Version 1.21 documentation and logs — `C:/Users/Stefan/Desktop/logs 1.21` (`effects.log`, `triggers.log`, `modifiers.log`, `event_targets.log`, `on_actions.log`)
  - ROAR clone — `C:/Users/Stefan/Documents/GitHub/roar`

**Rules** (`CLAUDE.md`)
- Use only effects, triggers and modifiers listed in the 1.21 logs.
- Write comments in English and mark your changes with `# roa`.
- Copy vanilla files only when necessary.
- Use UTF-8 with BOM, indent with tabs and check brace balance after every change.
- Commit only on request.
- Communicate with the user in German.

**Tools** (`tools/roa_port/`)
- `log_report.py` summarizes the log.
- `braces.py` checks brace balance.
- `loc_dupes.py` finds duplicate localization entries.
- `fix_regions.py` and `flatten_regions.py` handle regions.
- `assign_trade_goods.py` assigns trade goods.
- `fix_capital_holdings.py` fixes capital holdings.
- `check_titles.py`, `check_culture.py`, `check_rite.py`, `check_start_history.py`, `check_admin_domains.py` and `check_noble_families.py` run validation checks.

**Completed 1.21 migrations to preserve**
- Rites have replaced faiths in `rite =`, `rite_has_doctrine`, `rite_has_tenet`, `rite_has_parameter`, `scope:new_rite`, `on_county_rite_change`, `set_character_rite(_with_conversion)` and `set_county_rite`.
  - Many localization keys and script values still use `*_faith*`, including `majority_minority_*_faith`, `faith_migration_attraction` and `ep3_state_faith_conversion_mult_value`.
- `development` is now `prosperity` in values, innovations and localization keys.
- Districts replace `buildings` and Great Districts replace Great Buildings.
- `on_title_gain` in `zz_minorities_on_action.txt` and `faith_conversion_cost_mult` in `zz_minority_value_overrides.txt` were rebuilt on vanilla 1.21. Only ROAR's minority additions were carried over and marked with `# roa`.
- Duplicate ROAR event IDs (`south_asia.*`, `global_culture.*`) use `id_override_priority = 1`.
- The following files supply vanilla titles missing from ROAR's older `00_landed_titles.txt`.
  - `common/landed_titles/zz_roa_121_communes.txt` adds communes.
  - `common/landed_titles/zz_roa_121_admin_titles.txt` adds Byzantine and Chinese noble families and adventurer titles.
- The administrative AI grants land only as governorships to characters with an administrative government, meaning noble families (`c_nf_*`).
