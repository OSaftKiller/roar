import os
"""Find entries in mod-only files that redefine vanilla 1.21 entries of the same database.
Remove the redefinition when it contains no mod-specific identifiers (stale 1.17 copy)."""
import glob, os, re, sys, pickle, collections
sys.path.insert(0, os.path.dirname(__file__))
from pdxblocks import read, blocks, norm

ROOT = r'C:/Users/Stefan/Documents/Paradox Interactive/Crusader Kings III/mod/roa/common'
VAN = r'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game/common'
Vtok = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'vtokens.pkl'), 'rb'))
tok = re.compile(r'[A-Za-z_][A-Za-z0-9_]{2,}')
SKIP = {'on_action', 'landed_titles', 'culture', 'religion', 'defines', 'dna_data', 'named_colors', 'coat_of_arms',
        'bookmark_portraits', 'dynasties', 'dynasty_houses', 'province_terrain', 'genes', 'ethnicities'}
apply = '--apply' in sys.argv
stats = collections.Counter(); kept = collections.Counter()
for folder in sorted(os.listdir(ROOT)):
    if folder in SKIP or not os.path.isdir(f'{ROOT}/{folder}'): continue
    vdef = {}
    for f in glob.glob(f'{VAN}/{folder}/**/*.txt', recursive=True):
        rel = os.path.relpath(os.path.dirname(f), f'{VAN}/{folder}')
        t = read(f)
        for k, s, e in blocks(t):
            vdef[(rel, k)] = t[s:e]
    for f in glob.glob(f'{ROOT}/{folder}/**/*.txt', recursive=True):
        rel = os.path.relpath(os.path.dirname(f), f'{ROOT}/{folder}')
        if os.path.exists(f'{VAN}/{folder}/{os.path.relpath(f, ROOT + "/" + folder)}'): continue  # handled as file override
        t = read(f); out = t; removed = []
        for k, s, e in reversed(blocks(t)):
            if (rel, k) not in vdef or k.startswith('@'): continue
            mb = t[s:e]
            mtoks = {x for x in tok.findall(re.sub(r'#[^\n]*', '', mb)) if x not in Vtok}
            if mtoks or norm(mb) == norm(vdef[(rel, k)]) and False:
                kept[folder] += 1; continue
            removed.append(k)
            out = out[:s] + f'# roa 1.21: removed stale redefinition of vanilla "{k}" (vanilla 1.21 version applies)' + out[e:]
        if removed:
            stats[folder] += len(removed)
            print(f'{os.path.relpath(f, ROOT)}: {len(removed)} entfernt: {" ".join(reversed(removed[:6]))}{" ..." if len(removed) > 6 else ""}')
            if apply:
                open(f, 'w', encoding='utf-8-sig', newline='').write(out)
print('entfernt je Ordner:', dict(stats))
print('behalten (mit Mod-Inhalt):', dict(kept))
