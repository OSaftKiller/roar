# Remaining issues for ROA on CK3 1.21.2

## Merchant domiciles and port review

The log predates the changes. 43 merchant titles referenced 19 nonexistent
counties. 12 are held in 867, 16 in 1066 and 15 in 1178. Some earlier
companies are retired by design. A missing owner during cleanup does not
establish that a former company needs a new ruler.

The original county keys are recorded in 07_starting_merchant_families.txt.
Where borders differ, these are regional approximations based on baronies,
settlement locations and title history. The vanilla company holders,
governments and retirement dates are unchanged.

| Vanilla county | ROA seat | Capital barony |
| --- | --- | --- |
| c_BAL_solbin | c_solbin | b_solbinju |
| c_BAL_supin | c_taju | b_taju |
| c_BAL_west_cheolli | c_cheoli | b_poju |
| c_BAL_xinzhou | c_fuyu | b_fuzhao |
| c_BAL_yizhou | c_buyeo | b_boduna |
| c_BAL_yongcheon | c_sanggyeong | b_sanggyeong |
| c_JAV_sunda | c_pakuan_pajajaran | b_JAV_Pakuan_Pajajaran |
| c_LIAO_raozhou | c_KHI_qingzhou | b_qingzhou |
| c_LIAO_wuzhou | c_hure | b_hure |
| c_aran | c_ganja | b_ganja |
| c_eman_wuguihai | c_samarga | b_nelma |
| c_eman_yerenhe | c_ulunga | b_ulunga |
| c_gobi_ongi_gol | c_berke | b_berke |
| c_gobi_ulaantatar | c_dingxiang | b_dzamin_uude |
| c_kara_khoja | c_turfan | b_turfan |
| c_luobupo | c_lop_nur | b_loulan |
| c_penza | c_serdosk | b_serdosk |
| c_riga | c_vidzeme | b_riga |
| c_vien_chan | c_chantabuli | b_chantabuli |

### Static checks

- All 1,751 merchant titles point to counties with a capital barony, map
  pixels and a holding in province history. The history check found 499
  held companies in 867, 588 in 1066 and 707 in 1178. Both the company
  holder and the seat county holder passed the birth and death date check.
  This check cannot simulate engine succession.
- Three overrides were removed. Vanilla now handles luxury contract selection,
  merchant market checks and republic auctions. Startup still excludes
  self-tribute. The location check that could drop a tributary assignment
  is gone. Adventurer provisions again require a domicile after a title grant.
- The Latros title uses Ionia, which contains Halikarnassos in ROA.

### Runtime checks still required

1. Start fresh games at all three bookmarks. Check the 43 invalid merchant
   capitals and 41 domicile relocation errors against fresh logs.
2. In 1178, check the four external company upgrades. The log shows two
   sets of four failures. The main building is already at level 2. Vanilla
   checks the owner's domicile for the main building. The log does not
   identify the owners or prove that the seat changes resolve this.
3. Run the annual merchant pulse and check the menagerie, curio and
   patrician auction destinations. Verify that camps receive provisions.

### Wider review

The static inventory covers 1,012 paths from the combined Git comparisons
of 3b32343 and 0eafe7b against b861a9d. The scan compared script changes
with earlier ROAR files or installed vanilla, checked brace counts and
flagged constants, comments, optional scope checks and removed conditions.
This is not a gameplay test or a manual review of every line of every asset.
All 20,333 character removal comments have corresponding ID declarations
in the merged files. Matching IDs alone do not verify biographies.

- Forest of Dean is the only ROA barony found without province pixels.
  ID 12826 now has its name back. Its land boundary, locators and connections
  still need reconstruction. Retired IDs without baronies remain unnamed.
- The old Caucasus intro calls, Roman and Persian stance traits and Armenian
  Cilicia event lack original dependencies. The commented Luzon, Bisaya and
  Alevi handlers also need review before use. These features are not restored.
  The inactive bureaucracy effect still contains branches for obsolete
  authority laws and has no active caller in ROA.
- Dvin Shuka and Khiva Bazaar history entries have no matching district
  definitions in the installed game or ROA. Restoring those buildings needs
  real district definitions and upgrade paths.
- Optional RICE content remains documented in RICE_COMPATIBILITY.md.
  Guards for expired schemes, departed activity participants and observer
  screens can represent valid game states and were not removed wholesale.

## Deferred | Failed court removal for Zhào Wēidé

