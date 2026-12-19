"""Overrides for vanilla data that is keyed by vanilla province IDs / vanilla counties and does not fit the mod map.
- common/roads/road_types/00_base_roads.txt, 02_sea_roads.txt: vanilla roads filtered to valid ones on the mod map
- common/roads/road_modifiers/00_road_modifiers.txt: road lists filtered to the kept roads
- gfx/map/spline_network/spline_network.splnet: empty but valid binary (nodes are keyed by vanilla province IDs)
- common/trade/county_potential_trade_goods/county_potential_trade_goods.txt: filtered to counties of the mod
- common/connection_arrows/silk_road_arrows.txt: provinces without pixels removed, arrows with < 2 provinces dropped
Needs data/present_provinces.txt (run map_provinces.py first)."""
import glob, os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pdxblocks import read, blocks

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
VAN = r'C:/Program Files (x86)/Steam/steamapps/common/Crusader Kings III/game'
present = set(map(int, open(os.path.join(HERE, 'data', 'present_provinces.txt')).read().split()))
counties = set()
for f in glob.glob(ROOT + '/common/landed_titles/*.txt'):
    counties.update(re.findall(r'\b(c_[A-Za-z0-9_\-]+)\s*=\s*\{', read(f)))

def write(rel, text):
    p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8-sig', newline='\n').write(text)

# roads: keep vanilla roads whose provinces all exist and whose consecutive provinces are adjacent
import pickle
pairs = pickle.load(open(os.path.join(HERE, 'data', 'adjacent_pairs.pkl'), 'rb'))   # from map adjacency check
for line in open(os.path.join(ROOT, 'map_data', 'adjacencies.csv'), encoding='utf-8-sig', errors='replace'):
    q = line.split(';')
    if len(q) > 2 and q[0].strip().isdigit() and q[1].strip().isdigit():
        pairs.add(tuple(sorted((int(q[0]), int(q[1])))))
kept_roads = set(); road_stats = {}
for name in ('00_base_roads.txt', '02_sea_roads.txt'):
    t = read(VAN + '/common/roads/road_types/' + name)
    out = []; dropped_r = 0
    for k, s0, e0 in blocks(t):
        blk = t[s0:e0]
        provs = [int(x) for x in re.findall(r'^\s*(\d+)', re.search(r'provinces\s*=\s*\{([^}]*)\}', blk).group(1), re.M)]
        ok = all(x in present for x in provs) and all(tuple(sorted((a, c))) in pairs for a, c in zip(provs, provs[1:]))
        if ok:
            out.append(blk); kept_roads.add(k)
        else:
            dropped_r += 1
    road_stats[name] = (len(out), dropped_r)
    write(f'common/roads/road_types/{name}',
          f'# roa 1.21: vanilla roads filtered to roads that are valid on the mod map ({dropped_r} removed:\n'
          '# provinces without pixels or consecutive provinces that are not adjacent).\n'
          '# The spline network is empty; let the game generate it for the mod map (console: SplineNetwork.AppendAssets).\n\n'
          + '\n\n'.join(out) + '\n')
t = read(VAN + '/common/roads/road_modifiers/00_road_modifiers.txt')
def fix_type(m):
    items = [x for x in re.sub(r'#[^\n]*', '', m.group(2)).split() if x in kept_roads]
    return m.group(1) + 'type = {\n\t\t' + '\n\t\t'.join(items) + '\n\t}'
t2 = re.sub(r'(?m)^([ \t]*)type\s*=\s*\{([^}]*)\}', fix_type, t)   # only uncommented lines
write('common/roads/road_modifiers/00_road_modifiers.txt',
      '# roa 1.21: vanilla road modifiers; road lists filtered to the roads kept in common/roads/road_types.\n' + t2.lstrip('\ufeff'))

# spline network: version 4, three counters 0, three empty lists (Clausewitz binary)
tk = lambda x: struct.pack('<H', x)
i32 = lambda v: tk(0x000c) + struct.pack('<i', v)
b = tk(0x00ee) + tk(1) + i32(4) + tk(0x045a) + tk(1) + tk(3) + i32(0) + i32(0) + i32(0) + tk(4)
for sec in (0x05f4, 0x05f5, 0x05f6):
    b += tk(sec) + tk(1) + tk(3) + tk(4)
p = os.path.join(ROOT, 'gfx/map/spline_network/spline_network.splnet'); os.makedirs(os.path.dirname(p), exist_ok=True)
open(p, 'wb').write(b)

# trade goods
t = read(VAN + '/common/trade/county_potential_trade_goods/county_potential_trade_goods.txt')
kept = removed = 0
def fix(m):
    global kept, removed
    items = m.group(1).split(); k = [x for x in items if x in counties]
    kept += len(k); removed += len(items) - len(k)
    return 'counties = { ' + ' '.join(k) + ' }'
t2 = re.sub(r'counties\s*=\s*\{([^}]*)\}', fix, t)
write('common/trade/county_potential_trade_goods/county_potential_trade_goods.txt',
      '# roa 1.21: vanilla list filtered to counties that exist on the mod map.\n'
      '# TODO: assign trade goods to the mod-only counties.\n' + t2)

# silk road arrows
t = read(VAN + '/common/connection_arrows/silk_road_arrows.txt')
gone = []
def fixp(m):
    out = []
    for line in m.group(2).split('\n'):
        mm = re.match(r'\s*(\d+)', line)
        if mm and int(mm.group(1)) not in present:
            gone.append(mm.group(1)); continue
        out.append(line)
    return m.group(1) + '\n'.join(out) + m.group(3)
t2 = re.sub(r'(provinces\s*=\s*\{)([^}]*)(\})', fixp, t)
dropped = []
for k, s, e in reversed(blocks(t2)):
    lists = [re.findall(r'^\s*(\d+)', x, re.M) for x in re.findall(r'provinces\s*=\s*\{([^}]*)\}', t2[s:e])]
    if lists and min(len(x) for x in lists) < 2:
        t2 = t2[:s] + f'# roa 1.21: arrow "{k}" removed - fewer than two provinces left on the mod map' + t2[e:]; dropped.append(k)
write('common/connection_arrows/silk_road_arrows.txt',
      f'# roa 1.21: vanilla silk road arrows; province IDs without pixels on the mod map removed ({len(gone)}).\n'
      '# The remaining vanilla province IDs do not necessarily match the mod geography - redo for the mod map.\n' + t2.lstrip('\ufeff'))
print(f'roads {road_stats}, splnet empty; trade goods kept {kept} removed {removed}; '
      f'silk road provinces removed {len(gone)}, arrows dropped {dropped}')
