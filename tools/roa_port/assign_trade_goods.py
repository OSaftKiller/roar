"""Give ROAR-only counties potential trade goods, as close to vanilla as possible.

Vanilla 1.21 lists for every trade good the counties that can have it
(common/trade/county_potential_trade_goods). ROAR adds ~1,150 counties that are
in no list. For each of them:
  1. if one of its provinces is a vanilla province (same id AND same colour), it
     takes the goods of the vanilla county that province belonged to
     (capital province first) - typical when ROAR only split a vanilla county;
  2. otherwise it takes the goods most common among its neighbouring counties on
     the map (province adjacency from provinces.png), up to 4 like vanilla;
     islands use the counties across the neighbouring sea provinces.
Step 2 repeats so counties surrounded by other new counties get filled too.

python assign_trade_goods.py [--apply]
"""
import os, re, sys, glob
from collections import Counter, defaultdict
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxblocks import read, blocks

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
VAN = 'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game/'
GOODS = 'common/trade/county_potential_trade_goods/county_potential_trade_goods.txt'
MAXG = 4

def strip(t): return re.sub(r'#[^\n]*', '', t)
def goods_of(path):
    t = strip(read(path)); g = defaultdict(set)
    for k, a, b in blocks(t):
        m = re.search(r'counties\s*=\s*\{([^}]*)\}', t[a:b])
        if m:
            for c in m.group(1).split(): g[c].add(k)
    return g

def county_provs(files):
    res = {}
    for f in files:
        t = strip(read(f))
        for m in re.finditer(r'\b(c_[\w\-]+)\s*=\s*\{', t):
            j = m.end(); d = 1
            while d: d += (t[j] == '{') - (t[j] == '}'); j += 1
            ps = [int(p) for p in re.findall(r'province\s*=\s*(\d+)', t[m.end():j])]
            if ps: res[m.group(1)] = ps
    return res

def colours(path):
    d = {}
    for l in open(path, encoding='utf-8-sig', errors='replace'):
        p = l.split(';')
        if len(p) > 4 and p[0].isdigit():
            d[int(p[0])] = (int(p[1]), int(p[2]), int(p[3]))
    return d

vg = goods_of(VAN + GOODS)
mg = goods_of(os.path.join(ROOT, GOODS))
vfiles = {os.path.basename(f): f for f in glob.glob(VAN + 'common/landed_titles/*.txt')}
mfiles = dict(vfiles); mfiles.update({os.path.basename(f): f for f in glob.glob(os.path.join(ROOT, 'common/landed_titles/*.txt'))})
vcp = county_provs(vfiles.values()); mcp = county_provs(mfiles.values())
vcol = colours(VAN + 'map_data/definition.csv'); mcol = colours(os.path.join(ROOT, 'map_data/definition.csv'))
vprov2county = {p: c for c, ps in vcp.items() for p in ps}
prov2county = {p: c for c, ps in mcp.items() for p in ps}

assigned = {}
todo = [c for c in mcp if c not in mg]
src = Counter()
# step 1: vanilla province overlap
for c in todo:
    for p in mcp[c]:  # capital first
        if p in vprov2county and vcol.get(p) == mcol.get(p) and vg.get(vprov2county[p]):
            assigned[c] = set(vg[vprov2county[p]]); src['vanilla province'] += 1
            break

# province adjacency from the map
img = np.array(Image.open(os.path.join(ROOT, 'map_data/provinces.png')).convert('RGB')).astype(np.int64)
flat = (img[:, :, 0] << 16) | (img[:, :, 1] << 8) | img[:, :, 2]
col2id = {(r << 16) | (g << 8) | b: i for i, (r, g, b) in mcol.items()}
pairs = set()
for a, b in ((flat[:, :-1], flat[:, 1:]), (flat[:-1, :], flat[1:, :])):
    m = a != b
    pairs |= set(zip(a[m].tolist(), b[m].tolist()))
cadj = defaultdict(set)
padj = defaultdict(set)
for x, y in pairs:
    pa, pb = col2id.get(x), col2id.get(y)
    if pa and pb: padj[pa].add(pb); padj[pb].add(pa)
    ca, cb = prov2county.get(pa), prov2county.get(pb)
    if ca and cb and ca != cb:
        cadj[ca].add(cb); cadj[cb].add(ca)
