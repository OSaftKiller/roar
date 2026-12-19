# RICE compatibility for ROA on CK3 1.21.2

The inspected Workshop release is RICE 1.3.0 (2273832430), targeting CK3 1.19.*.
This checklist covers the ROA integration. The Workshop files have not been edited.
The static comparison assumes RICE loads first and ROA wins same-path conflicts.
Check the playset order before interpreting a game log.

## Code retained as comments

Search for the keys below in ROA. Reactivate only the relevant lines after checking
the updated RICE definitions. If RICE provides the same object itself, keep a single
owner instead of uncommenting a second definition.

| ROA file | Inactive code | Reason and reactivation test |
| --- | --- | --- |
| `history/characters/RICE_sri_lanka.txt` | `RICE_indian_ocean_004` (Mwinyi), `rite = mijikenda_pagan` | RICE embeds the faith in `religion_types/RICE_east_bantu_religion.txt`. Check for a separate CK3 1.21 faith and rite, icons, holy sites and localization. Replace the temporary regional `ngaiism_pagan` assignment with the commented line. Verify Mwinyi in 867. |
| `common/scripted_triggers/zz_RICE_override.txt` | `religion:amazigh_religion` in `RICE_sicily_faith_is_arabic_trigger` | Workshop `00_amazigh.txt` uses nested faiths. Restore this branch when the religion and its faiths load under 1.21. Verify the Sicily trigger with an Amazigh follower. |
| `common/culture/traditions/RICE_borrowed_for_sea_traditions.txt` | `monthly_county_control_decline_factor` in Beyond the Reach of Eagles (-0.20), White Huns (-0.25), Sea Nomads (+0.25) | The modifier is rejected in error.log and absent from modifiers.log. Keep the rest of each tradition active. Before restoring, verify that the supported modifier affects control decline only and test both rising and falling control. |
| `history/titles/k_kabulistan.txt` | Bangota's 867 holder assignment in `c_chitral` | Bangota died on 864.4.6 in both character files. Shalak inherited that day and lived until 920.6.9. Keep the conflicting line inactive unless the source dates change. Verify Shalak under Kabul in 867. |

### Eight inactive doctrine groups

The original blocks are kept at the end of
`common/religion/doctrine_group_types/sea_RICE_doctrine_group_types.txt`.
RICE 1.3.0 uses group-side lists. CK3 1.21 expects each member in
`common/religion/doctrine_types` to specify `doctrine_group_type`.
The other eight active groups have matching links.

| Group keys | Workshop source under doctrine_types |
| --- | --- |
| `rice_doctrine_horse_sacrifice` | `RICE_doctrines__misc.txt` |
| `rice_doctrine_late_manicheism_support`, `rice_doctrine_late_manicheism_reform`, `rice_doctrine_late_manicheism_abandon` | `RICE_doctrines_manicheism_special.txt` |
| `rice_zun_hephthalite_warriors`, `rice_zun_hephthalite_culture` | `RICE_doctrines_zunism.txt` |
| `rice_doctrine_kava_role` | `RICE_doctrines__misc_oceania.txt` |
| `rice_doctrine_dualist_ritual_purification` | `RICE_doctrines_dualism.txt` |

Compare the corresponding Workshop `RICE_doctrines_group_*.txt` files.
Restore the availability conditions only after linking each member. Leave legacy
`doctrine_types = { ... }` lists commented. Check faith creation, existing faiths
and the log for duplicate keys and empty groups. ROA comments cannot disable
separate definitions loaded directly by the Workshop mod.

## Active dependencies

- `history/characters/RICE_bon.txt` and `RICE_buddhist.txt` use the Workshop
  Tertön trait, its XP track and Milarepa's modifier. Check the Zhangzhung
  trait and modifier files and `RICE_buddhist_dna.txt` when updating.
- `history/characters/sea_RICE_shared_MENA.txt` refers to the rival
  `RICE_fatimid_african_003` in `RICE_lower_egypt.txt`.
- `common/scripted_effects/00_00_RICE_error_shusher.txt` retains both
  Yazidi and Yarsani emergence timers. Check the default rules in
  `RICE_game_rules.txt` and verify the actual startup effect in game.
  The former one-gold Norman placeholder is obsolete. RICE provides the
  real adventurer effect in `RICE_normandy_effects.txt`.
- Eleven substitute dynasty definitions were removed from
  `common/dynasties/roa_121_history_families.txt`. RICE owns these IDs in
  `00_RICE_dynasties.txt`, including the three Swahili families.
- `lamaminaro_paganism` has no matching definition in the inspected sources.
  Character 304738 uses the family rite `minaro_pagan`. This is a separate
  spelling issue from the Mijikenda conversion.

## Recheck after updates

Run both commands from the ROA root. They report unresolved assignments and
return a nonzero exit code if any remain.

```powershell
python -B tools/roa_port/check_history_references.py --dynasties
python -B tools/roa_port/check_history_references.py --dynasties --rice
```

The initial static check found 159 unknown keys across 276 assignments in ROA
alone and 144 across 256 with RICE. All 15 unresolved dynasty keys containing
`RICE` resolved with the Workshop layer. The remaining unresolved keys need
separate investigation. This check reads literal rite, faith, culture and dynasty
assignments. It cannot validate legacy religion fields, scripted execution,
asset loading or the game's actual load order.

Capture a fresh log with ROA alone and another with RICE plus ROA at the same
bookmark. Compare the keys above, including errors appearing only with both
mods. The paired in-game comparison is pending.
