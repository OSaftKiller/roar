"""Compare vanilla history files that the mod does not override with the mod map/history.
provinces: overlap with mod province history and share of provinces whose colour matches between vanilla and mod definition.csv
titles: share of titles that exist in the mod, overlap with mod title history
characters: ID collisions with mod characters
Prints only files that look problematic. Use --apply to write empty overrides / filtered copies (comments in English)."""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxblocks import read, blocks

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
VAN = r'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game'
apply = '--apply' in sys.argv

def names(p):
    # compare provinces by their colour in definition.csv (names may be renamed by the mod, colours identify the province)
    d = {}
    for line in open(p, encoding='utf-8-sig', errors='replace'):
        x = line.split(';')
        if x[0].strip().isdigit() and len(x) > 3: d[int(x[0])] = (x[1].strip(), x[2].strip(), x[3].strip())
    return d
vn, mn = names(VAN + '/map_data/definition.csv'), names(ROOT + '/map_data/definition.csv')

def vanilla_only(sub):
    for f in sorted(glob.glob(f'{VAN}/{sub}/**/*.txt', recursive=True)):
        rel = os.path.relpath(f, VAN).replace('\\', '/')
        if not os.path.exists(f'{ROOT}/{rel}'): yield rel, f

def empty(rel, why):
    print(f'   -> empty override: {rel} ({why})')
    if apply:
        p = f'{ROOT}/{rel}'; os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8-sig', newline='\n').write(f'# roa 1.21: intentionally empty - {why}.\n')

# provinces
mod_p = set()
for f in glob.glob(ROOT + '/history/provinces/**/*.txt', recursive=True):
    mod_p.update(int(k) for k, _, _ in blocks(read(f)) if k.isdigit())
print('== history/provinces')
for rel, f in vanilla_only('history/provinces'):
    ids = [int(k) for k, _, _ in blocks(read(f)) if k.isdigit()]
    if not ids: continue
    same = sum(1 for i in ids if vn.get(i) == mn.get(i)) / len(ids)
    ov = sum(1 for i in ids if i in mod_p)
    if same < 0.5 or ov == len(ids):
        print(f'{rel}: {len(ids)} provinces, same colour {same:.0%}, defined by mod {ov}')
        empty(rel, 'vanilla province IDs do not match the mod map' if same < 0.5 else 'the mod defines all these provinces itself')

# titles
titles = set()
for f in glob.glob(ROOT + '/common/landed_titles/*.txt') + [g for g in glob.glob(VAN + '/common/landed_titles/*.txt')
                                                             if not os.path.exists(ROOT + '/common/landed_titles/' + os.path.basename(g))]:
    titles.update(re.findall(r'\b([hekdcb]_[A-Za-z0-9_\-]+)\s*=\s*\{', read(f)))
mod_t = set()
for f in glob.glob(ROOT + '/history/titles/**/*.txt', recursive=True):
    mod_t.update(k for k, _, _ in blocks(read(f)))
print('== history/titles')
for rel, f in vanilla_only('history/titles'):
    ks = [k for k, _, _ in blocks(read(f)) if re.match(r'[hekdcb]_', k)]
    if not ks: continue
    ex = sum(1 for k in ks if k in titles); dup = sum(1 for k in ks if k in mod_t)
    if ex / len(ks) < 0.5 or dup:
        print(f'{rel}: {len(ks)} titles, existing {ex}, also in mod history {dup}')
        empty(rel, 'vanilla title history for titles missing on the mod map or defined by the mod')

# characters
mod_c = set()
for f in glob.glob(ROOT + '/history/characters/**/*.txt', recursive=True):
    mod_c.update(k for k, _, _ in blocks(read(f)))
print('== history/characters')
for rel, f in vanilla_only('history/characters'):
    t = read(f); bl = blocks(t)
    col = [k for k, _, _ in bl if k in mod_c]
    if col:
        print(f'{rel}: {len(bl)} characters, ID collisions {len(col)}')
        if apply:
            out = t
            for k, s, e in reversed(bl):
                if k in mod_c: out = out[:s] + f'# roa 1.21: character {k} removed - the mod defines a character with the same ID' + out[e:]
            p = f'{ROOT}/{rel}'; os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'w', encoding='utf-8-sig', newline='\n').write('# roa 1.21: vanilla file, characters colliding with mod character IDs removed.\n' + out.lstrip('\ufeff'))
