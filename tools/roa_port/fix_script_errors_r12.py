"""Round-12 script error fixes (see PORT_1.21.md). Each edit: (file, regex, replacement, expected count or None)."""
import re, sys
E = []
def e(f, pat, rep, n=None): E.append((f, pat, rep, n))
R = ' # roa 1.21'
# --- minorities
e('common/scripted_effects/minorities_effects.txt', r'majority_minority_(small|large)_rite\b', r'majority_minority_\1_faith', 4)
e('common/script_values/minority_script_values.txt', r'rite_has_tenet = tenet_monasticism', 'rite_has_doctrine = doctrine_monasticism_encouraged', 2)
e('common/scripted_effects/debug_minorities_effects.txt', r'custom_tooltip = "(\[[^"]+\])"', r'debug_log = "\1"' + R, 3)
# --- ccu: these are not cultural parameters (script values); the language_* variable stays unset
e('common/scripted_effects/ccu_scripted_effects.txt', r'\n(\t)else_if = \{ limit = \{ has_cultural_parameter = same_language_(group|family|union)_choice_factor \}[^\n]*', r'\n\1# roa 1.21: same_language_\2_choice_factor is not a cultural parameter - line removed', 3)
# --- culture creation names / maa / name lists
e('common/culture/creation_names/sea_hybrid.txt', r'heritage_vietic\b', 'heritage_viet', 8)
e('common/men_at_arms_types/sea_maa_types.txt', r'culture \?= \{ has_innovation = innovation_hand_cannons \}', 'culture = { has_cultural_parameter = unlock_late_medieval_gunpowder_units }' + R, 1)
e('common/men_at_arms_types/sea_cultural_maa_types.txt', r'culture \?= \{ has_innovation = ballista_elephant \}', 'culture = { has_innovation = innovation_ballista_elephant }' + R, 1)
# --- vanilla 1.21 changes in ROAR's older copies of vanilla files
e('common/on_action/culture_on_actions.txt', r'government_has_flag = government_has_county_tier_noble_families', 'NOT = { min_appointment_tier = tier_duchy }' + R + ': vanilla 1.21 check', 2)
e('common/scripted_triggers/00_hunt_triggers.txt', r'text = hunt_faith_cannot_hunt_parameter_tt', 'text = hunt_cannot_hunt_rite_parameter_tt' + R, 1)
e('common/scripted_triggers/00_hunt_triggers.txt', r'faith = \{ has_doctrine_parameter = cannot_hunt \}', 'rite = { rite_has_doctrine = special_doctrine_nothing_of_the_slain }' + R + ': vanilla 1.21', 1)
e('common/scripted_triggers/00_hunt_triggers.txt', r'\n\t+geographical_region = world_southern_china\n', '\n', 1)
e('common/scripted_triggers/00_hunt_triggers.txt', r'\n(\t+)OR = \{\n\t+has_building_or_higher = hunting_grounds_01\n\t+has_building_or_higher = royal_forest_01\n\t+\}', r'\n\1has_hunting_district_or_building = yes' + R + ': vanilla 1.21', 2)
# --- MPO decisions (vanilla copy): loc keys renamed development -> prosperity
e('common/decisions/dlc_decisions/mpo/mpo_decisions.txt', r'(gok_new_nomad_counties_lose|gok_other_counties_lose)_development_tt', r'\1_prosperity_tt', 2)
e('common/decisions/dlc_decisions/mpo/mpo_decisions.txt', r'development_based_on_herd_tt', 'prosperity_based_on_herd_tt', 1)
# --- rites instead of faiths
e('common/decisions/sea_caucasus_decisions.txt', r'set_character_faith_with_conversion = faith:(mtielta|nasraniyab)', r'set_character_rite_with_conversion = rite:\1' + R + ': is a rite now', None)
e('common/scripted_effects/sea_decisions_effects.txt', r'set_faith_as_involved = rite:nasrani', 'set_faith_as_involved = rite:nasrani.faith' + R, 1)
e('common/scripted_effects/sea_decisions_effects.txt', r'is_holy_site_of = rite:nasrani', 'is_holy_site_of = rite:nasrani.faith', 2)
e('common/scripted_effects/sea_decisions_effects.txt', r'set_county_faith = rite:nasrani', 'set_county_rite = rite:nasrani', 1)
e('events/south_asia_events.txt', r'set_character_faith = rite:ari', 'set_character_rite = rite:ari' + R, 1)
e('events/south_asia_events.txt', r'set_county_faith = rite:ari', 'set_county_rite = rite:ari' + R, 1)
# --- tenets are not doctrines in 1.21
e('common/scripted_effects/sea_decisions_effects.txt', r'remove_doctrine = tenet_adaptive', 'remove_tenet = tenet_adaptive' + R, 2)
e('common/scripted_effects/sea_decisions_effects.txt', r'add_doctrine = tenet_dharmic_pacifism', 'add_tenet = tenet_dharmic_pacifism' + R, 1)
e('common/scripted_effects/sea_decisions_effects.txt', r'add_doctrine = tenet_monasticism', 'add_doctrine = doctrine_monasticism_encouraged' + R + ': tenet_monasticism no longer exists', 1)
e('common/scripted_effects/sea_decisions_effects.txt', r'add_doctrine = tenet_unreformed_syncretism', 'add_tenet = tenet_unreformed_syncretism' + R, 1)
# --- adopt bureaucracy: 1.21 has no chinese_government / bureaucratic laws / that modifier
e('common/scripted_effects/sea_decisions_effects.txt', r'change_government = chinese_government', 'change_government = meritocratic_government' + R + ': chinese_government no longer exists', 3)
e('common/scripted_effects/sea_decisions_effects.txt', r'\n(\t+)(add_realm_law_skip_effects = bureaucratic_(?:vassal_)?authority_0)', r'\n\1# \2' + R + ': law no longer exists', 5)
e('common/scripted_effects/sea_decisions_effects.txt', r'\n(\t+)add_province_modifier = \{\n\t+modifier = converted_to_feudal_county_modifier\n\t+years = 10\n\t+\}', r'\n\1# add_province_modifier converted_to_feudal_county_modifier' + R + ': modifier no longer exists', 3)
# --- caucasus events
e('events/caucasus_events.txt', r'geographical_region = struggle_region_armenia', 'geographical_region = world_armenia' + R + ': struggle_region_armenia does not exist', 4)
e('events/caucasus_events.txt', r'any_county_province = \{\n(\t+)geographical_region = circassian_raid_region', r'any_county_province = {\n\1is_coastal = yes' + R + ': circassian_raid_region does not exist', 1)
e('events/caucasus_events.txt', r'add_gold = -25', 'remove_short_term_gold = 25' + R, 2)
e('events/caucasus_events.txt', r'caucasus_build_tower_effect = \{\n\t+LOCATION = [^\n]+\n\t+\}', 'caucasus_build_tower_effect = yes' + R + ': the effect takes no arguments', 3)
e('events/caucasus_events.txt', r'template = pirate_thamade_character', 'gender = male' + R + ': template pirate_thamade_character does not exist\n\t\t\tage = { 25 45 }\n\t\t\tculture = root.culture\n\t\t\tfaith = root.faith', 1)
# --- missing ROAR/RICE objects
e('common/scripted_triggers/sea_artifact_triggers.txt', r'culture = \{ has_unit_gfx = austronesian_unit_gfx \}', 'culture = { has_unit_gfx = southeast_asian_unit_gfx }' + R, 1)
e('events/sea_title_events.txt', r'culture = \{ has_name_list = name_list_chamic \}', 'culture = { has_cultural_pillar = heritage_chamic }' + R + ': name_list_chamic does not exist', 2)
for f, pat, rep, n in []: pass

apply = '--apply' in sys.argv
ok = True
byfile = {}
for f, pat, rep, n in E: byfile.setdefault(f, []).append((pat, rep, n))
for f, eds in byfile.items():
    s = open(f, encoding='utf-8-sig', newline='').read()
    crlf = '\r\n' in s
    t = s.replace('\r\n', '\n')
    for pat, rep, n in eds:
        t, k = re.subn(pat, rep, t)
        flag = '' if (n is None or k == n) else '  <-- expected %d' % n
        if flag: ok = False
        print('%-62s %3d  %s%s' % (f[-62:], k, pat[:60], flag))
    if apply:
        open(f, 'w', encoding='utf-8-sig', newline='').write(t.replace('\n', '\r\n') if crlf else t)
print('OK' if ok else 'MISMATCH')