- **Evidence** — 19 December 2026, 15:30:58, during the 1066 run. The same
  assertion appears in `error.log`, `debug.log` and `game.log` at
  `pdx_assert.cpp:619`. These are three records of one incident.
- **Observed behavior** — CK3 tried to remove Wēidé (`han_7147`, runtime ID
  39799) from the court of her father Zongdao (`han_6434`, runtime ID 37083,
  `d_gaoliang`). The engine reported that she was not a member of that court.
- **Source comparison** — The family, marriage and life dates in ROA
  `history/characters/zz_sea_overwrite_han.txt` match Vanilla
  `history/characters/han/zhao_8d99.txt`. The assertion has no script stack
  identifying the caller. The preceding contract error does not establish a
  causal link. Gameplay continued after the assertion.
- **Status** — Deferred. No court, family or event changes were made for this
  incident. Its cause and gameplay impact remain unconfirmed.
- **If reproduced** — Keep a save immediately before the incident, the in-game
  date, playset and steps. Compare Wēidé's actual employer and location with
  her father's court before and after the triggering action. Use the historical
  IDs above because runtime IDs can change between sessions.

## Trade routes | In-game checks pending

The 19 December log identified 323 routes touching 51 non-market endpoints.
ROA keeps one market per duchy. The static check found 756 distinct markets for
3,090 retained roads. It checked the declared baronies, their duchies, holding
assignments and capital defaults. Confirm market placement in new games at all
three bookmarks because existing saves retain their old markets.

Of the 323 routes, 164 keep their original path with corrected market definitions.
87 paths changed. 45 duplicate links and 12 routes inside a single market were
merged or removed. Another 15 Vanilla water routes served competing ports in
Pomerania and Kuyavia. ROA's existing inland markets cannot serve those sea
routes. Check access to Stettin and Kuyavia over land.

### Spline coverage

40 new adjacent province pairs have no direct matching strip in the shipped
spline network. Check the road graphics after regenerating splines in CK3.
The table lists one example route per pair. It does not cover pre-existing gaps.

| Layer | Province IDs | Example route |
| --- | --- | --- |
| Land | 124 - 126 | `bandava_to_medininkai_road` |
| Land | 130 - 153 | `pogesania_to_yatvyagi_road` |
| Land | 130 - 158 | `pogesania_to_yatvyagi_road` |
| Land | 157 - 158 | `pogesania_to_yatvyagi_road` |
| Land | 589 - 5473 | `kazan_to_martyuba_road` |
| Land | 889 - 5441 | `tyumen_to_ural_road` |
| Land | 1459 - 7675 | `darkhad_valley_to_arzhan_road` |
| Land | 2115 - 2125 | `artois_to_rouen_road` |
| Land | 2125 - 2133 | `artois_to_rouen_road` |
| Land | 2133 - 2135 | `artois_to_rouen_road` |
| Land | 5196 - 5285 | `chernigov_to_voronezh_road` |
| Land | 5285 - 5286 | `khopyor_to_voronezh_road` |
| Land | 7163 - 7168 | `iliq_to_qayaliq_road` |
| Land | 7163 - 16078 | `iliq_to_qayaliq_road` |
| Land | 7185 - 7193 | `chuguchak_to_hoboksar_road` |
| Land | 7190 - 7191 | `chuguchak_to_hoboksar_road` |
| Land | 7191 - 7193 | `chuguchak_to_hoboksar_road` |
| Land | 7412 - 7514 | `aley_to_terektai_road` |
| Land | 7435 - 15427 | `tomsk_to_kuzbas_road` |
| Land | 7489 - 7490 | `agairik_to_chuguchak_road` |
| Land | 7514 - 15945 | `aley_to_terektai_road` |
| Land | 7514 - 16033 | `katu_yaryk_to_kuzbas_road` |
| Land | 7584 - 15962 | `darkhad_valley_to_arzhan_road` |
| Land | 7618 - 15962 | `darkhad_valley_to_arzhan_road` |
| Land | 7631 - 16033 | `katu_yaryk_to_kuzbas_road` |
| Land | 7663 - 15427 | `katu_yaryk_to_kuzbas_road` |
| Land | 7673 - 7678 | `darkhad_valley_to_arzhan_road` |
| Land | 7675 - 7678 | `darkhad_valley_to_arzhan_road` |
| Sea | 445 - 1007 | `reval_to_oulu_sea_road` |
| Sea | 1316 - 8603 | `laksmanavati_to_goalpara_sea_road` |
| Sea | 5285 - 8583 | `voronezh_to_khopyor_sea_road` |
| Sea | 11790 - 12609 | `liao_zhenzhou_to_yuezhou_sea_road` |
| Sea | 12606 - 12609 | `liao_zhenzhou_to_yuezhou_sea_road` |
| Sea | 12662 - 15811 | `phi_pangasinan_to_phi_panay_sea_road` |
| Sea | 12684 - 15917 | `suma_ternate_to_suma_seram_sea_road` |
| Sea | 12685 - 17199 | `suma_luwu_to_suma_gorontalo_sea_road` |
| Sea | 12726 - 12769 | `jav_mataram_to_sum_lambri_sea_road` |
| Sea | 12726 - 16216 | `jav_mataram_to_sum_lambri_sea_road` |
| Sea | 12730 - 15063 | `mal_patani_to_mal_pahang_sea_road` |
| Sea | 12738 - 12769 | `jav_mataram_to_sum_lambri_sea_road` |

