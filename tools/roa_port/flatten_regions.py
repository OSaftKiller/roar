"""Remove "Region 'x' has multiple entries for the province 'y'" errors without changing geography.

Such duplicates come from sub-regions / titles inside one region that overlap (e.g. ROAR's base
world regions). For every region the error.log reports, the region is rewritten as the exact set
of provinces it resolves to today (each province once). Non-list attributes (graphical, color,
generate_modifiers, ...) are kept. Membership stays identical.

Effective definitions are resolved like the game loads them (vanilla + mod, same file name
replaces, name order, last definition wins). Results are merged into
map_data/geographical_regions/zzz_roa_121_region_fixes.txt (existing entries for the same
region are replaced).

python flatten_regions.py [error.log] [--apply]
"""
import glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxblocks import read, blocks

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
VAN = 'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game'
LOG = next((a for a in sys.argv[1:] if not a.startswith('--')), 'C:/Users/Stefan/Desktop/logs 1.21/error.log')
OUT = os.path.join(ROOT, 'map_data/geographical_regions/zzz_roa_121_region_fixes.txt')
LISTS = ('provinces', 'counties', 'duchies', 'kingdoms', 'empires', 'regions')

def strip(t): return re.sub(r'#[^\n]*', '', t)
def effective(sub):
    files = {os.path.basename(f): f for f in glob.glob('%s/%s/*.txt' % (VAN, sub))}
    files.update({os.path.basename(f): f for f in glob.glob('%s/%s/*.txt' % (ROOT, sub))})
    return [files[k] for k in sorted(files)]

# title -> provinces
title_prov = {}
for f in effective('common/landed_titles'):
    t = strip(read(f)); stack = []
    for m in re.finditer(r'([\w\-]+)\s*=\s*\{|\{|\}|province\s*=\s*(\d+)', t):
        if m.group(2):
            for k in stack:
                if k and re.match(r'[ekdcbh]_', k): title_prov.setdefault(k, set()).add(int(m.group(2)))
        elif m.group(0) == '}':
            if stack: stack.pop()
        else:
            stack.append(m.group(1))

regions = {}
for f in effective('map_data/geographical_regions'):
    t = read(f)
    for k, a, b in blocks(t): regions[k] = t[a:b]

def lists(body):
    return {key: m.group(1).split() for key in LISTS
            for m in [re.search(r'\b%s\s*=\s*\{([^{}]*)\}' % key, strip(body))] if m}

cache = {}
def provs(region, seen=()):
    if region in cache: return cache[region]
    out = set()
    for kind, items in lists(regions.get(region, '')).items():
        for i in items:
            if kind == 'provinces':
                if i.isdigit(): out.add(int(i))
            elif kind == 'regions':
                if i not in seen and i in regions: out |= provs(i, seen + (region,))
            else:
                out |= title_prov.get(i, set())
    cache[region] = out
    return out

dup = set()
for l in open(LOG, encoding='utf-8', errors='replace'):
    m = re.search(r"Region '([^']+)' ha(?:ve|s) multiple entries for the province", l)
    if m: dup.add(m.group(1))

new = {}
for r in sorted(dup):
    if r not in regions: print('not found', r); continue
    body = strip(regions[r])
    inner = body[body.index('{') + 1: body.rindex('}')]
    for key in LISTS:
        inner = re.sub(r'\b%s\s*=\s*\{[^{}]*\}' % key, '', inner)
    attrs = [l.strip() for l in inner.split('\n') if l.strip()]
    ps = sorted(provs(r))
    rows = [' '.join(map(str, ps[i:i + 20])) for i in range(0, len(ps), 20)]
    txt = '%s = { # roa 1.21: flattened to its exact province set (was listing overlapping entries)\n' % r
    txt += ''.join('\t%s\n' % a for a in attrs)
    txt += '\tprovinces = {\n' + ''.join('\t\t%s\n' % row for row in rows) + '\t}\n}'
    new[r] = txt
print('regions flattened', len(new))

if '--apply' in sys.argv:
    cur = read(OUT) if os.path.exists(OUT) else ''
    keep = []
    pos = 0
    out = []
    for k, a, b in blocks(cur):
        if k in new:
            out.append(cur[pos:a].rstrip('\n'))  # drop the old copy (keep preceding comments)
            # remove the "# from ..." comment line belonging to the dropped block
            out[-1] = re.sub(r'\n# from [^\n]*$', '', out[-1])
            pos = b
    out.append(cur[pos:])
    text = '\n'.join(x for x in out if x is not None).rstrip('\n')
    text += '\n\n# roa 1.21: regions below are flattened by tools/roa_port/flatten_regions.py\n\n'
    text += '\n\n'.join(new[r] for r in sorted(new)) + '\n'
    with open(OUT, 'w', encoding='utf-8-sig', newline='\n') as fh: fh.write(text.lstrip('\ufeff'))
    print('written', OUT)
