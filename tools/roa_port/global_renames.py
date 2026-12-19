import os
"""Mod-wide mechanical renames 1.17 -> 1.21 (common/, events/, history/)."""
import glob, os, re, sys, collections
sys.path.insert(0, os.path.dirname(__file__))
from pdxblocks import read, blocks

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
VAN = r'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game'

# building -> district (special districts)
b2d = {}
for f in glob.glob(VAN + '/common/districts/*.txt') + glob.glob(ROOT + '/common/districts/*.txt'):
    t = read(f)
    for k, s, e in blocks(t):
        m = re.search(r'primary_building\s*=\s*(\w+)', t[s:e])
        if m: b2d[m.group(1)] = k

def district(m):
    eff, b = m.group(1), m.group(2)
    d = b2d.get(b)
    if not d:
        missing_d[b] += 1
        d = b + '_district'
    return f'{eff.replace("building", "district")} = {d}'

missing_d = collections.Counter()
RULES = [
    # tenets
    (r'\bhas_doctrine(\s*=\s*)(tenet_\w+)', r'has_tenet\1\2'),
    (r'\bdoctrine:(tenet_\w+)', r'tenet:\1'),
    # development -> prosperity
    (r'\bchange_development_progress_with_overflow\b', 'change_prosperity_progress_with_overflow'),
    (r'\bchange_development_progress\b', 'change_prosperity_progress'),
    (r'\bchange_development_level\b', 'change_prosperity_level'),
    (r'\bdevelopment_level\b', 'prosperity_level'),
    (r'\b(\w+)_development_growth_factor\b', r'\1_prosperity_growth_factor'),   # terrain/region templates
    (r'\b(\w*)development_(growth|decline)(\w*)\b', r'\1prosperity_\2\3'),   # all growth/decline modifiers
    (r'\bdevelopment_growth_factor\b', 'prosperity_growth_factor'),
    (r'\bdevelopment_growth\b', 'prosperity_growth'),
    # opinion / control
    (r'\bcounty_opinion', 'popular_opinion'),
    (r'\bdifferent_faith_county_opinion_mult\b', 'different_faith_popular_opinion_mult'),
    (r'\b(monthly_)?county_control_growth_factor\b', 'monthly_control_change_mult'),
    (r'\b(monthly_)?county_control_growth_add\b', 'monthly_control_change'),
    # special buildings -> special districts
    (r'\b(any|every|random|ordered)_special_building_province\b', r'\1_special_district_province'),
    (r'\bhas_special_building_slot\b', 'has_special_district_slot'),
    (r'\bhas_special_building\b', 'has_special_district'),
    (r'\b(add_special_building_slot|add_special_building)\s*=\s*(\w+)', district),
    # state faith -> state rite
    (r'\bset_state_faith\s*=\s*faith:(\w+)', r'set_state_rite = faith:\1.main_rite'),
    (r'\bset_state_faith\s*=\s*(\w+)\b', r'set_state_rite = faith:\1.main_rite'),
]
RULES = [(re.compile(p), r) for p, r in RULES]

stats = collections.Counter(); changed = 0
files = glob.glob(ROOT + '/common/**/*.txt', recursive=True) + glob.glob(ROOT + '/events/**/*.txt', recursive=True) + \
        glob.glob(ROOT + '/history/**/*.txt', recursive=True)
for f in files:
    raw = open(f, 'rb').read()
    try:
        t = raw.decode('utf-8')
    except UnicodeDecodeError:
        t = raw.decode('cp1252');
    o = t
    for i, (p, r) in enumerate(RULES):
        t, n = p.subn(r, t)
        if n: stats[p.pattern] += n
    if t != o:
        open(f, 'wb').write(t.encode('utf-8')); changed += 1
for k, n in stats.most_common():
    print(f'{n:6d}  {k}')
print('Dateien geaendert:', changed)
print('Buildings ohne District (Name geraten):', dict(missing_d))