# islands: counties across neighbouring non-county (sea) provinces, up to 3 sea hops
sea_adj = defaultdict(set)
for c, ps in mcp.items():
    frontier = {q for p in ps for q in padj[p] if q not in prov2county}
    seen = set(frontier)
    for hop in range(3):
        found = {prov2county[r] for q in frontier for r in padj[q] if r in prov2county and prov2county[r] != c}
        if found: sea_adj[c] = found; break
        frontier = {r for q in frontier for r in padj[q] if r not in prov2county and r not in seen}
        seen |= frontier

# step 2: neighbours, repeated
def known(c): return mg.get(c) or assigned.get(c)
for rnd in range(30):
    changed = 0
    for c in todo:
        if c in assigned: continue
        cnt = Counter()
        nbs = [n for n in cadj[c] if known(n)] or [n for n in sea_adj[c] if known(n)]
        for n in nbs: cnt.update(known(n))
        if not nbs: continue
        assigned[c] = {g for g, _ in cnt.most_common(MAXG)}; src['neighbours'] += 1; changed += 1
    if not changed: break
# step 3: historical overrides for ROAR-only areas where neighbour inheritance is not plausible
# (kingdom -> goods; applied to the ROAR-only counties of that kingdom)
HIST = {
    'k_east_iri-an': 'fish fruit wood spices', 'k_north_iri-an': 'fish fruit wood spices',
    'k_south_iri-an': 'fish fruit wood spices', 'k_panua': 'fish fruit wood spices',  # sago/taro, nutmeg in the west
    'k_micronesia': 'fish fruit wood',  # coconut, fishing
    'k_timor': 'wood incense honey fish',  # sandalwood, beeswax
    'k_khamag': 'horses cattle wool iron', 'k_gobi': 'horses cattle wool salt',
    'k_bargujin': 'furs fish horses cattle', 'k_shiwei': 'furs horses cattle wool',
    'k_nenetsia': 'furs fish meat ivory',  # reindeer, walrus/mammoth ivory
    'k_vychegda': 'furs wood honey salt',  # Solvychegodsk salt
}
HIST_COUNTIES = {c: 'fish fruit wood' for c in ('c_pohnpei', 'c_chuuk', 'c_kosrae', 'c_guahan', 'c_saipan', 'c_palau', 'c_yap')}
def kingdom_of():
    t = strip(read(os.path.join(ROOT, 'common/landed_titles/00_landed_titles.txt')))
    stack, res = [], {}
    for m in re.finditer(r'([\w\-]+)\s*=\s*\{|\{|\}', t):
        g = m.group(0)
        if g == '}':
            if stack: stack.pop()
        elif m.group(1):
            n = m.group(1)
            if n.startswith('c_'): res[n] = next((x for x in reversed(stack) if x and x.startswith('k_')), None)
            stack.append(n)
        else: stack.append(None)
    return res
c2k = kingdom_of()
for c in todo:
    h = HIST_COUNTIES.get(c) or HIST.get(c2k.get(c))
    if h:
        assigned[c] = {'trade_good_' + g for g in h.split()}; src['historical'] += 1
left = [c for c in todo if c not in assigned]
print('ROAR counties without goods', len(todo), '| from vanilla province', src['vanilla province'],
      '| from neighbours', src['neighbours'], '| historical override', src['historical'], '| still empty', len(left), left[:15])

if '--apply' in sys.argv:
    path = os.path.join(ROOT, GOODS)
    raw = open(path, encoding='utf-8-sig', newline='').read(); crlf = '\r\n' in raw
    t = raw.replace('\r\n', '\n')
    per_good = defaultdict(list)
    for c, gs in sorted(assigned.items()):
        for g in gs: per_good[g].append(c)
    out, pos, missing = [], 0, []
    keys = set()
    for k, a, b in blocks(t):
        keys.add(k)
        if k not in per_good: continue
        body = t[a:b]
        i = body.rindex('}', 0, body.rindex('}'))  # closing brace of counties = { }
        add = ' # roa 1.21: ROAR counties (tools/roa_port/assign_trade_goods.py)\n\t\t' + ' '.join(per_good[k]) + '\n\t'
        body = body[:i].rstrip() + add + body[i:]
        out.append(t[pos:a]); out.append(body); pos = b
    out.append(t[pos:])
    missing = [g for g in per_good if g not in keys]
    nt = ''.join(out)
    open(path, 'w', encoding='utf-8-sig', newline='').write(nt.replace('\n', '\r\n') if crlf else nt)
    print('written; goods not present in mod file:', missing)