## Title history | Unresolved bookmark assignments

The 19 December 2026 log had 275 dead-holder and 97 missing-holder reports.
50 assignments on 30 titles were corrected in the source files. For Ufa the
ROA succession uses Okors (302289), Bezmer's son and the existing holder of
Yanokul, from 1063.1.2 until 1106.1.2. Verify both Ufa titles in 1066 and
check whether the assertion about removing Bezmer recurs.

The table covers the remaining **322 title and bookmark combinations**.
Each ID is the deceased holder reported by the engine. **Missing** means the
engine found no holder. A dash means no outstanding report from this log.
These are history inputs, not a count of titles still empty after game setup.

No invented rulers or automatic grants to nearby dukes were used. A replacement
needs a documented succession, a matching Vanilla title or a match to the
county capital barony, plus a living character for the relevant bookmark.
For some titles a later scripted assignment differs from the engine's result.
Check character definitions, dated transitions and competing overrides first.

| Title | 867 | 1066 | 1178 | ROA history source or missing block |
| --- | --- | --- | --- | --- |
| c_IDO_kai | **Missing** | **Missing** | **Missing** | k_maluku.txt |
| c_abun | **Missing** | **Missing** | **Missing** | k_ujung_samudranta.txt |
| c_agung_baru | - | sea_kayan_agung_baru_01 | sea_kayan_agung_baru_01 | k_tarakan.txt |
| c_aigun_china | **Missing** | **Missing** | **Missing** | No holder, government or liege entry |
| c_altyr | - | 303243 | 303243 | k_yenesei.txt |
| c_amarendrapura | - | - | khmer_tribhuvanaditya_01 | k_funan.txt |
| c_ambunti | - | papua008 | papua008 | k_north_iri-an.txt |
| c_angal | - | papua037 | papua037 | k_east_iri-an.txt |
| c_angoram | - | papua007 | papua007 | k_north_iri-an.txt |
| c_apsny | - | - | 1234366M4 | k_abkhazia.txt |
| c_arik_usun | - | - | dukha002 | k_otuken.txt |
| c_baibaliq | - | - | merkit003 | k_otuken.txt |
| c_baining | - | baining_papuan_01 | baining_papuan_01 | k_panua.txt |
| c_baliem | - | papua001 | papua001 | k_north_iri-an.txt |
| c_banda_sea | - | nunusaku_banda_1 | nunusaku_banda_1 | k_maluku.txt |
| c_bay-khaak | - | cik002 | cik002 | k_tuva.txt |
| c_berau | **Missing** | **Missing** | **Missing** | k_ujung_samudranta.txt |
| c_biak | - | biak_1 | biak_1 | k_north_iri-an.txt |
| c_boazi | - | papua042 | papua042 | k_south_iri-an.txt |
| c_boroo | - | - | merkit003 | k_otuken.txt |
| c_bula | - | nunusaku_bula_1 | nunusaku_bula_1 | k_maluku.txt |
| c_bulaka | - | papua041 | papua041 | k_south_iri-an.txt |
| c_chengle | **Missing** | **Missing** | **Missing** | No holder, government or liege entry |
| c_chuuk | **Missing** | **Missing** | **Missing** | k_micronesia.txt |
| c_dahur | **Missing** | **Missing** | **Missing** | No holder, government or liege entry |
| c_darialani | - | sea_magkaetae_01 | - | k_caucasus.txt |
| c_datadian | - | sea_kayan_datadian_01 | sea_kayan_datadian_01 | k_tarakan.txt |
| c_dayan_TEMP | **Missing** | **Missing** | **Missing** | No holder, government or liege entry |
| c_digoria | - | sea_aelbegatae_01 | - | k_caucasus.txt |
| c_divilikan | **Missing** | **Missing** | **Missing** | k_amianan.txt |
| c_dogiyai | - | papua016 | papua016 | k_north_iri-an.txt |
| c_dupaningan | **Missing** | **Missing** | **Missing** | k_amianan.txt |
| c_dzurdzukia | - | - | nakhchi_007 | k_caucasus.txt |
| c_elegest | - | cik001 | cik001 | k_tuva.txt |
| c_elevala | - | papua047 | papua047 | k_south_iri-an.txt |
| c_enga | - | papua038 | papua038 | k_east_iri-an.txt |
| c_ergel | **Missing** | **Missing** | **Missing** | No holder, government or liege entry |
| c_gogodala | - | papua043 | papua043 | k_south_iri-an.txt |
| c_guahan | **Missing** | **Missing** | **Missing** | k_micronesia.txt |
| c_hefa | **Missing** | **Missing** | **Missing** | No holder, government or liege entry |
| c_heicheng | **Missing** | **Missing** | **Missing** | No holder, government or liege entry |
| c_helong | - | sea_timor_helong_01_fic | sea_timor_helong_01_fic | k_timor.txt |
| c_hinggan | **Missing** | **Missing** | **Missing** | No holder, government or liege entry |
| c_houaphanh | - | - | mueangphuan015 | k_laos.txt |
| c_hourenshe_TEMP | - | cik002 | cik002 | k_tuva.txt |
| c_huli | - | papua_huli_01 | papua_huli_01 | k_east_iri-an.txt |
| c_ijivitari | - | papua031 | papua031 | k_east_iri-an.txt |
| c_irarutu | **Missing** | **Missing** | **Missing** | k_ujung_samudranta.txt |
| c_irik | - | 303243 | 303243 | k_yenesei.txt |
| c_isanapura | - | - | khmer_tribhuvanaditya_01 | k_funan.txt |
| c_isatabu | - | isatabu_papuan_01 | isatabu_papuan_01 | k_panua.txt |
| c_issar | - | 303243 | 303243 | k_yenesei.txt |
| c_jakedaqi | **Missing** | **Missing** | **Missing** | No holder, government or liege entry |
| c_jiangjungobi | - | 302972 | 302972 | k_dzungaria.txt |
| c_kamula | - | papua052 | papua052 | k_south_iri-an.txt |
| c_kapaur | **Missing** | **Missing** | **Missing** | k_ujung_samudranta.txt |
| c_kara-sayan | - | - | liaov038 | k_tuva.txt |
| c_karenni | **Missing** | **Missing** | **Missing** | No holder, government or liege entry |
| c_kemoro | - | papua054 | papua054 | k_south_iri-an.txt |
| c_kerema | - | papua033 | papua033 | k_east_iri-an.txt |
| c_khar_bukhyn | - | - | mongol008 | k_otuken.txt |
| c_kikori | - | papua050 | papua050 | k_south_iri-an.txt |
| c_kisteti | - | - | kistela_nakh | k_caucasus.txt |
| c_kiwai | - | papua051 | papua051 | k_south_iri-an.txt |
| c_koiali | - | papua030 | papua030 | k_east_iri-an.txt |
| c_kolepom | - | papua040 | papua040 | k_south_iri-an.txt |
| c_kopiago | - | papua004 | papua004 | k_north_iri-an.txt |
| c_korowai | - | papua049 | papua049 | k_south_iri-an.txt |
| c_kosrae | **Missing** | **Missing** | **Missing** | k_micronesia.txt |
| c_kotombaiwa | - | papua034 | papua034 | k_east_iri-an.txt |
| c_kumar | **Missing** | **Missing** | **Missing** | No holder, government or liege entry |
| c_kwale | - | papua029 | papua029 | k_east_iri-an.txt |
| c_lakshadvipa | - | 189041 | - | k_tamilakam.txt |
| c_larantuka | - | marapu_larantuka_1 | marapu_larantuka_1 | k_timor.txt |
| c_latangai | - | latangai_papuan_01 | latangai_papuan_01 | k_panua.txt |
| c_lauru | - | lauru_papuan_01 | lauru_papuan_01 | k_panua.txt |
| c_liwang | - | liwang_papuan_01 | liwang_papuan_01 | k_panua.txt |
| c_lolak | - | gorontalo001 | gorontalo001 | k_sulawesi.txt |
| c_maad | - | - | liaov038 | k_tuva.txt |
| c_madang | - | papua023 | papua023 | k_east_iri-an.txt |
| c_mahaga | - | mahaga_papuan_01 | mahaga_papuan_01 | k_panua.txt |
| c_mairasi | **Missing** | **Missing** | **Missing** | k_ujung_samudranta.txt |
| c_makira | - | makira_papuan_01 | makira_papuan_01 | k_panua.txt |
| c_maluligal | - | papua046 | papua046 | k_south_iri-an.txt |
| c_mambare | - | papua028 | papua028 | k_east_iri-an.txt |
| c_mamberamo | - | papua012 | papua012 | k_north_iri-an.txt |
| c_manus | - | manus_papuan_01 | manus_papuan_01 | k_panua.txt |
| c_mappi | - | papua048 | papua048 | k_south_iri-an.txt |
| c_maramapaina | - | maramapaina_papuan_01 | maramapaina_papuan_01 | k_panua.txt |
| c_marind | - | papua039 | papua039 | k_south_iri-an.txt |
| c_masohi | - | nunusaku_masohi_1 | nunusaku_masohi_1 | k_maluku.txt |
| c_mek | - | papua002 | papua002 | k_north_iri-an.txt |
| c_meneao | - | papua032 | papua032 | k_east_iri-an.txt |
| c_mengen | - | mengen_papuan_01 | mengen_papuan_01 | k_panua.txt |
| c_mergen | **Missing** | **Missing** | **Missing** | No holder, government or liege entry |
| c_momuna | - | papua005 | papua005 | k_north_iri-an.txt |
| c_moratau | - | papua027 | papua027 | k_east_iri-an.txt |
| c_morobe | - | papua020 | papua020 | k_east_iri-an.txt |
| c_mpur | **Missing** | **Missing** | **Missing** | k_ujung_samudranta.txt |
| c_muyua | - | papua026 | papua026 | k_east_iri-an.txt |
| c_nabire | - | papua015 | papua015 | k_north_iri-an.txt |
| c_naha_aya | - | sea_kayan_datadian_01 | sea_kayan_datadian_01 | k_tarakan.txt |
| c_nartsana | - | 183233 | - | k_caucasus.txt |
| c_nawa | - | papua018 | papua018 | k_north_iri-an.txt |
| c_nemangkawi | - | papua017 | papua017 | k_north_iri-an.txt |
| c_ngada | - | marapu_ngada_1 | marapu_ngada_1 | k_timor.txt |
| c_ngero | - | ngero_papuan_01 | ngero_papuan_01 | k_panua.txt |
| c_nogon | - | naiman002 | naiman002 | k_tuva.txt |
| c_ogrash | - | - | merkit003 | k_otuken.txt |
| c_oriomo | - | papua044 | papua044 | k_south_iri-an.txt |
| c_palau | - | - | palau002 | k_micronesia.txt |
| c_palu | - | kaili001 | kaili001 | k_sulawesi.txt |
| c_parahyangan | - | sea_sunda_parahyangan_02_fic | - | k_sunda.txt |
| c_pasangkayu | - | kaili001 | kaili001 | k_sulawesi.txt |
| c_pohnpei | **Missing** | **Missing** | **Missing** | k_micronesia.txt |
| c_pulo_tigah | - | - | sea_kadazan_pulo_tigah_02 | k_barune.txt |
| c_purari | - | papua035 | papua035 | k_east_iri-an.txt |
| c_qara-tun | - | - | mongol007 | k_otuken.txt |
| c_roviana | - | roviana_papuan_01 | roviana_papuan_01 | k_panua.txt |
| c_saipan | **Missing** | **Missing** | **Missing** | k_micronesia.txt |
| c_salawati | - | sea_salawati_1 | sea_salawati_1 | k_maluku.txt |
| c_samagaltay | - | naiman002 | naiman002 | k_tuva.txt |
| c_samaia | - | papua003 | papua003 | k_north_iri-an.txt |
| c_saryg-sep | - | cik002 | cik002 | k_tuva.txt |
| c_sawai | - | papua010 | papua010 | k_north_iri-an.txt |
| c_sentani | - | papua011 | papua011 | k_north_iri-an.txt |
| c_shenzhou_jilin | **Missing** | - | 194334 | k_goguryeo.txt |
| c_sougb | **Missing** | **Missing** | **Missing** | k_ujung_samudranta.txt |
| c_suau | - | papua024 | papua024 | k_east_iri-an.txt |
| c_sula | - | sea_sula_taliabu_01 | sea_sula_taliabu_01 | k_maluku.txt |
| c_talaud_islands | - | sea_minahasa_01 | sea_minahasa_01 | k_sulawesi.txt |
| c_tariku | - | papua019 | papua019 | k_north_iri-an.txt |
| c_tele_etu | - | - | merkit003 | k_otuken.txt |
| c_tinanggea | - | sea_tolaki_01 | sea_tolaki_01 | k_south_sulawesi.txt |
| c_tomu | - | papua053 | papua053 | k_south_iri-an.txt |
| c_topoyo | - | sea_mandar_01 | sea_mandar_01 | k_south_sulawesi.txt |
| c_tsatybaerzond | **Missing** | **Missing** | **Missing** | No holder, government or liege entry |
| c_tuula | - | - | mongol008 | k_otuken.txt |
| c_ulaan_kherem | - | - | mongol008 | k_otuken.txt |
| c_upat | - | papua022 | papua022 | k_east_iri-an.txt |
| c_vamino | - | papua009 | papua009 | k_north_iri-an.txt |
| c_vanatinai | - | papua025 | papua025 | k_east_iri-an.txt |
| c_wahgi | - | papua036 | papua036 | k_east_iri-an.txt |
| c_wampar | - | papua021 | papua021 | k_east_iri-an.txt |
| c_wewak | - | papua006 | papua006 | k_north_iri-an.txt |
| c_xiangkhouang | - | - | mueangphuan015 | k_laos.txt |
| c_yam | - | papua045 | papua045 | k_south_iri-an.txt |
| c_yap | **Missing** | **Missing** | **Missing** | k_micronesia.txt |
| c_yapen | - | papua014 | papua014 | k_north_iri-an.txt |
| d_alakol | - | - | 194213 | k_kipchak.txt |
| d_dzungar | - | basmyl002 | - | k_altai.txt |
| d_khazaria | - | 146194 | - | k_caspian_steppe.txt |
| d_kherlen | - | - | liaov034 | k_khamag.txt |
| d_kulusutai | - | - | liaov044 | k_khamag.txt |
| d_laamp_roma_1066 | - | - | sea_romani_3 | SEA_laamp_titles.txt |
| d_laamp_roma_867 | - | sea_romani_1 | sea_romani_1 | SEA_laamp_titles.txt |
| d_laamp_roma_936 | - | sea_romani_2 | sea_romani_2 | SEA_laamp_titles.txt |
| d_lebanon | - | 1234923 | - | k_syria.txt |
| d_liaozi | - | tribal_yanxun_zhao | tribal_yanxun_zhao | k_qianzhong.txt |
| d_otuken | - | - | kerait001 | k_otuken.txt |
| d_palau | - | - | palau002 | k_micronesia.txt |
| d_shira-ke_er | - | - | liaov045 | k_khamag.txt |
| d_tara | - | solqumyt001 | solqumyt001 | k_sibir.txt |
| d_turgay | - | roa_turkish08 | - | k_cuman.txt |
| k_pontic_steppe | - | - | 806 | k_pontic_steppe.txt |

### Active script differs from the logged holder

These are the last literal holder values found in the files. A reference can
itself be missing, invalid or superseded at runtime.

- 1066 `c_lakshadvipa` references `sea_malayali_lakshadvipa_4`. The log reports `189041`.
- 1178 `c_amarendrapura` references `sea_khmer_isanapura_04_fic`. The log reports `khmer_tribhuvanaditya_01`.
- 1178 `c_baibaliq` references `303262`. The log reports `merkit003`.
- 1178 `c_boroo` references `303262`. The log reports `merkit003`.
- 1178 `c_isanapura` references `sea_khmer_isanapura_04_fic`. The log reports `khmer_tribhuvanaditya_01`.
- 1178 `c_ogrash` references `tongra003`. The log reports `merkit003`.
- 1178 `c_pulo_tigah` references `sea_kadazan_pulo_tigah_03`. The log reports `sea_kadazan_pulo_tigah_02`.
- 1178 `c_tele_etu` references `303262`. The log reports `merkit003`.


c_venezia (province id: 2517) is under water